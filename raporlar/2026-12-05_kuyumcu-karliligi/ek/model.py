"""Kuyumcu ve yetkili müessese (A/B) kâr modeli. 5 Aralık 2026, eleştirmen (E2) düzeltmeleriyle.
Girdilerin kaynağı yanlarında; 'VARSAYIM' yazanlar kaynaksız tahmindir.
Çalıştır: python3 -I model.py  -> model_sonuc.md
"""
import math, pathlib

GRAM = 6024          # TL, gram altın 3.12.2026 (Bloomberg HT)
GUN = 26             # aylık çalışma günü (VARSAYIM)

# 2026 gelir vergisi tarifesi, ücret dışı gelirler (alomaliye; V3 #11 doğru)
DILIM = [(190_000, .15), (400_000, .20), (1_000_000, .27), (5_300_000, .35), (math.inf, .40)]
KV = 0.25            # kurumlar vergisi

def gelir_vergisi(m):
    v, alt = 0.0, 0.0
    for ust, o in DILIM:
        if m <= alt: break
        v += (min(m, ust) - alt) * o; alt = ust
    return v

def tr(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

# Ürün brüt marjları (satış fiyatına oranla) - meslekmaas blogu, düşük güven
MARJ_BRUT = {"sarrafiye (gram, çeyrek)": .015, "22 ayar bilezik": .04, "14 ayar/fantezi takı": .35}
# KDV özel matrah: altın bedeli dışındaki tutardan %20 -> marjın 1/1,2'si kalır.
# Gram altında KDV istisnası doğrulanmadı; ihtiyatlı olarak hepsine uygulandı (E2 A2).
KDV = 1.20
MARJ = {k: v / KDV for k, v in MARJ_BRUT.items()}
KARISIM = {
    "zayıf talep (2026 gibi)": (.75, .20, .05),
    "normal":                  (.60, .30, .10),
    "takı ağırlıklı":          (.45, .35, .20),
}
POS = 0.30 * 0.02    # VARSAYIM: satışın %30'u kartla, ortalama komisyon %2 -> cironun %0,6'sı
def net_marj(p): return sum(a * b for a, b in zip(p, MARJ.values())) - POS

# Personel işveren maliyeti: asgari ücret net 28.075,50 -> işverene 40.874,63 (csgb; oran ~1,456).
# eleman.net ortalamaları net mi brüt mü belirtmiyor (V3 #14); net kabul edildi (ihtiyatlı).
ORAN = 40_874.63 / 28_075.50
TEZGAH = round(36_100 * ORAN, -3)
USTA   = round(46_000 * ORAN, -3)
BAGKUR = 11_808      # sahibin Bağ-Kur primi, aylık 2026 (tahanci.av.tr; E2)
SAHIP_EMEK = 46_000  # sahibin emeğinin fırsat maliyeti: belgeli usta ortalama maaşı (net)

KUYUMCU = {
  "Küçük mahalle kuyumcusu (25–30 m², sen + 1 belgeli usta)": dict(
      kira=40_000,          # Esenler 25 m² ilanı (düşük güven)
      personel=USTA,        # yetki belgesi: ustalık/mesleki yeterlilik belgeli tam zamanlı çalışan şartı
      diger=35_000,         # VARSAYIM: muhasebe, sigorta, elektrik, alarm, oda, harç payı
      stok_g=3_000,         # blog: en az 3 kg
      kurulum=2_200_000),   # blog: stok hariç 1,7–2,7 milyon TL, orta nokta
  "Orta cadde kuyumcusu (40–60 m², sen + 2 tezgâhtar + 1 usta)": dict(
      kira=100_000,         # VARSAYIM (kaynak yok)
      personel=2 * TEZGAH + USTA,
      diger=60_000,         # VARSAYIM
      stok_g=6_000,         # VARSAYIM
      kurulum=3_500_000),   # VARSAYIM
}
SATIS_G = [500, 1_000, 1_500, 2_000, 3_000]
ALTIN_ARTIS = 0.20   # VARSAYIM: gram altının TL fiyatı bir yılda %20 artarsa (stok vergisi örneği)

out = []; w = out.append
w(f"# Model çıktısı\n\nGram altın {tr(GRAM)} TL · usta işveren maliyeti {tr(USTA)} TL · tezgâhtar {tr(TEZGAH)} TL · Bağ-Kur {tr(BAGKUR)} TL · kart komisyonu cironun %{tr(POS*100,1)}'i\n")
w("KDV ve kart komisyonu sonrası net marj: " + "; ".join(f"{k} %{tr(net_marj(v)*100,1)}" for k, v in KARISIM.items()) + "\n")

ozet = {}
for ad, s in KUYUMCU.items():
    sabit = s["kira"] + s["personel"] + s["diger"] + BAGKUR
    stok = s["stok_g"] * GRAM
    yatirim = stok + s["kurulum"]
    w(f"\n## {ad}\n")
    w(f"Aylık sabit gider {tr(sabit)} TL (Bağ-Kur dahil) · stok {s['stok_g']//1000} kg = {tr(stok/1e6,1)} milyon TL · kurulum {tr(s['kurulum']/1e6,1)} milyon TL · toplam {tr(yatirim/1e6,1)} milyon TL\n")
    w("\n**Başa baş satış**\n\n| Ürün karışımı | Aylık satış (TL) | Aylık gram | Günlük gram |\n|---|---|---|---|")
    for k, p in KARISIM.items():
        m = net_marj(p); bb = sabit / m
        ozet[(ad, k)] = bb / GRAM
        w(f"| {k} (%{tr(m*100,1)}) | {tr(bb/1e6,1)} milyon | {tr(bb/GRAM)} | {tr(bb/GRAM/GUN)} |")
    w("\n**Kâr** (aylık vergi öncesi; yıllık vergi sonrası; ek getiri = senin emeğin [ayda 46 bin TL net] düşüldükten sonra, altını elinde tutmanın üstüne)\n")
    w("| Aylık satış | Zayıf: aylık | Zayıf: yıllık net | Normal: aylık | Normal: yıllık net | Normal: ek getiri | Altın %20 artarsa ek stok vergisi (normal) |\n|---|---|---|---|---|---|---|")
    for g in SATIS_G:
        ciro = g * GRAM; row = [f"{tr(g)} g"]
        for k in ("zayıf talep (2026 gibi)", "normal"):
            kar = ciro * net_marj(KARISIM[k]) - sabit
            yil = kar * 12; net = yil - gelir_vergisi(yil) if yil > 0 else yil
            row += [f"{tr(kar/1e3)} bin", f"{tr(net/1e6,2)} milyon"]
            if k == "normal":
                ek = (net - SAHIP_EMEK * 12) / yatirim
                row.append(f"%{tr(ek*100,1)}")
                kazanc = stok * ALTIN_ARTIS
                ekv = gelir_vergisi(max(yil, 0) + kazanc + min(yil, 0)) - gelir_vergisi(max(yil, 0))
                row.append(f"{tr(ekv/1e6,2)} milyon")
        w("| " + " | ".join(row) + " |")
    w(f"\nStok riski: {s['stok_g']//1000} kg stok, gram 7.816'dan 6.403 TL'ye inince TL değeri {tr(s['stok_g']*(7816-6403)/1e6,1)} milyon TL düştü.")
    w(f"Stok vergisi: altın TL olarak %20 artarsa stokta {tr(stok*ALTIN_ARTIS/1e6,1)} milyon TL kâğıt üstü kazanç oluşur; stok döndükçe vergilenir, enflasyon düzeltmesi 2025–2027'de yok (KPMG).")

# ---- Yetkili müessese (döviz bürosu) ----
MAKAS = {"mahalle %0,34": 0.147 / 43.632, "Kapalıçarşı %0,14": (48.1420 - 48.0770) / 48.1420}
BSMV = 0.002         # kambiyo satış tutarı üzerinden binde 2, mükellef müessese (V3 #7)
REEL, YIL = 0.10, 10 # VARSAYIM: izin ücreti %10 reel faizle 10 yılda eşit taksite çevrildi
r = (1 + REEL) ** (1 / 12) - 1; n = YIL * 12
def taksit(P): return P * r / (1 - (1 + r) ** -n)
GRUP = {
  "B grubu": dict(ucret=(13_546_332, 29_801_930), sermaye=5_000_000,
                  sabit=60_000 + 2 * TEZGAH + 60_000 + 50_000),
  "A grubu": dict(ucret=(16_255_598, 32_511_196), sermaye=10_000_000,
                  sabit=100_000 + 3 * TEZGAH + 90_000 + 60_000 + 80_000),
}
w("\n\n## Yetkili müessese (döviz bürosu)\n")
w("Hacim = alınan + satılan döviz. Brüt kâr = hacim × makas ÷ 2 (alım ve satım dengeli varsayımı). BSMV yansıtılmazsa hacmin binde 1'i (satış tarafının binde 2'si) gider. İzin ücreti %10 reel faizle 10 yıllık eşit taksit (VARSAYIM). Sabit giderler VARSAYIM.\n")
w("| Grup | Açılış | Aylık sabit | İzin taksiti | Başa baş: mahalle, BSMV yansıtılır | mahalle, yansıtılmaz | Kapalıçarşı, yansıtılır | Kapalıçarşı, yansıtılmaz |\n|---|---|---|---|---|---|---|---|")
for ad, s in GRUP.items():
    lo, hi = s["ucret"]; ts = taksit((lo + hi) / 2); top = s["sabit"] + ts
    cells = []
    for m in MAKAS.values():
        for yansit in (True, False):
            nm = m / 2 - (0 if yansit else BSMV / 2)
            cells.append("hiç" if nm <= 0 else f"{tr(top/nm/1e6)} milyon/ay")
    w(f"| {ad} | {tr((lo+s['sermaye'])/1e6,1)}–{tr((hi+s['sermaye'])/1e6,1)} milyon | {tr(s['sabit']/1e3)} bin | {tr(ts/1e3)} bin | " + " | ".join(cells) + " |")
s = GRUP["B grubu"]; ts = taksit(sum(s["ucret"]) / 2); top = s["sabit"] + ts; m = MAKAS["mahalle %0,34"] / 2
w("\n**B grubu aylık kâr** (mahalle makası, BSMV müşteriye yansıtılır, kurumlar vergisi öncesi)\n\n| Aylık işlem hacmi | Günlük | Aylık kâr |\n|---|---|---|")
for h in (100e6, 300e6, 500e6, 1000e6):
    w(f"| {tr(h/1e6)} milyon TL | {tr(h/GUN/1e6,1)} milyon TL | {tr((h*m - top)/1e3)} bin TL |")

p = pathlib.Path(__file__).with_name("model_sonuc.md")
p.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
