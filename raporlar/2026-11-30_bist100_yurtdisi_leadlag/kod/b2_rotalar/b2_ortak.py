"""B2 · Günlük rotalar: veri, sinyal ve işlem motoru (YONTEM_v2 §3–5, DONDURULDU).

Dizinleme kuralı: her sinyal KARAR GÜNÜ D ile dizinlenir (R1: açılış D; R2/R4: uzlaşma D).
Panel satırı D'deki X_on = kapanışı (BIST kapanışı D-1, kesim D] aralığına düşen yurt dışı getiri.
Bütün β ve σ yalnız D'den önceki gözlemlerle (s < D) hesaplanır.
"""
import os, sys
import numpy as np, pandas as pd

KOK = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag"
VERI = os.path.join(KOK, "veri")
OUT = os.path.join(KOK, "ek", "b2_res")
WIN, MINP = 250, 120
IS_END, OOS_START = pd.Timestamp("2021-12-31"), pd.Timestamp("2022-01-01")
OS_START = pd.Timestamp("2022-09-23")          # açılış seansı başlangıcı (vadeli)
TOKYO_LATE = pd.Timestamp("2024-11-05")        # Tokyo kapanışı 06:30 UTC'ye kaydı

# Yarım günler (arife + 28 Ekim), hafta içi olanlar. F_XU030 hacmi bu günlerde medyanın %20–37'si (kontrol: b2_calistir).
YARIM = pd.DatetimeIndex([
    "2018-06-14", "2019-06-03", "2021-05-12", "2023-04-20", "2024-04-09", "2026-03-19",          # Ramazan arifesi
    "2017-08-31", "2018-08-20", "2020-07-30", "2021-07-19", "2022-07-08", "2023-06-27",
    "2025-06-05", "2026-05-26",                                                                  # Kurban arifesi
] + [f"{y}-10-28" for y in range(2017, 2027)])   # 28 Ekim (hafta sonuna düşerse takvimde yok)
OLAY = [("2018-08-01", "2018-08-31"), ("2021-12-01", "2021-12-31"), ("2023-02-01", "2023-02-28"),
        ("2025-03-19", "2025-03-21")]   # + 2026 fon krizi: tarih yok; vekil = 2026'nın en büyük 5 |F getirisi| günü


def load():
    P = pd.read_parquet(os.path.join(VERI, "panel_gunluk.parquet"))
    F = pd.read_parquet(os.path.join(VERI, "f_xu030_on_vade.parquet")).set_index("date").sort_index()
    U = pd.read_parquet(os.path.join(VERI, "f_usdtry_on_vade.parquet")).set_index("date").sort_index()
    V = pd.read_parquet(os.path.join(VERI, "viop_endeks_ve_usdtry.parquet"))
    return P, F, U, V


def yarim_gunler(F):
    y = YARIM[YARIM.isin(F.index)]
    return pd.DatetimeIndex(sorted(set(y)))


def roll_beta_resid(y, X, win=WIN, minp=MINP):
    """resid_D = y_D - X_D·b_D ; b_D = OLS(y_s ~ 1 + X_s), s < D, son `win` geçerli gözlem. (Kalıntıda sabit yok, şartname.)"""
    y = np.asarray(y, float); X = np.asarray(X, float).reshape(len(y), -1)
    ok = np.isfinite(y) & np.isfinite(X).all(1)
    idx = np.where(ok)[0]
    res = np.full(len(y), np.nan); B = np.full((len(y), X.shape[1]), np.nan)
    for i in range(len(y)):
        past = idx[idx < i][-win:]
        if len(past) < minp or not ok[i]:
            continue
        A = np.column_stack([np.ones(len(past)), X[past]])
        b = np.linalg.lstsq(A, y[past], rcond=None)[0][1:]
        B[i] = b; res[i] = y[i] - X[i] @ b
    return res, B


def zscore(s, win=WIN, minp=MINP):
    """z_D = s_D / std(s_{D-250..D-1}); o günün değeri σ'ya girmez."""
    s = pd.Series(s)
    v = s.dropna()                                     # pencere = son 250 GEÇERLİ gözlem
    sdv = v.rolling(win, min_periods=minp).std().shift(1)
    sd = sdv.reindex(s.index)
    return s / sd


