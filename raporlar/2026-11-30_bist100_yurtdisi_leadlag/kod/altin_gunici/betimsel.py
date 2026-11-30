"""G4 · 1. bölüm gün-içi betimsel (karar ölçütü değil): saatlik ve 5 dk çapraz korelasyon, Granger (HAC),
saat dilimi mevsimselliği, olay takvimi veri kontrolü, m5'te 5 dk gecikmeli giriş duyarlılığı. python3 -I betimsel.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy import stats as ss
from g4_ortak import Panel, nw_ols, olay_bar_maskesi, RES, IS0, IS1, OOS1, ET, CPI, NFP, FOMC
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/altin_veri")
from ortak_altin import panel
from kurallar import build, RULES, positions

P = Panel(); i = np.arange(P.n); Tn = P.T.tz_localize(None)
es = P.ret("ES=F", i - 1, i); gc = P.ret("GC=F", i - 1, i)
ev = olay_bar_maskesi(P.T)
S = {"IS": (Tn >= IS0) & (Tn < IS1), "OOS": (Tn >= IS1) & (Tn < OOS1), "tum": (Tn >= IS0) & (Tn < OOS1)}
out = {}


def xc(a, b, m, K):
    rows = []
    for k in range(-K, K + 1):
        bb = np.roll(b, -k)  # b(t+k)
        if k > 0: bb[-k:] = np.nan
        if k < 0: bb[:-k] = np.nan
        ok = m & ~np.isnan(a) & ~np.isnan(bb) & ~np.roll(~m, -k)
        rows.append((k, np.corrcoef(a[ok], bb[ok])[0, 1], int(ok.sum())))
    return rows


# 1) saatlik çapraz korelasyon: corr(ES_t, GC_{t+k}); k>0: ES önde
R = []
for nm, m in S.items():
    for evx in (False, True):
        mm = m & (~ev if evx else True)
        for k, r, n in xc(es, gc, mm, 6):
            R.append(dict(frekans="1s", orneklem=nm, olay_haric=evx, gecikme=k, rho=r, n=n, esik95=1.96 / np.sqrt(n)))
# 2) 5 dk: son 60 işlem günü
M = panel("m5_m15"); H = P.H
hr = M.index.ceil("60min")
rollmap = (H["roll_v2_GC=F"] | H["roll_v2_ES=F"] | H["ozel_gun"] | H["veri_hata"]).reindex(hr).fillna(True).values.astype(bool)
bad = M.hafta_sonu.values | M["roll_m5_GC=F"].values | M["roll_m5_ES=F"].values | rollmap
def r5(sym):
    x = M[f"m5_{sym}"].diff().values; f = M[f"barvar_m5_{sym}"].values.astype(bool)
    return np.where(bad | ~f | ~np.r_[False, f[:-1]], np.nan, x)
e5, g5 = r5("ES=F"), r5("GC=F")
d5 = pd.DatetimeIndex((M.index - pd.Timedelta(minutes=1)).tz_convert(ET).tz_localize(None) + pd.Timedelta(hours=6)).normalize()
ud = sorted(set(d5[~np.isnan(e5) & ~np.isnan(g5)])); ND = min(60, len(ud)); print("m5 gecerli gun", len(ud)); last60 = set(ud[-ND:])
m60 = np.asarray(d5.isin(list(last60)))
for evx in (False, True):
    ev5 = olay_bar_maskesi(M.index.ceil("60min")) if evx else np.zeros(len(M), bool)
    for k, r, n in xc(e5, g5, m60 & ~ev5, 12):
        R.append(dict(frekans="5dk", orneklem=f"son{ND}gun {ud[-ND].date()}–{ud[-1].date()}", olay_haric=evx, gecikme=k, rho=r, n=n, esik95=1.96 / np.sqrt(n)))
X = pd.DataFrame(R); X.to_csv(f"{RES}/g4_capraz_korelasyon.csv", index=False)
pd.set_option("display.width", 220)
print(X.pivot_table(index="gecikme", columns=["frekans", "orneklem", "olay_haric"], values="rho").round(3).to_string())
print("esik95", X.groupby(["frekans", "orneklem"]).esik95.max().round(3).to_dict())

# 3) Granger (HAC, NW 6): y_t ~ sabit + y lags + x lags; Wald x lags = 0
G = []
for nm in ("IS", "OOS", "tum"):
    for y, x, lab in ((gc, es, "ES→GC"), (es, gc, "GC→ES")):
        for p in (3, 6):
            Y = y.copy(); Xs = [np.ones(P.n)] + [np.r_[[np.nan] * l, y[:-l]] for l in range(1, p + 1)] + [np.r_[[np.nan] * l, x[:-l]] for l in range(1, p + 1)]
            Xm = np.column_stack(Xs); Y[~S[nm]] = np.nan
            b, t, V = nw_ols(Y, Xm, 6)
            sl = slice(1 + p, 1 + 2 * p); bb = b[sl]; W = bb @ np.linalg.inv(V[sl, sl]) @ bb
            G.append(dict(orneklem=nm, yon=lab, gecikme=p, wald=W, p=ss.chi2.sf(W, p), katsayilar=np.round(bb, 4).tolist(), t_ilk=round(t[1 + p], 2)))
G = pd.DataFrame(G); G.to_csv(f"{RES}/g4_granger.csv", index=False); print(G.to_string())

# 4) saat dilimi mevsimselliği (ET bar bitiş saati)
Z = []
for nm in ("IS", "OOS"):
    for sym, x in (("GC", gc), ("ES", es)):
        for h in range(24):
            k = S[nm] & (P.hET == h) & ~np.isnan(x)
            if k.sum() < 20: continue
            v = x[k] * 1e4
            Z.append(dict(orneklem=nm, seri=sym, bitis_saati_ET=h, n=int(k.sum()), ort_bps=v.mean(), sd_bps=v.std(), t=v.mean() / v.std() * np.sqrt(len(v))))
Z = pd.DataFrame(Z); Z.to_csv(f"{RES}/g4_saat_mevsimsellik.csv", index=False)
print(Z.pivot_table(index="bitis_saati_ET", columns=["seri", "orneklem"], values=["ort_bps", "sd_bps"]).round(1).to_string())

# 5) olay takvimi veri kontrolü: 08-09 ET (CPI/NFP) ve 14-15 ET (FOMC) barında |ES| ve |GC| / aynı saatin olay dışı medyanı
day = pd.DatetimeIndex(P.day)
def kontrol(dates, h):
    k = (P.hET == h); base_es = np.nanmedian(np.abs(es[k])); base_gc = np.nanmedian(np.abs(gc[k]))
    rows = []
    for d in dates:
        j = np.where(k & (day == pd.Timestamp(d)))[0]
        if len(j) == 0: rows.append((d, np.nan, np.nan)); continue
        rows.append((d, abs(es[j[0]]) / base_es, abs(gc[j[0]]) / base_gc))
    return pd.DataFrame(rows, columns=["tarih", "ES_oran", "GC_oran"])
K = pd.concat([kontrol(CPI, 9).assign(olay="CPI"), kontrol(NFP, 9).assign(olay="NFP"), kontrol(FOMC, 15).assign(olay="FOMC")])
K["belirgin"] = (K[["ES_oran", "GC_oran"]].max(axis=1) >= 2)
K.to_csv(f"{RES}/g4_olay_takvimi_kontrol.csv", index=False)
print(K.groupby("olay").agg(n=("tarih", "size"), veri_yok=("ES_oran", lambda s: s.isna().sum()), belirgin_pay=("belirgin", "mean"),
                            ES_medyan_oran=("ES_oran", "median")).round(2))
print("belirgin olmayan:", K[~K.belirgin & K.ES_oran.notna()][["olay", "tarih", "ES_oran", "GC_oran"]].round(2).values.tolist())
# takvim dışı büyük 08-09 ET barları (eksik olay adayı)
k = (P.hET == 9) & ~np.isnan(es); base = np.nanmedian(np.abs(es[k]))
cand = pd.Series(np.abs(es[k]) / base, index=day[k]).sort_values(ascending=False)
listed = set(pd.to_datetime(CPI + NFP))
print("liste dışı en büyük 08-09ET ES barları:", [(str(d.date()), round(v, 1)) for d, v in cand.items() if d not in listed][:8])

# 6) m5: 5 dk gecikmeli giriş duyarlılığı (ikincil)
lg = M["m5_GC=F"]; le = M["m5_ES=F"]
D = []
for r in [x for x in RULES if x["kind"] in ("H1", "H5a")]:
    C = build(P, r["sig"], r["tgt"], r["kind"])
    C = C[C.t >= M.index[0].tz_localize(None) + pd.Timedelta(hours=1)]
    pos = positions(C.z.values, r); C = C[(pos != 0) & ~np.isnan(C.Y.values)].assign(pos=pos[(pos != 0) & ~np.isnan(C.Y.values)])
    ser = lg if r["tgt"] == "GC=F" else le
    t0 = P.T[C.i.values]; t1 = P.T[C.j.values]
    g0 = (ser.reindex(t1).values - ser.reindex(t0).values)
    g5_ = (ser.reindex(t1 + pd.Timedelta(minutes=5)).values - ser.reindex(t0 + pd.Timedelta(minutes=5)).values)
    ok = ~np.isnan(g0) & ~np.isnan(g5_)
    D.append(dict(kural=r["kod"], n=int(ok.sum()), brut_T_bps=np.mean(C.pos.values[ok] * g0[ok]) * 1e4,
                  brut_T5dk_bps=np.mean(C.pos.values[ok] * g5_[ok]) * 1e4, panel_kontrol_bps=np.mean(C.pos.values[ok] * C.Y.values[ok]) * 1e4))
D = pd.DataFrame(D); D.to_csv(f"{RES}/g4_m5_gecikmeli_giris.csv", index=False); print(D.round(2).to_string())
