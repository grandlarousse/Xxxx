# Çürütme denemesi: geniş evrende "işlenebilir öncü -> takipçi yok" (30.11.2026)

Kod `kod/curutme_genis.py`, çıktılar `ek/dogrulama/curutme_genis/`. Tasarım A: seçim 2008-18 / sınama 2019-26. Tasarım B: 2019-22 / 2023-26. Hedefin dolar hacmi >= 10 mn $, maliyet 5/10/20 bps. Girişler: k1 = kapanış -> ertesi kapanış, a1 = ertesi açılış -> kapanış. "Fazla" = getiriden işlenebilir evrenin o günkü ortalaması çıkarılmış hali.

## Hüküm
**Sonuç ayakta.** Kodda hata yok. 9 biçimin hiçbirinde sınama döneminde maliyet sonrası anlamlı bir alım kuralı çıkmadı. Gerekçenin iki parçası düzeltilmeli:
1. **"Hiç ilişki yok" denemez.** Küçük ama gerçek öncülük var: kalibrasyon tekdüze artıyor, havuzun Z düzeyi t'si 2-4. Etki maliyetin çok altında.
2. **Güç savunması yanlış kurulmuş.** 0,05 sd'lik etki işlenebilir olurdu (öncü z >= 2 iken net +21-31 bps). Doğru gerekçe: böyle etkiler varsa bile veriden seçilemiyor; seçilenlerin sınama getirisi maliyeti karşılamıyor.

## Testler
| Test | Sonuç (seçim / sınama) | Etkisi |
|---|---|---|
| 1 Kod: sentetik | 0->1 t 4,98 (beklenen ~5,5), ters 1,22; 2 günlük gecikme h1 -1,19 / h3 2,04 | Destekliyor |
| 1 Gerçek Z'ye +0,10 | 159 çift, ortalama t 3,68, BH %13,8 (ana ajan %34); ters yön t -0,24 | Hizalama doğru; güç daha düşük |
| 2 Endüstri artığı | \|t\| >= 4: A 232 (beklenen 207), B 128 (322); BH 0; havuz k1 fazla net -3,7 ile -11,8 bps | Destekliyor |
| 3 Olay \|z\| >= 2 / >= 3 | BH 0. En iyi sonuç: A'da \|z\| >= 3, ilk 50 çift, k1 fazla net +10,9 bps, t 0,42. a1 -0,8 | Destekliyor |
| 3 Sakin hedef (\|z\| < 0,5) | Kalibrasyon düz (0,00-0,01). Havuz net -6,7 ile -10,2 bps | Destekliyor |
| 3 Yalnız alım (öncü z >= 2 ya da z <= -2) | Tek yönlü BH 0. Sınama havuzu fazla net -4,6 ile -14 bps | Destekliyor |
| 4 Havuz, ilk 50 / 200 / 1.000 / 5.000 çift | Seçim döneminde (yanlı) k1 fazla net +12/+42 bps. Sınamada A: -4,8 ile -7,5 bps (t -3,6 ile -9,8). B: -7,1 ile -9,1 bps. Z düzeyi hizalı t 2,0-2,8 | Destekliyor: gerçek ama çok küçük etki |
| 4 Aynı endüstri alt kümesi | Kalibrasyon, bütün çiftlerin yaklaşık 2 katı. Sınamada en iyi sonuç: A, ilk 50 çift, -0,9 bps (t -1,3) | Destekliyor |
| 5a Asya ADR'leri: SPY/QQQ/bölge ETF'i (ham) yükselince al | Gece getirisi koşulsuzun altında (Kore 2008-18: -27 bps); net hep negatif | Destekliyor; ADR'ler gece **geri veriyor** |
| 5a Tersi: SPY düşünce ADR al | Sepet k1 net +11/+12/+18 bps, t 1,1/0,6/1,2; TSM'nin SOXX'a göre fazlası +17/-11/+8 | Piyasa toparlanması, ADR öncülüğü değil |
| 5b İkizler: geride kalanı al | A'da 48, B'de 151 çift. Sınamada fark >= 1 için k1 fazla net -10,5 / -13,1 bps, a1 -21,7 / -16,5 bps | Destekliyor |
| 5c Yarıiletken/bellek (41 sembol) | A'da sınama kalibrasyonu negatif (-0,4/-0,5). B'de pozitif; ilk 10 çift k1 +23,9 bps (t 1,5), a1 +28,6 bps (t 2,1). Bu çiftlerin çoğu AMD hedefli | Karışık: rejime bağlı, çoklu testten geçmiyor |
| 6 Güç -> para | k = 0,05, öncü z >= 2: brüt 32-41 bps, net +21-31 bps. Çift başına yılda 7 işlem; tek çiftin 8 yıllık t'si 1,1 | **Zayıflatıyor**: ana ajanın gerekçesini düzeltir |

## Sabit (önceden tanımlı) çiftler, yalnız alım (`sabit_ciftler_islem.csv`)
| Öncü -> hedef, kural | 2008-2018 | 2019-2022 | 2023-2026 |
|---|---|---|---|
| MU -> WDC, MU z >= 1; k1 fazla net / t | +21,0 / 1,71 | +26,1 / 0,98 | +34,4 / 1,24 |
| aynı kural, a1 | +13,5 / 1,28 | -2,5 / -0,12 | +10,0 / 0,45 |
| ADI -> AMD, ADI z <= -1; k1 | -5,4 / -0,21 | +55,3 / 2,40 | +68,4 / 2,15 |
| TER -> AMD, TER z <= -1; k1 | -49,9 / -1,81 | +61,6 / 2,32 | +52,9 / 1,52 |

MU -> WDC'nin yönü tutarlı ama hiçbir dönemde anlamlı değil; getiri gece geliyor. ADI/TER -> AMD 2019 öncesinde ters ve veriden seçildi. İşlenebilir aday yok.

Not (hata değil): `tarama_genis.py:387-424` (`guc`) etkiyi F'ye ekliyor. Z'ye eklenince güç %34 değil %14.

## Açık kalanlar
- Küçük hisseler (dv < 10 mn $) bilerek dışarıda.
- Kapanış girişi, öncünün kapanış hareketini emir anında bildiğini varsayıyor (15:50 vekili sınanmadı).
- Güç -> para hesabında ham oynaklık kullanıldı; getiri %15-20 fazla tahmin edilmiş olabilir.
