# V4 bagimsiz yeniden uretim: ham Yahoo + VIOP bulten parquet + Is Yatirim aksam verisi. Ortak kutuphane yok.
import sys, numpy as np, pandas as pd
D = sys.argv[1]; VIOP = sys.argv[2]
def rd(p):
    x = pd.read_parquet(p); return x
def st(r):
    r = pd.Series(r).dropna(); n = len(r)
    return r.mean()*1e4, (r.mean()/(r.std(ddof=1)/np.sqrt(n)) if n > 2 else np.nan), n
def cor(a, b):
    m = pd.concat([a, b], axis=1).dropna(); return m.iloc[:, 0].corr(m.iloc[:, 1]), len(m)
def tcor(r, n): return r*np.sqrt((n-2)/(1-r*r))
OUT = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.append(s)

# --- XU100 gunluk
xd = rd(f"{D}/daily/XU100.IS.parquet"); xd.index = pd.to_datetime(xd.index.date); xd = xd[~xd.index.duplicated(keep='last')]
xd = xd[(xd.o > 0) & (xd.c > 0)][['o', 'c']].copy()
xd = xd[xd.index < '2026-11-30']  # son gun eksik (v=0, kapanis yok)
xd['pc'] = xd.c.shift(); xd['gap'] = xd.o/xd.pc-1; xd['id'] = xd.c/xd.o-1; xd['cc'] = xd.c/xd.pc-1
xd['prevdate'] = pd.Series(xd.index, index=xd.index).shift()
# --- S&P gunluk
sp = rd(f"{D}/daily/^GSPC.parquet"); sp.index = pd.to_datetime(sp.index.date); sp = sp[~sp.index.duplicated(keep='last')]
sp = sp[sp.index < '2026-11-30']; sp['r'] = sp.c.pct_change()
# --- F_XU030 on vade (kendi kuralim: vadesi bugunden sonra olan en yakin kontrat)
v = pd.read_parquet(VIOP); v = v[(v.root == 'XU030')].copy()
v = v[v.expiry > v.date].sort_values(['date', 'expiry'])
v['rank'] = v.groupby('date').cumcount()
f = v[v['rank'] == 0].set_index('date')
f = f[(f.open > 0) & (f.settle > 0) & (f.prev_settle > 0)]
f['gap'] = f.open/f.prev_settle-1; f['id'] = f.settle/f.open-1
P("F_XU030 on vade gun:", len(f), f.index.min().date(), f.index.max().date(), "| |gap|>10% gun:", int((f.gap.abs() > .1).sum()))
f = f[f.gap.abs() < .15]

# --- ES saatlik: T aninda bilinen = bitisi <= T olan son tam barin kapanisi
eh = rd(f"{D}/h1/ES=F.parquet"); eh = eh[(eh.index.minute == 0) & (eh.index.second == 0)]
esend = pd.Series(eh.c.values, index=eh.index + pd.Timedelta(hours=1)).sort_index()
def es_at(ts): return esend.asof(ts)
# saatlik ornek (2024-07+)
H = xd[xd.index >= '2024-07-11'].copy()
H['es0'] = [es_at(pd.Timestamp(d).tz_localize('UTC') + pd.Timedelta(hours=15, minutes=10)) for d in H.prevdate]
H['es1'] = [es_at(pd.Timestamp(d).tz_localize('UTC') + pd.Timedelta(hours=6, minutes=30)) for d in H.index]
H['es1b'] = [es_at(pd.Timestamp(d).tz_localize('UTC') + pd.Timedelta(hours=6, minutes=20)) for d in H.index]
H['es_on'] = H.es1/H.es0-1
H = H.join(f[['gap', 'id']].add_prefix('f_'), how='left')
P("\n== 1) Saatlik ornek", H.index.min().date(), H.index.max().date(), "n", H.es_on.notna().sum())
r, n = cor(H.es_on, H.gap); P(f"corr(ES_on, XU100 gap) = {r:.3f} n={n}")
m = H[['es_on', 'gap']].dropna(); m = m[(m.es_on != 0) & (m.gap != 0)]
hit = (np.sign(m.es_on) == np.sign(m.gap)).mean(); up = (m.gap > 0).mean()
P(f"yon isabeti = {hit:.3f}  taban (gap>0 orani) = {up:.3f}, max(p,1-p) = {max(up,1-up):.3f}, n={len(m)}")
r, n = cor(H.es_on, H.f_gap); P(f"corr(ES_on, F_XU030 gap) = {r:.3f} n={n}")
P("\n== 2) Gece -> gun ici")
r, n = cor(H.es_on, H.id); P(f"corr(ES_on, XU100 id) = {r:.3f} n={n} t={tcor(r,n):.2f}")
r, n = cor(H.es_on, H.f_id); P(f"corr(ES_on, F_XU030 id) = {r:.3f} n={n} t={tcor(r,n):.2f}")

