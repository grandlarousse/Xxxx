#!/usr/bin/env python3
"""Çiğli Balatçık 22562 ada 3 parsel ihalesi - senaryo hesabı.

Girdi varsayımları PARAMS sözlüğünde; kaynakları RAPOR.md içinde.
Çalıştırma: python3 hesap.py
"""

PARAMS = {
    "alan_m2": 500.0,
    "muhammen": 10_000_000.0,
    "acilis": 5_300_000.0,
    # Alıcının ihale bedeli üstüne ödedikleri (şartname m.9)
    "kdv": 0.10,
    "damga": 0.00569,
    "tapu_alici": 0.02,
    # İmar
    "emsal": 1.50,
    # satılabilir brüt alan / emsal alanı (balkon vb. emsal harici satılabilir kısım)
    "satilabilir_carpan": 1.10,
    # toplam inşaat alanı / emsal alanı (otopark, sığınak, ortak alan dahil)
    "insaat_carpan": 1.40,
    # Piyasa (TL/m2) - ajan bulgularıyla güncellenir
    "daire_m2_fiyat": 70_000.0,
    "dukkan_m2_fiyat": 110_000.0,
    "insaat_maliyet_m2": 35_000.0,
    # Kat karşılığında arsa sahibi payı
    "arsa_payi": 0.45,
    "daire_brut_m2": 100.0,
}


def tum_maliyet(bedel, p=PARAMS):
    return bedel * (1 + p["kdv"] + p["damga"] + p["tapu_alici"])


def alim_tablosu(p=PARAMS):
    print("\n== 1) İhale bedeline göre cepten çıkan toplam ==")
    print(f"{'İhale bedeli':>14} {'TL/m2':>8} {'KDV+damga+harç':>15} {'Toplam':>13} {'Toplam TL/m2':>13}")
    for b in (5_300_000, 6_000_000, 7_000_000, 8_000_000, 9_000_000,
              10_000_000, 12_500_000, 15_000_000):
        t = tum_maliyet(b, p)
        print(f"{b:>14,.0f} {b/p['alan_m2']:>8,.0f} {t-b:>15,.0f} {t:>13,.0f} {t/p['alan_m2']:>13,.0f}")


def paydas_avantaji(p=PARAMS):
    print("\n== 2) Paydaşın net nakit yükü (kendi payı mahsup edilirse; vergiler hariç) ==")
    for ad, pay in (("Emay (%76,68)", 4601 / 6000), ("Emay+Famu (%88,34)", 4601 / 6000 + 1399 / 12000)):
        print(ad)
        for b in (5_300_000, 8_000_000, 10_000_000, 12_500_000, 15_000_000):
            print(f"   teklif {b:>12,.0f} -> başkalarına ödeyeceği net {b*(1-pay):>11,.0f}")


def insaat_senaryolari(p=PARAMS):
    print("\n== 3) 18 uygulamasından sonra elde kalan alan ve kat karşılığı ==")
    print(f"{'DOP':>5} {'Net m2':>7} {'Emsal m2':>9} {'Satılabilir':>11} {'Daire(2+1)':>10} "
          f"{'Sahibe daire':>12} {'Sahibe m2':>9} {'Sahibin payı TL':>16}")
    out = []
    for dop in (0.0, 0.20, 0.30, 0.40, 0.45):
        net = p["alan_m2"] * (1 - dop)
        emsal_alan = net * p["emsal"]
        sat = emsal_alan * p["satilabilir_carpan"]
        daire = sat / p["daire_brut_m2"]
        sahibe_m2 = sat * p["arsa_payi"]
        sahibe_tl = sahibe_m2 * p["daire_m2_fiyat"]
        out.append((dop, net, emsal_alan, sat, sahibe_m2, sahibe_tl))
        print(f"{dop:>5.0%} {net:>7,.0f} {emsal_alan:>9,.0f} {sat:>11,.0f} {daire:>10.1f} "
              f"{daire*p['arsa_payi']:>12.1f} {sahibe_m2:>9,.0f} {sahibe_tl:>16,.0f}")
    return out


def kendin_yaptir(p=PARAMS):
    print("\n== 4) Kendi paranla yaptırma (müteahhide yapım bedeli ödeyerek) ==")
    print(f"{'DOP':>5} {'İnşaat m2':>10} {'İnşaat maliyeti':>16} {'Satış geliri':>14} {'Fark (arsa hariç)':>18}")
    for dop in (0.0, 0.30, 0.45):
        net = p["alan_m2"] * (1 - dop)
        emsal_alan = net * p["emsal"]
        ins = emsal_alan * p["insaat_carpan"]
        mal = ins * p["insaat_maliyet_m2"]
        gel = emsal_alan * p["satilabilir_carpan"] * p["daire_m2_fiyat"]
        print(f"{dop:>5.0%} {ins:>10,.0f} {mal:>16,.0f} {gel:>14,.0f} {gel-mal:>18,.0f}")


def kar_matrisi(p=PARAMS):
    print("\n== 5) Kat karşılığı: bugünkü fiyatlarla sahibin payı - toplam alım maliyeti ==")
    bedeller = (5_300_000, 7_000_000, 8_500_000, 10_000_000, 12_500_000)
    print(f"{'DOP \\ bedel':>12}" + "".join(f"{b/1e6:>10.1f}M" for b in bedeller))
    for dop in (0.0, 0.30, 0.45):
        net = p["alan_m2"] * (1 - dop)
        sahibe_tl = net * p["emsal"] * p["satilabilir_carpan"] * p["arsa_payi"] * p["daire_m2_fiyat"]
        print(f"{dop:>12.0%}" + "".join(f"{(sahibe_tl - tum_maliyet(b, p))/1e6:>10.1f}M" for b in bedeller))


if __name__ == "__main__":
    alim_tablosu()
    paydas_avantaji()
    insaat_senaryolari()
    kendin_yaptir()
    kar_matrisi()
