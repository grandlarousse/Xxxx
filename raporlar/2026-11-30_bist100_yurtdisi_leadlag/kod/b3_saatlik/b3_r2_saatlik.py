"""B3 · R2-saatlik ("kapanışta al"), bilgi amaçlı. Karar: BIST kapanışı t (15:10 UTC; F_XU030 uzlaşması 15:00–15:10).
Sinyal (kapanışta bilinen): r_X = ln X(15:00 t)/X(15:00 t−1) [panel_saatlik X@1500 − X@p1500; panel değerleri log fiyat], X ∈ ES, NQ, STOXX50E, DAX, TUR, EEM.
  Artık: s = r_X − β̂·r_B, β̂ = r_X'in r_B'ye geçmiş 250 gün (en az 60) regresyonu (t−1'e kadar). z = s / geçmiş σ.
  r_B (BIST'in aynı penceredeki hareketi) üç sürümle (C1 Z4 / YONTEM (iii)):
   V0 'kapanış': XU100 günlük kapanıştan kapanışa (15:10→15:10; yurt dışı 15:00 → 10 dk fark). Ana sürüm.
   V1 'yaş eşleşmiş': XU100 Yahoo saatlik anlık (kışın 14:30, yaş 30 dk); yurt dışı anlık da aynı ana (15:00−yaş) çekilir.
   V2 'gün atılan': saatlik XU100 anlık, iki uçta da yaş = 0 olmayan günler atılır.
Hedefler: F_XU030 ön vade uzlaşma(t)→açılış(t+1) 's2o', uzlaşma(t)→uzlaşma(t+1) 's2s1' (aynı kontrat; B2 tanımları);
  spot XU100 kapanış(t)→açılış(t+1), →kapanış(t+1), TL taşıması düşülmüş (B2 spot_targets).
Kural: pos = sign(z)·1{|z|>0,5}, takip yönü (e=+1). Maliyet 10 bps gidiş-dönüş. Yarım günler, işlem yok/bayat açılış dışlanır.
Örneklem: vadeli sinyaller (ES, NQ) 2024-07+, nakit 2024-01+ (Yahoo saatlik başlangıcı). Testler ikiye bölünür.
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri"); import ortak
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/b2_rotalar"); import b2_ortak as B2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import b3_ortak as O

P, F, U, V = B2.load(); HALF = B2.yarim_gunler(F)
S = ortak.load_panel("saatlik"); S.index = pd.DatetimeIndex(S.index)
TF = B2.targets(F, HALF); TS = B2.spot_targets(P, B2.xu030_carry(F, P))
DRV = {"ES": "ES=F", "NQ": "NQ=F", "STOXX": "^STOXX50E", "DAX": "^GDAXI", "TUR": "TUR", "EEM": "EEM"}
idx = S.index[~S.index.isin(B2.YARIM)]
S = S.loc[idx]
ya0, ya1 = S["XU100.IS@1500_yas_dk"], S["XU100.IS@p1500_yas_dk"]
okyas = (ya0 <= 30) & (ya1 <= 30)
rB = {"V0": P.XU100_cc.reindex(idx).where(~P.XU100_islem_yok.reindex(idx).astype(bool)),
      "V1": (S["XU100.IS@1500"] - S["XU100.IS@p1500"]).where(okyas),
      "V2": (S["XU100.IS@1500"] - S["XU100.IS@p1500"]).where((ya0 == 0) & (ya1 == 0))}
# önceki BIST günü (p uçları için)
prev = pd.Series(S.index, index=S.index).shift(1)
sig, yasfark = {}, {}
for k, sym in DRV.items():
    rx = S[f"{sym}@1500"] - S[f"{sym}@p1500"]   # panel anlık görüntüleri LOG fiyattır
    ser = ortak.bar_series(sym, "h1")
    t1 = pd.DatetimeIndex(S.index + pd.Timedelta(hours=15) - pd.to_timedelta(ya0.fillna(0).values, unit="m")).tz_localize("UTC")
    t0 = pd.DatetimeIndex(pd.DatetimeIndex(prev.values) + pd.Timedelta(hours=15) - pd.to_timedelta(ya1.fillna(0).values, unit="m")).tz_localize("UTC")
    s1 = ortak.snap(sym, t1, series=ser, max_age="20h"); s0 = ortak.snap(sym, t0, series=ser, max_age="20h")
    rx1 = pd.Series(np.log(s1.px.values / s0.px.values), index=S.index)
    yasfark[k] = dict(V1_yurtdisi_yas_dk_medyan_kis=float(np.nanmedian(s1.age_min.values[ya0.values == 30])),
                      V0_yurtdisi_yas_dk_medyan=float(np.nanmedian(S[f"{sym}@1500_yas_dk"])) if f"{sym}@1500_yas_dk" in S else None)
    start = pd.Timestamp("2024-07-01") if sym.endswith("=F") else pd.Timestamp("2024-01-01")
    for v in ["V0", "V1", "V2"]:
        x = (rx1 if v == "V1" else rx).where(S.index >= start)
        b = rB[v]
        res = pd.Series(np.nan, index=S.index)
        xv, bv = x.values, b.values
        for i in range(len(S)):
            lo = max(0, i - 250); m = np.isfinite(xv[lo:i]) & np.isfinite(bv[lo:i])
            if m.sum() >= 60 and np.isfinite(xv[i]) and np.isfinite(bv[i]):
                bb = np.polyfit(bv[lo:i][m], xv[lo:i][m], 1)[0]; res.iloc[i] = xv[i] - bb * bv[i]
        sig[(k, v, "art")] = res
        if v == "V0": sig[(k, v, "ham")] = x
Z = pd.DataFrame({f"{k}_{v}_{t}": O.zpast(s) for (k, v, t), s in sig.items()})
R = pd.DataFrame({"F_s2o": TF.s2o.reindex(idx), "F_s2s1": TF.s2s1.reindex(idx),
                  "X_s2o": TS.s2o.reindex(idx), "X_s2s1": TS.s2s1.reindex(idx)})
rows = []; grids = {}
for col in Z.columns:
    k, v, t = col.split("_")
    for rc in R.columns:
        d = O.ozet(Z[col], R[rc], 0.5, 1, 10.0, 3, Z.index); b, tt, r, n = O.ols_hac(R[rc], Z[col], 3)
        g = f"{v}_{t}"; tid = f"R2h_{col}_{rc}"
        rows.append(dict(id=tid, surucu=k, surum=v, sinyal=t, hedef=rc, grid=g, egim_t=tt, corr=r, n_egim=n, **d))
        grids.setdefault(g, []).append((tid, col, rc, 0.5, 1))
T = pd.DataFrame(rows)
nl = pd.concat([O.kaydir_null(Z, R, tl) for g, tl in grids.items()])
T = T.merge(nl[["ad", "p_ham", "p_maxt"]], left_on="id", right_on="ad").drop(columns="ad")
T["bh_q_R2"] = O.bh(T.p_ham.values)
T.to_csv(f"{O.OUT}/r2_saatlik_kurallar.csv", index=False)
# çapraz kontrol: Yahoo saatlik pencere vs günlük kapanış (XU100 ve XU030), yaşa göre
cc = []
for nm, a, bcol in [("XU100", "XU100.IS", "XU100_cc"), ("XU030", "XU030.IS", "XU030_cc")]:
    h = S[f"{a}@1500"] - S[f"{a}@p1500"]; dcc = P[bcol].reindex(idx)
    for lab, m in [("yas0", (ya0 == 0) & (ya1 == 0)), ("yas30", (ya0 == 30) & (ya1 == 30))]:
        j = pd.concat([h[m], dcc[m]], axis=1).dropna(); dd = j.iloc[:, 0] - j.iloc[:, 1]
        cc.append(dict(seri=nm, gunler=lab, n=len(dd), corr=float(np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1]),
                       fark_mutlak_medyan_bps=float(1e4 * dd.abs().median())))
pd.DataFrame(cc).to_csv(f"{O.OUT}/r2_capraz_kontrol.csv", index=False)
json.dump(dict(n_test=len(T), yas=yasfark, n_gun=len(idx), n_yas30=int((ya0 == 30).sum())), open(f"{O.OUT}/r2_meta.json", "w"), indent=1)
pd.set_option("display.width", 250)
print(pd.DataFrame(cc).round(3).to_string(index=False)); print(yasfark)
cols = ["id", "n", "brut_bps", "net10_bps", "t", "t_y1", "t_y2", "isabet", "taban_oran", "egim_t", "corr", "p_ham", "p_maxt", "bh_q_R2", "netSR_yillik"]
print(T.sort_values("p_ham")[cols].head(20).round(3).to_string(index=False))
print(T[T.grid == "V0_art"][cols].round(3).to_string(index=False))