# --- 3) gunluk 2016-11-14+
X = xd[xd.index >= '2016-11-14'].copy()
spidx = sp.index.values
def sp_prev(d):
    i = np.searchsorted(spidx, np.datetime64(d)) - 1
    return sp.r.iloc[i] if i >= 0 else np.nan
X['sp_prev'] = [sp_prev(d) for d in X.index]; X['sp_same'] = sp.r.reindex(X.index)
P("\n== 3) Gunluk 2016-11-14+", "n", len(X))
for a, b in [('sp_prev', 'gap'), ('sp_prev', 'id'), ('sp_same', 'cc'), ('sp_prev', 'cc')]:
    r, n = cor(X[a], X[b]); P(f"corr({a}, XU100 {b}) = {r:.3f} n={n}")

# --- 4) R5 2010-2026
Y = xd[xd.index >= '2010-01-01'].copy()
Y['sp_same'] = sp.r.reindex(Y.index)
Y['nxt_cc'] = Y.cc.shift(-1); Y['nxt_gap'] = Y.gap.shift(-1); Y['nxt_id'] = Y.id.shift(-1)
T = Y[(Y.sp_same > 0)].dropna(subset=['nxt_cc'])
mu, t, n = st(T.nxt_cc); P(f"\n== 4) R5 brut {mu:.1f} bps t={t:.2f} n={n}; gap payi {T.nxt_gap.mean()*1e4:.1f}, gun ici payi {T.nxt_id.mean()*1e4:.1f}")
mu, t, n = st(Y[Y.sp_same <= 0].nxt_cc); P(f"   (S&P dustu gunleri sonrasi cc: {mu:.1f} bps t={t:.2f} n={n}); tum gunler ort cc {Y.nxt_cc.mean()*1e4:.1f}")
mu, t, n = st(T.nxt_id); P(f"   gun ici payi t={t:.2f}")

# --- 7) gap -> gun ici
P("\n== 7) Gap donuyor mu")
r, n = cor(X.gap, X.id); P(f"XU100 2016-11+: corr(gap, id) = {r:.3f} n={n} t={tcor(r,n):.2f}")
r, n = cor(f.gap, f.id); P(f"F_XU030 {f.index.min().date()}+: corr(gap, id) = {r:.3f} n={n} t={tcor(r,n):.2f}")
ff = f[f.index >= '2022-09-23']; r, n = cor(ff.gap, ff.id); P(f"F_XU030 2022-09-23+ (acilis seansi donemi): corr = {r:.3f} n={n} t={tcor(r,n):.2f}")

# --- 6) R1 sabah, gunluk ES artigi
ed = rd(f"{D}/daily/ES=F.parquet"); ed = ed.set_index(pd.to_datetime(ed.ldate)); ed = ed[~ed.index.duplicated(keep='last')]
ed = ed[ed.index < '2026-11-30']; ed['r'] = ed.c.pct_change()
eidx = ed.index.values
def es_prev(d):
    i = np.searchsorted(eidx, np.datetime64(d)) - 1
    return ed.r.iloc[i] if i >= 0 else np.nan
