"""Altın kolu panelleri: saatlik_utc, gunluk_esanli, m5_m15 + roll tespiti.
Çalıştır: python3 -I panel_uret.py   (önce zaman_dogrula.py)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from ortak_altin import load_raw, bar_end, known_at, ET, OUT, FUT

H1 = ["GC=F", "SI=F", "ES=F", "NQ=F", "YM=F", "RTY=F", "^GSPC", "^NDX", "^VIX", "DX-Y.NYB", "^TNX", "GLD"]
MX = ["GC=F", "ES=F", "NQ=F", "DX-Y.NYB"]
NOVOL = {"^VIX", "DX-Y.NYB", "^TNX", "^GSPC", "^NDX"}  # Yahoo hacmi yok/anlamsız (endeks)
log = {}


# ---------- CME takvim bayrakları (UTC ızgara için) ----------
def cme_flags(grid, step):
    """(T-step, T] aralığı hafta sonu kapanışına (Cuma 17:00 – Pazar 18:00 ET) ya da
    günlük araya (17:00–18:00 ET) değiyorsa True."""
    out_w, out_b = np.zeros(len(grid), bool), np.zeros(len(grid), bool)
    sub = pd.Timedelta(minutes=5)
    n = int(pd.Timedelta(step) / sub)
    for k in range(n):
        t = (grid - k * sub - sub / 2).tz_convert(ET)  # aralık içindeki örnek noktalar
        dow, hr = t.dayofweek, t.hour
        wk = (dow == 5) | ((dow == 4) & (hr >= 17)) | ((dow == 6) & (hr < 18))
        br = (~wk) & (hr == 17)
        out_w |= np.asarray(wk); out_b |= np.asarray(br)
    return out_w, out_b


# ---------- gün içi roll tespiti ----------
def third_fridays(years, months):
    out = []
    for y in years:
        for mo in months:
            d = pd.Timestamp(y, mo, 15)
            out.append(d + pd.Timedelta(days=(4 - d.dayofweek) % 7))
    return pd.DatetimeIndex(out)


def wide_window(sym, y0, y1):
    """Geniş roll penceresi (ET tarihleri): Yahoo bu aralıkta kontratlar arasında gidip gelebiliyor."""
    out = set()
    B = pd.offsets.BDay
    if sym in ("ES=F", "NQ=F", "YM=F", "RTY=F"):
        for tf in third_fridays(range(y0, y1 + 1), [3, 6, 9, 12]):
            out |= set(pd.bdate_range(tf - B(8), tf + B(1)))
    else:
        months = [1, 3, 5, 7, 11] if sym == "GC=F" else [2, 4, 6, 8, 11]
        for y in range(y0, y1 + 1):
            for mo in months:
                f = pd.Timestamp(y, mo, 1) + pd.offsets.MonthBegin(1)
                f = f if f.dayofweek < 5 else f + B(1)
                out |= set(pd.bdate_range(f - B(4), f + B(10)))
    return out


def roll_bars(d, sym, kind):
    """Açılış - önceki kapanış boşluğu. Bitişik barlarda |boşluk| > max(eşik, 10×robust ölçek);
    bitişik olmayan ve 18:00 ET seans açılışı olmayan barlarda (ör. vade Cuması 16:00 ET tek-baskı bar) > 30 bps.
    Geniş roll penceresindeki ya da aynı gün >=2 kez tekrarlayan (kontrat gidip gelmesi) -> roll; diğerleri -> sicrama.
    Döner: roll_maskesi, sicrama_maskesi, tekil_bayrak, boşluk(bps)"""
    e = bar_end(d, sym, kind)
    contig = np.r_[False, e[:-1].asi8 == d.index.as_unit("ns").asi8[1:]]
    g = pd.Series(np.log(d.o / d.c.shift(1)).values * 1e4, index=d.index)
    gc = g.where(contig)
    sc = 1.4826 * gc.abs().rolling(500, min_periods=50).median().bfill()
    thr = np.maximum({"h1": 15, "m15": 12, "m5": 10}[kind], 10 * sc)
    et = d.index.tz_convert(ET)
    sess_open = (et.hour == 18) & (et.minute == 0)
    f1 = pd.Series(contig, index=d.index) & (g.abs() > thr)
    f2 = pd.Series(~contig & ~sess_open, index=d.index) & (g.abs() > 30)
    f = (f1 | f2).fillna(False)
    day = pd.Series(et.tz_localize(None).normalize(), index=d.index)
    win = day.isin(wide_window(sym, et[0].year, et[-1].year))
    flip = f.groupby(day.values).transform("sum") >= 2
    roll = (f & win) | (flip & win)
    sic = (f & ~win) | (flip & ~win)
    return roll, sic, f, g


def fresh_flags(d, sym, kind, grid):
    """(T-step, T] içinde biten gerçek bar var mı (hacimli ya da hacimsiz seri)."""
    e = bar_end(d, sym, kind)
    ok = np.ones(len(d), bool) if sym in NOVOL else (d.v.fillna(0).values > 0)
    s = pd.Series(1, index=e[ok]).groupby(level=0).sum()
    step = pd.Timedelta({"h1": "60min", "m5": "5min", "m15": "15min"}[kind])
    gi = grid.as_unit("ns").asi8
    ei = np.sort(s.index.as_unit("ns").asi8)
    lo = np.searchsorted(ei, gi - step.value, side="right")
    hi = np.searchsorted(ei, gi, side="right")
    return hi > lo


def flag_on_grid(d, sym, kind, mask, grid):
    e = bar_end(d, sym, kind)[np.asarray(mask)]
    step = pd.Timedelta({"h1": "60min", "m5": "5min", "m15": "15min"}[kind])
    gi = grid.as_unit("ns").asi8; ei = np.sort(e.as_unit("ns").asi8)
    return np.searchsorted(ei, gi, side="right") > np.searchsorted(ei, gi - step.value, side="right")


def intraday_panel(kind_list, syms, step, fname):
    raws = {(k, s): load_raw(s, k) for k in kind_list for s in syms}
    t0 = min(r.index[0] for r in raws.values()).ceil(step)
    t1 = max(bar_end(r, s, k)[-1] for (k, s), r in raws.items()).floor(step)
    grid = pd.date_range(t0, t1, freq=step, tz="UTC").as_unit("ns")
    P = {}
    for (k, s), d in raws.items():
        pre = "" if len(kind_list) == 1 else k + "_"
        g = grid if k != "m15" else grid[(grid.minute % 15) == 0]
        P[pre + s] = pd.Series(np.log(known_at(d, s, k, g).values), index=g).reindex(grid)
        P[f"barvar_{pre}{s}"] = pd.Series(fresh_flags(d, s, k, g), index=g).reindex(grid).fillna(False).astype(bool)
        if s in FUT:
            fl, sic, single, gc = roll_bars(d, s, k)
            P[f"roll_{pre}{s}"] = pd.Series(flag_on_grid(d, s, k, fl.values, g), index=g).reindex(grid).fillna(False).astype(bool)
            if s in ("ES=F", "NQ=F", "YM=F", "RTY=F"):  # vade Cuması 16:00 ET -> sonraki işlem günü 17:00 ET (Pazar açılışı dahil)
                cm = np.zeros(len(grid), bool)
                for tf in third_fridays(range(grid[0].year, grid[-1].year + 1), [3, 6, 9, 12]):
                    a_ = pd.Timestamp(tf + pd.Timedelta(hours=16)).tz_localize(ET).tz_convert("UTC")
                    b_ = pd.Timestamp(tf + pd.offsets.BDay(1) + pd.Timedelta(hours=17)).tz_localize(ET).tz_convert("UTC")
                    cm |= np.asarray((grid > a_) & (grid <= b_))
                P[f"roll_{pre}{s}"] = P[f"roll_{pre}{s}"] | cm
            P[f"sicrama_{pre}{s}"] = pd.Series(flag_on_grid(d, s, k, sic.values, g), index=g).reindex(grid).fillna(False).astype(bool)
            ev = single[single & fl].index
            log[f"{k}_{s}_roll_bar"] = len(ev)
            log[f"{k}_{s}_sicrama_bar"] = int((single & ~fl).sum())
            log[f"{k}_{s}_roll_gun"] = sorted(set(str(x) for x in fl[fl].index.tz_convert(ET).date))
            log[f"{k}_{s}_sicrama_gun"] = sorted(set(str(x) for x in sic[sic].index.tz_convert(ET).date))
            if k == "h1":
                log[f"{k}_{s}_roll_saat_ET"] = pd.Series(ev.tz_convert(ET).strftime("%H:%M")).value_counts().head(4).to_dict()
                log[f"{k}_{s}_roll_ornek"] = [(str(t.tz_convert(ET))[:16], round(float(gc[t]))) for t in ev[-6:]]
    df = pd.DataFrame(P, index=grid)
    w, b = cme_flags(grid, step)
    df["hafta_sonu"], df["cme_ara"] = w, b
    df.index.name = "T_utc"
    df.to_parquet(os.path.join(OUT, fname))
    return df, raws


# ---------- (a) saatlik ----------
h, raws_h = intraday_panel(["h1"], H1, "60min", "saatlik_utc.parquet")
log["saatlik"] = [str(h.index[0]), str(h.index[-1]), h.shape]

# ---------- (c) 5/15 dk ----------
m, _ = intraday_panel(["m5", "m15"], MX, "5min", "m5_m15.parquet")
log["m5_m15"] = [str(m.index[0]), str(m.index[-1]), m.shape]


# ---------- (b) günlük ----------
def daily(sym):
    d = load_raw(sym, "daily")
    return pd.Series(np.log(d.c.values), index=pd.DatetimeIndex(d.ldate).normalize())


def cal_roll(idx, sym):
    """Bilinen vade takvimi penceresi (seri kendi işlem günleri üzerinde)."""
    f = pd.Series(False, index=idx)
    pos = pd.Series(np.arange(len(idx)), index=idx)
    yrs = range(idx[0].year, idx[-1].year + 1)
    if sym in ("ES=F", "NQ=F", "YM=F", "RTY=F"):
        for tf in third_fridays(yrs, [3, 6, 9, 12]):
            i = idx.searchsorted(tf)  # vade Cuması (tatilse sonraki gün) + ertesi işlem günü
            f.iloc[i:i + 2] = True
    else:
        months = [1, 3, 5, 7, 11] if sym == "GC=F" else [2, 4, 6, 8, 11]
        for y in yrs:
            for mo in months:
                nxt = pd.Timestamp(y, mo, 1) + pd.offsets.MonthBegin(1)
                i = idx.searchsorted(nxt)  # sonraki ayın ilk işlem günü
                f.iloc[max(i - 4, 0):i + 1] = True  # ayın son 4 işlem günü + sonraki ayın ilki
    return f


def basis_jump(a, b, z=5):
    x = (a - b).dropna().diff().dropna()
    med = x.rolling(60, center=True, min_periods=20).median()
    mad = 1.4826 * (x - med).abs().rolling(60, center=True, min_periods=20).median()
    return ((x - med).abs() / mad > z)


D = {}
names = {"GLD": "GLD_1600", "IAU": "IAU_1600", "^GSPC": "GSPC_1600", "^NDX": "NDX_1600", "^DJI": "DJI_1600",
         "^RUT": "RUT_1600", "TIP": "TIP_1600", "TLT": "TLT_1600", "^VIX": "VIX_1615",
         "GC=F": "GC_settle1330", "SI=F": "SI_gunluk_saatbelirsiz", "ES=F": "ES_settle1600", "NQ=F": "NQ_settle1600",
         "YM=F": "YM_settle1600", "RTY=F": "RTY_settle1600", "DX-Y.NYB": "DXY_1500", "^TNX": "TNX_1500"}
for s, n in names.items():
    D[n] = daily(s)
G = pd.DataFrame(D)
pairs = {"ES=F": "^GSPC", "NQ=F": "^NDX", "YM=F": "^DJI", "RTY=F": "^RUT", "GC=F": "GLD"}
hroll_days = {s: set(pd.DatetimeIndex(h.index[h[f"roll_{s}"]].tz_convert(ET).tz_localize(None).normalize())) for s in FUT}
for s in FUT:
    ser = daily(s)
    cal = cal_roll(ser.index, s)
    hd = pd.Series(ser.index.isin(list(hroll_days[s])), index=ser.index)
    bj = basis_jump(ser, daily(pairs[s])).reindex(ser.index).fillna(False) if s in pairs else pd.Series(False, index=ser.index)
    c = cal[cal].index
    near_cal = pd.Series([len(c) > 0 and np.abs((c - t).days).min() <= 4 for t in ser.index], index=ser.index)
    G[f"roll_{names[s]}"] = (cal | hd | (bj & near_cal)).reindex(G.index).fillna(False).astype(bool)
    hs = set(pd.DatetimeIndex(h.index[h[f"sicrama_{s}"]].tz_convert(ET).tz_localize(None).normalize()))
    G[f"sicrama_{names[s]}"] = ((bj & ~near_cal) | pd.Series(ser.index.isin(list(hs)), index=ser.index)).reindex(G.index).fillna(False).astype(bool)
    if s in pairs:
        log[f"gunluk_{s}_baz_sicrama"] = [int(bj.sum()), f"takvim penceresine <=4 gün: {near_cal[bj].mean():.2f}"]
    # saatlik tespit edilen roll günleri takvim penceresinde mi
    hdd = [t for t in hroll_days[s] if t in cal.index]
    log[f"gunluk_{s}_saatlik_roll_gun_takvimde"] = f"{sum(cal[t] for t in hdd)}/{len(hdd)}"

# eşzamanlı 16:00 ET anlık görüntüsü (saatlik veriden)
dates = pd.DatetimeIndex(sorted(set(h.index.tz_convert(ET).tz_localize(None).normalize())))
dates = dates[dates.dayofweek < 5]
snapT = (dates + pd.Timedelta(hours=16)).tz_localize(ET).tz_convert("UTC").as_unit("ns")
S = pd.DataFrame(index=dates)
S["anlik_utc"] = snapT
hh = h.reindex(snapT)
snapname = {s: s.replace("=F", "").replace("^", "").replace("DX-Y.NYB", "DXY") for s in H1}
for s in H1:
    col = "snap1600_" + snapname[s] + ("_k1500" if s == "^TNX" else "")
    S[col] = hh[s].values
    # o gün içinde (son 24 saat) gerçek bar var mı
    S["snapbar_" + snapname[s]] = h[f"barvar_{s}"].rolling(24, min_periods=1).max().reindex(snapT).astype(bool).values
    if s in FUT:
        S["snaproll_" + snapname[s]] = (h[f"roll_{s}"] | h[f"sicrama_{s}"]).rolling(24, min_periods=1).max().reindex(snapT).astype(bool).values
# yarım gün: ^GSPC'nin o günkü son barı 16:00 ET'den önce bitiyor
gs = load_raw("^GSPC", "h1"); ge = bar_end(gs, "^GSPC", "h1")
last_end = pd.Series(ge.tz_convert(ET).tz_localize(None), index=gs.index.tz_convert(ET).tz_localize(None).normalize()).groupby(level=0).max()
S["yarim_gun"] = (last_end.reindex(dates) < dates + pd.Timedelta(hours=16)).fillna(False).values
S["gsp_islem_gunu"] = dates.isin(last_end.index)
S = S[S.gsp_islem_gunu | S.filter(like="snapbar_GC").any(axis=1)]
G.index.name = "tarih_ET"; S.index.name = "tarih_ET"
out = G.join(S, how="left")
out.to_parquet(os.path.join(OUT, "gunluk_esanli.parquet"))
log["gunluk"] = [str(out.index[0].date()), str(out.index[-1].date()), out.shape, f"snap satır {S.shape[0]}", f"yarim_gun {int(S.yarim_gun.sum())}"]
for k, v in log.items():
    print(k, v)
json.dump({k: str(v) for k, v in log.items()}, open(os.path.join(OUT, "panel_log.json"), "w"), ensure_ascii=False, indent=1)
