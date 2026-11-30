"""Birim testi (şartname 0-(v), Z9): geleceği değiştirmek geçmiş sinyali ve z'yi değiştirmez.
Test 1: D0'dan SONRAKİ bütün girdiler rastgele bozulur -> D <= D0 sinyalleri (ham ve z) birebir aynı kalmalı.
Test 2: R1 için D0 gününün kendisinde açılıştan sonra öğrenilen girdiler (XU100_cc[D0], F/U uzlaşma D0) bozulur
        -> açılış-zamanlı sinyaller (ES_res, TUR_res, EEM_res, EU_res, ASIA_on, gap/dev) D0'da aynı kalmalı.
Çalıştır: python3 -I b2_test_sizma.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import b2_ortak as O


def all_sig(P, F, U, V):
    S = O.build_signals(P, F, U, V)
    G = O.gap_signals(F, S)
    Z = pd.concat({c: O.zscore(S[c]) for c in ["ES_res", "TUR_res", "EEM_res", "EU_res", "ASIA_on", "ASIA_day", "ES3", "TUR3"]}, axis=1)
    ZG = pd.concat({c: O.zscore(G[c]) for c in ["gap", "dev"]}, axis=1)
    return S, G, Z, ZG


def same(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    return bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def main():
    rng = np.random.default_rng(7)
    P, F, U, V = O.load()
    D0 = pd.Timestamp("2021-06-15")
    S, G, Z, ZG = all_sig(P, F, U, V)
    # Test 1
    P2, F2, U2, V2 = P.copy(), F.copy(), U.copy(), V.copy()
    num = P2.select_dtypes("float").columns
    m = P2.index > D0
    P2.loc[m, num] = P2.loc[m, num] * rng.normal(1, 0.5, (m.sum(), len(num)))
    for X in (F2, U2):
        mm = X.index > D0
        for c in ["settle_ret", "gap_open", "id", "settle"]:
            X.loc[mm, c] = X.loc[mm, c] * rng.normal(1, 0.5, mm.sum())
    mv = V2.date > D0; V2.loc[mv, "settle"] = V2.loc[mv, "settle"] * rng.normal(1, 0.05, mv.sum())
    S2, G2, Z2, ZG2 = all_sig(P2, F2, U2, V2)
    k = S.index <= D0; kg = G.index <= D0
    r1 = {c: same(S.loc[k, c], S2.loc[k, c]) for c in ["ES_res", "TUR_res", "EEM_res", "EU_res", "ASIA_on", "ASIA_day", "ES3", "TUR3"]}
    r1.update({"z_" + c: same(Z.loc[k, c], Z2.loc[k, c]) for c in Z.columns})
    r1.update({"gap_" + c: same(G.loc[kg, c], G2.loc[kg, c]) for c in G.columns})
    r1.update({"zgap_" + c: same(ZG.loc[kg, c], ZG2.loc[kg, c]) for c in ZG.columns})
    changed_after = not same(S.loc[~k, "ES_res"].values[:50], S2.loc[~k, "ES_res"].values[:50])
    # Test 2
    P3, F3, U3 = P.copy(), F.copy(), U.copy()
    P3.loc[D0, "XU100_cc"] *= 5; P3.loc[D0, "XU100_id"] *= 5
    F3.loc[D0, "settle_ret"] += 0.05; F3.loc[D0, "id"] += 0.05; U3.loc[D0, "settle_ret"] += 0.05
    S3, G3, Z3, ZG3 = all_sig(P3, F3, U3, V)
    r2 = {c: same(S.loc[D0, c], S3.loc[D0, c]) for c in ["ES_res", "TUR_res", "EEM_res", "EU_res", "ASIA_on"]}
    r2.update({"z_" + c: same(Z.loc[D0, c], Z3.loc[D0, c]) for c in ["ES_res", "TUR_res", "EEM_res", "EU_res", "ASIA_on"]})
    r2.update({c: same(G.loc[D0, c], G3.loc[D0, c]) for c in ["gap", "dev"]})
    ok = all(r1.values()) and all(r2.values()) and changed_after
    out = pd.Series({**{"T1_" + a: b for a, b in r1.items()}, **{"T2_" + a: b for a, b in r2.items()},
                     "kontrol_gelecek_degisti": changed_after, "SONUC_GECTI": ok})
    out.to_csv(os.path.join(O.OUT, "b2_birim_testi_sizma.csv"), header=["deger"])
    print(out.to_string()); assert ok, "SIZMA TESTİ BAŞARISIZ"


if __name__ == "__main__":
    main()
