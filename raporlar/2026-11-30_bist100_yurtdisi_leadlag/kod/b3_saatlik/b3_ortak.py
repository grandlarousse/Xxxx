"""B3 ortak istatistik araçları (bilgi amaçlı rotalar R2-saatlik, R3, R6; YONTEM_v2 §4).
- nw_t: Newey-West (Bartlett) t, ortalama için.  ols_hac: y = a + b·x, HAC t(b).
- kural: pos = e·sign(z)·1{|z|>c}; işlem başına brüt getiri; net = brüt − maliyet (gidiş-dönüş).
- kaydir_null: dairesel kaydırma (tam gün katları, k ∈ [20, n−20]); bütün sinyal sütunları BİRLİKTE kaydırılır,
  böylece aile içi bağımlılık korunur. Dönüş: her test için ham p ve aile max-|t| (tek adımlı Romano–Wolf) p.
- bh: Benjamini–Hochberg q.  holm: Holm düzeltmesi.
"""
import numpy as np, pandas as pd

KOK = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag"
OUT = KOK + "/ek/b3_res"
SEED, B = 20261130, 1000


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 10: return np.nan
    e = x - x.mean(); s = e @ e / n
    for l in range(1, min(L, n - 1) + 1):
        s += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return x.mean() / np.sqrt(s / n) if s > 0 else np.nan


def ols_hac(y, x, L=5):
    """Dönüş: (b, t_HAC, corr, n)."""
    y = np.asarray(y, float); x = np.asarray(x, float); m = np.isfinite(y) & np.isfinite(x)
    y, x = y[m], x[m]; n = len(y)
    if n < 15 or np.std(x) == 0: return np.nan, np.nan, np.nan, n
    X = np.column_stack([np.ones(n), x]); XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; u = y - X @ b
    g = X * u[:, None]; S = g.T @ g
    for l in range(1, min(L, n - 1) + 1):
        w = 1 - l / (L + 1); G = g[l:].T @ g[:-l]; S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    return b[1], b[1] / np.sqrt(V[1, 1]), np.corrcoef(x, y)[0, 1], n


def kural(z, r, c=0.0, e=1):
    z = np.asarray(z, float); r = np.asarray(r, float)
    a = np.isfinite(z) & np.isfinite(r) & (np.abs(z) > c)
    return (e * np.sign(z[a]) * r[a]), a


def ozet(z, r, c, e, cost_bps=10.0, L=5, idx=None):
    g, a = kural(z, r, c, e)
    n = len(g)
    d = dict(n=n, brut_bps=1e4 * g.mean() if n else np.nan, t=nw_t(g, L),
             net10_bps=1e4 * g.mean() - cost_bps if n else np.nan,
             isabet=float((g > 0).mean()) if n else np.nan)
    d["taban_oran"] = float((np.asarray(r, float)[a] > 0).mean()) if n else np.nan
    if idx is not None and n:
        ix = pd.DatetimeIndex(np.asarray(idx)[a]); h = len(g) // 2
        d.update(n_y1=h, t_y1=nw_t(g[:h], L), net10_y1=1e4 * g[:h].mean() - cost_bps,
                 n_y2=n - h, t_y2=nw_t(g[h:], L), net10_y2=1e4 * g[h:].mean() - cost_bps,
                 bas=str(ix.min().date()), bit=str(ix.max().date()))
    d["netSR_yillik"] = (np.mean(g) - cost_bps / 1e4) / np.std(g) * np.sqrt(252 * n / max(1, len(r))) if n > 2 and np.std(g) > 0 else np.nan
    return d


def kaydir_null(Z, R, tests, B=B, minshift=20, seed=SEED, stat="kural"):
    """Z: DataFrame (gün × sinyal sütunları), R: DataFrame (gün × hedef sütunları), aynı index.
    tests: [(ad, zcol, rcol, c, e)]. Sinyaller tam gün kaydırılır (np.roll). stat='kural' -> kural ortalaması NW t,
    'egim' -> HAC eğim t. Dönüş: DataFrame(ad, t_obs, p_ham, p_maxt)."""
    rng = np.random.default_rng(seed); n = len(Z)
    def tvec(Zv):
        out = []
        for (_, zc, rc, c, e) in tests:
            if stat == "kural":
                g, _ = kural(Zv[zc], R[rc].values, c, e); out.append(nw_t(g))
            else:
                out.append(ols_hac(R[rc].values, Zv[zc])[1])
        return np.array(out)
    Zd = {c: Z[c].values for c in Z.columns}
    t0 = tvec(Zd)
    # Olası kaydırma sayısı K = n − 2·minshift ≤ B ise hepsi tek tek sayılır (küçük örneklemde p'nin alt sınırı 1/(K+1)).
    ks = np.arange(minshift, n - minshift) if n - 2 * minshift <= B else rng.integers(minshift, n - minshift, B)
    T = np.empty((len(ks), len(tests)))
    for b, k in enumerate(ks):
        T[b] = tvec({c: np.roll(v, k) for c, v in Zd.items()})
    A = np.abs(T); mx = np.nanmax(A, axis=1); K = len(ks)
    p_ham = [(np.sum(A[:, i] >= abs(t0[i])) + 1) / (K + 1) if np.isfinite(t0[i]) else np.nan for i in range(len(tests))]
    p_mx = [(np.sum(mx >= abs(t0[i])) + 1) / (K + 1) if np.isfinite(t0[i]) else np.nan for i in range(len(tests))]
    return pd.DataFrame(dict(ad=[t[0] for t in tests], t_obs=t0, p_ham=p_ham, p_maxt=p_mx))


def bh(p):
    p = np.asarray(p, float); n = np.isfinite(p).sum(); q = np.full_like(p, np.nan)
    o = np.argsort(np.where(np.isfinite(p), p, np.inf)); ranks = np.arange(1, len(p) + 1)
    pv = p[o]; qq = pv * n / ranks; qq = np.minimum.accumulate(qq[::-1])[::-1]; q[o] = np.minimum(qq, 1)
    q[~np.isfinite(p)] = np.nan; return q


def holm(p):
    p = np.asarray(p, float); m = np.isfinite(p).sum(); o = np.argsort(np.where(np.isfinite(p), p, np.inf))
    adj = np.full_like(p, np.nan); run = 0
    for i, j in enumerate(o[:m]):
        run = max(run, min(1, (m - i) * p[j])); adj[j] = run
    return adj


def zpast(s, win=250, minp=60):
    """z = s / std(geçmiş, t−1'e kadar). Bugünkü değer σ'ya girmez."""
    sd = s.rolling(win, min_periods=minp).std().shift(1)
    return s / sd
