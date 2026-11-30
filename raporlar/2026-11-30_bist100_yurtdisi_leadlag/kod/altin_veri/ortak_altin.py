"""Altın kolu ortak yardımcıları (ham veri yükleme + panel okuma).

Paneller (veri/altin/):
  saatlik_utc.parquet   index T_utc = UTC saat başı. <SYM> = log(bitişi <= T olan son barın kapanışı).
                        barvar_<SYM>: (T-1s, T] içinde gerçek bar bitti mi. roll_<SYM>/sicrama_<SYM>: vadeli
                        kontrat değişimi / veri sıçraması bayrağı. hafta_sonu, cme_ara: (T-1s,T] CME kapanışına değiyor.
  gunluk_esanli.parquet index tarih_ET. (1) Yahoo günlük log kapanışları, sütun adında kapanış saati (ET):
                        GLD_1600, GSPC_1600 ... VIX_1615, GC_settle1330, ES_settle1600, DXY_1500, TNX_1500,
                        SI_gunluk_saatbelirsiz; roll_*/sicrama_* bayrakları (2000+).
                        (2) snap1600_<SYM>: saatlik veriden 16:00 ET (20 UTC yaz / 21 UTC kış) anlık görüntü
                        (2024+); snapbar_*, snaproll_* (son 24 saatte roll/sıçrama), yarim_gun, anlik_utc.
  m5_m15.parquet        5 dk UTC ızgara; m5_<SYM>, m15_<SYM> (yalnız :00/:15/:30/:45'te dolu) + bayraklar.
Kullanım:
  import sys; sys.path.insert(0, '<kod/altin_veri>'); from ortak_altin import panel, getiri
  h = panel('saatlik'); r = getiri(h, 'GC=F', adim=1)   # NaN = kullanma
  g = panel('gunluk'); uzun = g[['GLD_1600','GSPC_1600']].diff()   # eşli kapanışlar
"""
import os
import numpy as np
import pandas as pd

RAW = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin"
OUT = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri/altin"
ET = "America/New_York"
FUT = ["GC=F", "SI=F", "ES=F", "NQ=F", "YM=F", "RTY=F"]
# Seans kapanışı (ET saat:dk) — son bar bu saatte biter. None = 24 saat (kesme yok)
CLOSE_ET = {**{s: (17, 0) for s in FUT}, "^GSPC": (16, 0), "^NDX": (16, 0), "GLD": (16, 0),
            "^VIX": (16, 15), "^TNX": (15, 0), "DX-Y.NYB": (17, 0)}
STEP = {"h1": "60min", "m5": "5min", "m15": "15min"}
TODAY = pd.Timestamp("2026-11-30")


def load_raw(sym, kind):
    """Ham Yahoo barı; yarım (canlı) son bar ve bugünün günlük satırı atılır."""
    d = pd.read_parquet(os.path.join(RAW, kind, sym.replace("/", "_") + ".parquet"))
    if kind == "daily":
        return d[d["ldate"] < TODAY]
    st = pd.Timedelta(STEP[kind])
    ok = (d.index.second == 0) & ((d.index - d.index.floor("5min")) == pd.Timedelta(0))
    d = d[ok]
    # bugün henüz bitmemiş bar (indirme ~15:00 UTC) — son barı at
    return d.iloc[:-1] if d.index[-1] + st > pd.Timestamp("2026-11-30 14:55", tz="UTC") else d


