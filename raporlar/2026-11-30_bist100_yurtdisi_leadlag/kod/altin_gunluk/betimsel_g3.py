"""G3 betimsel (test ailesine girmez): yıllık/rejim korelasyon-beta, kayan korelasyon PNG, kısmi korelasyon,
güvenli liman (epizot bootstrap), çapraz korelasyon −5..+5, HAC Granger.  python3 -I betimsel_g3.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortak_g3 import *

D = veri()
D = D[D.index >= "2005-01-01"].copy()
r = D[["r_GLD", "r_SPX"]].copy()
r.loc[D.excl.values, :] = np.nan            # yarım gün ve tatil dönüşü dışarıda
out = {}

# ---- yıllık ve rejim korelasyon / beta (GLD = a + b·SPX)
def cb(x):
    x = x.dropna()
    if len(x) < 15: return pd.Series({"n": len(x), "rho": np.nan, "beta": np.nan})
    return pd.Series({"n": len(x), "rho": x.r_GLD.corr(x.r_SPX), "beta": np.cov(x.r_GLD, x.r_SPX)[0, 1] / x.r_SPX.var()})
Y = r.groupby(r.index.year).apply(cb)
Y.to_csv(os.path.join(RES, "g3_yillik_korelasyon.csv"))
REJ = {"2008": ("2008-01-01", "2008-12-31"), "2011": ("2011-01-01", "2011-12-31"), "2013": ("2013-01-01", "2013-12-31"),
       "2020-03": ("2020-02-19", "2020-03-31"), "2022": ("2022-01-01", "2022-12-31"), "2024-26": ("2024-01-01", END),
       "2026-03": ("2026-03-01", "2026-03-31"), "IS 2005-16": PER["IS"], "OOS1 2017-21": PER["OOS1"], "OOS2 2022-26": PER["OOS2"],
       "Tümü": (START, END)}
Rj = pd.DataFrame({k: cb(r.loc[a:b]) for k, (a, b) in REJ.items()}).T
Rj.to_csv(os.path.join(RES, "g3_rejim_korelasyon.csv"))

# ---- kayan 60/250 gün korelasyon PNG
rc60 = r.r_GLD.rolling(60, min_periods=50).corr(r.r_SPX)
rc250 = r.r_GLD.rolling(250, min_periods=200).corr(r.r_SPX)
fig, ax = plt.subplots(figsize=(11, 4.2), dpi=130)
ax.plot(rc60.index, rc60, color="#9bb7d4", lw=0.8, label="60 gün")
ax.plot(rc250.index, rc250, color="#1f4e79", lw=1.8, label="250 gün")
ax.axhline(0, color="#555", lw=0.7)
for k in ("2020-03", "2026-03"):
    a, b = REJ[k]; ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color="#d9822b", alpha=0.25, lw=0)
ax.axvline(pd.Timestamp("2017-01-01"), color="#888", ls="--", lw=0.8); ax.axvline(pd.Timestamp("2022-01-01"), color="#888", ls="--", lw=0.8)
ax.set_title("GLD ile S&P 500 günlük getiri korelasyonu (16:00 ET eşzamanlı), kayan pencere")
ax.set_ylabel("korelasyon"); ax.set_ylim(-0.9, 0.9); ax.legend(loc="lower left", frameon=False)
ax.text(pd.Timestamp("2017-03-01"), 0.82, "OOS1", color="#666", fontsize=8); ax.text(pd.Timestamp("2022-03-01"), 0.82, "OOS2", color="#666", fontsize=8)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(RES, "g3_kayan_korelasyon.png")); plt.close(fig)

# ---- kısmi korelasyon: DXY (15:00 ET), DFII10, T10YIE kontrollü
dxy = pd.read_parquet(os.path.join(RAW, "daily", "DX-Y.NYB.parquet")); dxy.index = pd.DatetimeIndex(dxy.ldate).normalize()
dxy = np.log(dxy.c[~dxy.index.duplicated()]).reindex(D.index)
fr = {}
for s in ("DFII10", "T10YIE"):
    f = pd.read_csv(os.path.join(RAW, "fred", s + ".csv"), parse_dates=["observation_date"]).set_index("observation_date")[s]
    fr[s] = pd.to_numeric(f, errors="coerce").reindex(D.index)
C = pd.DataFrame({"r_GLD": D.r_GLD, "r_SPX": D.r_SPX, "dDXY": dxy.diff() * 1e4,
                  "dDFII10": fr["DFII10"].diff() * 100, "dT10YIE": fr["T10YIE"].diff() * 100}, index=D.index)
C.loc[D.excl.values] = np.nan
def kismi(x, ctr):
    x = x.dropna()
    if len(x) < 30: return np.nan, len(x)
    Z = sm.add_constant(x[ctr]); e1 = sm.OLS(x.r_GLD, Z).fit().resid; e2 = sm.OLS(x.r_SPX, Z).fit().resid
    return np.corrcoef(e1, e2)[0, 1], len(x)
KP = []
for k, (a, b) in REJ.items():
    x = C.loc[a:b]
    rho0 = x.dropna()[["r_GLD", "r_SPX"]].corr().iloc[0, 1]
    p1, n = kismi(x, ["dDXY"]); p2, _ = kismi(x, ["dDXY", "dDFII10", "dT10YIE"])
    # 2 günlük örtüşmeyen getiriyle duyarlılık (DXY 15:00 kayması)
    x2 = x.dropna().rolling(2).sum().iloc[1::2]
    p3, n2 = kismi(x2, ["dDXY", "dDFII10", "dT10YIE"])
    KP.append({"donem": k, "n": n, "rho_ham": rho0, "kismi_DXY": p1, "kismi_DXY_reel_basabas": p2, "kismi_2gun": p3, "n_2gun": n2})
for yv in range(2005, 2027):
    x = C.loc[f"{yv}-01-01":f"{yv}-12-31"]
    p2, n = kismi(x, ["dDXY", "dDFII10", "dT10YIE"])
    KP.append({"donem": str(yv), "n": n, "rho_ham": x.dropna()[["r_GLD", "r_SPX"]].corr().iloc[0, 1], "kismi_DXY": kismi(x, ["dDXY"])[0], "kismi_DXY_reel_basabas": p2})
pd.DataFrame(KP).to_csv(os.path.join(RES, "g3_kismi_korelasyon.csv"), index=False)

# ---- güvenli liman (Baur–Lucey): S&P en kötü %5 / %1 günleri, epizot (3 gün içi = tek olay), epizot bootstrap
lc = D.GLD_c
fwd = {"ayni_gun": D.r_GLD}
for h in (1, 5, 15):
    fwd[f"+{h}g"] = (lc.shift(-h) - lc) * 1e4
F = pd.DataFrame(fwd)
TEM = [("2020-02-19", "2020-03-31"), ("2026-03-01", "2026-03-31")]
def teminat(d): return any(pd.Timestamp(a) <= d <= pd.Timestamp(b) for a, b in TEM)
rng = np.random.default_rng(5)
SH, EP = [], []
x = D.r_SPX.where(~D.excl)
pos = {d: i for i, d in enumerate(D.index)}
for qn, q in (("%5", 0.05), ("%1", 0.01)):
    thr = x.quantile(q)
    ev = x.index[x <= thr]
    eps, last = [], -99
    for d in ev:
        i = pos[d]
        if i - last > 3: eps.append(d)
        last = i
    for d in eps:
        EP.append({"esik": qn, "tarih": d.date(), "SPX_bps": D.r_SPX[d], "teminat": teminat(d), **F.loc[d].to_dict()})
    for grp, sel in (("tümü", eps), ("teminat hariç", [d for d in eps if not teminat(d)]), ("teminat epizotları", [d for d in eps if teminat(d)])):
        for col in F.columns:
            v = F.loc[sel, col].dropna().values
            if len(v) == 0: continue
            bs = rng.choice(v, (10000, len(v))).mean(1) if len(v) > 1 else np.array([v[0]])
            SH.append({"esik": qn, "esik_bps": thr, "grup": grp, "ufuk": col, "epizot": len(v), "ort_bps": v.mean(), "medyan_bps": np.median(v),
                       "ci95_alt": np.percentile(bs, 2.5), "ci95_ust": np.percentile(bs, 97.5), "pay_pozitif": (v > 0).mean(),
                       "kosulsuz_ort_bps": F[col].mean()})
pd.DataFrame(SH).to_csv(os.path.join(RES, "g3_guvenli_liman.csv"), index=False)
pd.DataFrame(EP).to_csv(os.path.join(RES, "g3_guvenli_liman_epizotlar.csv"), index=False)

# ---- çapraz korelasyon: corr(SPX_t, GLD_{t+k}); k>0 = S&P öncü
XC = []
for P in ("IS", "OOS", "OOS1", "OOS2"):
    a, b = PER[P]; rr = r.loc[a:b]
    for k in range(-5, 6):
        z = pd.concat([rr.r_SPX, rr.r_GLD.shift(-k)], axis=1).dropna()
        XC.append({"donem": P, "k": k, "rho": z.iloc[:, 0].corr(z.iloc[:, 1]), "n": len(z), "se_yaklasik": 1 / np.sqrt(len(z))})
pd.DataFrame(XC).to_csv(os.path.join(RES, "g3_capraz_korelasyon.csv"), index=False)

# ---- Granger (HAC): y_t ~ sabit + y lag1..p + x lag1..p ; H0: x gecikmeleri 0
GR = []
for P in ("IS", "OOS", "OOS1", "OOS2"):
    a, b = PER[P]; rr = r.loc[a:b]
    for yv, xv in (("r_GLD", "r_SPX"), ("r_SPX", "r_GLD")):
        for p in (1, 5):
            Z = pd.DataFrame({"y": rr[yv]})
            for l in range(1, p + 1):
                Z[f"y{l}"] = rr[yv].shift(l); Z[f"x{l}"] = rr[xv].shift(l)
            Z = Z.dropna()
            f = sm.OLS(Z.y, sm.add_constant(Z.drop(columns="y"))).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
            w = f.wald_test(" = 0, ".join(f"x{l}" for l in range(1, p + 1)) + " = 0", scalar=True)
            GR.append({"donem": P, "yon": f"{xv[2:]} -> {yv[2:]}", "gecikme": p, "n": len(Z), "wald": float(w.statistic), "p": float(w.pvalue),
                       "x1_katsayi": f.params["x1"], "x1_t": f.tvalues["x1"]})
pd.DataFrame(GR).to_csv(os.path.join(RES, "g3_granger.csv"), index=False)

pd.set_option("display.width", 220)
print(Y.round(3).T.to_string()); print(Rj.round(3).to_string())
print(pd.DataFrame(KP).head(11).round(3).to_string())
print(pd.DataFrame(SH).round(1).to_string())
print(pd.DataFrame(XC).pivot(index="k", columns="donem", values="rho").round(3).to_string())
print(pd.DataFrame(GR).round(3).to_string())
