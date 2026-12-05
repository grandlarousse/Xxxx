"""Kuyumcu ve yetkili müessese (A/B) kâr modeli. 5 Aralık 2026.
Girdilerin kaynağı yanlarında; 'VARSAYIM' yazanlar kaynaksız tahmindir.
Çalıştır: python3 -I model.py  -> model_sonuc.md
"""
import math, pathlib

GRAM = 6024          # TL, gram altın 3.12.2026 (Bloomberg HT)
GUN = 26             # aylık çalışma günü (VARSAYIM)

# 2026 gelir vergisi tarifesi, ücret dışı gelirler (alomaliye, doğrulamada)
DILIM = [(190_000, .15), (400_000, .20), (1_000_000, .27), (5_300_000, .35), (math.inf, .40)]
KV = 0.25            # kurumlar vergisi

def gelir_vergisi(m):
    v, alt = 0.0, 0.0
    for ust, o in DILIM:
        if m <= alt: break
        v += (min(m, ust) - alt) * o; alt = ust
    return v

# Ürün brüt marjları (satış fiyatına oranla) - meslekmaas blogu, düşük güven
MARJ = {"sarrafiye (gram, çeyrek)": .015, "22 ayar bilezik": .04, "14 ayar/fantezi takı": .35}
KARISIM = {   # satış tutarı payları
    "zayıf talep (2026 gibi)": (.75, .20, .05),
    "normal":                  (.60, .30, .10),
    "takı ağırlıklı":          (.45, .35, .20),
}
def harman(p): return sum(a*b for a, b in zip(p, MARJ.values()))

# Personel işveren maliyeti: asgari ücret net 28.075,5 -> işverene 40.875 (oran ~1,456).
ORAN = 40_875 / 28_075.5
TEZGAH = round(36_100 * ORAN, -3)   # tezgâhtar ort. net 36.100 (eleman.net)
USTA   = round(46_000 * ORAN, -3)   # kuyumcu ort. net 46.000 (eleman.net)

KUYUMCU = {
  "Küçük mahalle kuyumcusu (25–30 m², sen + 1 belgeli usta)": dict(
      kira=40_000,          # Esenler 25 m² ilanı (düşük güven)
      personel=USTA,        # yetki belgesi: ustalık/mesleki yeterlilik belgeli tam zamanlı çalışan şartı
      diger=35_000,         # VARSAYIM: muhasebe, sigorta, elektrik, alarm, oda, harç payı
      stok_g=3_000,         # blog: en az 3 kg
      kurulum=2_200_000),   # blog: stok hariç 1,7–2,7 milyon TL, orta nokta
  "Orta cadde kuyumcusu (40–60 m², sen + 2 tezgâhtar + 1 usta)": dict(
      kira=100_000,         # VARSAYIM (kaynak yok)
      personel=2*TEZGAH + USTA,
      diger=60_000,         # VARSAYIM
      stok_g=6_000,         # VARSAYIM
      kurulum=3_500_000),   # VARSAYIM
}
SATIS_G = [500, 1_000, 2_000, 3_000]   # aylık satış, gram altın karşılığı TL

out = []
w = out.append
w(f"# Model çıktısı\n\nGram altın {GRAM:,} TL · tezgâhtar işveren maliyeti {TEZGAH:,.0f} TL · usta {USTA:,.0f} TL\n".replace(",", "."))
w("Harman brüt marj: " + "; ".join(f"{k} %{harman(v)*100:.1f}" for k, v in KARISIM.items()) + "\n")

