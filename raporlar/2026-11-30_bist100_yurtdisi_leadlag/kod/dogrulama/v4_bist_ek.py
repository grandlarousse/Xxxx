# V4 ek kontroller: taban tanimi, R5 varyantlari, gap-gun ici varyantlari, aksam kurali isaretli surum
import sys, runpy, numpy as np, pandas as pd, io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    g = runpy.run_path(sys.argv[0].replace('_ek.py', '.py'), run_name='x')
H, X, Y, xd, sp, f, ev, st = g['H'], g['X'], g['Y'], g['xd'], g['sp'], g['f'], g['ev'], g['st']
m = H[['es_on', 'gap']].dropna(); m = m[(m.es_on != 0) & (m.gap != 0)]
pe, pg = (m.es_on > 0).mean(), (m.gap > 0).mean()
print(f"ES_on>0 orani {pe:.3f}, gap>0 orani {pg:.3f}, bagimsizlik tabani {pe*pg+(1-pe)*(1-pg):.3f}")
print("ES yukari gunlerde gap>0:", round((m[m.es_on>0].gap>0).mean(),3), "ES asagi gunlerde gap<0:", round((m[m.es_on<0].gap<0).mean(),3))
# R5 varyantlari
T = Y[Y.sp_same > 0].dropna(subset=['nxt_cc']); D = Y[Y.sp_same <= 0].dropna(subset=['nxt_cc'])
lg = np.log1p
for lab, s in [('log', lg(T.nxt_cc)), ('2010-2025', T.loc[:'2025-12-31', 'nxt_cc']), ('2010-2026 sp>0 ve sonraki gun takvim<=4', T[(pd.Series(T.index,index=T.index).shift(-0)).notna()].nxt_cc)]:
    mu, t, n = st(s); print(f"R5 {lab}: {mu:.1f} t={t:.2f} n={n}")
diff = T.nxt_cc.mean()-D.nxt_cc.mean(); se = np.sqrt(T.nxt_cc.var()/len(T)+D.nxt_cc.var()/len(D)); print(f"R5 fark(yukari-asagi) {diff*1e4:.1f} bps t={diff/se:.2f}")
dm = T.nxt_cc - Y.nxt_cc.mean(); print(f"R5 kosulsuz ortalamaya gore fazlalik {dm.mean()*1e4:.1f} bps")
# HAC t (Newey-West 5) yaklasik: cakisma yok, gerek yok. Yillara gore
print("R5 yillik brut bps:", (T.nxt_cc.groupby(T.index.year).mean()*1e4).round(0).astype(int).to_dict())
# 7) gap->id varyantlari
for lab, Z in [('XU100 2016-11+', X), ('XU100 2010+', Y), ('XU100 2020+', X[X.index>='2020'])]:
    a = Z[['gap', 'id']].dropna()
    print(f"{lab}: pearson {a.gap.corr(a.id):.3f} spearman {a.gap.corr(a.id, method='spearman'):.3f} | id|gap>0 {a[a.gap>0].id.mean()*1e4:.1f} bps, id|gap<0 {a[a.gap<0].id.mean()*1e4:.1f} bps | uc gaplar(|gap|>%1) corr {a[a.gap.abs()>.01].gap.corr(a[a.gap.abs()>.01].id):.3f} n={int((a.gap.abs()>.01).sum())}")
a = f[['gap', 'id']].dropna(); print(f"F_XU030: spearman {a.gap.corr(a.id, method='spearman'):.3f} id|gap>0 {a[a.gap>0].id.mean()*1e4:.1f} id|gap<0 {a[a.gap<0].id.mean()*1e4:.1f}")
# kirpilmis (winsor %1)
w = X[['gap','id']].dropna().clip(lower=X[['gap','id']].quantile(.01), upper=X[['gap','id']].quantile(.99), axis=1); print("XU100 2016-11+ winsor corr", round(w.gap.corr(w.id),3))
# aksam: isaretli kural
E = ev[ev.taze].dropna(subset=['r_ev', 'es_ev', 'r_nx'])
for lab, Z in [('tum', E), ('gun basi 1', E.sort_values('rank').groupby('date').head(1))]:
    s = np.sign(Z.es_ev)*Z.r_nx - 0.001; mu, t, n = st(s); print(f"aksam isaretli (al/sat) {lab}: {mu:.1f} bps t={t:.2f} n={n}")
    s = Z[Z.es_ev > 0]; print(f"   long-only brut {s.r_nx.mean()*1e4:.1f} n={len(s)}")
# taze tanimi: m5 son bar (h60 yerine) ile
print("h60 taze gun son saat dagilimi:", ev[ev['rank'].isin([0,1])].last_ts.dt.hour.value_counts().to_dict())