R = xd[xd.index >= '2015-06-01'].copy()
R['es'] = [es_prev(d) for d in R.index]; R['xcc_prev'] = R.cc.shift()
R = R.join(f[['id']].add_prefix('f_'), how='left')
cv = R.es.rolling(250, min_periods=200).cov(R.xcc_prev); vv = R.xcc_prev.rolling(250, min_periods=200).var()
R['beta'] = (cv/vv).shift(1)
R['res'] = R.es - R.beta*R.xcc_prev
R['z'] = R.res/R.res.rolling(250, min_periods=200).std().shift(1)
R['pos'] = np.where(R.z.abs() > .5, np.sign(R.z), 0)
R['net'] = np.where(R.pos != 0, R.pos*R.f_id - 0.001, np.nan)
for lab, a, b in [('IS 2017-03..2021', '2017-03-01', '2021-12-31'), ('OOS 2022..2026', '2022-01-01', '2026-12-31')]:
    s = R.loc[a:b, 'net']; mu, t, n = st(s); P(f"== 6) R1 {lab}: net {mu:.1f} bps t={t:.2f} n={n}")

# --- 5) aksam seansi
A = pd.read_csv(f"{D}/isy_aksam/h60.csv", parse_dates=['ts_utc'])
M5 = pd.read_csv(f"{D}/isy_aksam/m5.csv", parse_dates=['ts_utc'])
# h60 px = bar kapanisi mi? m5 ile karsilastir
j = A.merge(M5.assign(ts_utc=M5.ts_utc.dt.floor('h')).groupby(['kod', 'ts_utc']).px.last().reset_index(), on=['kod', 'ts_utc'], suffixes=('', '_m5last'))
P("\n== 5) h60 px == m5 o saatin son px'i orani:", round((j.px == j.px_m5last).mean(), 3), "n", len(j))
A['date'] = A.ts_utc.dt.normalize()
ev = A[A.ts_utc.dt.hour >= 16].sort_values('ts_utc').groupby(['kod', 'date']).agg(last_ts=('ts_utc', 'last'), px=('px', 'last')).reset_index()
vv5 = v.rename(columns={'code': 'kod'})[['date', 'kod', 'settle', 'rank', 'expiry']]
ev = ev.merge(vv5, on=['kod', 'date'], how='left')
nxt = v.rename(columns={'code': 'kod'})[['date', 'kod', 'open']].sort_values('date')
ev['nopen'] = [nxt[(nxt.kod == k) & (nxt.date > d)].open.iloc[0] if ((nxt.kod == k) & (nxt.date > d)).any() else np.nan for k, d in zip(ev.kod, ev.date)]
lh = ev.last_ts.dt.hour + ev.last_ts.dt.minute/60
ev['taze'] = (lh >= 19) & (lh <= 20) & ev['rank'].isin([0, 1])
ev['es_ev'] = [es_at(d.tz_localize('UTC') + pd.Timedelta(hours=20))/es_at(d.tz_localize('UTC') + pd.Timedelta(hours=15)) - 1 for d in ev.date]
ev['r_ev'] = ev.px/ev.settle-1; ev['r_nx'] = ev.nopen/ev.px-1
E = ev[ev.taze].dropna(subset=['r_ev', 'es_ev'])
P("taze kontrat-gun:", len(E), "tekil gun:", E.date.nunique(), E.date.min().date() if len(E) else None, E.date.max().date() if len(E) else None)
b = np.polyfit(E.es_ev, E.r_ev, 1)[0]; r = E.es_ev.corr(E.r_ev); P(f"beta = {b:.3f} corr = {r:.3f} (tum kontrat-gun)")
E1 = E.sort_values('rank').groupby('date').head(1)
b = np.polyfit(E1.es_ev, E1.r_ev, 1)[0]; r = E1.es_ev.corr(E1.r_ev); P(f"beta = {b:.3f} corr = {r:.3f} (gun basi 1, on vade oncelikli, n={len(E1)})")
for lab, Z in [('tum kontrat-gun', E), ('gun basi 1', E1)]:
    tr = Z[(Z.es_ev > 0)].dropna(subset=['r_nx'])
    mu, t, n = st(tr.r_nx - 0.001); P(f"kural ES aksam>0 al->ertesi acilis sat, 10 bps: {lab}: {mu:.1f} bps t={t:.2f} n={n}")
    mu, t, n = st(Z.dropna(subset=['r_nx']).r_nx); P(f"   (taze gunlerde aksam->acilis kosulsuz ort {mu:.1f} bps n={n})")

