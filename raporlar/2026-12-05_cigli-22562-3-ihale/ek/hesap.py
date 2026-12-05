#!/usr/bin/env python3
"""Çiğli Balatçık 22562 ada 3 parsel ihalesi - senaryo hesabı.

Girdiler aşağıda; kaynakları ve güven düzeyleri RAPOR.md içinde.
Fiyatlar Aralık 2026 ilan (istenen) fiyatlarına dayanır; gerçekleşen fiyat değildir.
Tüm tutarlar bugünkü parayladır (enflasyondan arındırılmış).
Çalıştırma: python3 hesap.py
"""

ALAN = 500.0                # m2 (TKGM: 16,0 m x 31,5 m)

# Alıcının ihale bedeli üstüne ödedikleri (şartname m.9)
KDV, DAMGA, TAPU = 0.10, 0.00569, 0.02
CARPAN = 1 + KDV + DAMGA + TAPU          # 1,12569

EMSAL = 1.50
SATILABILIR = 1.10   # satılabilir brüt alan / emsal alanı (varsayım)
INSAAT = 1.50        # toplam inşaat alanı / emsal alanı (bodrum otopark dahil; varsayım)
MUT_KAR = 0.20       # müteahhidin satış gelirinden beklediği kâr payı (varsayım)
DAIRE_BRUT = 85.0    # tipik 2+1 brüt m2 (ilanlar 70-90)
INSAAT_SURE = 2.5    # ruhsat + inşaat, yıl (varsayım)

REEL_ISKONTO = 0.08  # yıllık reel iskonto: bekleme + belirsizlik (varsayım)
CIKIS_MASRAF = 0.04  # satarken: satıcı tapu harcı binde 20 + emlakçı ~%2
DAK_VERGI = 0.35     # 5 yıldan önce satışta reel kazanca uygulanan gelir vergisi (yaklaşık; varsayım)
HEDEF_KAR = 0.20     # tavan teklif: toplam alım maliyetinin üstüne istenen net pay

# (ad, DOP kesintisi, yeni daire TL/m2, inşaat maliyeti TL/m2, net imarlı arsa TL/m2, bekleme yılı)
SENARYOLAR = [
    ("Kötü", 0.45, 75_000, 34_000, 22_000, 5),
    ("Orta", 0.20, 85_000, 32_000, 35_000, 3),
    ("İyi",  0.00, 90_000, 30_000, 40_000, 2),
]


def tum(bedel):
    return bedel * CARPAN


def tl(x):
    return f"{x:,.0f}".replace(",", ".")


def arsa_bugunku_deger(net, arsa_f, yil, alim):
    """Arsayı satınca ele geçen net tutarın bugünkü değeri.
    İki yoldan iyisi: (a) parselleme bitince sat, 5 yıldan önceyse reel kazanca vergi;
    (b) 5 yılı doldurup vergisiz sat."""
    brut = net * arsa_f * (1 - CIKIS_MASRAF)
    if yil >= 5:
        return brut / (1 + REEL_ISKONTO) ** yil
    vergi = DAK_VERGI * max(0.0, brut - alim)
    a = (brut - vergi) / (1 + REEL_ISKONTO) ** yil
    b = brut / (1 + REEL_ISKONTO) ** 5
    return max(a, b)


def tavan(net, arsa_f, yil):
    lo, hi = 0.0, 40_000_000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if arsa_bugunku_deger(net, arsa_f, yil, tum(mid)) >= tum(mid) * (1 + HEDEF_KAR):
            lo = mid
        else:
            hi = mid
    return lo


def bolum1():
    print("\n== 1) İhale bedeline göre cepten çıkan toplam ==")
    print(f"{'İhale bedeli':>12} {'TL/m2':>7} {'KDV+damga+harç':>15} {'Toplam':>12} {'Toplam TL/m2':>13}")
    for b in (5_300_000, 6_000_000, 6_500_000, 7_500_000, 9_000_000, 10_000_000, 12_500_000):
        t = tum(b)
        print(f"{tl(b):>12} {tl(b/ALAN):>7} {tl(t-b):>15} {tl(t):>12} {tl(t/ALAN):>13}")


def bolum2():
    print("\n== 2) Paydaş kazanırsa diğer paydaşlara düşen tutar ==")
    for ad, pay in (("Emay (4601/6000 = %76,68)", 4601 / 6000),
                    ("Emay + Famu (%88,34)", 4601 / 6000 + 1399 / 12000)):
        print(ad)
        for b in (5_300_000, 6_500_000, 10_000_000, 15_000_000):
            print(f"   teklif {tl(b):>11} -> diğer paydaşların payı {tl(b*(1-pay)):>10}")


