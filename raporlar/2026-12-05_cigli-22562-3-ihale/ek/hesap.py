#!/usr/bin/env python3
"""Çiğli Balatçık 22562 ada 3 parsel ihalesi - senaryo hesabı.

Girdiler aşağıda; kaynakları ve güven düzeyleri RAPOR.md içinde.
Fiyatlar Aralık 2026 ilan (istenen) fiyatlarına dayanır; gerçekleşen fiyat değildir.
Çalıştırma: python3 hesap.py
"""

ALAN = 500.0                # m2 (TKGM: 16,0 m x 31,5 m)
MUHAMMEN = 10_000_000.0
ACILIS = 5_300_000.0

# Alıcının ihale bedeli üstüne ödedikleri (şartname m.9)
KDV, DAMGA, TAPU = 0.10, 0.00569, 0.02
CARPAN = 1 + KDV + DAMGA + TAPU          # 1,12569

EMSAL = 1.50
SATILABILIR = 1.10   # satılabilir brüt alan / emsal alanı (varsayım)
INSAAT = 1.50        # toplam inşaat alanı / emsal alanı (bodrum otopark dahil; varsayım)

# Üç senaryo: (ad, DOP kesintisi, yeni daire TL/m2, inşaat maliyeti TL/m2,
#              arsa sahibi payı, imarlı arsa TL/m2, bekleme yılı)
SENARYOLAR = [
    ("Kötü", 0.45, 70_000, 36_000, 0.38, 22_000, 5),
    ("Orta", 0.20, 85_000, 32_000, 0.42, 35_000, 3),
    ("İyi",  0.00, 100_000, 28_000, 0.47, 50_000, 2),
]
REEL_ISKONTO = 0.08   # yıllık reel iskonto (bekleme + belirsizlik); varsayım
DAIRE_BRUT = 85.0     # tipik 2+1 brüt m2 (ilanlar 70-90)
MUT_KAR = 0.20        # müteahhidin satış gelirinden beklediği pay (varsayım)


def tum(bedel):
    return bedel * CARPAN


def tl(x):
    return f"{x:,.0f}".replace(",", ".")


def bolum1():
    print("\n== 1) İhale bedeline göre cepten çıkan toplam ==")
    print(f"{'İhale bedeli':>12} {'TL/m2':>7} {'KDV+damga+harç':>15} {'Toplam':>12} {'Toplam TL/m2':>13}")
    for b in (5_300_000, 6_000_000, 7_000_000, 8_000_000, 9_000_000,
              10_000_000, 12_500_000, 15_000_000):
        t = tum(b)
        print(f"{tl(b):>12} {tl(b/ALAN):>7} {tl(t-b):>15} {tl(t):>12} {tl(t/ALAN):>13}")


def bolum2():
    print("\n== 2) Paydaşın kendi payı düşüldükten sonra diğer paydaşlara düşen tutar ==")
    for ad, pay in (("Emay (4601/6000 = %76,68)", 4601 / 6000),
                    ("Emay + Famu (%88,34)", 4601 / 6000 + 1399 / 12000)):
        print(ad)
        for b in (5_300_000, 8_000_000, 10_000_000, 12_500_000, 15_000_000):
            print(f"   teklif {tl(b):>11} -> diğer paydaşların payı {tl(b*(1-pay)):>10}")


def bolum3():
    print("\n== 3) Kat karşılığı: kaç daire çıkar, sahibine kaçı düşer ==")
    print(f"{'Senaryo':<6} {'DOP':>4} {'Net m2':>6} {'Emsal m2':>8} {'Satılabilir':>11} "
          f"{'Daire':>5} {'Pay':>4} {'Sahibe':>6} {'Sahibe m2':>9} {'Değeri (bugünkü fiyat)':>22}")
    out = {}
    for ad, dop, daire_f, ins_f, pay, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        ems = net * EMSAL
        sat = ems * SATILABILIR
        adet = sat / DAIRE_BRUT
        sah_m2 = sat * pay
        sah_tl = sah_m2 * daire_f
        out[ad] = sah_tl
        print(f"{ad:<6} {dop:>4.0%} {net:>6.0f} {ems:>8.0f} {sat:>11.0f} "
              f"{adet:>5.1f} {pay:>4.0%} {adet*pay:>6.1f} {sah_m2:>9.0f} {tl(sah_tl):>22}")
    return out