# --- Curutme
P("\n== CURUTME (on-kayitli 4 test; istatistik: ES_on isaretiyle al/sat, 10 bps gidis-donus; p iki yonlu brut ortalama ve corr)")
from math import erf, sqrt
def pval(t): return 2*(1-0.5*(1+erf(abs(t)/sqrt(2))))
res = []
def trade(sig, ret, lab):
    m = pd.concat([sig, ret], axis=1).dropna(); m = m[m.iloc[:, 0] != 0]
    g = np.sign(m.iloc[:, 0])*m.iloc[:, 1]
    mu_g, t_g, n = st(g); mu_n, t_n, _ = st(g-0.001)
    r = m.iloc[:, 0].corr(m.iloc[:, 1]); tr = tcor(r, n)
    P(f"{lab}: corr={r:.3f} (t {tr:.2f}) n={n} | brut {mu_g:.1f} bps t={t_g:.2f} | net {mu_n:.1f} bps t={t_n:.2f}")
    res.append((lab, pval(t_g), pval(tr)))
H['es_on_b'] = H.es1b/H.es0-1
trade(H.es_on_b, H.f_id, "(a) ES 15:10->06:20, F_XU030 acilis->uzlasma 2024-07+")
xh = rd(f"{D}/h1/XU100.IS.parquet"); xh = xh[xh.index.strftime('%H:%M') == '07:30']; xh.index = pd.to_datetime(xh.index.date)
H['ent'] = xh.c.reindex(H.index); H['b_ret'] = H.c/H.ent-1
H['es_ent'] = [es_at(pd.Timestamp(d).tz_localize('UTC') + pd.Timedelta(hours=8, minutes=30)) for d in H.index]
trade(H.es_ent/H.es0-1, H.b_ret, "(b) XU100 giris 07:30 UTC barinin kapanisi (11:30 TSI) -> kapanis, sinyal ES 15:10->08:30")
trade(H.es_on, H.b_ret, "    (b') ayni, sinyal ES 15:10->06:30 (ek)")
gapd = (H.index.to_series() - pd.to_datetime(H.prevdate)).dt.days
Hc = H[gapd <= 3]; P(f"(c) donus gunu (onceki BIST gunune >3 takvim gunu) cikarilan: {(gapd>3).sum()} gun")
trade(Hc.es_on, Hc.f_id, "(c) tatil donusleri haric, F_XU030 acilis->uzlasma")
trade(Hc.es_on, Hc.id, "    (c') ayni, XU100 acilis->kapanis (ek)")
Hd = H[H.es_on.abs() > .01]
trade(Hd.es_on, Hd.f_id, "(d) |ES gece|>%1, F_XU030 acilis->uzlasma")
trade(Hd.es_on, Hd.id, "    (d') ayni, XU100 acilis->kapanis (ek)")
# gunluk uzun ornek ek: tatil haric ve |S&P|>1
gx = (X.index.to_series() - pd.to_datetime(X.prevdate)).dt.days
trade(X.sp_prev[gx <= 3], X.id[gx <= 3], "    (c'') gunluk 2016-11+, S&P_{t-1} -> XU100 id, tatil donusu haric (ek)")
Xd = X[X.sp_prev.abs() > .01]; trade(Xd.sp_prev, Xd.id, "    (d'') gunluk 2016-11+, |S&P_{t-1}|>%1 -> XU100 id (ek)")
P("\nHolm (4 on-kayitli, brut ortalama p ve corr p):")
prim = [x for x in res if not x[0].startswith('    ')]
for k in (1, 2):
    ps = sorted([(x[k], x[0][:4]) for x in prim]); 
    out = []; rej = True
    for i, (p, l) in enumerate(ps):
        thr = .05/(4-i); rej = rej and p < thr; out.append(f"{l} p={p:.3f} esik={thr:.4f} {'RED' if rej else 'kabul'}")
    P(("  brut: " if k == 1 else "  corr: ") + " | ".join(out))
P("ek (secondary) p:", " | ".join(f"{x[0].strip()[:5]} p_brut={x[1]:.3f}" for x in res if x[0].startswith('    ')))
