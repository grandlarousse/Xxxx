"""Yahoo günlük kapanışı hangi anlık görüntüye denk geliyor? (altın kolu)
Her sembol, her aday an için: günlük c ile o anda bilinen saatlik/5dk fiyat arasındaki
|log fark| medyanı, <=2 bps eşleşme oranı, günlük getiri korelasyonu. Ayrıca tarih kaydırma (D-1, D+1).
Çıktı: veri/altin/zaman_tablosu_altin.csv ve zaman_detay_altin.csv
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from ortak_altin import load_raw, known_at, ET, OUT

SYMS = ["GC=F", "SI=F", "ES=F", "NQ=F", "YM=F", "RTY=F", "^GSPC", "^NDX", "^VIX", "DX-Y.NYB", "^TNX", "GLD"]
M5 = ["GC=F", "ES=F", "NQ=F", "DX-Y.NYB"]
UTC_H = list(range(13, 24))
ET_T = [(13, 30), (14, 0), (14, 30), (15, 0), (16, 0), (16, 15), (17, 0)]


def stats(dc, snap):
    j = pd.concat([dc.rename("d"), snap.rename("s")], axis=1).dropna()
    if len(j) < 20:
        return dict(n=len(j))
    diff = (np.log(j.d) - np.log(j.s)) * 1e4
    rd, rs = np.log(j.d).diff(), np.log(j.s).diff()
    return dict(n=len(j), med_abs_bps=round(diff.abs().median(), 2), esles_2bps=round((diff.abs() <= 2).mean(), 3),
                kor=round(rd.corr(rs), 4))


rows = []
for kind, syms in [("h1", SYMS), ("m5", M5)]:
    for s in syms:
        d = load_raw(s, kind)
        dd = load_raw(s, "daily")
        dates = pd.DatetimeIndex(dd["ldate"])
        dc = pd.Series(dd["c"].values, index=dates)
        lo = d.index[0].tz_convert(ET).tz_localize(None).normalize() + pd.Timedelta(days=1)
        dc = dc[dc.index >= lo]
        cands = [(f"{h:02d}:00UTC", (dc.index + pd.Timedelta(hours=h)).tz_localize("UTC")) for h in UTC_H]
        cands += [(f"{h:02d}:{m:02d}ET", (dc.index + pd.Timedelta(hours=h, minutes=m)).tz_localize(ET)) for h, m in ET_T]
        for lab, g in cands:
            g = pd.DatetimeIndex(g).tz_convert("UTC")
            snap = pd.Series(known_at(d, s, kind, g).values, index=dc.index)
            for sh in (-1, 0, 1):
                st = stats(dc, snap.shift(sh))
                rows.append(dict(sembol=s, veri=kind, an=lab, kaydirma=sh, **st))
det = pd.DataFrame(rows)
det.to_csv(os.path.join(OUT, "zaman_detay_altin.csv"), index=False)
# özet: kaydırma 0, sembol×veri başına en iyi an (en düşük medyan fark), ayrıca 17-23 UTC korelasyonları
z = det[det.kaydirma == 0]
best = z.sort_values(["sembol", "veri", "med_abs_bps"]).groupby(["sembol", "veri"]).head(1)
pv_k = z[z.an.str.endswith("UTC")].pivot_table(index=["sembol", "veri"], columns="an", values="kor")
pv_d = z[z.an.str.endswith("UTC")].pivot_table(index=["sembol", "veri"], columns="an", values="med_abs_bps")
sh = det[det.an.isin(best.an.unique())].merge(best[["sembol", "veri", "an"]], on=["sembol", "veri", "an"])
shp = sh.pivot_table(index=["sembol", "veri"], columns="kaydirma", values="esles_2bps")
shp.columns = [f"esles_kaydirma{c:+d}" for c in shp.columns]
out = best.set_index(["sembol", "veri"])[["an", "n", "med_abs_bps", "esles_2bps", "kor"]].rename(columns={"an": "en_iyi_an"})
pv_k.columns = ["kor_" + c for c in pv_k.columns]
pv_d.columns = ["fark_" + c for c in pv_d.columns]
out = out.join(shp).join(pv_k).join(pv_d)
out.to_csv(os.path.join(OUT, "zaman_tablosu_altin.csv"))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(out[["en_iyi_an", "n", "med_abs_bps", "esles_2bps", "kor", "esles_kaydirma-1", "esles_kaydirma+0", "esles_kaydirma+1"]])
print(z[z.an.str.endswith("ET")].pivot_table(index=["sembol", "veri"], columns="an", values="esles_2bps"))
print(pv_d.round(1))
