"""Günlük kapanış <-> gün-içi anlık görüntü eşleşmesi (getiri korelasyonu ve seviye farkı), yaz/kış ayrı.
Kullanım: python3 -I dogrula_zaman.py h1|m5 [SYM ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import zaman
from ydl import BASE
KIND = sys.argv[1]
STEP = pd.Timedelta(minutes=60 if KIND == "h1" else 5)
SYMS = sys.argv[2:]
CUT = pd.Timestamp("2026-11-30")

def snapper(sym, h):
    end = zaman.bar_end(sym, h.index, STEP)
    s = pd.Series(h["c"].values, index=end).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    def f(tg):
        pos = s.index.searchsorted(tg, side="right") - 1
        v = np.where(pos >= 0, s.values[np.clip(pos, 0, None)], np.nan)
        age = tg.values - s.index.values[np.clip(pos, 0, None)]
        v[age > np.timedelta64(5, "h")] = np.nan
        return v
    return f

rows = []
for sym in SYMS:
    h = pd.read_parquet(f"{BASE}/{KIND}/{sym}.parquet")
    d = pd.read_parquet(f"{BASE}/daily/{sym}.parquet")
    d = d[(d["ldate"] >= h.index[0].tz_localize(None).normalize() + pd.Timedelta(days=3)) & (d["ldate"] < CUT)]
    ld = pd.DatetimeIndex(d["ldate"].values); cu = zaman.close_utc(sym, ld)
    lc = np.log(d["c"].values); rd = np.diff(lc, prepend=np.nan)
    f = snapper(sym, h)
    # mevsim: ABD DST (yaz) mı?
    us = pd.DatetimeIndex([c.tz_convert("America/New_York").utcoffset() for c in cu]) if False else None
    summer = np.array([pd.Timestamp(x).tz_localize("America/New_York").utcoffset().total_seconds() == -4*3600 for x in ld])
    res = {"sym": sym, "kind": KIND, "n": len(ld), "atanan_kapanis_utc_yaz/kis": "/".join(sorted({c.strftime("%H:%M") for c in cu}))}
    offs = range(-360, 361, 15 if KIND == "m5" else 30)
    best = {}
    for o in offs:
        sv = np.log(f(cu + pd.Timedelta(minutes=o))); rs = np.diff(sv, prepend=np.nan)
        for lab, m in [("yaz", summer), ("kis", ~summer)]:
            ok = m & ~np.isnan(rd) & ~np.isnan(rs)
            if ok.sum() < 15: continue
            c = np.corrcoef(rd[ok], rs[ok])[0, 1]; md = np.median(np.abs(lc - sv)[ok]) * 1e4
            if o == 0: res[f"corr0_{lab}"] = round(c, 3); res[f"medbp0_{lab}"] = round(md, 1); res[f"n_{lab}"] = int(ok.sum())
            if lab not in best or c > best[lab][1] + 1e-4: best[lab] = (o, c, md)
    for lab, (o, c, md) in best.items():
        res[f"enIyiOfset_dk_{lab}"] = o; res[f"enIyiCorr_{lab}"] = round(c, 3)
    rows.append(res); print(res, flush=True)
out = os.path.join(BASE, f"dogrulama_{KIND}.csv")
old = pd.read_csv(out) if os.path.exists(out) else pd.DataFrame()
if len(old) and "kind" in old: old = old[~old["sym"].isin(SYMS)]
pd.concat([old, pd.DataFrame(rows)]).to_csv(out, index=False)