def bolum3():
    print("\n== 3) Arsayı alıp parselleme bitince satma (vergi ve satış masrafı sonrası, bugünkü parayla) ==")
    print(f"{'Senaryo':<6} {'Net m2':>6} {'TL/m2':>7} {'Brüt değer':>11} {'Yıl':>3} {'Tavan teklif (%20 pay)':>23} {'Başa baş teklif':>16}")
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        global HEDEF_KAR
        tv = tavan(net, arsa_f, yil)
        eski, HEDEF_KAR = HEDEF_KAR, 0.0
        bb = tavan(net, arsa_f, yil)
        HEDEF_KAR = eski
        print(f"{ad:<6} {net:>6.0f} {tl(arsa_f):>7} {tl(net*arsa_f):>11} {yil:>3} {tl(tv):>23} {tl(bb):>16}")


def bolum4():
    print("\n== 4) Teklife göre net kâr/zarar, milyon TL (parantez: toplam alım maliyetine oranı) ==")
    bedeller = (5_300_000, 6_000_000, 6_500_000, 7_500_000, 9_000_000, 10_000_000)
    print(f"{'Senaryo':<8}" + "".join(f"{b/1e6:>14.1f}M" for b in bedeller))
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        satir = f"{ad:<8}"
        for b in bedeller:
            k = arsa_bugunku_deger(net, arsa_f, yil, tum(b)) - tum(b)
            satir += f"{k/1e6:>+8.1f} ({k/tum(b):>+4.0%}) "
        print(satir)


def bolum5():
    print("\n== 5) Duyarlılık: orta senaryoda net arsa m2 değerine göre tavan teklif ==")
    for f in (25_000, 30_000, 35_000, 40_000, 45_000):
        print(f"   {tl(f)} TL/m2 -> tavan {tl(tavan(400, f, 3))}")
    print("   Orta senaryoda net alana göre tavan (35.000 TL/m2):")
    for n in (300, 350, 400, 450, 500):
        print(f"   net {n} m2 -> tavan {tl(tavan(n, 35_000, 3))}")


def bolum6():
    print("\n== 6) Kat karşılığı: kaç daire çıkar, sahibine kaçı düşer ==")
    print("   pay = 1 - müteahhit kârı - (inşaat maliyeti / satış geliri)")
    print(f"{'Senaryo':<6} {'Net m2':>6} {'Emsal m2':>8} {'Satılabilir':>11} {'Daire':>5} {'Pay':>4} "
          f"{'Sahibe':>6} {'Sahibe m2':>9} {'Teslimde değeri':>15} {'Yıl':>4} {'Bugünkü değeri':>14}")
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        ems = net * EMSAL
        sat = ems * SATILABILIR
        gelir = sat * daire_f
        maliyet = ems * INSAAT * ins_f
        pay = 1 - MUT_KAR - maliyet / gelir
        adet = sat / DAIRE_BRUT
        sah_m2 = sat * pay
        sah_tl = sah_m2 * daire_f
        t = yil + INSAAT_SURE
        print(f"{ad:<6} {net:>6.0f} {ems:>8.0f} {sat:>11.0f} {adet:>5.1f} {pay:>4.0%} "
              f"{adet*pay:>6.1f} {sah_m2:>9.0f} {tl(sah_tl):>15} {t:>4.1f} {tl(sah_tl/(1+REEL_ISKONTO)**t):>14}")
        artik = (gelir * (1 - MUT_KAR) - maliyet) / net
        print(f"       artık değer yöntemiyle net arsa: {tl(artik)} TL/m2 (senaryoda kullanılan: {tl(arsa_f)})")


def bolum7():
    print("\n== 7) İnşaatı kendi paranla yaptırırsan (KDV, finansman ve satış vergileri hariç) ==")
    print(f"{'Senaryo':<6} {'İnşaat m2':>9} {'İnşaat maliyeti':>16} {'Satış geliri':>13} {'Fark (arsa hariç)':>18}")
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        ems = net * EMSAL
        ins_m2 = ems * INSAAT
        mal = ins_m2 * ins_f
        gel = ems * SATILABILIR * daire_f
        print(f"{ad:<6} {ins_m2:>9.0f} {tl(mal):>16} {tl(gel):>13} {tl(gel-mal):>18}")


def bolum8():
    print("\n== 8) Zemin kat dükkân (plan izin verirse) ==")
    for ad, dop, *_ in SENARYOLAR:
        net = ALAN * (1 - dop)
        print(f"{ad:<6} net {net:>4.0f} m2 -> zemin kat (taban oranı %30-40) {net*0.30:>4.0f}-{net*0.40:>4.0f} m2 "
              f"= 60 m2'lik {net*0.30/60:.1f}-{net*0.40/60:.1f} dükkân")
    for kira_m2 in (250, 457):
        kira = 60 * kira_m2
        print(f"   60 m2 dükkân, {kira_m2} TL/m2 kira -> ayda {tl(kira)} TL; %6,5 getiriyle değeri {tl(kira*12/0.065)} TL")


