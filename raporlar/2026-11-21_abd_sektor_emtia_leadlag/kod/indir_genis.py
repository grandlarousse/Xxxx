"""Genişletilmiş evren indirici: ABD'de işlem gören bütün adi hisse ve ADR'ler (Nasdaq screener listesi, veri_genis/liste.csv)
+ mevcut evrendeki ETF, endeks, vadeli ve yabancı seriler. 2005'ten bugüne günlük. Çıktı: veri_genis/ham/*.csv, veri_genis/meta.csv
Kullanım: python3 kod/indir_genis.py   (yarıda kalırsa yeniden çalıştır: yalnız eksikleri indirir)"""
import csv, os, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indir
import pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VG = os.path.join(KOK, "veri_genis")
indir.BAS = 1104537600  # 2005-01-01

def main():
    os.makedirs(os.path.join(VG, "ham"), exist_ok=True)
    liste = pd.read_csv(os.path.join(VG, "liste.csv"), keep_default_na=False)
    eski = pd.read_csv(os.path.join(KOK, "veri", "meta.csv"))
    diger = eski[eski.tur != "EQUITY"].sembol.tolist() + eski[(eski.tur == "EQUITY") & (eski.saat_dilimi != "America/New_York")].sembol.tolist()
    semboller = sorted(set(liste.sembol) | set(diger) | set(eski[eski.tur == "EQUITY"].sembol))
    eksik = [s for s in semboller if not os.path.exists(os.path.join(VG, "ham", indir.dosya_adi(s) + ".csv"))]
    print(len(semboller), "sembol;", len(eksik), "indirilecek", flush=True)
    bitis = int(time.time()) + 86400
    meta_yol = os.path.join(VG, "meta.csv")
    metalar = pd.read_csv(meta_yol).to_dict("records") if os.path.exists(meta_yol) else []
    hatalar = []

    def is_(s):
        try:
            return indir.isle(s, VG, bitis), None
        except Exception as e:  # noqa: BLE001
            return None, (s, str(e)[:100])

    with ThreadPoolExecutor(max_workers=8) as ex:
        for k, (m, h) in enumerate(ex.map(is_, eksik), 1):
            if m: metalar.append(m)
            else: hatalar.append(h)
            if k % 500 == 0:
                print(f"{k}/{len(eksik)} tamam, {len(hatalar)} hata", flush=True)
                pd.DataFrame(metalar).drop_duplicates("sembol", keep="last").to_csv(meta_yol, index=False)
    md = pd.DataFrame(metalar).drop_duplicates("sembol", keep="last")
    ek = liste.set_index("sembol")[["piyasa_degeri", "sektor", "endustri", "ulke"]]
    md = md.drop(columns=[c for c in ek.columns if c in md.columns]).merge(ek, left_on="sembol", right_index=True, how="left")
    md.to_csv(meta_yol, index=False)
    with open(os.path.join(VG, "indirme_hatalari.txt"), "w") as f:
        for s, e in hatalar: f.write(f"{s}\t{e}\n")
    print(f"BITTI: {len(md)} sembol meta'da, {len(hatalar)} hata", flush=True)

if __name__ == "__main__":
    main()