for ad, s in KUYUMCU.items():
    sabit = s["kira"] + s["personel"] + s["diger"]
    stok = s["stok_g"] * GRAM
    yatirim = stok + s["kurulum"]
    w(f"\n## {ad}\n")
    w(f"Aylık sabit gider {sabit:,.0f} TL · stok {s['stok_g']/1000:.0f} kg = {stok/1e6:.1f} milyon TL · kurulum {s['kurulum']/1e6:.1f} milyon TL · toplam {yatirim/1e6:.1f} milyon TL\n".replace(",", "."))
    w("\n**Başa baş satış** (giderleri tam karşılayan satış)\n\n| Ürün karışımı | Aylık satış (TL) | Aylık gram | Günlük gram |\n|---|---|---|---|")
    for k, p in KARISIM.items():
        m = harman(p); bb = sabit / m
        w(f"| {k} (%{m*100:.1f}) | {bb/1e6:.1f} milyon | {bb/GRAM:,.0f} | {bb/GRAM/GUN:.0f} |".replace(",", "."))
    w("\n**Kâr** (vergi öncesi aylık / vergi sonrası yıllık, şahıs işletmesi; zayıf ve normal karışım)\n\n| Aylık satış | Ciro (TL) | Zayıf: aylık | Zayıf: yıllık net | Normal: aylık | Normal: yıllık net | Normal: yatırıma yıllık getiri |\n|---|---|---|---|---|---|---|")
    for g in SATIS_G:
        ciro = g * GRAM; row = [f"{g:,} g".replace(",", "."), f"{ciro/1e6:.1f} milyon"]
        for k in ("zayıf talep (2026 gibi)", "normal"):
            kar = ciro * harman(KARISIM[k]) - sabit
            yil = kar * 12; net = yil - gelir_vergisi(yil) if yil > 0 else yil
            row += [f"{kar/1e3:,.0f} bin".replace(",", "."), f"{net/1e6:.2f} milyon"]
            if k == "normal": row.append(f"%{net/yatirim*100:.1f}")
        w("| " + " | ".join(row) + " |")

# Altın fiyatı riski: 29 Ocak 2026 7.816 -> 28 Ekim 2026 6.403 TL (Midas)
for g in (3_000, 6_000):
    w(f"\nStok riski: {g/1000:.0f} kg stok, gram 7.816'dan 6.403 TL'ye inince TL değeri {g*(7816-6403)/1e6:.1f} milyon TL düştü (altın cinsinden kayıp yok).")

# ---- Yetkili müessese (döviz bürosu) ----
# Büro makası: 1.2.2026 USD 43,485 / 43,632 (Sözcü) -> %0,34; Kapalıçarşı 27.8.2026 %0,02–0,14 (Uzmanpara)
MAKAS = {"mahalle bürosu %0,34": 0.147/43.632, "Kapalıçarşı %0,14 (sabah)": (48.1420-48.0770)/48.1420, "Kapalıçarşı %0,02 (öğleden sonra)": 0.01/48.07}
GRUP = {
  "B grubu": dict(ucret=(13_546_332, 29_801_930), sermaye=5_000_000,
                  sabit=60_000 + 2*TEZGAH + 60_000 + 50_000),   # VARSAYIM: kira 60 bin, 2 personel, uyum görevlisi 60 bin, diğer 50 bin
  "A grubu": dict(ucret=(16_255_598, 32_511_196), sermaye=10_000_000,
                  sabit=100_000 + 3*TEZGAH + 90_000 + 60_000 + 80_000),  # VARSAYIM: kira, 3 personel, deneyimli genel müdür 90 bin, uyum 60 bin, diğer 80 bin
}
w("\n\n## Yetkili müessese (döviz bürosu)\n")
w("Kambiyo satışlarında BSMV binde 2, mükellef müessese (V3). Müşteriye yansıtılmazsa hacmin binde 1'i kadar ek maliyet: Kapalıçarşı makasında (hacmin on binde 1–7'si brüt kâr) bu tek başına kârı siler.\n")
w("İşlem hacmi = müşteriden alınan + müşteriye satılan döviz toplamı. Brüt kâr = hacim × makas ÷ 2. İzin ücreti 10 yıla bölündü (VARSAYIM). Kambiyo vergisi dahil değil.\n")
w("| Grup | Açılış: izin ücreti + sermaye | Aylık sabit gider | İzin ücreti payı (aylık) | Başa baş aylık hacim: " + " | ".join(MAKAS) + " |\n|---|---|---|---|" + "---|"*len(MAKAS))
for ad, s in GRUP.items():
    lo, hi = s["ucret"]
    pay = ((lo + hi) / 2) / 120
    top = s["sabit"] + pay
    cells = [f"{top/(m/2)/1e6:,.0f} milyon TL (günde {top/(m/2)/GUN/1e6:,.1f} milyon)".replace(",", ".") for m in MAKAS.values()]
    w(f"| {ad} | {(lo+s['sermaye'])/1e6:.1f}–{(hi+s['sermaye'])/1e6:.1f} milyon TL | {s['sabit']/1e3:,.0f} bin TL | {pay/1e3:,.0f} bin TL | ".replace(",", ".") + " | ".join(cells) + " |")

p = pathlib.Path(__file__).with_name("model_sonuc.md")
p.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