def usdtry_carry(U, V):
    """Günlük taşıma (log/takvim günü) = ln(F_sonraki/F_ön)/(vade farkı gün), aynı gün iki vade. 10g medyan."""
    v = V[V.root == "USDTRY"][["date", "code", "expiry", "settle", "qty"]].copy()
    out = {}
    for d, grp in v.groupby("date"):
        if d not in U.index: continue
        fc = U.at[d, "code"]; fe = U.at[d, "expiry"]
        g2 = grp[(grp.expiry > fe) & (grp.settle > 0)].sort_values("expiry")
        f1 = grp[grp.code == fc]
        if len(g2) == 0 or len(f1) == 0: continue
        n = g2.iloc[0]; dd = (n.expiry - fe).days
        if dd <= 0: continue
        out[d] = np.log(n.settle / f1.settle.iloc[0]) / dd
    c = pd.Series(out).sort_index()
    return c.rolling(10, min_periods=3).median()


def usdtry_level(U, carry):
    """Taşıma düzeltmeli spot-eşdeğer log seviye: Σ(settle_ret + carry_{önceki gün}·takvim günü)."""
    u = U.copy()
    ok = u.traded & ~u.bad & u.settle_ret.notna()
    days = u.index.to_series().diff().dt.days
    car = carry.reindex(u.index).ffill().shift(1)
    step = (u.settle_ret + car * days).where(ok, 0.0)
    return step.cumsum()


def xu030_carry(F, P):
    """Spot TL taşıma (r - q, log/takvim günü) = ln(F_uzlaşma / XU030 kapanış)/(vadeye gün); 20g medyan, bir gün gecikmeli."""
    x = P["XU030_C"].reindex(F.index)
    dte = (F.expiry - F.index.to_series()).dt.days
    k = np.log(F.settle_lvl / x) / dte.clip(lower=1)
    k = k.where(dte >= 5)
    return k.rolling(20, min_periods=5).median().shift(1)


def build_signals(P, F, U, V, dusd_kaynak="F_USDTRY"):
    """Panel takviminde (index = karar günü D) bütün sinyaller."""
    S = pd.DataFrame(index=P.index)
    xu = P["XU100_cc"].where(~P["XU100_islem_yok"].astype(bool))
    xl = xu.shift(1)                                   # XU100_cc_{D-1}
    def on(sym):
        return P[f"{sym}_on"].where(P[f"{sym}_n_on"] > 0)
    for nm, sym in [("ES_res", "ES=F"), ("EEM_res", "EEM"), ("EU_res", "^STOXX50E")]:
        S[nm], _ = roll_beta_resid(on(sym).values, xl.values)
    if dusd_kaynak == "F_USDTRY":
        lvl = usdtry_level(U, usdtry_carry(U, V))
        d = lvl.reindex(P.index).diff()                # 15:10 D-1 -> 15:10 D (panel takvimi)
        d[d.index < U.index[0] + pd.Timedelta(days=1)] = np.nan
        dusd_l = d.shift(1)                            # ΔUSDTRY_{D-1}
    else:                                              # TRY=X: ldate D 00:00 UTC; doğru kaydırma = panel satırı D
        dusd_l = on("TRY=X")
    S["dUSD_l"] = dusd_l
    S["TUR_res"], _ = roll_beta_resid(on("TUR").values, np.column_stack([xl.values, dusd_l.values]))
    # ASIA_on (vadeli τ): Tayvan, Sidney her zaman; Tokyo 2024-11-05 öncesi; Seul (06:30 UTC) hiçbir zaman.
    a = pd.concat([on("^TWII"), on("^AXJO"), on("^N225").where(P.index < TOKYO_LATE)], axis=1)
    S["ASIA_on"] = a.mean(axis=1, skipna=True).where(a.notna().any(axis=1))
    a2 = pd.concat([on("^TWII"), on("^AXJO"), on("^N225"), on("^KS11")], axis=1)   # spot τ (06:40 UTC)
    S["ASIA_on_spot"] = a2.mean(axis=1).where(a2.notna().any(axis=1))
    dd = pd.concat([P[f"{s}_day"].where(P[f"{s}_n_day"] > 0) for s in ["^HSI", "000001.SS", "^NSEI"]], axis=1)
    S["ASIA_day"] = dd.mean(axis=1).where(dd.notna().any(axis=1))
    S["ES3"] = S["ES_res"].rolling(3, min_periods=3).sum()
    S["TUR3"] = S["TUR_res"].rolling(3, min_periods=3).sum()
    for k in ["NQ=F", "RTY=F", "^VIX", "DX-Y.NYB", "EWZ", "EZA", "EPOL", "GREK"]:
        S[k + "_res"], _ = roll_beta_resid(on(k).values, xl.values)
    bz = on("BZ=F"); sd = bz.rolling(250, min_periods=60).std().shift(1)
    bz = bz.where(bz.abs() <= 4 * sd)                  # (iv) kaba roll dışlama
    S["BZ=F_res"], _ = roll_beta_resid(bz.values, xl.values)
    S["GSPC_on"] = on("^GSPC")
    return S