def bolum9():
    print("\n== 9) Gerçek değer ve alış fiyatı (ihale bedeli cinsinden, bugünkü parayla) ==")
    print("   'Bugünkü hâliyle gerçek değer' = başa baş teklif: bekleme, kesinti, vergi ve masraf")
    print("   düşüldükten sonra yılda %8 reel getiriyi tam karşılayan en yüksek ihale bedeli.")
    global HEDEF_KAR
    eski, HEDEF_KAR = HEDEF_KAR, 0.0
    degerler = {}
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        degerler[ad] = (tavan(net, arsa_f, yil), net, arsa_f)
    HEDEF_KAR = eski
    print(f"   İmarı bitmiş 500 m2 olsaydı: {tl(ALAN*22_000)} - {tl(ALAN*40_000)} TL (22.000-40.000 TL/m2)")
    print(f"   Bilirkişi: 10.000.000 TL (20.000 TL/m2); metindeki 25.000 ile 12.500.000 TL")
    for ad, (d, net, arsa_f) in degerler.items():
        print(f"   {ad:<5} gerçek değer {tl(d):>11} TL = {tl(d/ALAN):>6} TL/m2 (brüt 500 m2 üzerinden)")
    print(f"\n{'Alış (ihale bedeli)':<20}" + "".join(f"{ad:>10}" for ad in degerler))
    for b in (5_300_000, 6_500_000, 9_000_000, 10_000_000):
        print(f"{tl(b):<20}" + "".join(f"{b/d:>9.0%} " for d, _, _ in degerler.values()))
    print("   (yüzde = alış fiyatı / gerçek değer; %100'ün altı ucuz, üstü pahalı)")
    print("\n   Net m2 başına cepten çıkan ve o arsanın parselleme sonrası m2 değeri:")
    for b in (5_300_000, 6_500_000):
        print(f"   teklif {tl(b)} (cepten {tl(tum(b))}): " + "; ".join(
            f"{ad} {tl(tum(b)/net)} / {tl(arsa_f)}" for ad, (d, net, arsa_f) in degerler.items()))


def bolum10():
    print("\n== 10) Uzun ufuk (20 yıl): daha düşük reel iskonto, 5 yıl sonrası satışta vergi yok ==")
    print("   Arsa en erken 5. yılda (vergisiz) satılır varsayımı; tutarlar milyon TL, ihale bedeli cinsinden.")
    print(f"{'Senaryo':<6} {'iskonto':>7} {'başa baş':>9} {'tavan(%20)':>10} {'5,3 mn kâr':>11} {'6,5 mn kâr':>11} {'8,0 mn kâr':>11}")
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        for r in (0.08, 0.05, 0.03, 0.0):
            T = max(yil, 5)
            pv = net * arsa_f * (1 - CIKIS_MASRAF) / (1 + r) ** T
            print(f"{ad:<6} {r:>7.0%} {pv/CARPAN/1e6:>9.1f} {pv/1.2/CARPAN/1e6:>10.1f} "
                  f"{(pv-tum(5_300_000))/1e6:>+11.1f} {(pv-tum(6_500_000))/1e6:>+11.1f} {(pv-tum(8_000_000))/1e6:>+11.1f}")
    print("\n   Kat karşılığıyla daireye çevirip tutma: teslimdeki daire değerinin bugünkü karşılığı (milyon TL)")
    for ad, dop, daire_f, ins_f, arsa_f, yil in SENARYOLAR:
        net = ALAN * (1 - dop)
        ems = net * EMSAL
        sat = ems * SATILABILIR
        pay = 1 - MUT_KAR - (ems * INSAAT * ins_f) / (sat * daire_f)
        deger = sat * pay * daire_f
        t = yil + INSAAT_SURE
        print(f"   {ad:<5} {sat*pay:>4.0f} m2 daire, {t:.1f} yıl sonra, değeri {deger/1e6:.1f}; "
              + "; ".join(f"%{int(r*100)} ile {deger/(1+r)**t/1e6:.1f} (başa baş teklif {deger/(1+r)**t/CARPAN/1e6:.1f})" for r in (0.05, 0.03)))
    print("\n   Aynı parayla bugün hazır daire almak (karşılaştırma): cepten 7,3 mn ile 70-85 bin TL/m2'den "
          f"{7_316_985/85_000:.0f}-{7_316_985/70_000:.0f} m2 daire")
    print(f"   En kötü alt durum (hisseli küçük pay, 275 m2 x 11.250 TL/m2): {tl(275*11_250)} TL")


if __name__ == "__main__":
    bolum1()
    bolum2()
    bolum3()
    bolum4()
    bolum5()
    bolum6()
    bolum7()
    bolum8()
    bolum9()
    bolum10()
