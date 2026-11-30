"""B3 · R3: VİOP akşam seansı (GERÇEK akşam fiyatları, İş Yatırım saatlik). Bilgi amaçlı (YONTEM_v2 §3 sonu).
Girdi: scratchpad isy_aksam/h60.csv ve m5.csv (aksam_topla.py ile çekildi), bülten (viop_endeks_ve_usdtry.parquet),
ön vade (f_xu030_on_vade.parquet), Yahoo ES=F h1.
Tanımlar (UTC): akşam seansı 16:00–20:00 (19:00–23:00 TSİ). Akşam son fiyatı = saat 16–20 barlarının sonuncusu.
TAZE: son akşam barı saat ≥ 19 (yani 19:00–20:00 arasında işlem var). İş Yatırım bar'ı yalnız işlem olan saatte üretir
(kontrol: ön vadede gündüz saatlerinin ~%100'ü dolu; akşam boşlukları = işlem yok).
Sıra (rank): o gün bültende listelenen F_XU030 sözleşmeleri vadeye göre, ön vade (f_xu030_on_vade.code) = 1.
Getiriler aynı sözleşmede: akşam son → ertesi bülten açılışı (açılış seansı, yoksa ACILIS FIYATI) ve → ertesi uzlaşma.
Sinyaller: ES_ev = ln ES(20:00)/ES(15:00) [h1 bar sonu ≤ zaman]; sapma = ln(akşam/uzlaşma_d) − β̂·ES_ev (β̂ geçmiş,
genişleyen, en az 15 gün; öncesi NaN); ES_gece = ln ES(06:20 ertesi)/ES(20:00) — giriş anında bilinmez, yalnız açıklayıcı.
Yaz = ABD yaz saati (ABD kapanışı 20:00 UTC = akşam seansı sonu); kış = ABD kapanışı 21:00 UTC (akşamdan 1 saat sonra).
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri"); import ortak
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import b3_ortak as O

SCR = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/isy_aksam"
H = pd.read_csv(f"{SCR}/h60.csv", parse_dates=["ts_utc"]); M5 = pd.read_csv(f"{SCR}/m5.csv", parse_dates=["ts_utc"])
for d in (H, M5): d["d"] = d.ts_utc.dt.normalize(); d["h"] = d.ts_utc.dt.hour
V = pd.read_parquet(ortak.VERI + "/viop_endeks_ve_usdtry.parquet"); V["code"] = V.code.astype(str)
V = V[V.code.str.startswith("F_XU030")].copy(); V["date"] = pd.to_datetime(V.date)
F = pd.read_parquet(ortak.VERI + "/f_xu030_on_vade.parquet"); F["date"] = pd.to_datetime(F.date)
front = F.set_index("date").code.astype(str)
V["front_exp"] = V.date.map(F.set_index("date").expiry)
V = V[V.expiry >= V.front_exp]
V["rank"] = V.groupby("date").expiry.rank(method="dense").astype(int)
V = V.sort_values(["code", "date"])
V["open_px"] = V.os_price.where(V.os_price > 0, V.open.where(V.open > 0))
for c in ["open_px", "settle", "date", "qty"]:
    V[c + "_n"] = V.groupby("code")[c].shift(-1)

# --- akşam son fiyatı ve tazelik ---
E = H[(H.h >= 16)].sort_values("ts_utc").groupby(["kod", "d"]).agg(eve_px=("px", "last"), eve_h=("h", "last"),
                                                                    n_eve_bar=("px", "size")).reset_index()
m5e = M5[(M5.h >= 16)].sort_values("ts_utc").groupby(["kod", "d"]).agg(m5_last=("ts_utc", "last"), m5_n=("px", "size")).reset_index()
E = E.merge(m5e, on=["kod", "d"], how="left")
E["m5_dk_once"] = (E.d + pd.Timedelta(hours=20) - E.m5_last) / pd.Timedelta(minutes=1) - 5   # son işlem barı bitişi → 20:00
D = V.merge(E, left_on=["code", "date"], right_on=["kod", "d"], how="left")
# ISY verisinin kapsadığı sözleşme-günleri: sözleşmenin ISY'deki ilk gününden sonrası
first = H.groupby("kod").d.min()
D = D[D.code.isin(first.index)]; D = D[D.date >= D.code.map(first)]
D = D[D.date <= pd.Timestamp("2026-11-27")]
D["taze"] = D.eve_h >= 19
D["aksam_var"] = D.eve_px.notna()

# --- ES ---
es = ortak.bar_series("ES=F", "h1")
def snap(ts):
    return ortak.snap("ES=F", pd.DatetimeIndex(ts).tz_localize("UTC"), series=es, max_age="3h")["px"].values
D["es15"] = snap(D.date + pd.Timedelta(hours=15)); D["es20"] = snap(D.date + pd.Timedelta(hours=20))
D["es0620n"] = snap(D.date_n + pd.Timedelta(hours=6, minutes=20))
D["ES_ev"] = np.log(D.es20 / D.es15); D["ES_gece"] = np.log(D.es0620n / D.es20)
D["yaz"] = [pd.Timestamp(x).tz_localize("America/New_York").utcoffset() == pd.Timedelta(hours=-4) for x in D.date]
D["ev_ret"] = np.log(D.eve_px / D.settle)                   # uzlaşma d → akşam son
D["r_open"] = np.log(D.open_px_n / D.eve_px); D["r_settle"] = np.log(D.settle_n / D.eve_px)
D["gap_tot"] = np.log(D.open_px_n / D.settle)              # uzlaşma d → açılış d+1 (bülten)
D["s2s"] = np.log(D.settle_n / D.settle)
D["yarim"] = D.date.isin(pd.DatetimeIndex(["2026-03-19", "2026-05-26", "2026-10-28"]))

# --- sayım tablosu ---
cnt = D[~D.yarim].groupby(["code", "rank"]).agg(gun=("date", "size"), aksam_islem_gunu=("aksam_var", "sum"),
      taze_gun=("taze", "sum"), qty_medyan=("qty", "median"), islem_medyan=("trades", "median"),
      eve_bar_medyan=("n_eve_bar", "median"), m5_son_dk_medyan=("m5_dk_once", "median")).reset_index()
cnt.to_csv(f"{O.OUT}/r3_kapsam.csv", index=False)

# --- saatlik ES izleme (taze ardışık barlar) ---
HH = H.sort_values("ts_utc").copy()
HH["dp"] = HH.groupby(["kod", "d"]).px.transform(lambda s: np.log(s).diff())
HH["hprev"] = HH.groupby(["kod", "d"]).h.shift(1)
HH = HH[(HH.h >= 16) & (HH.hprev == HH.h - 1)]
end = HH.ts_utc.dt.tz_localize("UTC") + pd.Timedelta(hours=1)
HH["es_h"] = np.log(ortak.snap("ES=F", end, series=es, max_age="1h")["px"].values /
                    ortak.snap("ES=F", end - pd.Timedelta(hours=1), series=es, max_age="1h")["px"].values)
HH = HH.merge(D[["code", "date", "rank"]], left_on=["kod", "d"], right_on=["code", "date"], how="left")
izl = []
for (lab, g) in [("rank1", HH[HH["rank"] == 1]), ("rank2", HH[HH["rank"] == 2]), ("rank3+", HH[HH["rank"] >= 3])]:
    b, t, r, n = O.ols_hac(g.dp, g.es_h, 3); izl.append(dict(grup=lab, olcu="saatlik akşam Δp ~ ES aynı saat", beta=b, t=t, corr=r, n=n))
# Roll (1984) etkin makas: m5 ardışık getirilerin negatif öz-kovaryansı, ön vade, akşam vs gündüz
M = M5.sort_values("ts_utc").merge(D[["code", "date", "rank"]], left_on=["kod", "d"], right_on=["code", "date"], how="left")
M["dp"] = M.groupby(["kod", "d"]).px.transform(lambda s: np.log(s).diff())
M["dp1"] = M.groupby(["kod", "d"]).dp.shift(1)
for lab, g in [("gunduz", M[(M["rank"] == 1) & (M.h.between(7, 14))]), ("aksam", M[(M["rank"] == 1) & (M.h >= 16)]),
               ("aksam_rank2", M[(M["rank"] == 2) & (M.h >= 16)])]:
    g = g.dropna(subset=["dp", "dp1"]); cv = np.cov(g.dp, g.dp1)[0, 1]
    izl.append(dict(grup=lab, olcu="Roll makas (bps, m5, ön vade)", beta=2e4 * np.sqrt(-cv) if cv < 0 else 0.0, t=np.nan, corr=np.nan, n=len(g)))

# --- analiz örneklemi: gün başına bir gözlem: ön vade tazeyse o, değilse taze 2. vade ---
A = D[(~D.yarim) & D["rank"].le(2) & D.taze & D.ES_ev.notna() & D.r_open.notna()].sort_values(["date", "rank"])
A = A.drop_duplicates("date", keep="first").set_index("date").sort_index()
# β: akşam fiyatı ES'yi ne kadar izliyor (genişleyen, geçmiş)
bet = []
for i in range(len(A)):
    p = A.iloc[:i]
    bet.append(np.polyfit(p.ES_ev, p.ev_ret, 1)[0] if len(p) >= 15 else np.nan)
A["beta_gecmis"] = bet; A["sapma"] = A.ev_ret - A.beta_gecmis * A.ES_ev
A.to_csv(f"{O.OUT}/r3_orneklem.csv")
desc = []
def reg(lab, y, x, g):
    b, t, r, n = O.ols_hac(g[y], g[x], 3); desc.append(dict(grup=lab, y=y, x=x, b=b, t=t, corr=r, n=n))
for lab, g in [("hepsi", A), ("yaz", A[A.yaz]), ("kis", A[~A.yaz])]:
    reg(lab, "ev_ret", "ES_ev", g)            # akşam ES'yi ne kadar fiyatlıyor
    reg(lab, "gap_tot", "ES_ev", g)           # ertesi açılışa kadar toplam fiyatlama (ES_ev kısmı)
    reg(lab, "gap_tot", "ES_gece", g)
    reg(lab, "r_open", "ES_ev", g)            # akşam girişinden sonra kalan (kalıntı)
    reg(lab, "r_open", "ES_gece", g)          # açıklayıcı: gece ABD → açılış
    reg(lab, "r_settle", "ES_ev", g)
    reg(lab, "r_open", "sapma", g)
    reg(lab, "r_settle", "sapma", g)
# bayat fiyat tehlikesi gösterimi: aynı regresyon rank≥3 ya da bayat günlerde
S = D[(~D.yarim) & D.aksam_var & ~(D["rank"].le(2) & D.taze) & D.ES_ev.notna() & D.r_open.notna()]
S = S.assign(sapma=S.ev_ret - (A.beta_gecmis.dropna().iloc[-1]) * S.ES_ev)
reg("BAYAT/uzak (gösterim)", "ev_ret", "ES_ev", S); reg("BAYAT/uzak (gösterim)", "r_open", "sapma", S)
reg("BAYAT/uzak (gösterim)", "r_open", "ES_ev", S)
pd.DataFrame(desc).to_csv(f"{O.OUT}/r3_regresyon.csv", index=False)
pd.DataFrame(izl).to_csv(f"{O.OUT}/r3_izleme_makas.csv", index=False)

# --- kurallar (sayılan testler) ---
A["z_es"] = A.ES_ev; A["z_sap"] = A.sapma   # c=0 kuralı yalnız işarete bakar
tests = []
for sub, msk in [("hepsi", np.ones(len(A), bool)), ("yaz", A.yaz.values), ("kis", ~A.yaz.values)]:
    for zc, e, lab in [("z_es", 1, "ES_ev yönünde (kullanıcı kuralı)"), ("z_sap", -1, "sapmaya karşı")]:
        for rc in ["r_open", "r_settle"]:
            g = A[msk]
            d = O.ozet(g[zc], g[rc], 0.0, e, 10.0, 3, g.index); b, t, r, n = O.ols_hac(g[rc], g[zc], 3)
            tests.append(dict(id=f"R3_{sub}_{zc}_{rc}", alt=sub, sinyal=lab, hedef=rc, egim_t=t, corr=r, **d))
T = pd.DataFrame(tests)
# dairesel kaydırma (havuz, 4 test) — tam gün katları
# Her alt örneklemde ayrı kaydırma (kış n≈18: k ∈ [3, n−3) → en küçük ulaşılabilir p ≈ 1/(n−5)). p_maxt = o alt örneklemin 4 testi içinde.
nls = []
for sub, msk in [("hepsi", np.ones(len(A), bool)), ("yaz", A.yaz.values), ("kis", ~A.yaz.values)]:
    g = A[msk]; ok = g[["z_es", "z_sap"]].notna().all(axis=1); g = g[ok]
    tl = [(f"R3_{sub}_{z}_{r}", z, r, 0.0, e) for z, e in [("z_es", 1), ("z_sap", -1)] for r in ["r_open", "r_settle"]]
    nls.append(O.kaydir_null(g[["z_es", "z_sap"]], g[["r_open", "r_settle"]], tl, minshift=10 if sub == "hepsi" else 3))
nl = pd.concat(nls)
T = T.merge(nl[["ad", "p_ham", "p_maxt"]], left_on="id", right_on="ad", how="left").drop(columns="ad")
# sağlamlık: en iyi 3 işlem çıkarılınca brüt ortalama
def ucsuz(row):
    g = A if row.alt == "hepsi" else A[A.yaz] if row.alt == "yaz" else A[~A.yaz]
    zc = "z_es" if "z_es" in row.id else "z_sap"; e = 1 if zc == "z_es" else -1
    gg, _ = O.kural(g[zc], g[row.hedef], 0.0, e); gg = np.sort(gg)[:-3]
    return 1e4 * gg.mean() if len(gg) else np.nan
T["brut_bps_eniyi3_haric"] = T.apply(ucsuz, axis=1)
T.to_csv(f"{O.OUT}/r3_kurallar.csv", index=False)
meta = dict(n_gun_analiz=len(A), n_gun_rank1=int((A["rank"] == 1).sum()), n_gun_rank2=int((A["rank"] == 2).sum()),
            n_yaz=int(A.yaz.sum()), n_kis=int((~A.yaz).sum()), bas=str(A.index.min().date()), bit=str(A.index.max().date()),
            beta_son=float(A.beta_gecmis.dropna().iloc[-1]), n_test=len(T) + len(desc))
json.dump(meta, open(f"{O.OUT}/r3_meta.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(cnt.to_string(index=False)); print(pd.DataFrame(izl).round(3).to_string(index=False))
print(pd.DataFrame(desc).round(3).to_string(index=False))
print(T[["id", "n", "brut_bps", "net10_bps", "brut_bps_eniyi3_haric", "t", "isabet", "taban_oran", "egim_t", "p_ham", "p_maxt"]].round(3).to_string(index=False)); print(meta)