def gap_signals(F, S):
    """R1 karşı-kural, F takviminde: gap_F(D), dev(D) = gap − β̂·ES_res(D) (β̂ s<D)."""
    G = pd.DataFrame(index=F.index)
    ok = F.traded & ~F.bad & (F.open_src != "yok")
    G["gap"] = F.gap_open.where(ok)
    es = S["ES_res"].reindex(F.index)
    G["dev"], _ = roll_beta_resid(G["gap"].values, es.values)
    return G


def targets(F, half):
    """F takviminde hedefler (karar günü i). Aynı kontrat içinde; roll içeren çok günlü işlem atlanır."""
    T = pd.DataFrame(index=F.index)
    good = F.traded & ~F.bad & ~F.index.isin(half)
    code = F.code
    T["id"] = F["id"].where(good & (F.open_src != "yok"))                           # açılış D → uzlaşma D
    T["id_close"] = np.log(F.close / F.open).where(good & (F.open_src != "yok"))      # dolum: uzlaşma yerine kapanış
    g1 = good.shift(-1, fill_value=False) & good
    T["s2o"] = F.gap_open.shift(-1).where(g1 & (F.open_src.shift(-1) != "yok"))     # uzlaşma D → açılış D+1
    T["s2s1"] = F.settle_ret.shift(-1).where(g1)                                    # uzlaşma D → uzlaşma D+1
    same1 = code.shift(-1) == code
    T["c2c1"] = np.log(F.close.shift(-1) / F.close).where(g1 & same1)
    T["c2o"] = np.log(F.open.shift(-1) / F.close).where(g1 & same1 & (F.open_src.shift(-1) != "yok"))
    g3 = good & good.shift(-1, fill_value=False) & good.shift(-2, fill_value=False) & good.shift(-3, fill_value=False)
    same3 = (code.shift(-1) == code.shift(-3)) & (code.shift(-2) == code.shift(-3))  # D+1..D+3 aynı kontrat (roll yok)
    T["s2s3"] = (F.settle_ret.shift(-1) + F.settle_ret.shift(-2) + F.settle_ret.shift(-3)).where(g3 & same3)
    same3c = same3 & (code == code.shift(-3))
    T["c2c3"] = np.log(F.close.shift(-3) / F.close).where(g3 & same3c)
    return T


def spot_targets(P, kspot):
    """Spot XU100 (bilgi): gece tutuşlarından TL taşıması (r−q)×takvim günü düşülür."""
    T = pd.DataFrame(index=P.index)
    bad = P.XU100_islem_yok.astype(bool) | P.XU100_bayat_acilis.astype(bool)
    k = kspot.reindex(P.index).ffill()
    days = (P.index.to_series().shift(-1) - P.index.to_series()).dt.days
    days3 = (P.index.to_series().shift(-3) - P.index.to_series()).dt.days
    T["id"] = P.XU100_id.where(~bad)
    T["s2o"] = (P.XU100_gap.shift(-1) - k * days).where(~bad.shift(-1, fill_value=True))
    T["s2s1"] = (P.XU100_cc.shift(-1) - k * days).where(~P.XU100_islem_yok.astype(bool).shift(-1, fill_value=True))
    T["s2s3"] = (P.XU100_cc.shift(-1) + P.XU100_cc.shift(-2) + P.XU100_cc.shift(-3) - k * days3)
    for c in ["s2o", "s2s1", "s2s3"]:
        T[c + "_ham"] = {"s2o": P.XU100_gap.shift(-1), "s2s1": P.XU100_cc.shift(-1),
                         "s2s3": P.XU100_cc.shift(-1) + P.XU100_cc.shift(-2) + P.XU100_cc.shift(-3)}[c]
    return T


def nw_t(x, L):
    x = np.asarray(x, float); n = len(x)
    if n < 10: return np.nan
    m = x.mean(); e = x - m
    s = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        s += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return m / np.sqrt(s / n) if s > 0 else np.nan


def trades(z, r, c, e, h):
    """pos = e·sign(z)·1{|z|>c}; örtüşmeyen işlemler (h>1: açgözlü). Dönüş: (indeks, pos, getiri) dizileri."""
    z = np.asarray(z, float); r = np.asarray(r, float)
    act = np.isfinite(z) & np.isfinite(r) & (np.abs(z) > c)
    idx = np.where(act)[0]
    if h > 1 and len(idx):
        keep = []; nxt = -1
        for i in idx:
            if i >= nxt:
                keep.append(i); nxt = i + h
        idx = np.array(keep, int)
    pos = e * np.sign(z[idx])
    return idx, pos, pos * r[idx]
