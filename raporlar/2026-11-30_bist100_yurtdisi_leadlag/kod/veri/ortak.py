"""Okuma yardımcıları (BIST100 <- yurt dışı lead-lag).
    import sys; sys.path.insert(0, '/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri'); import ortak
    g = ortak.load_panel('gunluk')    # panel_gunluk.parquet (index = BIST günü)
    s = ortak.load_panel('saatlik')   # panel_saatlik.parquet
    d = ortak.load_daily('^GSPC')     # temiz günlük seri + close_utc + r (log getiri)
    x = ortak.snap('ES=F', pd.DatetimeIndex([...], tz='UTC'))   # T anında bilinen son fiyat (bar bitişi <= T)
Ham veri: BASE (scratchpad). İşlenmiş paneller: VERI. Zaman kuralları: zaman.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import zaman

BASE = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data"
VERI = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "veri")
STEP = {"h1": pd.Timedelta(minutes=60), "m5": pd.Timedelta(minutes=5)}
CASH_FOR_FUT = {"ES=F": "^GSPC", "NQ=F": "^NDX", "YM=F": "^DJI", "RTY=F": "^RUT"}


def raw(sym, kind="daily"):
    """Ham Yahoo parquet (o,h,l,c,adj,v,ldate; index = UTC bar başlangıcı)."""
    return pd.read_parquet(os.path.join(BASE, kind, sym.replace("/", "_") + ".parquet"))


def asof_cut(sym):
    """İndirme anı (dosya mtime, UTC): kapanışı bu andan sonra olan günlük satırlar eksik gün sayılır."""
    return pd.Timestamp(os.path.getmtime(os.path.join(BASE, "daily", sym + ".parquet")), unit="s", tz="UTC")


def load_daily(sym, sigma_filter=12.0, fix_roll=True):
    """Temiz günlük seri. Sütunlar: o,h,l,c,adj,v, px (getiri fiyatı: adj), close_utc, r (log getiri, önceki geçerli kapanıştan),
    bayrak (''/'tatil_kopya'/'sigma'/'roll'). index = borsa yerel tarihi.
    - Bitmemiş gün (close_utc > indirme anı) atılır.
    - Tatil kopyası (o=h=l=c=önceki c) atılır.
    - Yurt dışı: |r| > sigma_filter x geçmiş 250g std -> r=NaN (simetrik). Vadeli roll günleri nakit endeks getirisiyle değiştirilir.
    - XU100/XU030/XBANK: 2020-07-27 öncesi 100'e bölünmemişse bölünür."""
    d = raw(sym).copy()
    d.index = pd.DatetimeIndex(d["ldate"].values); d = d[~d.index.duplicated(keep="last")].drop(columns="ldate").sort_index()
    d = d[(d["c"] > 0) & d["c"].notna()]
    d["close_utc"] = zaman.close_utc(sym, d.index)
    d = d[d["close_utc"] <= asof_cut(sym) - pd.Timedelta(minutes=20)]
    if sym.endswith(".IS"):
        j = np.log(d["c"]).diff()
        big = j[j.abs() > np.log(20)]
        for t, v in big.items():  # 100'e bölünme
            f = np.exp(v); f = 10 ** np.round(np.log10(f))
            for col in ["o", "h", "l", "c", "adj"]: d.loc[d.index < t, col] = d.loc[d.index < t, col] * f
    pc = d["c"].shift(1)
    dup = (d["o"] == d["h"]) & (d["h"] == d["l"]) & (d["l"] == d["c"]) & (d["c"] == pc)
    d = d[~dup]
    d["px"] = d["adj"].where(d["adj"] > 0, d["c"])
    d["r"] = np.log(d["px"]).diff()
    d["bayrak"] = ""
    if not sym.endswith(".IS"):
        sd = d["r"].rolling(250, min_periods=60).std().shift(1)
        bad = (d["r"].abs() > sigma_filter * sd) & sd.notna()
        d.loc[bad, "r"] = np.nan; d.loc[bad, "bayrak"] = "sigma"
    if fix_roll and sym in CASH_FOR_FUT:
        c = load_daily(CASH_FOR_FUT[sym], fix_roll=False)["r"].reindex(d.index)
        diff = (d["r"] - c)
        mad = diff.abs().rolling(250, min_periods=60).median().shift(1)
        rollwin = d.index.month.isin([3, 6, 9, 12]) & (d.index.day >= 7) & (d.index.day <= 22)
        roll = rollwin & (diff.abs() > np.maximum(8 * mad, 0.002)) & c.notna()
        d.loc[roll, "r"] = c[roll]; d.loc[roll, "bayrak"] = "roll"
    d.attrs["n_tatil_kopya"] = int(dup.sum())
    return d


def load_panel(name="gunluk"):
    """name: 'gunluk' | 'saatlik'. index = BIST işlem günü (tz-naive tarih)."""
    return pd.read_parquet(os.path.join(VERI, f"panel_{name}.parquet"))


def bar_series(sym, kind="h1"):
    """Gün-içi kapanış serisi, index = bar BİTİŞ anı (UTC; nakit borsada son bar seans kapanışında biter)."""
    h = raw(sym, kind)
    end = zaman.bar_end(sym, h.index, STEP[kind])
    s = pd.Series(h["c"].values, index=end).sort_index()
    return s[~s.index.duplicated(keep="last")].dropna()


def snap(sym, targets, kind="h1", max_age="5D", series=None):
    """T anında bilinen son fiyat: bitiş zamanı <= T olan son barın kapanışı. Dönüş: DataFrame(px, bar_end, age_min)."""
    s = bar_series(sym, kind) if series is None else series
    tg = pd.DatetimeIndex(targets)
    pos = s.index.searchsorted(tg, side="right") - 1
    okp = pos >= 0
    px = np.where(okp, s.values[np.clip(pos, 0, None)], np.nan)
    be = pd.DatetimeIndex(np.where(okp, s.index.values[np.clip(pos, 0, None)], np.datetime64("NaT"))).tz_localize("UTC")
    age = (tg - be) / pd.Timedelta(minutes=1)
    px = np.where((age > pd.Timedelta(max_age) / pd.Timedelta(minutes=1)) | (tg < s.index[0]), np.nan, px)
    return pd.DataFrame({"px": px, "bar_end": be, "age_min": age}, index=tg)
