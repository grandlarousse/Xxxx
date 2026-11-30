"""B3 · R6: seans içi saatlik öncülük (bilgi amaçlı, en çok 6 test + 2 'keşif').
Hedef: XU030.IS Yahoo saatlik barı [h:30, h+1:30] UTC getirisi (günün ilk barı hedef değil; gap içerir).
Sinyal: ES=F / ^STOXX50E saatlik barı [h−1:00, h:00] (h:30'da bilinen son TAM saat; Yahoo yurt dışı barları :00'da,
  BIST barları :30'da başlıyor → 30 dk gecikmeli giriş, ihtiyatlı). Artık = sinyal − β̂·XU030[h−1:30, h:30]
  (β̂: önceki günlere kadar havuzlanmış, genişleyen, en az 20 gün).
Gün-içi mevsimsellik: hedef ve sinyalden dilim (bar başlangıç saati) ortalaması düşülür; z = (sinyal − dilim ort.) /
  dilim σ — ikisi de yalnız önceki günlerle (genişleyen, en az 20 gün).
Kural: pos = sign(z)·1{|z|>0,5}, BIST'in takip ettiği yön (e=+1). Maliyet 10 bps (gidiş-dönüş). HAC gecikmesi 8 bar.
Testler (6): ES_ham, ES_art, STX_ham, STX_art (bütün dilimler), ES_ham_ABD, ES_art_ABD (hedef barı 13:30 ve 14:30 UTC:
  ABD nakit açılışının olduğu saatler). Keşif (2): m5 ile tam pencere ES[h−1:00,h:00] → XU100[h:00,h+1:00] (2026-09+).
Boş hipotez: dairesel kaydırma, tam gün katları (gün × dilim matrisi satırları birlikte kaydırılır).
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri"); import ortak
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/b2_rotalar"); import b2_ortak as B2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import b3_ortak as O
L = 8


def bars(sym, kind="h1"):
    h = ortak.raw(sym, kind)[["c"]].copy(); h = h[~h.index.duplicated(keep="last")].sort_index()
    return h.c


def build(xu, fx_map, tgt_start_min, step):
    """xu: BIST bar kapanış serisi (index bar başlangıcı). Hedef bar j: [t_j, t_j+step]; giriş t_j = önceki barın sonu."""
    d = pd.DataFrame({"c": xu}); d["day"] = d.index.tz_convert(None).normalize()
    # Yahoo: c(bar başlangıcı t_j) = t_j+step anındaki fiyat. Hedef = bar j'nin kendi getirisi [t_j, t_j+step];
    # giriş fiyatı c(j−1) (t_j anı). r_prev = bar j−1 [t_j−step, t_j] (girişte bilinir). Günün ilk barı NaN (gap içerir).
    d["r"] = d.groupby("day").c.transform(lambda s: np.log(s).diff())
    d["r_prev"] = d.groupby("day").c.transform(lambda s: np.log(s).diff().shift(1))
    d = d[d.index.minute == tgt_start_min]
    for k, s in fx_map.items():
        ts = d.index - pd.Timedelta(minutes=tgt_start_min)       # h:00
        a = s.reindex(ts - step); b = s.reindex(ts)              # bar başlangıcı h−1:00 ve h:00 → [h−1, h] = c(h−1 barı)/c(h−2 barı)
        # Yahoo c(bar başlangıcı x) = x+step anındaki fiyat → [h−1:00,h:00] getirisi = ln c(h−1 barı)/c(h−2 barı)
        a2 = s.reindex(ts - 2 * step); b2 = s.reindex(ts - step)
        d[k] = np.log(b2.values / a2.values)
    d = d[d.r.notna()]
    d["slot"] = d.index.hour * 100 + d.index.minute
    return d


def prep(d, sigs, start):
    d = d[(d.day >= start) & ~d.day.isin(B2.YARIM)].copy()
    days = np.sort(d.day.unique())
    # dilim ortalaması ve σ: yalnız önceki günler (genişleyen)
    def past_stat(col):
        piv = d.pivot_table(index="day", columns="slot", values=col)
        mu = piv.expanding(20).mean().shift(1); sd = piv.expanding(20).std().shift(1)
        return mu, sd
    mu_r, _ = past_stat("r")
    d["r_adj"] = d.r - mu_r.stack().reindex(pd.MultiIndex.from_arrays([d.day, d.slot])).values
    for s in sigs:
        # artık: s − β̂·r_prev, β̂ önceki günlerden (havuz, genişleyen)
        beta = pd.Series(np.nan, index=days)
        for i, dd in enumerate(days):
            p = d[(d.day < dd)][[s, "r_prev"]].dropna()
            if len(p) and len(np.unique(d.day[d.day < dd])) >= 20:
                beta.iloc[i] = np.polyfit(p.r_prev, p[s], 1)[0]
        d[s + "_art"] = d[s] - beta.reindex(d.day).values * d.r_prev
        for v in [s, s + "_art"]:
            mu, sd = past_stat(v); key = pd.MultiIndex.from_arrays([d.day, d.slot])
            d["z_" + v] = (d[v] - mu.stack().reindex(key).values) / sd.stack().reindex(key).values
    return d


def run(d, tests, label):
    rows = []
    for tid, zc, msk in tests:
        g = d[msk(d)]
        o = O.ozet(g[zc], g.r_adj, 0.5, 1, 10.0, L, g.index.tz_convert(None)); b, t, r, n = O.ols_hac(g.r_adj, g[zc], L)
        o2 = O.ozet(g[zc], g.r, 0.5, 1, 10.0, L)
        rows.append(dict(id=tid, grup=label, n_bar=n, egim_t=t, corr=r, brut_bps_ham_hedef=o2["brut_bps"], **o))
    T = pd.DataFrame(rows)
    # dairesel kaydırma: gün × dilim matrisinde satırları kaydır
    days = np.sort(d.day.unique()); slots = np.sort(d.slot.unique()); key = pd.MultiIndex.from_product([days, slots])
    full = d.set_index(["day", "slot"]).reindex(key)
    zcols = sorted({t[1] for t in tests}); Zm = {c: full[c].values.reshape(len(days), len(slots)) for c in zcols}
    R = full.r_adj.values; fr = full.reset_index().rename(columns={"level_0": "day", "level_1": "slot"})
    masks = {t[0]: np.asarray(t[2](fr), bool) for t in tests}
    rng = np.random.default_rng(O.SEED)
    def tv(Zd):
        out = []
        for tid, zc, _ in tests:
            z = Zd[zc].ravel().copy(); z[~masks[tid]] = np.nan
            g, _ = O.kural(z, R, 0.5, 1); out.append(O.nw_t(g, L))
        return np.array(out)
    t0 = tv(Zm); TT = np.array([tv({c: np.roll(v, rng.integers(20, len(days) - 20), axis=0) for c, v in Zm.items()}) for _ in range(O.B)])
    A = np.abs(TT); mx = np.nanmax(A, axis=1)
    T["p_ham"] = [(np.sum(A[:, i] >= abs(t0[i])) + 1) / (O.B + 1) for i in range(len(tests))]
    T["p_maxt"] = [(np.sum(mx >= abs(t0[i])) + 1) / (O.B + 1) for i in range(len(tests))]
    T["t_kaydirma_obs"] = t0
    return T


# ---- ana: Yahoo h1 ----
xu = bars("XU030.IS"); es = bars("ES=F"); sx = bars("^STOXX50E")
d = build(xu, {"ES": es, "STX": sx}, 30, pd.Timedelta(hours=1))
d = prep(d, ["ES", "STX"], pd.Timestamp("2024-07-10"))
allm = lambda x: np.ones(len(x), bool)
us = lambda x: (x.slot >= 1330).values
T1 = run(d, [("R6_ES_ham", "z_ES", allm), ("R6_ES_art", "z_ES_art", allm), ("R6_STX_ham", "z_STX", allm),
             ("R6_STX_art", "z_STX_art", allm), ("R6_ES_ham_ABD", "z_ES", us), ("R6_ES_art_ABD", "z_ES_art", us)], "ana_h1")
T1["holm"] = O.holm(T1.p_ham.values)
# ---- keşif: m5 tam pencere (ES[h−1,h] → XU100[h,h+1]) ----
x5 = bars("XU100.IS", "m5"); e5 = bars("ES=F", "m5")
xh = x5[x5.index.minute == 55]           # bar 55 başlangıcı → c = h+1:00 fiyatı; hedef [h:00,h+1:00] = c(h:55)/c(h−1:55)
eh = e5[e5.index.minute == 55]
xh.index = xh.index + pd.Timedelta(minutes=5); eh.index = eh.index + pd.Timedelta(minutes=5)   # zaman = fiyatın ait olduğu an (:00)
d5 = pd.DataFrame({"c": xh}); d5["day"] = d5.index.tz_convert(None).normalize()
d5["r"] = d5.groupby("day").c.transform(lambda s: np.log(s).diff().shift(-1)); d5["r_prev"] = d5.groupby("day").c.transform(lambda s: np.log(s).diff())
d5["ES"] = np.log(eh.reindex(d5.index).values / eh.reindex(d5.index - pd.Timedelta(hours=1)).values)
d5 = d5[d5.r.notna()]; d5["slot"] = d5.index.hour * 100
d5 = prep(d5, ["ES"], pd.Timestamp("2026-09-01"))
T2 = run(d5, [("K_R6m5_ES_ham", "z_ES", allm), ("K_R6m5_ES_art", "z_ES_art", allm)], "kesif_m5")
T = pd.concat([T1, T2]); T.to_csv(f"{O.OUT}/r6_kurallar.csv", index=False)
mev = d.groupby("slot").r.agg(["mean", "std", "count"]); mev["mean_bps"] = 1e4 * mev["mean"]; mev.to_csv(f"{O.OUT}/r6_dilim_mevsimsellik.csv")
json.dump(dict(n_gun_h1=int(d.day.nunique()), n_gun_m5=int(d5.day.nunique()), bas=str(d.day.min().date()), bit=str(d.day.max().date()),
               n_test=6, n_kesif=2), open(f"{O.OUT}/r6_meta.json", "w"), indent=1)
pd.set_option("display.width", 250)
print(mev.round(5).to_string())
print(T[["id", "n_bar", "n", "brut_bps", "brut_bps_ham_hedef", "net10_bps", "t", "t_y1", "t_y2", "isabet", "egim_t", "corr", "p_ham", "p_maxt"]].round(3).to_string(index=False))
