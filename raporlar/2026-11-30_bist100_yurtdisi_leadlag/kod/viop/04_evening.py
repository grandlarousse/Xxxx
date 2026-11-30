"""Akşam seansı (VİOP 19:00-23:00 TSİ = 16:00-20:00 UTC) bülten fiyatlarına giriyor mu? Yahoo saatlik XU030.IS ve ES=F (730 gün).
T = bülten tarihi. Testler (F_XU030 ön vade, 03_build çıktısı):
 (a) xs_hi_T = ln F_high_T - ln max(spot saatlik high, T gündüz) - basis_T ;  basis_T = ln(settle_T / spot kapanış_T).
     Akşam fiyatı T bültenine giriyorsa xs_hi ES akşam yükselişiyle (T-1 akşamı ya da T akşamı) pozitif ilişkili olmalı.
 (b) ln(ACILIS FIYATI / ACILIS SEANSI FIYATI) farklı olduğu günler: ES T-1 akşam getirisiyle ilişki.
 (c) gap_open (os_price/prev_settle) ve open/prev_settle'ın ES T-1 15:15->16:00, 16->20, 20->06:30 UTC getirilerine regresyonu.
Çıktı: ekrana tablolar + veri/../ek yok (sadece not)."""
import sys, os, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from yahoo_load import load
S = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/yahoo"
V = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri"
X = pd.read_parquet(f"{V}/f_xu030_on_vade.parquet").set_index("date")
sp = load(f"{S}/XU030.IS_60m.json", daily=False).dropna(subset=["c"])
es = load(f"{S}/ES=F_60m.json", daily=False).dropna(subset=["c"])
print("spot saatlik bar başlangıçları (UTC saat):", sorted(sp.index.hour.unique()), sp.index.min(), sp.index.max())
sp["d"] = sp.index.normalize()  # gündüz seansı UTC günü = yerel gün
day = sp.groupby("d").agg(sh=("h", "max"), sl=("l", "min"), sc=("c", "last"))
esc = pd.Series(es["c"].values, index=es.index + pd.Timedelta(hours=1))  # bar sonu
def at(ts):
    p = esc.index.searchsorted(ts, side="right") - 1
    return esc.values[p] if p >= 0 else np.nan
def path(a, b, col):
    w = es[(es.index >= a) & (es.index < b)][col]
    return w.max() if col == "h" else w.min()
cal = X.index[X.index >= sp.index.min().normalize()]
rows = []
for i in range(1, len(cal)):
    T0, T = cal[i - 1], cal[i]
    U = lambda d, h, m=0: d + pd.Timedelta(hours=h, minutes=m)
    e1515, e16, e20, e0630 = at(U(T0, 15, 15)), at(U(T0, 16)), at(U(T0, 20)), at(U(T, 6, 30))
    f16, f20 = at(U(T, 16)), at(U(T, 20))
    rows.append(dict(date=T, es_pre=np.log(e16 / e1515), es_ev=np.log(e20 / e16), es_night=np.log(e0630 / e20),
                     ev_up=np.log(path(U(T0, 16), U(T0, 20), "h") / e16), ev_dn=np.log(path(U(T0, 16), U(T0, 20), "l") / e16),
                     evT_up=np.log(path(U(T, 16), U(T, 20), "h") / at(U(T, 15, 15))), evT_dn=np.log(path(U(T, 16), U(T, 20), "l") / at(U(T, 15, 15))),
                     es_evT=np.log(f20 / f16)))
E = pd.DataFrame(rows).set_index("date")
G = X.join(E, how="inner").join(day, how="inner")
G["basis"] = np.log(G["settle"] / G["sc"])
G["xs_hi"] = np.log(G["high"]) - np.log(G["sh"]) - G["basis"]
G["xs_lo"] = np.log(G["low"]) - np.log(G["sl"]) - G["basis"]
G["o_vs_os"] = np.log(G["open"] / G["os_price"])
G["gap_os"] = np.log(G["os_price"] / G["prev_settle"]); G["gap_op"] = np.log(G["open"] / G["prev_settle"])
G = G.replace([np.inf, -np.inf], np.nan)
print("n gün:", len(G), G.index.min().date(), G.index.max().date())
print("open != os_price gün oranı: %.3f" % (G["o_vs_os"].abs() > 1e-9).mean(), " |ln fark| medyan bps (farklı olanlarda): %.1f" % (1e4 * G.loc[G["o_vs_os"].abs() > 1e-9, "o_vs_os"].abs().median()))
def reg(y, xs):
    d = G[[y] + xs].dropna(); m = sm.OLS(d[y], sm.add_constant(d[xs])).fit(cov_type="HC1")
    return " ".join(f"{x}: b={m.params[x]:.3f} t={m.tvalues[x]:.1f}" for x in xs) + f" | R2={m.rsquared:.3f} n={len(d)}"
print("(a) xs_hi ~ T-1 akşam yolu (ev_up) + T akşam yolu (evT_up):", reg("xs_hi", ["ev_up", "evT_up"]))
print("(a) xs_lo ~ ev_dn + evT_dn:", reg("xs_lo", ["ev_dn", "evT_dn"]))
print("    xs_hi medyan bps %.1f, xs_lo medyan bps %.1f; F_high > spot_high*e^basis +50bps gün oranı %.3f" % (1e4 * G["xs_hi"].median(), 1e4 * G["xs_lo"].median(), (G["xs_hi"] > 0.005).mean()))
print("(c) gap_os (açılış seansı/önceki uzlaşma) ~ ES T-1 15:15-16, 16-20, 20-06:30:", reg("gap_os", ["es_pre", "es_ev", "es_night"]))
print("(c) gap_op (ACILIS FIYATI/önceki uzlaşma)  ~ aynı:", reg("gap_op", ["es_pre", "es_ev", "es_night"]))
print("(c) close_settle (kapanış/uzlaşma, T) ~ ES T akşamı 16-20:", reg("close_settle", ["es_evT"]))
print("    |close/settle| medyan bps %.1f" % (1e4 * G["close_settle"].abs().median()))
