"""G4 · 2. bölüm saatlik kurallar H1–H5 (16) + 4. bölüm kıyas/null + 5. bölüm karar + ikincil aile.
Çalıştır: python3 -I kurallar.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy import stats as ss
from g4_ortak import Panel, ewma_z, nw_t, nw_ols, olay_bar_maskesi, RES, IS0, IS1, OOS1, ET

RT = {"fut": 2.0, "fut_lo": 1.0, "stres": 4.0, "cfd": 2.0}; SWAP = 1.75  # bps; doğrulanmadı
rng = np.random.default_rng(20261130)


def build(P, sig, tgt, kind, c=None, beta=None):
    """Aday tablosu: i giriş, j çıkış, s0 sinyal başlangıcı, z, Y, slot, day."""
    n, idx, hET = P.n, np.arange(P.n), P.hET
    R = lambda s, a, b: (P.ret("GC=F", a, b) - beta * P.ret("DX-Y.NYB", a, b)) if s == "GCo" else P.ret(s, a, b)
    pos_h = {h: np.where(hET == h)[0] for h in range(24)}
    nxt = lambda i, h: np.r_[pos_h[h], n + 10][np.searchsorted(pos_h[h], i, "right")]
    prv = lambda i, h: np.r_[-10, pos_h[h]][np.searchsorted(pos_h[h], i, "left")]
    if kind in ("H1", "H5a", "H5b", "H5c"):
        i = idx; s0 = i - 1; X = R(sig, s0, i); slot = hET
        z = ewma_z(X, slot)
        j = {"H1": i + 1, "H5a": i + 1, "H5b": i + 4, "H5c": None}[kind]
        if kind == "H5c":
            j = nxt(i, 16)
    elif kind == "H2":
        i = idx[(P.T.hour % 4) == 0]; s0 = i - 4; X = R(sig, s0, i); slot = P.T.hour[i]; z = ewma_z(X, slot); j = i + 4
    elif kind == "H3":
        i = idx[hET == 9]; s0 = prv(i, 18); s0 = np.where(i - s0 <= 16, s0, -10); X = R(sig, s0, i)
        slot = np.zeros(len(i), int); z = ewma_z(X, slot); j = i + 1
    elif kind == "H4":
        i = idx[hET == 16]; s0 = prv(i, 9); s0 = np.where(i - s0 <= 8, s0, -10); X = R(sig, s0, i)
        slot = np.zeros(len(i), int); z = ewma_z(X, slot); j = nxt(i, 9); j = np.where(j - i <= 18, j, n + 10)
    Y = R(tgt, i, j)
    jj = np.clip(j, 0, n - 1)
    C = pd.DataFrame(dict(i=i, j=jj, s0=np.clip(s0, 0, n - 1), z=z, Y=Y, slot=slot, day=P.day[i], t=P.T[i].tz_localize(None)))
    C = C[(j < n)]
    C["IS"] = (C.t >= IS0) & (C.t < IS1); C["OOS"] = (C.t >= IS1) & (C.t < OOS1)
    mu = C[C.IS].groupby("slot").Y.mean()
    C["Ydm"] = C.Y - C.slot.map(mu).fillna(0)
    return C.reset_index(drop=True)


def positions(z, rule):
    z = np.asarray(z, float)
    if rule["tip"] == "esik":
        return np.where(np.abs(z) > rule["c"], np.sign(z), 0.0)
    return np.where(z < -2, 1.0, 0.0)  # H5: alım


def nonoverlap(i, j, keep):
    out = keep.copy(); last = -1
    for k in np.where(keep)[0]:
        if i[k] < last:
            out[k] = False
        else:
            last = j[k]
    return out


def trades_of(C, z, rule):
    pos = positions(z, rule)
    keep = (pos != 0) & ~np.isnan(C.Y.values)
    if rule.get("no"):
        o = np.argsort(C.i.values, kind="stable"); k2 = keep[o].copy()
        k2 = nonoverlap(C.i.values[o], C.j.values[o], k2); keep = np.zeros_like(keep); keep[o] = k2
    return pos, keep


def costs(T, cum17, rt):
    """Pozisyon değişimi başına rt/2; ardışık (giriş = önceki çıkış) işlemler arasında yalnız fark kesilir."""
    T = T.sort_values("i"); i, j, p = T.i.values, T.j.values, T.pos.values
    prev_c = np.r_[False, i[1:] == j[:-1]]; next_c = np.r_[i[1:] == j[:-1], False]
    pp = np.r_[0, p[:-1]]
    c = rt / 2 * (np.abs(p - np.where(prev_c, pp, 0)) + np.where(next_c, 0, np.abs(p)))
    sw = (cum17[j] - cum17[i]) * SWAP
    return pd.Series(c, index=T.index), pd.Series(sw, index=T.index)


def evaluate(C, pos, keep, mask, P, cum17, dret, sw=True):
    D = C[mask].copy(); D["pos"] = pos[mask]; D["tr"] = keep[mask]
    valid = D[~np.isnan(D.Y)]
    days = pd.Index(sorted(valid.day.unique()))
    T = D[D.tr].copy()
    out = dict(n=len(T), n_uzun=int((T.pos > 0).sum()), n_kisa=int((T.pos < 0).sum()), gun=len(days))
    if len(T) < 3:
        return out, None
    T["g"] = T.pos * T.Y * 1e4; T["gdm"] = T.pos * T.Ydm * 1e4
    cf, swp = costs(T, cum17, 1.0)
    pdm = T.groupby("day").gdm.sum().reindex(days, fill_value=0)
    t, se = nw_t(pdm.values, 5)
    out.update(brut_bps=T.g.mean(), brut_dm_bps=T.gdm.mean(), uzun_bps=T.g[T.pos > 0].mean(), kisa_bps=T.g[T.pos < 0].mean(),
               t=t, p_hac=2 * ss.norm.sf(abs(t)) if t == t else np.nan,
               se_islem=se * len(days) / len(T))
    for k, rt in RT.items():
        net = T.g - cf * rt - (swp if k == "cfd" else 0)
        out[f"net_{k}"] = net.mean()
    praw = T.groupby("day").g.sum().reindex(days, fill_value=0)
    x = dret.reindex(days).values * 1e4
    b, tb, _ = nw_ols(praw.values, np.c_[np.ones(len(x)), x], 5)
    out.update(alfa_bps_gun=b[0], alfa_t=tb[0], beta=b[1])
    T["q"] = pd.PeriodIndex(pd.DatetimeIndex(T.day), freq="Q")
    qn = (T.g - cf * RT["fut"]).groupby(T.q).agg(["sum", "count"]); qn = qn[qn["count"] >= 5]
    out["ceyrek_pozitif"] = (qn["sum"] > 0).mean() if len(qn) else np.nan
    out["ceyrek_n"] = len(qn)
    return out, pdm


def shift_null(C, rule, mask):
    """IS içinde tam işlem günü katlarıyla dairesel kaydırma (k=5..N-5). Saat dilimi yapısı korunur."""
    D = C[mask].reset_index(drop=True)
    days = pd.Index(sorted(D.day.unique())); N = len(days)
    dord = days.get_indexer(D.day); sl = pd.Index(sorted(D.slot.unique())); so = sl.get_indexer(D.slot)
    Z = np.full((N, len(sl)), np.nan); ok = ~np.isnan(D.z.values); Z[dord[ok], so[ok]] = D.z.values[ok]
    Ydm = D.Ydm.values; yok = ~np.isnan(Ydm)
    vdays = np.zeros(N, bool); vdays[np.unique(dord[yok])] = True
    ts = []
    for k in range(5, N - 4):
        zs = Z[(dord - k) % N, so]
        pos, keep = trades_of(D, zs, rule)
        pnl = np.bincount(dord[keep], weights=pos[keep] * Ydm[keep], minlength=N)[vdays]
        ts.append(nw_t(pnl, 5)[0])
    return np.array(ts)


def stat_boot(pdm, B=2000, L=5):
    x = pdm.values; n = len(x); m = x.mean(); bs = np.empty(B)
    for b in range(B):
        idx = np.empty(n, int); k = rng.integers(n)
        for t in range(n):
            idx[t] = k
            k = rng.integers(n) if rng.random() < 1 / L else (k + 1) % n
        bs[b] = x[idx].mean()
    return np.mean(np.abs(bs - m) >= abs(m))


def bh(p):
    p = np.asarray(p); n = len(p); o = np.argsort(p); q = p[o] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]; out = np.empty(n); out[o] = np.minimum(q, 1); return out


def by(p):
    return np.minimum(bh(p) * np.sum(1 / np.arange(1, len(p) + 1)), 1)


RULES = []
for a, b, lab in [("ES=F", "GC=F", "ES→GC"), ("GC=F", "ES=F", "GC→ES")]:
    for c in (0.5, 1):
        RULES.append(dict(kod=f"H1 {lab} c={c}", kind="H1", sig=a, tgt=b, tip="esik", c=c))
for a, b, lab in [("ES=F", "GC=F", "ES→GC"), ("GC=F", "ES=F", "GC→ES")]:
    for c in (0.5, 1):
        RULES.append(dict(kod=f"H2 {lab} 4s c={c}", kind="H2", sig=a, tgt=b, tip="esik", c=c))
RULES += [dict(kod="H3 ES→ES gece→09-10ET", kind="H3", sig="ES=F", tgt="ES=F", tip="esik", c=1),
          dict(kod="H3 GC→ES gece→09-10ET", kind="H3", sig="GC=F", tgt="ES=F", tip="esik", c=1),
          dict(kod="H3 ES→GC gece→09-10ET", kind="H3", sig="ES=F", tgt="GC=F", tip="esik", c=1),
          dict(kod="H4 ES→GC 09-16ET→ertesi 09ET", kind="H4", sig="ES=F", tgt="GC=F", tip="esik", c=1),
          dict(kod="H4 GC→ES 09-16ET→ertesi 09ET", kind="H4", sig="GC=F", tgt="ES=F", tip="esik", c=1),
          dict(kod="H5 ES z<-2→GC 1s", kind="H5a", sig="ES=F", tgt="GC=F", tip="h5"),
          dict(kod="H5 ES z<-2→GC 4s", kind="H5b", sig="ES=F", tgt="GC=F", tip="h5", no=True),
          dict(kod="H5 ES z<-2→GC sonraki 16ET", kind="H5c", sig="ES=F", tgt="GC=F", tip="h5", no=True)]


def daily_ret(P, sym):
    r = P.ret(sym, np.arange(P.n) - 1, np.arange(P.n))
    return pd.Series(r, index=pd.DatetimeIndex(P.day)).groupby(level=0).sum(min_count=1)


def run_family(P, rules, full=True, evmask=None, beta=None):
    cum17 = np.cumsum(P.hET == 17)
    rows = []
    for r in rules:
        C = build(P, r["sig"], r["tgt"], r["kind"], beta=beta)
        if evmask is not None:
            ce = np.r_[0, np.cumsum(evmask)]
            C = C[(ce[C.j.values + 1] - ce[C.s0.values + 1]) == 0].reset_index(drop=True)
        dret = daily_ret(P, "GC=F" if r["tgt"] in ("GC=F", "GCo") else r["tgt"])
        pos, keep = trades_of(C, C.z.values, r)
        row = dict(kural=r["kod"])
        for smp in ("IS", "OOS"):
            o, pdm = evaluate(C, pos, keep, C[smp].values, P, cum17, dret)
            row.update({f"{k}_{smp}": v for k, v in o.items()})
            if smp == "IS":
                pdm_is = pdm
        if full:
            m = C.IS.values
            tn = shift_null(C, r, m)
            row["p_kaydirma"] = np.mean(np.abs(tn) >= abs(row["t_IS"])) if row.get("t_IS") == row.get("t_IS") else np.nan
            row["kaydirma_n"] = len(tn)
            row["p_boot"] = stat_boot(pdm_is) if pdm_is is not None else np.nan
            # kıyas: aynı uzun/kısa oranlı rastgele sinyal (IS, 300 permütasyon) ve her zaman uzun
            D = C[m & ~np.isnan(C.Y.values) & ~np.isnan(C.z.values)].reset_index(drop=True)
            pos0, keep0 = trades_of(D, D.z.values, r); pv = pos0.copy()
            tr_ = []
            for _ in range(300):
                pp = rng.permutation(pv); kk = pp != 0
                pdm = pd.Series(pp[kk] * D.Ydm.values[kk]).groupby(D.day.values[kk]).sum().reindex(sorted(D.day.unique()), fill_value=0)
                tr_.append(nw_t(pdm.values, 5)[0])
            row["rastgele_t_q975"] = np.nanquantile(tr_, 0.975)
            for smp in ("IS", "OOS"):
                V = C[C[smp].values & ~np.isnan(C.Y.values)]
                dl = (V.Y * 1e4).groupby(V.day).sum()
                row[f"hep_uzun_bps_{smp}"] = V.Y.mean() * 1e4; row[f"hep_uzun_t_{smp}"] = nw_t(dl.values, 5)[0]
            row["_sr_is"] = pdm_is.mean() / pdm_is.std() if pdm_is is not None else np.nan
            row["_T_is"] = len(pdm_is) if pdm_is is not None else 0
            row["_sk"] = ss.skew(pdm_is) if pdm_is is not None else 0
            row["_ku"] = ss.kurtosis(pdm_is, fisher=False) if pdm_is is not None else 3
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    P = Panel()
    F = run_family(P, RULES)
    # p birincil = max(HAC, kaydırma null); BH/BY 16 kural (KISMİ aile: günlük 24 kural G-diğer ajanda)
    F["p_birincil"] = F[["p_hac_IS", "p_kaydirma"]].max(axis=1)
    F["bh_q_kismi"] = bh(F.p_birincil.values); F["by_q_kismi"] = by(F.p_birincil.values)
    # Deflated Sharpe (N=250)
    Nn, g_ = 250, 0.5772
    vsr = np.nanvar(F._sr_is.values, ddof=1)
    sr0 = np.sqrt(vsr) * ((1 - g_) * ss.norm.ppf(1 - 1 / Nn) + g_ * ss.norm.ppf(1 - 1 / (Nn * np.e)))
    F["dsr"] = ss.norm.cdf((F._sr_is - sr0) * np.sqrt(F._T_is - 1) / np.sqrt(1 - F._sk * F._sr_is + (F._ku - 1) / 4 * F._sr_is ** 2))
    # güç: OOS'ta tek yönlü %5, güç %80 için saptanabilir en küçük işlem başı etki (bps)
    F["mde_oos_bps"] = 2.486 * F.se_islem_IS * np.sqrt(F.n_IS / F.n_OOS.clip(lower=1))

    def label(r):
        ok = (r.t_IS >= 2) and (r.bh_q_kismi <= 0.10) and (r.t_OOS >= 1.65) and (r.alfa_t_IS >= 2) and \
             (r.n_IS >= 30) and (r.n_OOS >= 30) and (r.net_fut_IS > 0) and (r.net_fut_OOS > 0)
        if ok:
            return "aday (rejim koşullu)"
        # birleşik (IS+OOS) işlem başı etki: üst %95 sınır maliyeti (2 bps) karşılayamıyorsa 'etki yok'
        n = r.n_IS + r.n_OOS
        m = (r.brut_dm_bps_IS * r.n_IS + r.brut_dm_bps_OOS * r.n_OOS) / n
        se = np.sqrt((r.se_islem_IS ** 2 * r.n_IS ** 2 + r.se_islem_OOS ** 2 * r.n_OOS ** 2)) / n
        if r.t_IS <= -2 and r.t_OOS <= -1.65:
            return "kullanılamaz: ters işaret (her iki dönemde)"
        if m + 1.645 * se < RT["fut"]:
            return "kullanılamaz: etki yok (maliyeti karşılayan etki dışlandı)"
        return "kullanılamaz: güç yetersiz"
    F["etiket"] = F.apply(label, axis=1)
    F.drop(columns=[c for c in F if c.startswith("_")]).to_csv(f"{RES}/g4_kurallar.csv", index=False)
    F[["kural", "t_IS", "p_hac_IS", "p_kaydirma", "kaydirma_n", "p_boot", "p_birincil", "bh_q_kismi", "by_q_kismi"]].assign(
        aile="KISMİ (yalnız 16 saatlik kural; birincil aile 40)").to_csv(f"{RES}/g4_is_p.csv", index=False)
    pd.set_option("display.width", 250)
    print(F[["kural", "n_IS", "n_OOS", "brut_dm_bps_IS", "t_IS", "p_kaydirma", "p_boot", "bh_q_kismi", "t_OOS", "net_fut_IS", "net_fut_OOS", "alfa_t_IS", "rastgele_t_q975", "mde_oos_bps", "etiket"]].round(3).to_string())
