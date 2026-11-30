"""G4 ikincil/duyarlılık: sıçrama hariç, olay günleri hariç, NQ/YM/RTY, DXY-orto. altın, 'yalnız saat dilimi' kuralı,
kural × enstrüman uygulanabilirlik tablosu. Seçim için kullanılmaz. python3 -I ikincil.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from kurallar import RULES, run_family, daily_ret, RT, SWAP
from g4_ortak import Panel, nw_t, nw_ols, olay_bar_maskesi, RES, IS0, IS1, OOS1

cols = ["kural", "n_IS", "brut_dm_bps_IS", "t_IS", "n_OOS", "brut_dm_bps_OOS", "t_OOS", "net_fut_OOS"]
out = []
P = Panel()
F0 = pd.read_csv(f"{RES}/g4_kurallar.csv")[cols].assign(surum="birincil (sıçrama dahil)")
out.append(F0)
# sıçrama hariç
Ps = Panel(sicrama_haric=True)
out.append(run_family(Ps, RULES, full=False)[cols].assign(surum="sıçrama barları hariç"))
# olay günleri hariç (CPI/NFP 08-11 ET, FOMC 14-16 ET; sinyal ya da hedef penceresi değiyorsa)
ev = olay_bar_maskesi(P.T)
out.append(run_family(P, RULES, full=False, evmask=ev)[cols].assign(surum="olay pencereleri hariç"))
# NQ/YM/RTY
for alt in ["NQ=F", "YM=F", "RTY=F"]:
    R2 = [{**r, "sig": alt if r["sig"] == "ES=F" else r["sig"], "tgt": alt if r["tgt"] == "ES=F" else r["tgt"],
           "kod": r["kod"].replace("ES", alt[:-2])} for r in RULES]
    out.append(run_family(P, R2, full=False)[cols].assign(surum=f"ikincil: {alt[:-2]}"))
# DXY'ye ortogonalleştirilmiş altın (beta IS, 1 saatlik)
i = np.arange(P.n); g = P.ret("GC=F", i - 1, i); d = P.ret("DX-Y.NYB", i - 1, i)
isx = (P.T.tz_localize(None) >= IS0) & (P.T.tz_localize(None) < IS1)
ok = isx & ~np.isnan(g) & ~np.isnan(d)
beta = np.polyfit(d[ok], g[ok], 1)[0]
R3 = [{**r, "sig": "GCo" if r["sig"] == "GC=F" else r["sig"], "tgt": "GCo" if r["tgt"] == "GC=F" else r["tgt"],
       "kod": r["kod"].replace("GC", "GCo")} for r in RULES]
out.append(run_family(P, R3, full=False, beta=beta)[cols].assign(surum=f"ikincil: GC DXY-orto (beta={beta:.2f})"))
S = pd.concat(out); S.to_csv(f"{RES}/g4_ikincil.csv", index=False)
pd.set_option("display.width", 250)
print(S.pivot_table(index="kural", columns="surum", values=["t_IS"], aggfunc="first").round(2).to_string()[:6000])
print(S[S.surum.str.startswith(("sıçrama", "olay"))].round(2).to_string())

# ---- 'yalnız saat dilimi' kıyası: Asya uzun (18:00–03:00 ET barları), diğer saatler düz ----
r = P.ret("GC=F", i - 1, i); e = P.ret("ES=F", i - 1, i)
hb = P.hET  # bar bitiş saati
ses = np.where((hb >= 19) | (hb <= 3), "Asya 18-03ET", np.where(hb <= 8, "Londra 03-08ET", "ABD 08-17ET"))
rows = []
for smp, (a, b) in {"IS": (IS0, IS1), "OOS": (IS1, OOS1)}.items():
    m = (P.T.tz_localize(None) >= a) & (P.T.tz_localize(None) < b)
    for sym, x in (("GC", r), ("ES", e)):
        for s in ("Asya 18-03ET", "Londra 03-08ET", "ABD 08-17ET"):
            k = m & (ses == s) & ~np.isnan(x)
            dl = pd.Series(x[k] * 1e4).groupby(P.day[k]).sum()
            rows.append(dict(orneklem=smp, seri=sym, seans=s, saat_n=int(k.sum()), gun_n=len(dl), ort_bps_saat=x[k].mean() * 1e4,
                             gun_toplam_bps=dl.mean(), t=nw_t(dl.values, 5)[0],
                             net_gun_bps_2rt=dl.mean() - RT["fut"] if sym == "GC" and s.startswith("Asya") else np.nan))
K = pd.DataFrame(rows); K.to_csv(f"{RES}/g4_saat_dilimi_kurali.csv", index=False); print(K.round(2).to_string())

# ---- kural × enstrüman uygulanabilirlik ----
U = []
for rr in RULES:
    k = rr["kind"]; tg = "GC" if rr["tgt"] == "GC=F" else "ES"
    viop = "—" if tg == "ES" else ("hayır (şartname: ABD kapanışı/Asya gecesi dışı)" if k in ("H3", "H4", "H5c") else
                                     "kısmen (yalnız VİOP seans saatlerindeki sinyaller; 15 bps)")
    U.append(dict(kural=rr["kod"], hedef=tg, GC_MGC_vadeli="evet (1–2 bps)" if tg == "GC" else "—",
                  ES_MES_vadeli="evet (1–2 bps, doğrulanmadı)" if tg == "ES" else "—",
                  CFD=("evet (2 bps + gecelik swap 1,5–2 bps)" if k in ("H4", "H5c", "H2") else "evet (2 bps)") if tg == "GC" else "evet (endeks CFD, doğrulanmadı)",
                  VIOP_ons_altin=viop, ETF="hayır (GLD/SPY gece işlem görmez)" if k in ("H1", "H2", "H4", "H5a", "H5b", "H5c") else "hayır (09:30 öncesi sinyal; ETF açılışta girer, hedef penceresi kayar)"))
pd.DataFrame(U).to_csv(f"{RES}/g4_uygulanabilirlik.csv", index=False)
