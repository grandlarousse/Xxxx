"""B3 · bütün testleri tek tabloda toplar, BH (keşif) uygular. Sırayla: b3_r3_aksam.py, b3_r2_saatlik.py, b3_r6_seansici.py, bu dosya.
p: dairesel kaydırma ham p (varsa), yoksa HAC t'den iki yönlü normal p. Bütün testler sayılır (açıklayıcı ölçümler hariç: akşam
fiyatının ES'yi izleme β'sı, ES_gece regresyonları; bunlar giriş anında bilinmeyen ya da öngörü olmayan ölçümlerdir)."""
import os, sys, numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import b3_ortak as O
r2 = pd.read_csv(f"{O.OUT}/r2_saatlik_kurallar.csv"); r3 = pd.read_csv(f"{O.OUT}/r3_kurallar.csv")
r3g = pd.read_csv(f"{O.OUT}/r3_regresyon.csv"); r6 = pd.read_csv(f"{O.OUT}/r6_kurallar.csv")
p2 = lambda t: 2 * norm.sf(np.abs(t))
rows = []
for _, r in r2.iterrows(): rows.append(dict(id=r.id, rota="R2-saatlik", tur="kural", n=r.n, t=r.t, net10_bps=r.net10_bps, p=r.p_ham, p_maxt=r.p_maxt))
for _, r in r3.iterrows(): rows.append(dict(id=r.id, rota="R3", tur="kural", n=r.n, t=r.t, net10_bps=r.net10_bps,
                                            p=r.p_ham if np.isfinite(r.p_ham) else p2(r.t), p_maxt=r.p_maxt))
g = r3g[r3g.y.isin(["r_open", "r_settle"]) & r3g.x.isin(["ES_ev", "sapma"]) & ~r3g.grup.str.startswith("BAYAT")]
# R3 eğim testleri: p dairesel kaydırmadan (stat='egim'), alt örneklem başına; n küçük olduğundan normal yaklaşım kullanılmaz.
A3 = pd.read_csv(f"{O.OUT}/r3_orneklem.csv", index_col=0, parse_dates=True)
preg = {}
for sub, m in [("hepsi", np.ones(len(A3), bool)), ("yaz", A3.yaz.values), ("kis", ~A3.yaz.values)]:
    for x in ["ES_ev", "sapma"]:
        gg = A3[m]; gg = gg[gg[x].notna()]
        tl = [(f"R3reg_{sub}_{y}~{x}", x, y, 0.0, 1) for y in ["r_open", "r_settle"]]
        nl = O.kaydir_null(gg[[x]], gg[["r_open", "r_settle"]], tl, minshift=10 if sub == "hepsi" else 3, stat="egim")
        preg.update(dict(zip(nl.ad, zip(nl.p_ham, nl.p_maxt))))
for _, r in g.iterrows():
    k = f"R3reg_{r.grup}_{r.y}~{r.x}"
    rows.append(dict(id=k, rota="R3", tur="eğim", n=r.n, t=r.t, net10_bps=np.nan, p=preg[k][0], p_maxt=preg[k][1], p_normal=p2(r.t)))
for _, r in r6.iterrows(): rows.append(dict(id=r.id, rota="R6" if r.grup == "ana_h1" else "R6-keşif", tur="kural", n=r.n, t=r.t,
                                            net10_bps=r.net10_bps, p=r.p_ham, p_maxt=r.p_maxt))
A = pd.DataFrame(rows); A["bh_q_B3"] = O.bh(A.p.values)
A.to_csv(f"{O.OUT}/b3_tum_testler_bh.csv", index=False)
print("test sayısı:", A.groupby("rota").size().to_dict(), "toplam", len(A))
print("BH q<0.10:", int((A.bh_q_B3 < 0.10).sum()), " ham p<0.05:", int((A.p < 0.05).sum()), " p_maxt<0.10:", int((A.p_maxt < 0.10).sum()))
print(A.sort_values("p").head(8).round(4).to_string(index=False))
