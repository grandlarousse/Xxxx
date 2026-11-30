"""B2 · Doğrulayıcı aile (30 test, F_XU030) + istatistik (§4) + karar kuralı (§5) + R5 gösterimi + spot bilgi + keşif.
Çalıştır: python3 -I b2_calistir.py   (çıktılar ek/b2_res/)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy import stats
import b2_ortak as O

B = 1000; SEED = 20261130; COSTS = [3, 6, 10, 20]
P, F, U, V = O.load()
HALF = O.yarim_gunler(F)
S = O.build_signals(P, F, U, V)
S_try = O.build_signals(P, F, U, V, dusd_kaynak="TRY=X")
G = O.gap_signals(F, S)
T = O.targets(F, HALF)
FI = F.index; N = len(FI)
ZP = {c: O.zscore(S[c]) for c in S.columns if c not in ("dUSD_l",)}
ZPt = {c: O.zscore(S_try[c]) for c in ["TUR_res", "TUR3"]}
ZG = {c: O.zscore(G[c]) for c in G.columns}


def zF(name, src="P"):
    if src == "G": return ZG[name].reindex(FI).values
    if src == "T": return ZPt[name].reindex(FI).values
    return ZP[name].reindex(FI).values


# ---------------- Doğrulayıcı aile (DONDURULDU) ----------------
FAM = []
def add(route, label, sig, src, tgt, c, e, h):
    FAM.append(dict(id=f"T{len(FAM)+1:02d}", route=route, label=label, signal=sig, src=src, target=tgt, c=c, e=e, h=h))
for sig in ["ES_res", "TUR_res", "EEM_res", "EU_res", "ASIA_on"]:
    for c in [0.5, 1.0]: add("R1", f"R1 {sig} c{c} açılış→uzlaşma", sig, "P", "id", c, +1, 1)
for tgt in ["s2o", "s2s1"]:
    for c in [0.5, 1.0]: add("R2", f"R2 ASIA_day c{c} uzlaşma→{'açılış+1' if tgt=='s2o' else 'uzlaşma+1'}", "ASIA_day", "P", tgt, c, +1, 1)
for tgt, h in [("s2s1", 1), ("s2s3", 3)]:
    for c in [0.5, 1.0]: add("R2", f"R2 ES_res(t-1, bayat) c{c} uzlaşma→uzlaşma+{h}", "ES_res", "P", tgt, c, +1, h)
for sig in ["ES3", "TUR3"]:
    for tgt, h in [("s2s1", 1), ("s2s3", 3)]:
        for c in [0.5, 1.0]: add("R4", f"R4 {sig} c{c} uzlaşma→uzlaşma+{h}", sig, "P", tgt, c, +1, h)
for sig in ["dev", "gap"]:
    for c in [0.5, 1.0]: add("R1K", f"R1K {sig} c{c} (karşı) açılış→uzlaşma", sig, "G", "id", c, -1, 1)
assert len(FAM) == 30
ZM = np.vstack([zF(t["signal"], t["src"]) for t in FAM])
RM = np.vstack([T[t["target"]].values for t in FAM])


def run(z, r, t, idx_filter=None):
    i, pos, x = O.trades(z, r, t["c"], t["e"], t["h"])
    if idx_filter is not None:
        k = idx_filter[i]; i, pos, x = i[k], pos[k], x[k]
    return i, pos, x


def summ(i, pos, x, r_all, mask_all, h, years):
    n = len(x)
    if n < 10: return dict(n=n)
    bps = x.mean() * 1e4; tt = O.nw_t(x, max(1, h))
    d = dict(n=n, gross_bps=bps, t=tt, p1=1 - stats.t.cdf(tt, n - 1), p2=2 * (1 - stats.t.cdf(abs(tt), n - 1)),
             hit=(x > 0).mean(), trades_yr=n / years, breakeven_bps=bps)
    ra = r_all[mask_all & np.isfinite(r_all)]
    pu, pd_ = (ra > 0).mean(), (ra < 0).mean()
    d["base_hit"] = np.where(pos > 0, pu, pd_).mean()
    d["always_long_bps"] = ra.mean() * 1e4
    for c in COSTS: d[f"net{c}"] = bps - c
    cum = np.cumsum(x - 10e-4); d["mdd10_pct"] = (np.maximum.accumulate(np.r_[0, cum]) - np.r_[0, cum]).max() * 100
    d["long_share"] = (pos > 0).mean()
    return d


def timing_by_year(i, pos, r_all, valid):
    """Al/sat: yıl içi drift düzeltmeli zamanlama değeri = ort pos·(r − μ_yıl)."""
    yrs = FI.year.values
    out = {}
    for y in np.unique(yrs[i]):
        mu = np.nanmean(r_all[(yrs == y) & valid])
        k = yrs[i] == y
        out[int(y)] = float(np.mean(pos[k] * (r_all[i[k]] - mu)) * 1e4)
    return out


ISm = np.asarray(FI <= O.IS_END); OOSm = np.asarray(FI >= O.OOS_START); ALLm = np.ones(N, bool)
yrs_is = (O.IS_END - FI[0]).days / 365.25; yrs_oos = (FI[-1] - O.OOS_START).days / 365.25; yrs_all = (FI[-1] - FI[0]).days / 365.25
rows = []; TRD = {}
for k, t in enumerate(FAM):
    z, r = ZM[k], RM[k]
    i, pos, x = run(z, r, t); TRD[t["id"]] = (i, pos, x)
    row = dict(t)
    for nm, m, yy in [("all", ALLm, yrs_all), ("is", ISm, yrs_is), ("oos", OOSm, yrs_oos)]:
        kk = m[i]; s = summ(i[kk], pos[kk], x[kk], r, m, t["h"], yy)
        row.update({f"{a}_{nm}": b for a, b in s.items()})
    tv = timing_by_year(i, pos, r, np.isfinite(r))
    oy = {y: v for y, v in tv.items() if y >= 2022}
    row["tv_oos_pos_share"] = np.mean([v > 0 for v in oy.values()]) if oy else np.nan
    row["tv_by_year"] = json.dumps({y: round(v, 1) for y, v in tv.items()})
    # en iyi 10 işlem çıkarılınca (net10)
    for nm, m in [("all", ALLm), ("oos", OOSm)]:
        kk = m[i]; xx = np.sort(x[kk] - 10e-4)
        row[f"net10_ex_top10_{nm}"] = xx[:-10].mean() * 1e4 if len(xx) > 20 else np.nan
    rows.append(row)
R = pd.DataFrame(rows)

# ---------------- Romano–Wolf / max-t, dairesel kaydırma (tam gün katları) ----------------
rng = np.random.default_rng(SEED)
t_obs = R["t_all"].values.astype(float)
TS = np.full((B, 30), np.nan)
for b in range(B):
    sh = int(rng.integers(20, N - 20))
    for k, t in enumerate(FAM):
        _, _, x = O.trades(np.roll(ZM[k], sh), RM[k], t["c"], t["e"], t["h"])
        TS[b, k] = O.nw_t(x, max(1, t["h"])) if len(x) >= 10 else np.nan


def rw_stepdown(tobs, tstar):
    order = np.argsort(-tobs); p = np.empty(len(tobs)); prev = 0
    for j, k in enumerate(order):
        rem = order[j:]
        mx = np.nanmax(tstar[:, rem], axis=1)
        pj = max(prev, np.mean(mx >= tobs[k])); p[k] = pj; prev = pj
    return p
R["rw_p2"] = rw_stepdown(np.abs(t_obs), np.abs(TS))     # iki yönlü (ana, muhafazakâr)
R["rw_p1"] = rw_stepdown(t_obs, TS)                     # tek yönlü (önceden kayıtlı işaret)
R["shift_p2_single"] = [np.mean(np.abs(TS[:, k]) >= abs(t_obs[k])) for k in range(30)]
from statsmodels.stats.multitest import multipletests
R["bh_q2"] = multipletests(R["p2_all"].values, method="fdr_bh")[1]

# ---------------- IS seçimi (rota başına ≤3: IS t≥2, doğru işaret) ve OOS Holm ----------------
R["selected"] = False
for rt, g in R.groupby("route"):
    c = g[(g["t_is"] >= 2)].sort_values("t_is", ascending=False).head(3)
    R.loc[c.index, "selected"] = True
sel = R[R.selected]
R["holm_p"] = np.nan
if len(sel):
    R.loc[sel.index, "holm_p"] = multipletests(sel["p1_oos"].values, method="holm")[1]

# ---------------- Ek kesitler, olay dışlama, dolum ----------------
f26 = F.loc["2026", "settle_ret"].abs().nlargest(5).index
ev = np.zeros(N, bool)
for a, b_ in O.OLAY: ev |= ((FI >= a) & (FI <= b_))
ev |= FI.isin(f26)
SL = {"2017-19": (FI.year <= 2019), "2020-21": FI.year.isin([2020, 2021]), "2022-23": FI.year.isin([2022, 2023]),
      "2023-06+": FI >= "2023-06-01", "2025-26": FI.year >= 2025,
      "acilis_oncesi_2022-09-23": FI < O.OS_START, "acilis_seansi_2022-09-23+": FI >= O.OS_START}
slrows = []
for k, t in enumerate(FAM):
    i, pos, x = TRD[t["id"]]; d = dict(id=t["id"], label=t["label"])
    for nm, m in SL.items():
        kk = np.asarray(m)[i]; d[f"net10_{nm}"] = (x[kk].mean() * 1e4 - 10) if kk.sum() >= 10 else np.nan
        d[f"n_{nm}"] = int(kk.sum())
    kk = ~ev[i]; d["net10_olaysiz"] = x[kk].mean() * 1e4 - 10; d["t_olaysiz"] = O.nw_t(x[kk], max(1, t["h"]))
    alt = {"id": "id_close", "s2o": "c2o", "s2s1": "c2c1", "s2s3": "c2c3"}[t["target"]]
    _, _, xa = O.trades(ZM[k], T[alt].values, t["c"], t["e"], t["h"])
    d["dolum_kapanis_net10"] = xa.mean() * 1e4 - 10 if len(xa) else np.nan
    d["dolum_kapanis_t"] = O.nw_t(xa, max(1, t["h"]))
    slrows.append(d)
SLR = pd.DataFrame(slrows)

# ---------------- TUR_res kur kaynağı duyarlılığı (TRY=X, doğru kaydırma) ----------------
sens = []
for k, t in enumerate(FAM):
    if t["signal"] not in ("TUR_res", "TUR3"): continue
    z2 = zF(t["signal"], "T"); i, pos, x = O.trades(z2, RM[k], t["c"], t["e"], t["h"])
    kk = ISm[i]; ko = OOSm[i]
    sens.append(dict(id=t["id"], label=t["label"], kaynak="TRY=X", n=len(x), gross_bps=x.mean() * 1e4, t=O.nw_t(x, t["h"]),
                     t_is=O.nw_t(x[kk], t["h"]), t_oos=O.nw_t(x[ko], t["h"]),
                     ana_gross_bps=R.loc[k, "gross_bps_all"], ana_t=R.loc[k, "t_all"]))
SENS = pd.DataFrame(sens)

# ---------------- Kapasite (R1: açılış seansı miktarının %10'u) ----------------
osm = (FI >= O.OS_START)
cap = dict(os_qty_med=float(F.os_qty[osm].median()), os_qty_p25=float(F.os_qty[osm].quantile(.25)),
           os_value_med_tl=float(F.os_value[osm].median()),
           cap10_kontrat_med=float(0.1 * F.os_qty[osm].median()), cap10_tl_med=float(0.1 * F.os_value[osm].median()),
           cap10_kontrat_p25=float(0.1 * F.os_qty[osm].quantile(.25)),
           gunluk_qty_med=float(F.qty[osm].median()), kontrat_tl_son=float(F.os_value[osm].iloc[-1] / F.os_qty[osm].iloc[-1]))

# ---------------- R5: kullanıcının ham kuralı (ileriye bakar) ----------------
gs = S["GSPC_on"]                                     # panel satırı D = ABD günü D-1 kapanışı (20/21 UTC)
Pn = P.copy(); spm = (P.index >= FI[0])
xu_cc_next = P.XU100_cc.shift(-1); xu_gap_next = P.XU100_gap.shift(-1); xu_id_next = P.XU100_id.shift(-1)
sig_t = gs.shift(-1)                                  # ABD günü t (BIST t kapanışından SONRA kapanır) -> karar BIST kapanışı t: ileriye bakma
sig_stale = gs                                        # ABD günü t-1: BIST kapanışı t'de bilinir
okx = ~(P.XU100_islem_yok.astype(bool) | P.XU100_bayat_acilis.astype(bool)).shift(-1, fill_value=True)
def r5(sig, tgt, nm, long_only=True, mask=spm):
    m = mask & sig.notna() & tgt.notna() & okx
    s, r = sig[m], tgt[m]
    pos = (s > 0).astype(float) if long_only else np.sign(s)
    x = (pos * r)[pos != 0]
    yrs = (r.index[-1] - r.index[0]).days / 365.25
    return dict(surum=nm, n=len(x), gross_bps=x.mean() * 1e4, t=O.nw_t(x.values, 1), hit=(x > 0).mean(),
                net10_bps=x.mean() * 1e4 - 10, always_long_bps=r.mean() * 1e4,
                timing_bps_per_day=((pos * r).mean() - (pos != 0).mean() * r.mean()) * 1e4,
                yillik_log_pct=x.sum() / yrs * 100, yillik_log_net10_pct=(x - 10e-4).sum() / yrs * 100)
R5 = [r5(sig_t, xu_cc_next, "R5 ham: S&P t↑ → XU100 kapanış t→t+1 (İLERİYE BAKAR)"),
      r5(sig_t, xu_gap_next, "  ayrıştırma: aynı günlerin gece/gap payı (kapanış t→açılış t+1)"),
      r5(sig_t, xu_id_next, "  ayrıştırma: gün-içi payı (açılış t+1→kapanış t+1) = S&P'yi bildikten sonra işlenebilir kısım"),
      r5(sig_stale, xu_cc_next, "İşlenebilir bayat: S&P t−1↑ → XU100 kapanış t→t+1"),
      r5(sig_t, xu_cc_next, "R5 ham al/sat (ileriye bakar)", long_only=False)]
# F_XU030 sürümü
gsF = sig_t.reindex(FI); gsFs = sig_stale.reindex(FI)
def r5f(sig, tgt, nm):
    m = sig.notna() & tgt.notna()
    pos = (sig[m] > 0).astype(float); r = tgt[m]; x = (pos * r)[pos != 0]
    yrs = (r.index[-1] - r.index[0]).days / 365.25
    return dict(surum=nm, n=len(x), gross_bps=x.mean() * 1e4, t=O.nw_t(x.values, 1), hit=(x > 0).mean(),
                net10_bps=x.mean() * 1e4 - 10, always_long_bps=r.mean() * 1e4,
                timing_bps_per_day=((pos * r).mean() - (pos != 0).mean() * r.mean()) * 1e4,
                yillik_log_pct=x.sum() / yrs * 100, yillik_log_net10_pct=(x - 10e-4).sum() / yrs * 100)
T_ = T.copy(); T_["id_next"] = T["id"].shift(-1)
R5 += [r5f(gsF, T_["s2s1"], "F_XU030 ham: S&P t↑ → uzlaşma t→t+1 (İLERİYE BAKAR)"),
       r5f(gsF, T_["s2o"], "  F ayrıştırma: uzlaşma t→açılış t+1"),
       r5f(gsF, T_["id_next"], "  F ayrıştırma: açılış t+1→uzlaşma t+1 (işlenebilir kısım)"),
       r5f(gsFs, T_["s2s1"], "F işlenebilir bayat: S&P t−1↑ → uzlaşma t→t+1")]
R5 = pd.DataFrame(R5)
for nm, m in [("IS", P.index <= O.IS_END), ("OOS", P.index >= O.OOS_START)]:
    R5 = pd.concat([R5, pd.DataFrame([r5(sig_t, xu_cc_next, f"R5 ham {nm}", mask=spm & m),
                                      r5(sig_t, xu_id_next, f"R5 işlenebilir (açılış t+1→kapanış) {nm}", mask=spm & m)])])

# ---------------- Spot XU100 (bilgi; TL taşıma düşülmüş + zamanlama değeri) ----------------
kspot = O.xu030_carry(F, P)
TS_ = O.spot_targets(P, kspot)
Gs = pd.DataFrame(index=P.index)
Gs["gap"] = P.XU100_gap.where(~(P.XU100_islem_yok.astype(bool) | P.XU100_bayat_acilis.astype(bool)))
Gs["dev"], _ = O.roll_beta_resid(Gs["gap"].values, S["ES_res"].values)
ZGs = {c: O.zscore(Gs[c]) for c in Gs.columns}
PI = P.index; spm_np = np.asarray(PI >= FI[0])
sprow = []
for t in FAM:
    sig = "ASIA_on_spot" if t["signal"] == "ASIA_on" else t["signal"]
    z = (ZGs[sig] if t["src"] == "G" else ZP[sig]).values.copy(); z[~spm_np] = np.nan
    for ver, tg in [("faiz_dusulmus", t["target"]), ("ham", t["target"] + "_ham" if t["target"] != "id" else "id")]:
        r = TS_[tg].values
        i, pos, x = O.trades(z, r, t["c"], t["e"], t["h"])
        yv = PI.year.values; tv = {}
        for y in np.unique(yv[i]):
            mu = np.nanmean(r[(yv == y) & spm_np]); kk = yv[i] == y; tv[int(y)] = np.mean(pos[kk] * (r[i[kk]] - mu))
        oos = PI[i] >= O.OOS_START
        sprow.append(dict(id=t["id"], label=t["label"].replace("R1 ASIA_on", "R1 ASIA_on(spot τ)"), surum=ver, n=len(x),
                          gross_bps=x.mean() * 1e4, t=O.nw_t(x, t["h"]), p2=2 * (1 - stats.norm.cdf(abs(O.nw_t(x, t["h"])))),
                          t_oos=O.nw_t(x[oos], t["h"]), net10_oos=x[oos].mean() * 1e4 - 10,
                          zamanlama_bps=np.mean(list(tv.values())) * 1e4,
                          tv_yil_pozitif=np.mean([v > 0 for v in tv.values()])))
SP = pd.DataFrame(sprow)
# R5'in TL taşıması düşülmüş spot sürümleri ve gap–ES_res bağı (beklenti kontrolü)
R5 = pd.concat([R5, pd.DataFrame([r5(sig_t, TS_["s2s1"], "R5 ham, TL taşıması (r−q) düşülmüş (İLERİYE BAKAR)"),
                                  r5(sig_stale, TS_["s2s1"], "İşlenebilir bayat, TL taşıması düşülmüş")])])
gF = G["gap"]; eF = S["ES_res"].reindex(FI)
gap_corr = {nm: float(pd.concat([gF, eF], axis=1)[m].corr().iloc[0, 1]) for nm, m in
            [("2017-03..2022-09-22", FI < O.OS_START), ("2022-09-23+", FI >= O.OS_START)]}

# ---------------- Keşif ailesi (sayılır, BH, karar vermez) ----------------
kes = []
def kes_add(fam, lab, z, r, c, e, h):
    i, pos, x = O.trades(z, r, c, e, h)
    tt = O.nw_t(x, h) if len(x) >= 10 else np.nan
    oos = FI[i] >= O.OOS_START if len(i) and len(z) == N else (PI[i] >= O.OOS_START)
    kes.append(dict(aile=fam, label=lab, n=len(x), gross_bps=x.mean() * 1e4 if len(x) else np.nan, t=tt,
                    p2=2 * (1 - stats.norm.cdf(abs(tt))) if np.isfinite(tt) else np.nan,
                    t_oos=O.nw_t(x[oos], h) if oos.sum() >= 10 else np.nan))
for sym, e in [("NQ=F", 1), ("RTY=F", 1), ("^VIX", -1), ("BZ=F", 1), ("DX-Y.NYB", -1), ("EWZ", 1), ("EZA", 1), ("EPOL", 1), ("GREK", 1)]:
    for c in [0.5, 1.0]: kes_add("diger_surucu_R1_F", f"R1 {sym}_res c{c} (e={e:+d})", zF(sym + "_res"), T["id"].values, c, e, 1)
for _, r in SP[SP.surum == "faiz_dusulmus"].iterrows():
    kes.append(dict(aile="spot_XU100", label="spot " + r["label"], n=r["n"], gross_bps=r["gross_bps"], t=r["t"], p2=r["p2"], t_oos=r["t_oos"]))
seen = set()
for k, t in enumerate(FAM):
    key = (t["signal"], t["target"], t["e"], t["h"])
    if key in seen: continue
    seen.add(key)
    for c in [0.0, 0.25, 0.75, 1.5, 2.0]:
        kes_add("esik_izgarasi_F", t["label"].replace(f"c{t['c']}", f"c{c}"), ZM[k], RM[k], c, t["e"], t["h"])
KES = pd.DataFrame(kes)
KES["bh_q"] = np.nan
okk = KES.p2.notna()
KES.loc[okk, "bh_q"] = multipletests(KES.loc[okk, "p2"].values, method="fdr_bh")[1]

# ---------------- Karar kuralı (§5) ----------------
def label(r):
    crit = {"IS_secildi": bool(r.selected), "OOS_holm_lt_0.05": bool(r.selected and r.holm_p < 0.05 and r.t_oos > 0),
            "RW_lt_0.10": bool(r.rw_p2 < 0.10), "net10_gt0": bool(r.net10_all > 0 and r.net10_oos > 0),
            "OOS_n_ge_150": bool(r.n_oos >= 150), "top10_haric_pozitif": bool(r.net10_ex_top10_oos > 0),
            "tv_oos_ge_65": bool(r.tv_oos_pos_share >= 0.65)}
    n_ok = sum(crit.values())
    if all(crit.values()): lab = "aday (yeniden üretim + çürütme bekliyor)"
    elif crit["IS_secildi"]: lab = "kullanılamaz (IS'te seçildi, OOS/diğer ölçüt geçmedi)"
    else: lab = "kullanılamaz"
    return pd.Series({**crit, "n_kriter": n_ok, "etiket": lab})
R = pd.concat([R, R.apply(label, axis=1)], axis=1)

# ---------------- Yazım ----------------
R.to_csv(os.path.join(O.OUT, "b2_aile30.csv"), index=False)
SLR.to_csv(os.path.join(O.OUT, "b2_kesitler_dolum.csv"), index=False)
SENS.to_csv(os.path.join(O.OUT, "b2_tur_kur_duyarlilik.csv"), index=False)
R5.to_csv(os.path.join(O.OUT, "b2_r5_gosterim.csv"), index=False)
SP.to_csv(os.path.join(O.OUT, "b2_spot_bilgi.csv"), index=False)
KES.to_csv(os.path.join(O.OUT, "b2_kesif_ailesi.csv"), index=False)
pd.DataFrame(TS, columns=R.id).to_parquet(os.path.join(O.OUT, "b2_rw_null_t.parquet"))
halfq = (F.qty / F.qty.rolling(21, center=True).median()).reindex(HALF)
meta = dict(N_F_gun=N, B=B, seed=SEED, yarim_gun_sayisi=len(HALF), yarim_gun_qty_orani_medyan=float(halfq.median()),
            olay_2026_vekil=[str(d.date()) for d in f26], kapasite=cap,
            usdtry_carry_yillik_medyan_pct=float(O.usdtry_carry(U, V).median() * 365 * 100),
            xu030_carry_yillik_medyan_pct=float(kspot.median() * 365 * 100),
            kspot_yillik_by_year={int(y): round(float(v * 365 * 100), 1) for y, v in kspot.groupby(kspot.index.year).median().items()},
            n_kesif=int(len(KES)), n_kesif_bh_q_lt_0_10=int((KES.bh_q < 0.10).sum()),
            secilen=R.loc[R.selected, "id"].tolist(), corr_Fgap_ESres=gap_corr)
json.dump(meta, open(os.path.join(O.OUT, "b2_meta.json"), "w"), ensure_ascii=False, indent=1, default=float)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(R[["id", "label", "n_is", "n_oos", "gross_bps_all", "t_all", "t_is", "t_oos", "net10_is", "net10_oos", "rw_p2", "rw_p1", "selected", "holm_p", "tv_oos_pos_share"]].round(3).to_string())
print(json.dumps(meta, ensure_ascii=False, default=float)[:1500])
