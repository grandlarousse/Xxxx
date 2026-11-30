"""G3: 24 günlük birincil kural (D1–D9), kıyaslar, null'lar, BH (kısmi aile), DSR, ikincil aile.
python3 -I kurallar_g3.py  -> ek/altin_res/*.csv
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
from scipy import stats
from ortak_g3 import *

D = veri()
idx = D.index
N = len(D)
MG, MS = Motor(D, "GLD"), Motor(D, "SPY")
zS, zG = D.z_SPX.values, D.z_GLD.values
rho = D.rho60_prev.values


def thr(z, c):
    return np.where(np.abs(z) > c, np.sign(z), 0.0)


r9 = np.where(np.abs(rho) >= 0.1, np.sign(rho), 0.0)
isd = donem_maske(idx, "IS")
k8 = np.nanstd(D.r_SPY.values[isd]) / np.nanstd(D.r_GLD.values[isd])
M8 = MotorD8(D, k8)

# kural: ad -> (tip, motor, sinyal, ufuk, hedef etiketi, tanım)
K = {}
for c, cn in ((0.5, "05"), (1, "1")):
    K[f"D1_c{cn}"] = ("tek", MG, thr(zS, c), 1, "GLD", f"S&P_t z, |z|>{c}, sign(z) -> GLD açılış(t+1)->kapanış(t+1)")
    K[f"D2_c{cn}"] = ("tek", MS, thr(zG, c), 1, "SPY", f"GLD_t z, |z|>{c}, sign(z) -> SPY açılış(t+1)->kapanış(t+1)")
for c, cn in ((0.5, "05"), (1, "1")):
    K[f"D3_c{cn}"] = ("tek", MG, thr(zS, c), 3, "GLD", f"D1 3 gün: açılış(t+1)->kapanış(t+3), örtüşmeyen, |z|>{c}")
    K[f"D4_c{cn}"] = ("tek", MS, thr(zG, c), 3, "SPY", f"D2 3 gün, örtüşmeyen, |z|>{c}")
for h in (1, 3, 5):
    K[f"D5_h{h}"] = ("tek", MG, np.where(zS < -2, 1.0, 0.0), h, "GLD", f"S&P z<-2 -> GLD al, t+1 açılış -> t+{h} kapanış")
for h in (1, 3, 5):
    K[f"D6_h{h}"] = ("tek", MG, np.where(zS > 2, -1.0, 0.0), h, "GLD", f"S&P z>+2 -> GLD sat, t+1 açılış -> t+{h} kapanış")
for side, sg in (("neg", -1.0), ("pos", 1.0)):
    for h in (1, 3):
        cond = (zG < -2) if side == "neg" else (zG > 2)
        K[f"D7_{side}_h{h}"] = ("tek", MS, np.where(cond, sg, 0.0), h, "SPY",
                                f"GLD z{'<-2' if side=='neg' else '>+2'} -> SPY yön={'sat' if sg<0 else 'al'} (sinyal yönü), t+{h}")
for w in (20, 60):
    for mod in ("mr", "mom"):
        K[f"D8_w{w}_{mod}"] = ("d8", M8, M8.zs(w), w, "SPY-kGLD",
                               f"log(SPY/GLD) {w}g z, |z|>1, {'ortalamaya dönüş' if mod=='mr' else 'momentum'}, Cuma sinyal, haftalık, k={k8:.3f}")
K["D9_D1"] = ("tek", MG, thr(zS, 1) * r9, 1, "GLD", "D1 (c=1) × sign(ρ60,t-1); |ρ|<0,1 işlem yok")
K["D9_D2"] = ("tek", MS, thr(zG, 1) * r9, 1, "SPY", "D2 (c=1) × sign(ρ60,t-1); |ρ|<0,1 işlem yok")
assert len(K) == 24


def calis(ad, rt=RT, sh=False, s_override=None):
    tip, M, s, h, tg, _ = K[ad]
    s = s if s_override is None else s_override
    if tip == "tek":
        g, cost, pos, sel, d = M.gunluk(s, h, rt, sh)
        lag = h
    else:
        g, cost, pos, sel, d = M.gunluk(s, ad.split("_")[2], rt)
        lag = 5
    return g, cost, pos, sel, d, lag


def dayanak(ad):
    tip, M, s, h, tg, _ = K[ad]
    if tip == "d8":
        return np.c_[M.oo_s, M.oo_g]
    return D["r_" + tg].values


def ozet(g, cost, pos, sel, d, lag, msk, X=None):
    net = (g - cost)
    tr = msk[sel] if len(sel) else np.array([], bool)
    n_tr = int(tr.sum())
    y = net[msk]
    m, t, p = hac_t(y, lag)
    tot = y.sum()
    o = {"n": n_tr, "uzun": int((d[tr] > 0).sum()) if n_tr else 0, "net_bps": tot / n_tr if n_tr else np.nan,
         "brut_bps": g[msk].sum() / n_tr if n_tr else np.nan, "t": t, "p": p, "gun": int(msk.sum())}
    if X is not None:
        Xm = X[msk]
        _, at, _ = hac_t(y, lag, Xm)
        o["alfa_t"] = at
    # uzun / kısa ayrı
    for nm, sgn in (("L", 1), ("S", -1)):
        part = np.where(np.sign(pos) == sgn, net, 0.0)[msk]
        # pozisyon değişim maliyeti işlem yönüne aittir
        ntr = int(((d[tr] == sgn) if n_tr else np.array([])).sum())
        _, tt, _ = hac_t(part, lag) if ntr > 2 else (np.nan, np.nan, np.nan)
        o[f"{nm}_n"] = ntr
        o[f"{nm}_net_bps"] = part.sum() / ntr if ntr else np.nan
        o[f"{nm}_t"] = tt
    return o


rows, daily_is = [], {}
for ad in K:
    g, cost, pos, sel, d, lag = calis(ad)
    X = dayanak(ad)
    r = {"kural": ad, "tanim": K[ad][5], "hedef": K[ad][4], "ufuk": K[ad][3] if K[ad][0] == "tek" else 5}
    for P in ("IS", "OOS", "OOS1", "OOS2"):
        msk = donem_maske(idx, P)
        if K[ad][0] == "tek":
            # dönem = sinyal günü; günlük P&L'yi girişin sinyal gününe göre kes
            msk_d = msk.copy()
        else:
            msk_d = msk
        o = ozet(g, cost, pos, sel, d, lag, msk_d, X)
        for kk, v in o.items():
            r[f"{P}_{kk}"] = v
    # stres maliyeti (4 bps)
    g4, c4, p4, s4, d4, _ = calis(ad, rt=2 * RT)
    for P in ("IS", "OOS"):
        o = ozet(g4, c4, p4, s4, d4, lag, donem_maske(idx, P))
        r[f"{P}_stres_net_bps"], r[f"{P}_stres_t"] = o["net_bps"], o["t"]
    # sıçrama hariç (ex-ante açılış boşluğu > 5σ girişi atla)
    if K[ad][0] == "tek":
        gj, cj, pj, sj, dj, _ = calis(ad, sh=True)
        for P in ("IS", "OOS"):
            o = ozet(gj, cj, pj, sj, dj, lag, donem_maske(idx, P))
            r[f"{P}_sichar_net_bps"], r[f"{P}_sichar_t"], r[f"{P}_sichar_n"] = o["net_bps"], o["t"], o["n"]
    rows.append(r)
    daily_is[ad] = (g - cost)[isd]
T = pd.DataFrame(rows).set_index("kural")

# ---- null'lar (yalnız IS): dairesel kaydırma (tam gün, ≥5, ±5 dışlanır) ve durağan blok bootstrap
rng = np.random.default_rng(11)
isi = np.where(isd)[0]
nis = len(isi)
shifts = rng.choice(np.arange(5, nis - 5), size=1000, replace=False)
BI = stat_boot_idx(nis, 2000, blk=5)
pn = {}
for ad in K:
    tip, M, s, h, tg, _ = K[ad]
    g, cost, pos, sel, d, lag = calis(ad)
    obs = g[isd].mean()
    null = np.empty(len(shifts))
    s_is = np.asarray(s, float)[isi]
    for j, k in enumerate(shifts):
        s2 = np.zeros(N) if tip == "tek" else np.full(N, np.nan)
        s2[isi] = np.roll(s_is, k)
        gg = calis(ad, s_override=s2)[0]
        null[j] = gg[isd].mean()
    mu0 = null.mean()
    p_shift = (1 + np.sum(np.abs(null - mu0) >= abs(obs - mu0))) / (1 + len(null))
    y = daily_is[ad]
    mb = y[BI].mean(1)
    p_boot = (1 + np.sum(np.abs(mb - y.mean()) >= abs(y.mean()))) / (1 + len(mb))
    # rastgele sinyal: aynı işlem sayısı ve uzun oranı (aynı uygun giriş günleri arasından)
    if tip == "tek":
        R = M.Rh(h)
        cand = np.where(isd & ~M.excl & ~np.roll(M.excl, -1) & ~np.isnan(np.roll(R, -1)))[0]
        cand = cand[cand + h < N]
        sel_is = sel[isd[sel]]
        ntr, nl = len(sel_is), int((d[isd[sel]] > 0).sum())
        rr = np.empty(1000)
        for j in range(1000):
            ch = rng.choice(cand, ntr, replace=False)
            sg = np.r_[np.ones(nl), -np.ones(ntr - nl)]
            rr[j] = np.mean(sg * R[ch + 1])
        obs_tr = np.mean(d[isd[sel]] * R[sel_is + 1])
        p_rand = (1 + np.sum(rr >= obs_tr)) / 1001
        rand_mu = rr.mean()
    else:
        p_rand, rand_mu = np.nan, np.nan
    pn[ad] = {"p_shift": p_shift, "null_shift_ort_bps_gun": mu0, "p_boot": p_boot, "p_rastgele_tekyon": p_rand,
              "rastgele_brut_bps_islem": rand_mu}
T = T.join(pd.DataFrame(pn).T)

# ---- BH / BY (kısmi aile: 24 günlük kural, IS HAC p)
def bh(p, by=False):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p)
    cm = np.sum(1.0 / np.arange(1, m + 1)) if by else 1.0
    q = p[o] * m * cm / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(m); out[o] = np.minimum(q, 1); return out
T["bh_q_kismi"] = bh(T.IS_p.values)
T["by_q_kismi"] = bh(T.IS_p.values, by=True)
T["p_muhafazakar"] = T[["IS_p", "p_shift", "p_boot"]].max(1)
T["bh_q_kismi_muhaf"] = bh(T.p_muhafazakar.values)

# ---- Deflated Sharpe (N=250), IS günlük net seriler
SR = {a: daily_is[a].mean() / daily_is[a].std() for a in K}
V = np.var(list(SR.values()), ddof=1)
Nn, eg = 250, 0.5772156649
SR0 = np.sqrt(V) * ((1 - eg) * stats.norm.ppf(1 - 1 / Nn) + eg * stats.norm.ppf(1 - 1 / (Nn * np.e)))
for a in K:
    y = daily_is[a]; sr = SR[a]; Tn = len(y)
    g3, g4 = stats.skew(y), stats.kurtosis(y, fisher=False)
    T.loc[a, "SR_yillik_IS"] = sr * np.sqrt(252)
    T.loc[a, "DSR"] = stats.norm.cdf((sr - SR0) * np.sqrt(Tn - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
T.attrs["SR0_yillik"] = SR0 * np.sqrt(252)

# ---- güç: saptanabilir en küçük etki (iki yönlü %5, güç %80) işlem başına bps ve yıllık SR
for a in K:
    n_tr = T.loc[a, "IS_n"]; y = daily_is[a]
    se_day = abs(y.mean() / T.loc[a, "IS_t"]) if T.loc[a, "IS_t"] not in (0, np.nan) and np.isfinite(T.loc[a, "IS_t"]) else np.nan
    se_tr = se_day * len(y) / n_tr if n_tr else np.nan
    T.loc[a, "MDE_IS_bps_islem"] = 2.80 * se_tr
    yrs = len(y) / 252
    T.loc[a, "MDE_IS_SR_yillik"] = 2.80 / np.sqrt(yrs)
    oos = donem_maske(idx, "OOS")
    n_o = T.loc[a, "OOS_n"]
    to = T.loc[a, "OOS_t"]
    g, cost, pos, sel, d, lag = calis(a)
    yo = (g - cost)[oos]
    se_o = abs(yo.mean() / to) * len(yo) / n_o if n_o and np.isfinite(to) and to != 0 else np.nan
    T.loc[a, "MDE_OOS_tekyon_bps_islem"] = (1.645 + 0.842) * se_o

# ---- karar kuralı (şartname §5) + etiket
ETKI_ESIK = 10.0   # bps/işlem: önceden yazıldı (≈ 5 × ETF gidiş-dönüş); MDE bunun altındaysa anlamsızlık "etki yok"
def etiket(r):
    neden = []
    if not (r.IS_t >= 2): neden.append("IS t<2")
    if not (r.bh_q_kismi <= 0.10): neden.append("BH q>0,10")
    sgn = np.sign(r.IS_net_bps)
    if not (np.sign(r.OOS_net_bps) == sgn and r.OOS_t * sgn >= 1.65): neden.append("OOS tutmadı")
    if not (np.sign(r.OOS1_net_bps) == sgn and np.sign(r.OOS2_net_bps) == sgn): neden.append("alt-OOS işaret farklı")
    if not (r.IS_alfa_t >= 2): neden.append("alfa t<2")
    if not (r.IS_n >= 30 and r.OOS_n >= 30): neden.append("işlem<30")
    if not (r.IS_net_bps > 0 and r.OOS_net_bps > 0): neden.append("net≤0")
    if not neden:
        return "kullanılabilir (yeniden üretim/çürütme bekliyor)", ""
    if r.IS_t <= -2:
        lab = "kullanılamaz (IS'te ters yönde anlamlı; kural tanımı dışı)"
    elif abs(r.IS_t) < 2:
        lab = "kullanılamaz: etki yok" if r.MDE_IS_bps_islem <= ETKI_ESIK else "kullanılamaz: güç yetersiz"
    else:
        lab = "kullanılamaz"
    return lab, "; ".join(neden)
L = T.apply(lambda r: pd.Series(etiket(r), index=["etiket", "neden"]), axis=1)
T = T.join(L)

# ---- kıyas: her zaman uzun (aynı hedef penceresi, aynı örtüşmeme), IS/OOS
kiy = []
for nm, M in (("GLD", MG), ("SPY", MS)):
    for h in (1, 3, 5):
        s = np.ones(N)
        g, cost, pos, sel, d = M.gunluk(s, h)
        for P in ("IS", "OOS", "OOS1", "OOS2"):
            o = ozet(g, cost, pos, sel, d, h, donem_maske(idx, P))
            kiy.append({"kiyas": f"her zaman uzun {nm} açılış->t+{h} kapanış", "donem": P, "n": o["n"], "net_bps": o["net_bps"], "t": o["t"]})
for P in ("IS", "OOS", "OOS1", "OOS2"):
    msk = donem_maske(idx, P)
    for nm in ("GLD", "SPY"):
        y = D["r_" + nm].values[msk]
        _, t, _ = hac_t(y, 1)
        kiy.append({"kiyas": f"al-tut {nm} kapanış->kapanış (günlük)", "donem": P, "n": int(np.isfinite(y).sum()), "net_bps": np.nanmean(y), "t": t})
pd.DataFrame(kiy).to_csv(os.path.join(RES, "g3_kiyas_gunluk.csv"), index=False)

# ---- ikincil aile (yalnız doğrulama): NDX/DJI/RUT ile D1/D2; VIX>30 bölmesi
ik = []
for ix, etf in (("^NDX", "QQQ"), ("^DJI", "DIA"), ("^RUT", "IWM")):
    xi = ld(ix).reindex(idx); e = ld(etf).reindex(idx)
    rX = np.log(xi.c).diff() * 1e4
    zX = (rX / ewma_sig_prev(rX)).values
    D2 = D.copy()
    D2["E_c"] = np.log(e.adj); D2["E_o"] = np.log(e.o * e.adj / e.c); D2["E_oc"] = np.log(e.c / e.o) * 1e4
    D2["r_E"] = D2.E_c.diff() * 1e4; D2["gap_E"] = (D2.E_o - D2.E_c.shift()) * 1e4; D2["sig_E"] = ewma_sig_prev(D2.r_E)
    ME = Motor(D2, "E")
    for c in (0.5, 1):
        for nm, M, s, tg in ((f"D1[{ix}]", MG, thr(zX, c), "GLD"), (f"D2[{etf}]", ME, thr(zG, c), "E")):
            g, cost, pos, sel, d = M.gunluk(s, 1)
            r = {"kural": f"{nm}_c{c}"}
            for P in ("IS", "OOS", "OOS1", "OOS2"):
                o = ozet(g, cost, pos, sel, d, 1, donem_maske(idx, P))
                r.update({f"{P}_n": o["n"], f"{P}_net_bps": o["net_bps"], f"{P}_t": o["t"]})
            ik.append(r)
vix = ld("^VIX").c.reindex(idx).shift(1).values   # VIX t-1 seviyesi
for ad in ["D1_c05", "D1_c1", "D2_c05", "D2_c1", "D5_h1", "D5_h3", "D5_h5", "D6_h1", "D7_neg_h1", "D7_pos_h1"]:
    tip, M, s, h, tg, _ = K[ad]
    for nm, cond in (("VIX>30", vix > 30), ("VIX≤30", vix <= 30)):
        s2 = np.where(cond, s, 0.0)
        g, cost, pos, sel, d = M.gunluk(s2, h)
        r = {"kural": f"{ad} | {nm}"}
        for P in ("IS", "OOS", "OOS1", "OOS2"):
            o = ozet(g, cost, pos, sel, d, h, donem_maske(idx, P))
            r.update({f"{P}_n": o["n"], f"{P}_net_bps": o["net_bps"], f"{P}_t": o["t"]})
        ik.append(r)
pd.DataFrame(ik).to_csv(os.path.join(RES, "g3_ikincil_gunluk.csv"), index=False)

# ---- çıktılar
T.to_csv(os.path.join(RES, "g3_kurallar_gunluk.csv"))
T[["IS_t", "IS_p", "p_shift", "p_boot", "p_muhafazakar", "IS_n", "IS_net_bps"]].rename(
    columns={"IS_p": "p_is_hac", "p_shift": "p_is_kaydirma", "p_boot": "p_is_bootstrap"}).to_csv(os.path.join(RES, "g3_is_p.csv"))
meta = {"k_D8": k8, "SR0_yillik_DSR": T.attrs["SR0_yillik"], "V_SR_gunluk": V,
        "dislanan_gun": {"yarim": int(D.yarim.sum()), "tatil_donus": int(D.tatil_donus.sum())},
        "dislanan_gun_IS": {"yarim": int(D.yarim[isd].sum()), "tatil_donus": int(D.tatil_donus[isd].sum())},
        "orneklem": [str(idx[0].date()), str(idx[-1].date())]}
json.dump(meta, open(os.path.join(RES, "g3_meta.json"), "w"), ensure_ascii=False, indent=1, default=float)
pd.set_option("display.width", 250)
cols = ["IS_n", "IS_net_bps", "IS_t", "OOS_n", "OOS_net_bps", "OOS_t", "OOS1_t", "OOS2_t", "IS_alfa_t", "bh_q_kismi",
        "p_shift", "p_boot", "DSR", "MDE_IS_bps_islem", "etiket"]
print(T[cols].round(3).to_string())
print(json.dumps(meta, default=float))