def bar_end(d, sym, kind):
    """Bar bitiş zamanı = min(başlangıç+aralık, sonraki bar başlangıcı, seans kapanışı)."""
    i = d.index.as_unit("ns").asi8
    end = i + pd.Timedelta(STEP[kind]).value
    nxt = np.r_[i[1:], np.iinfo(np.int64).max]
    end = np.minimum(end, nxt)
    ce = CLOSE_ET.get(sym)
    if ce:
        et = d.index.tz_convert(ET)
        cap = (et.tz_localize(None).normalize() + pd.Timedelta(hours=ce[0], minutes=ce[1])).tz_localize(ET, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").as_unit("ns").asi8
        use = i < cap
        end = np.where(use, np.minimum(end, cap), end)
    end = pd.DatetimeIndex(end).tz_localize("UTC")
    return end


def known_at(d, sym, kind, grid):
    """grid (UTC) anlarında bilinen son kapanış (bitişi <= T olan son bar)."""
    e = bar_end(d, sym, kind)
    s = pd.Series(d["c"].values, index=e)
    grid = pd.DatetimeIndex(grid).as_unit("ns")
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.reindex(s.index.union(grid)).ffill().reindex(grid)


def panel(name):
    f = {"saatlik": "saatlik_utc", "gunluk": "gunluk_esanli", "uzun": "gunluk_uzun", "m5_m15": "m5_m15"}[name]
    return pd.read_parquet(os.path.join(OUT, f + ".parquet"))


def getiri(h, sym, adim=1, pre=""):
    """Panelden adim-adımlık log getiri. NaN: başlangıç ya da bitiş anında taze bar yok, pencere
    hafta sonu/CME arasına, roll ya da sıçrama bayrağına değiyor. pre='m5_'/'m15_' 5/15 dk panel için;
    m15 için sonuç yalnız :00/:15/:30/:45 satırlarında döner."""
    c = pre + sym
    k = 3 if pre == "m15_" else 1  # m15: 5 dk ızgarada 3 satır = 1 bar
    bad = (h["hafta_sonu"] | h["cme_ara"]).astype(int)
    for f in (f"roll_{c}", f"sicrama_{c}"):
        if f in h:
            bad = bad | h[f].astype(int)
    bad = bad.rolling(adim * k).max().fillna(1).astype(bool)
    if k == 3:
        sel = h.index.minute % 15 == 0
        h, bad = h[sel], bad[sel]
    fr = h[f"barvar_{c}"]
    r = h[c].diff(adim)
    bad = bad | ~fr | ~fr.shift(adim, fill_value=False)
    return r.mask(bad)


def panel_v2():
    """G4 düzeltilmiş saatlik panel (saatlik_utc_v2.parquet): roll_v2_* = takvim ∪ boşluk ∪ 16:00 baz sıçraması;
    sicrama_v2_* ex-ante; veri_hata (>=4 vadelide aynı anda boşluk); ozel_gun = tatil | yarim_gun | tatil_donus;
    islem_gunu (CME seans tarihi), saat_ET (bar bitişi)."""
    return pd.read_parquet(os.path.join(OUT, "saatlik_utc_v2.parquet"))


def getiri_v2(h, sym, adim=1, sicrama_haric=False, ozel_haric=True):
    """panel_v2() üzerinde adim saatlik log getiri. NaN: başlangıç/bitişte taze bar yok, pencere hafta sonuna,
    roll_v2'ye, veri_hata'ya (ve ozel_haric ise özel güne; sicrama_haric ise sicrama_v2'ye) değiyor.
    CME günlük arası (cme_ara) maske DEĞİL. Eski getiri() değişmedi."""
    bad = h["hafta_sonu"].astype(bool) | h["veri_hata"].astype(bool)
    if f"roll_v2_{sym}" in h:
        bad = bad | h[f"roll_v2_{sym}"].astype(bool)
    if sicrama_haric and f"sicrama_v2_{sym}" in h:
        bad = bad | h[f"sicrama_v2_{sym}"].astype(bool)
    if ozel_haric:
        bad = bad | h["ozel_gun"].astype(bool)
    bad = bad.astype(int).rolling(adim, min_periods=adim).max().fillna(1).astype(bool)
    fr = h[f"barvar_v2_{sym}"] if f"barvar_v2_{sym}" in h else h[f"barvar_{sym}"]
    fr = fr.astype(bool)
    # başlangıç CME arasında (17-18 ET) ise 17:00 kapanışı geçerli başlangıç fiyatıdır
    fr0 = fr | (h["cme_ara"].astype(bool) & fr.shift(1, fill_value=False))
    r = h[sym].diff(adim)
    bad = bad | ~fr | ~fr0.shift(adim, fill_value=False)
    return r.mask(bad)
