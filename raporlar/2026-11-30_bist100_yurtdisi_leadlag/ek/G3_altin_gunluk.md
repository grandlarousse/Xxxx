# G3 · Altın kolu, günlük: 24 birincil kural (D1–D9) ve betimsel analiz

_30.11.2026 · kod/veri ajanı · şartname notlar/YONTEM_altin_v2.md (DONDURULDU) · betikler kod/altin_gunluk/ · sonuçlar ek/altin_res/g3_* · yatırım tavsiyesi değildir_

## Kısa sonuç
- **24 günlük kuralın hiçbiri "kullanılabilir" değil.**
  - Hiçbir kuralda IS t ≥ 2 yok. En güçlü sonuç D2_c05: IS t −1,97. Bu, kural yönünün tersine zayıf bir dönüş demek: GLD yükselince ertesi gün SPY gün içinde düşüyor. OOS'ta bu ilişki tersine dönüyor (t +1,16).
  - Kısmi BH q 24 kuralın hepsinde 0,94. BY q 1. Muhafazakâr p ile (HAC, kaydırma ve bootstrap p'lerinin en büyüğü) BH q 0,95.
- **Günlük öncülük yok.** Granger testi her yönde ve her dönemde anlamsız. Bu, beklentiyle uyumlu.
- **Aykırı bulgu: aynı gün "güvenli liman" tepkisi görülmüyor.**
  - S&P'nin en kötü %5 günlerinde GLD aynı gün ortalama −24 bps (175 epizot, %95 GA −50…+2).
  - En kötü %1 günlerinde −58 bps (33 epizot, GA −140…+23).

## Uygulama
- **Veri ve dönem.** 2005-01-03 → 2026-11-27. GLD ve SPY düzeltilmiş kapanış; açılış adj/c oranıyla düzeltildi. Sinyal ^GSPC'den.
- **Kontrol değişkenleri.** FRED DFII10 ve T10YIE (HTTP 200, ilk denemede) ile DXY (15:00 ET).
- **Zamanlama.** Sinyal t'de 16:00 ET kapanışında, giriş t+1 açılışında, çıkış t+h kapanışında. İşlemler örtüşmüyor.
- **z hesabı.** z = r / EWMA σ (λ = 0,94, t−1'e kadar).
- **Dışlanan günler.** Yarım günler (47; panelle birebir) ve tatil dönüşleri (204), sinyal ya da giriş günü olamaz.
- **Maliyet.** Her pozisyon değişiminde 2 bps, stres senaryosunda 4 bps. D8'de iki bacağa kesildi.
- **İstatistik.**
  - t: takvim-günlük net P&L üzerinde HAC; gecikme = ufuk.
  - Null'lar: tam gün dairesel kaydırma (1000 tekrar, ±5 gün dışlandı) ve durağan blok bootstrap (2000 tekrar, blok 5 gün).
  - Rastgele sinyal kıyası: aynı işlem sayısı ve uzun oranı.
  - Alfa t: net P&L'nin dayanak getirisine regresyonundan.
  - DSR: N = 250, SR₀ = 0,61 (yıllık).
- **Hesaptan önce sabitlenen yorumlar.** Şartname bunları açık bırakıyordu.
  - D8: eşik |z| > 1, k = σ_SPY/σ_GLD (IS) = 0,990, Cuma sinyali, haftalık tutma.
  - D7: işlem yönü sinyal yönü, p iki yönlü.
  - BH girdisi IS HAC p'si.
  - "Etki yok" etiketi: MDE ≤ 10 bps/işlem ise. Değilse "güç yetersiz".
- **Yeniden hesap.** D1_c05 ve D5_h3 ham dosyalardan ayrı kodla hesaplandı; sonuç birebir (1548 / 0,388 ve 102 / −10,669). Bu, şartnamedeki bağımsız yeniden üretim yerine geçmez.

## Birincil kurallar (Tablo 1–2)
- **D1/D2:** |t| ≤ 1,97. MDE 7–10 bps, yani etki varsa görülebilirdi: "etki yok".
- **D4_c05:** OOS +12,4 bps (t 1,77), ama IS −0,7 bps. Karar kuralından geçmiyor.
- **D5 (S&P z < −2 → GLD al):** IS t −1,14 / −0,45 / +0,70. Şoktan sonraki açılışta altın almak kazandırmıyor.
- **D6_h1:** OOS −24,7 bps (t −2,46, alfa t −2,32). Kural yönünün tersine: güçlü S&P günlerinden sonra altın yükselmiş. IS t −0,20 olduğu için yalnız keşif bilgisi. Aynı durum D9_D1 için de geçerli (OOS t −2,25).
- **D7, D8:** IS |t| ≤ 0,69.
- **Stres maliyeti ve sıçrama hariç sürüm** (ex-ante: açılış boşluğu > 5σ olan girişler atlandı): hiçbir etiketi değiştirmiyor.
- **Uzun ve kısa taraf:** IS'te |t| ≥ 2 olan taraf yok. OOS'ta D4_c05 uzun (t 2,64) ve D3_c05 kısa (t −2,05) çıkıyor; ikisinin de IS karşılığı yok.

## Kıyaslar ve null
- **Her zaman uzun GLD, açılış → kapanış:** IS −3,0 bps (t −1,86). Altının getirisi gece oluşuyor.
- **Al-tut GLD:** OOS +4,5 bps/gün (t 2,13).
- **Kaydırma null'u:** ortalaması |μ| ≤ 0,26 bps/gün, yani trend kuralları alfa gibi göstermiyor. En küçük p 0,107.
- **Rastgele sinyal kıyası:** en küçük p 0,06 (D6_h3).

## Betimsel
- **Korelasyon ve beta.**
  - Tüm dönem ρ 0,08, β 0,08. IS 0,05, OOS1 0,07, OOS2 0,20.
  - Yıllık ρ −0,33 (2016) ile +0,44 (2026) arasında.
  - 250 günlük korelasyon bugün 0,43; serinin tepesi 0,445. 60 günlük tepe 0,81 (24.06.2026).
- **Rejimler:** 2008 0,00 · 2011 −0,02 · 2013 0,18 · 2020-03 0,20 · 2022 0,20 · 2024–26 0,26 · 2026-03 0,44 (β 0,92).
- **Kısmi korelasyon (DXY, ΔDFII10, ΔT10YIE kontrollü):**
  - 2022: ham 0,20 → kısmi −0,14. Yani 2022'deki bağ dolar ve reel faiz kanalından geliyor.
  - 2024–26: 0,25. Kontrollere dayanıklı.
  - 2 günlük getiriyle tüm dönem −0,02.
- **Güvenli liman, +15 gün:** ortalama +67 bps, koşulsuz +57 bps'ten ayırt edilemiyor.
- **Teminat satışı dönemleri:**
  - 19.02–23.03.2020: S&P −%41 (log), GLD −%3,7.
  - Mart 2026: S&P −%5,2, GLD −%11,7. Bu ayda kuyruk günü yok, bu yüzden epizot listesine girmiyor.
  - Teminat epizotlarında (n = 2) GLD sonraki günlerde düşüyor: %1 eşiğinde +1 gün −293 bps.
- **Çapraz korelasyon:** IS'te k = ±1 için ±0,05 (se ≈ 0,02). OOS'ta tekrar etmiyor.
- **Granger:** en küçük p 0,074 (IS, S&P → GLD). OOS'ta p ≥ 0,14.

## Güç
- IS'te saptanabilir en küçük etki yıllık SR 0,81.
- İşlem başına MDE:
  - D1/D2: 7–10 bps
  - D3/D4: 18–25 bps
  - D5–D7: 29–104 bps
  - D8: 53–56 bps
- Olay kurallarında ve haftalık kurallarda sonuç "etki yok" değil, "güç yetersiz".

## İkincil aile (yalnız doğrulama)
- **D2 ters yön:** D2[QQQ]_c1 (t −2,29), D2[DIA]_c05 (t −2,11) ve D2[DIA]_c1 (t −2,02), birincildeki ters dönüşle uyumlu. Hiçbiri OOS'ta tekrar etmiyor.
- **VIX > 30 bölmesi:** D1_c05 IS +29,1 bps (t 2,15), OOS t 0,59. Keşif bilgisi.

## Açık kalanlar
- **Birleşik 40 kurallık BH** ana ajanda. Günlük p'lerin en küçüğü 0,049; birleşik ailede hiçbir günlük kural q ≤ 0,10'a inemez.
- **Doğrulanmayan iki gün:** 05.11.2026 (−445 bps) ve 20.11.2026 (−377 bps) ^GSPC kapanışları başka kaynakla kontrol edilmedi. G2, 05.11 için veri hatası şüphesi bildirmişti.
- **DXY'nin 16:00 sürümü:** 2024+ için snap1600_DXY ile tekrar yapılmadı.

## Tablo 1 · Birincil günlük kurallar (net = 2 bps sonrası, işlem başına; t = HAC; DSR N=250; MDE = IS'te %80 güçle saptanabilir en küçük etki)

| Kural | IS n | IS net bps | IS t | OOS n | OOS net bps | OOS t | t 17–21 / 22–26 | alfa t (IS) | BH q (kısmi) | DSR | MDE bps | Etiket |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1_c05 | 1548 | 0,4 | 0,16 | 1278 | 1,4 | 0,70 | 0,21 / 0,75 | 0,15 | 0,94 | 0,03 | 7 | etki yok |
| D2_c05 | 1573 | -4,7 | -1,97 | 1298 | 2,7 | 1,16 | 1,13 / 0,53 | -2,01 | 0,94 | 0,00 | 7 | etki yok |
| D1_c1 | 835 | 0,2 | 0,08 | 664 | 1,2 | 0,41 | 1,46 / -0,77 | 0,14 | 0,94 | 0,02 | 9 | etki yok |
| D2_c1 | 775 | -5,8 | -1,66 | 654 | -0,2 | -0,06 | 0,53 / -0,57 | -1,67 | 0,94 | 0,00 | 10 | etki yok |
| D3_c05 | 764 | 1,4 | 0,19 | 635 | -4,0 | -0,61 | -0,64 / -0,31 | 0,21 | 0,94 | 0,03 | 21 | güç yetersiz |
| D4_c05 | 779 | -0,7 | -0,11 | 639 | 12,4 | 1,77 | 1,01 / 1,53 | -0,21 | 0,94 | 0,01 | 18 | güç yetersiz |
| D3_c1 | 538 | 5,8 | 0,65 | 417 | -3,0 | -0,39 | 0,17 / -0,59 | 0,76 | 0,94 | 0,07 | 25 | güç yetersiz |
| D4_c1 | 531 | 4,7 | 0,58 | 437 | 7,8 | 0,89 | 1,64 / -0,46 | 0,54 | 0,94 | 0,06 | 22 | güç yetersiz |
| D5_h1 | 113 | -12,5 | -1,14 | 89 | -11,5 | -1,10 | -1,41 / 0,04 | -1,32 | 0,94 | 0,00 | 31 | güç yetersiz |
| D5_h3 | 102 | -10,7 | -0,45 | 80 | -17,0 | -0,76 | -0,94 / -0,17 | -0,99 | 0,94 | 0,01 | 66 | güç yetersiz |
| D5_h5 | 91 | 22,5 | 0,70 | 71 | 4,3 | 0,14 | -0,79 / 0,84 | 0,20 | 0,94 | 0,08 | 91 | güç yetersiz |
| D6_h1 | 64 | -2,1 | -0,20 | 50 | -24,7 | -2,46 | -2,00 / -1,44 | -0,05 | 0,94 | 0,01 | 29 | güç yetersiz |
| D6_h3 | 63 | 30,5 | 0,93 | 48 | -23,9 | -1,27 | -0,91 / -0,89 | 1,27 | 0,94 | 0,12 | 91 | güç yetersiz |
| D6_h5 | 62 | 16,7 | 0,45 | 47 | -18,5 | -0,61 | -0,35 / -0,50 | 0,96 | 0,94 | 0,04 | 104 | güç yetersiz |
| D7_neg_h1 | 92 | -1,6 | -0,13 | 73 | 0,9 | 0,08 | -0,87 / 0,90 | 0,21 | 0,94 | 0,01 | 34 | güç yetersiz |
| D7_neg_h3 | 85 | -2,1 | -0,11 | 65 | -18,7 | -0,67 | 0,23 / -1,02 | 0,39 | 0,94 | 0,01 | 53 | güç yetersiz |
| D7_pos_h1 | 72 | -4,5 | -0,35 | 73 | 3,2 | 0,26 | 0,58 / -0,20 | -0,61 | 0,94 | 0,01 | 37 | güç yetersiz |
| D7_pos_h3 | 69 | 9,3 | 0,35 | 68 | 20,9 | 0,89 | 1,04 / 0,02 | -0,05 | 0,94 | 0,04 | 75 | güç yetersiz |
| D8_w20_mr | 337 | -8,2 | -0,43 | 284 | 6,8 | 0,38 | 0,55 / 0,04 | -0,72 | 0,94 | 0,01 | 53 | güç yetersiz |
| D8_w20_mom | 337 | 4,2 | 0,22 | 284 | -10,4 | -0,59 | -0,71 / -0,17 | 0,50 | 0,94 | 0,03 | 53 | güç yetersiz |
| D8_w60_mr | 339 | -13,7 | -0,69 | 283 | -2,4 | -0,14 | -0,12 / -0,07 | -1,07 | 0,94 | 0,00 | 56 | güç yetersiz |
| D8_w60_mom | 339 | 11,6 | 0,58 | 283 | 0,3 | 0,02 | 0,03 / -0,00 | 0,96 | 0,94 | 0,06 | 56 | güç yetersiz |
| D9_D1 | 626 | -2,7 | -0,71 | 525 | -6,6 | -2,25 | -2,51 / -0,89 | -0,74 | 0,94 | 0,00 | 11 | güç yetersiz |
| D9_D2 | 574 | -4,6 | -1,11 | 509 | 0,9 | 0,23 | -0,60 / 0,78 | -1,27 | 0,94 | 0,00 | 12 | güç yetersiz |

## Tablo 2 · Uzun/kısa ayrımı, stres maliyeti (4 bps) ve sıçrama hariç sürüm

| Kural | IS uzun n / bps / t | IS kısa n / bps / t | OOS uzun bps / t | OOS kısa bps / t | stres 4 bps IS / OOS | sıçrama hariç t IS / OOS |
|---|---|---|---|---|---|---|
| D1_c05 | 828 / -1,6 / -0,50 | 720 / 2,7 / 0,76 | 1,3 / 0,57 | 1,4 / 0,43 | -1,6 / -0,6 | 0,18 / 0,70 |
| D2_c05 | 835 / -5,8 / -1,70 | 738 / -3,5 / -1,05 | 2,0 / 0,63 | 3,5 / 0,98 | -6,7 / 0,7 | -1,97 / 1,16 |
| D1_c1 | 432 / -3,4 / -0,84 | 403 / 4,2 / 0,88 | 0,6 / 0,19 | 1,8 / 0,37 | -1,8 / -0,8 | 0,10 / 0,41 |
| D2_c1 | 403 / -7,4 / -1,53 | 372 / -4,1 / -0,81 | -3,7 / -0,77 | 3,4 / 0,68 | -7,8 / -2,2 | -1,66 / -0,06 |
| D3_c05 | 413 / 1,6 / 0,17 | 351 / 1,1 / 0,10 | 9,0 / 1,13 | -21,5 / -2,05 | -0,6 / -6,0 | 0,23 / -0,61 |
| D4_c05 | 428 / 2,7 / 0,30 | 351 / -4,9 / -0,51 | 24,5 / 2,64 | -1,1 / -0,11 | -2,7 / 10,4 | -0,11 / 1,77 |
| D3_c1 | 275 / 7,4 / 0,62 | 263 / 4,3 / 0,32 | 3,7 / 0,41 | -12,3 / -0,95 | 3,8 / -5,0 | 0,70 / -0,39 |
| D4_c1 | 268 / 5,3 / 0,46 | 263 / 4,0 / 0,36 | 17,1 / 1,53 | -2,8 / -0,22 | 2,7 / 5,8 | 0,58 / 0,89 |
| D5_h1 | 113 / -12,5 / -1,14 | 0 / – / – | -11,5 / -1,10 | – / – | -14,5 / -13,5 | -1,14 / -1,10 |
| D5_h3 | 102 / -10,7 / -0,45 | 0 / – / – | -17,0 / -0,76 | – / – | -12,7 / -19,0 | -0,45 / -0,76 |
| D5_h5 | 91 / 22,5 / 0,70 | 0 / – / – | 4,3 / 0,14 | – / – | 20,5 / 2,3 | 0,70 / 0,14 |
| D6_h1 | 0 / – / – | 64 / -2,1 / -0,20 | – / – | -24,7 / -2,46 | -4,1 / -26,7 | -0,27 / -2,46 |
| D6_h3 | 0 / – / – | 63 / 30,5 / 0,93 | – / – | -23,9 / -1,27 | 28,5 / -25,9 | 0,89 / -1,27 |
| D6_h5 | 0 / – / – | 62 / 16,7 / 0,45 | – / – | -18,5 / -0,61 | 14,7 / -20,5 | 0,45 / -0,61 |
| D7_neg_h1 | 0 / – / – | 92 / -1,6 / -0,13 | – / – | 0,9 / 0,08 | -3,6 / -1,1 | -0,13 / 0,08 |
| D7_neg_h3 | 0 / – / – | 85 / -2,1 / -0,11 | – / – | -18,7 / -0,67 | -4,1 / -20,7 | -0,11 / -0,67 |
| D7_pos_h1 | 72 / -4,5 / -0,35 | 0 / – / – | 3,2 / 0,26 | – / – | -6,5 / 1,2 | -0,35 / 0,26 |
| D7_pos_h3 | 69 / 9,3 / 0,35 | 0 / – / – | 20,9 / 0,89 | – / – | 7,3 / 18,9 | 0,35 / 0,89 |
| D8_w20_mr | 168 / 3,2 / 0,10 | 169 / -17,7 / -0,81 | 25,6 / 0,80 | -7,0 / -0,38 | -10,2 / 4,9 | – / – |
| D8_w20_mom | 169 / 15,6 / 0,71 | 168 / -5,5 / -0,18 | 5,1 / 0,28 | -27,8 / -0,87 | 2,2 / -12,3 | – / – |
| D8_w60_mr | 154 / -15,7 / -0,43 | 185 / -11,1 / -0,54 | 10,4 / 0,30 | -11,0 / -0,64 | -14,7 / -3,4 | – / – |
| D8_w60_mom | 185 / 10,0 / 0,49 | 154 / 14,6 / 0,40 | 10,0 / 0,58 | -11,5 / -0,34 | 10,5 / -0,7 | – / – |
| D9_D1 | 320 / -6,9 / -1,23 | 306 / 1,7 / 0,35 | -7,4 / -1,64 | -5,8 / -1,50 | -4,7 / -8,6 | -0,73 / -2,25 |
| D9_D2 | 302 / -6,7 / -1,10 | 272 / -2,3 / -0,40 | -2,5 / -0,46 | 4,3 / 0,77 | -6,6 / -1,1 | -1,11 / 0,23 |

Dosyalar (ek/altin_res/): g3_kurallar_gunluk.csv (tüm sütunlar), g3_is_p.csv, g3_kiyas_gunluk.csv, g3_ikincil_gunluk.csv, g3_yillik_korelasyon.csv, g3_rejim_korelasyon.csv, g3_kismi_korelasyon.csv, g3_guvenli_liman.csv, g3_guvenli_liman_epizotlar.csv, g3_capraz_korelasyon.csv, g3_granger.csv, g3_kayan_korelasyon.png, g3_meta.json.