def bolum4():
    print("\n== 4) Kendi paranla yaptırma (inşaatı sen finanse edersen) ==")
    print(f"{'Senaryo':<6} {'İnşaat m2':>9} {'Maliyet (KDV hariç)':>20} {'Satış geliri':>13} {'Fark (arsa hariç)':>18}")
    for ad, dop, daire_f, ins_f, pay, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        ems = net * EMSAL
        ins_m2 = ems * INSAAT
        mal = ins_m2 * ins_f
        gel = ems * SATILABILIR * daire_f
        print(f"{ad:<6} {ins_m2:>9.0f} {tl(mal):>20} {tl(gel):>13} {tl(gel-mal):>18}")


def bolum5():
    print("\n== 5) Artık değer yöntemiyle imarlı (net) arsanın m2 değeri ==")
    print("   (satış geliri - inşaat maliyeti - müteahhit kârı) / net parsel m2")
    for ad, dop, daire_f, ins_f, pay, arsa_f, yil in SENARYOLAR:
        gelir = EMSAL * SATILABILIR * daire_f
        maliyet = EMSAL * INSAAT * ins_f
        artik = gelir - maliyet - MUT_KAR * gelir
        print(f"{ad:<6} gelir {tl(gelir):>8}  maliyet {tl(maliyet):>7}  artık değer {tl(artik):>7} TL/m2 "
              f"(senaryoda kullanılan arsa değeri {tl(arsa_f)})")


def bolum6():
    print("\n== 6) Arsayı elde tutup imar bitince satma: değer ve başa baş teklif ==")
    print(f"{'Senaryo':<6} {'Net m2':>6} {'TL/m2':>7} {'Değer':>11} {'Yıl':>3} {'Bugünkü değer':>13} "
          f"{'Başa baş teklif':>15} {'%30 kâr için teklif':>19}")
    res = {}
    for ad, dop, daire_f, ins_f, pay, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        deger = net * arsa_f
        bugun = deger / (1 + REEL_ISKONTO) ** yil
        basabas = bugun / CARPAN
        kar30 = bugun / 1.30 / CARPAN
        res[ad] = (bugun, basabas, kar30)
        print(f"{ad:<6} {net:>6.0f} {tl(arsa_f):>7} {tl(deger):>11} {yil:>3} {tl(bugun):>13} "
              f"{tl(basabas):>15} {tl(kar30):>19}")
    return res


def bolum7(res):
    print("\n== 7) Teklife göre reel kâr/zarar (bugünkü değer - toplam alım maliyeti), milyon TL ==")
    bedeller = (5_300_000, 7_000_000, 8_000_000, 10_000_000, 12_500_000)
    print(f"{'Senaryo':<8}" + "".join(f"{b/1e6:>8.1f}M" for b in bedeller))
    for ad, (bugun, _, _) in res.items():
        print(f"{ad:<8}" + "".join(f"{(bugun - tum(b))/1e6:>+8.1f} " for b in bedeller))


def bolum8():
    print("\n== 8) Zemin kat dükkân (plan izin verirse) ==")
    for ad, dop, *_ in SENARYOLAR:
        net = ALAN * (1 - dop)
        for taks in (0.30, 0.40):
            print(f"{ad:<6} net {net:>4.0f} m2, taban oranı {taks:.0%} -> zemin kat {net*taks:>4.0f} m2 "
                  f"(60 m2'lik {net*taks/60:.1f} dükkân)")


if __name__ == "__main__":
    bolum1()
    bolum2()
    bolum3()
    bolum4()
    bolum5()
    r = bolum6()
    bolum7(r)
    bolum8()
