# B2 · Günlük rotalar: doğrulayıcı aile (30 test, F_XU030), R5 gösterimi, spot bilgi

_30.11.2026 · şartname YONTEM_v2 (DONDURULDU) · kod `kod/b2_rotalar/` · sonuçlar `ek/b2_res/` · yatırım tavsiyesi değildir_

## Kısa sonuç
- **Kullanılabilir kural yok; aday da yok.** IS'te 4 varyant seçildi (T06, T09, T10, T19); OOS'ta hiçbiri anlamlı değil (OOS t 0,34–0,84, Holm p ≥ 0,80). Kural kartı yazılmadı.
- Romano–Wolf (iki yönlü, dairesel kaydırma, 1000 tekrar) en küçük p: T10 0,10. Tek yönlü sürümde T10 0,052, T09 0,073; ikisi de OOS'ta çöktü.
- **ES gece artığı açılıştan sonra kalıntı taşımıyor** (T01/T02 tam dönem t 1,04/0,96, OOS 0,23/0,40). Önceki bulguyla uyumlu.
- **Aykırı sonuç (gizlenmedi):** Fung-Lam-Lam karşı kuralı (T27–T30) ters işaret verdi. Gap'e karşı işlem işlem başına -12,5 bps brüt kaybettirdi (yön t -2,13); yani gap gün içinde dönmedi, hafifçe sürdü. Bu, ön kayıtlı işarete göre "doğru işaret" değil; IS'te seçilemez. Devam yönlü kural sonradan bakıldığı için yalnız gözlemdir. OOS'ta t -0,68, yani zayıf. dev ile yalnız gap neredeyse aynı: ES'nin ima ettiği gap'ten sapma ek bilgi taşımıyor.
- **ASIA_on'un IS gücü eski açılış mekanizmasına bağlı.** 2022-09-23 öncesi açılış = ilk sürekli işlem (06:30 UTC). O dönemde net10 12,4/26,4 bps; açılış seansından sonra -8,8/-8,6 bps. Spot sürümde (müzayede açılışı, spot τ) t yalnız 0,74/1,11.

## Uygulama ve yorum kararları (belgelenmiş)
1. **Sızma birim testi geçti** (33/33 kontrol, `b2_birim_testi_sizma.csv`). D0 sonrasını bozmak D0 ve öncesindeki sinyali ve z'yi değiştirmiyor. D0 günü açılıştan sonra öğrenilen veriyi bozmak R1 sinyalini değiştirmiyor. β: geçmiş 250 geçerli gözlem (en az 120), s < D. σ: aynı, o gün hariç.
2. **Kur (TUR_res):** F_USDTRY ön vade uzlaşma getirisi + taşıma. Taşıma aynı günün iki vadesinden çıkarıldı: ln(F₂/F₁)/gün farkı, 10 günlük medyan, bir gün gecikmeli. Medyan yıllık %21,3. TLREF/politika faizi indirilmedi, çünkü vade yapısı aynı bilgiyi piyasadan veriyor. Duyarlılık için TRY=X panel satırı D kullanıldı (00:00 UTC, TUR penceresiyle örtüşür). Sonuç değişmedi: TUR testlerinin hiçbiri iki kaynakta birden t ≥ 2 değil (`b2_tur_kur_duyarlilik.csv`). T26 tam dönem t 2,11 iken TRY=X ile 1,08.
3. **Vadeli ASIA_on:** Tayvan ve Sidney her zaman, Tokyo 2024-11-05 öncesi. **Seul hiç alınmadı.** KOSPI 2016-08-01'den beri 15:30 KST (06:30 UTC) kapanıyor; vadeli τ (06:20, öncesinde 06:30) anında bilinmiyor. Şartnamedeki "2024-11-05'ten beri Seul yok" ifadesi Seul için ileriye bakma yaratırdı. Spot τ (06:40) dört piyasayı da içerir.
4. **R4 "t−2..t":** Panel satırları t−2..t, yani uzlaşma t'de bilinen son üç gece. §1'deki ES_res_t (ABD t kapanışı) uzlaşma t'de bilinmiyor.
5. Yurt dışı kapanış olmayan pencerede (ABD tatili) sinyal NaN; −β·XU100_cc kalıntısı sahte sinyal üretmesin diye.
6. **İşlemler:** pos = e·sign(z)·1{|z|>c}. e = +1, karşı kuralda −1. Örtüşmeyen işlem; h = 3'te açgözlü seçim. Çok günlü tutuşta D+1..D+3 aynı kontrat olmalı (roll atlanır). 2023-02-08…14 (işlem yok) ve 21 yarım gün dışlandı. Yarım günlerde F hacmi normalin medyan %33'ü; bu, arife takvimini doğruluyor.
7. **İstatistik:** HAC (Newey–West) gecikmesi = ufuk, işlem düzeyinde. RW ana p iki yönlü (muhafazakâr); tek yönlü de CSV'de. BH ikincil: q < 0,10 olan testler T09, T10 (q 0,085); RW ile aynı tablo, OOS'ta çöküyorlar.
8. **Olay dışlama:** 2018-08, 2021-12, 2023-02, 2025-03-19/21. "2026 fon krizi"nin tarihi şartnamede yok; vekil olarak 2026'nın en büyük 5 |getiri| günü alındı (2026-05-21, 2026-09-16, 2026-05-22, 2026-04-08, 2026-06-15).
9. **Dolum:** Uzlaşma yerine kapanış fiyatıyla sonuçlar `b2_kesitler_dolum.csv`'de. R1'de sonuç değişmiyor (T09/T10 t 2,64/2,78). R2/R4'te kapanış fiyatıyla net değerler çok oynuyor (ör. T17 net10 7,9 → -38,3). Anlamlı hâle gelen test yok: R2/R4'te en büyük |t| 1,85. 2022-09 sonrası "ilk sürekli işlem" fiyatı bültende yok (açılış alanı = müzayede fiyatı). Bu yüzden 2022-09 öncesi dönem bu varyantın yerine geçiyor.
10. **Kapasite (R1, açılış seansı, 2022-09-23+):** Medyan os_qty 95,5 kontrat. %10'u ≈ 9,6 kontrat ≈ 0,97 mn TL; alt çeyrekte 4,9 kontrat. Kontrat ≈ 137,9 bin TL. R2/R4 için uzlaşma penceresi hacmi verisi yok.
11. Bağımsız yeniden üretim ve çürütme turu yapılmadı; OOS'u geçen aday olmadığı için gerekmedi.

## 30 testin tablosu (bps; net10 = brüt − 10 bps gidiş-dönüş; başabaş = tam dönem brüt bps/işlem)
| # | rota | sinyal | işlem | c | n IS/OOS | t IS | t OOS | net10 IS | net10 OOS | başabaş | RW p | seçildi | Holm p | etiket |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | R1 | ES_res | açılış→uzlaşma | 0,5 | 554/630 | 1,34 | 0,23 | 0,6 | -8,1 | 5,9 | 0,98 | – | – | kullanılamaz |
| T02 | R1 | ES_res | açılış→uzlaşma | 1,0 | 255/311 | 0,97 | 0,40 | 3,5 | -5,3 | 8,7 | 0,98 | – | – | kullanılamaz |
| T03 | R1 | TUR_res | açılış→uzlaşma | 0,5 | 437/473 | 0,71 | -2,36 | -2,9 | -32,9 | -8,5 | 0,97 | – | – | kullanılamaz |
| T04 | R1 | TUR_res | açılış→uzlaşma | 1,0 | 205/164 | 0,98 | -1,51 | 6,7 | -36,3 | -2,4 | 1,00 | – | – | kullanılamaz |
| T05 | R1 | EEM_res | açılış→uzlaşma | 0,5 | 648/666 | 0,78 | 0,57 | -5,0 | -5,7 | 4,7 | 0,98 | – | – | kullanılamaz |
| T06 | R1 | EEM_res | açılış→uzlaşma | 1,0 | 295/343 | 2,10 | 0,84 | 11,5 | -1,5 | 14,5 | 0,61 | evet | 0,80 | kullanılamaz |
| T07 | R1 | EU_res | açılış→uzlaşma | 0,5 | 623/646 | 1,00 | 1,26 | -3,8 | -0,3 | 8,0 | 0,86 | – | – | kullanılamaz |
| T08 | R1 | EU_res | açılış→uzlaşma | 1,0 | 296/315 | 1,30 | 1,50 | 1,6 | 6,4 | 14,0 | 0,63 | – | – | kullanılamaz |
| T09 | R1 | ASIA_on | açılış→uzlaşma | 0,5 | 623/689 | 3,70 | 0,45 | 14,6 | -7,0 | 13,3 | 0,13 | evet | 0,85 | kullanılamaz |
| T10 | R1 | ASIA_on | açılış→uzlaşma | 1,0 | 276/326 | 3,51 | 0,57 | 30,1 | -4,5 | 21,4 | 0,10 | evet | 0,85 | kullanılamaz |
| T11 | R2 | ASIA_day | uzlaşma→açılış+1 | 0,5 | 652/683 | -1,38 | 0,72 | -11,5 | -8,2 | 0,2 | 1,00 | – | – | kullanılamaz |
| T12 | R2 | ASIA_day | uzlaşma→açılış+1 | 1,0 | 314/286 | -1,90 | -0,46 | -13,6 | -12,1 | -2,9 | 0,97 | – | – | kullanılamaz |
| T13 | R2 | ASIA_day | uzlaşma→uzlaşma+1 | 0,5 | 652/683 | -0,25 | 1,04 | -11,5 | -2,3 | 3,2 | 0,99 | – | – | kullanılamaz |
| T14 | R2 | ASIA_day | uzlaşma→uzlaşma+1 | 1,0 | 314/286 | 1,30 | 0,46 | 1,0 | -4,2 | 8,5 | 0,97 | – | – | kullanılamaz |
| T15 | R2 | ES_res (t−1, bayat) | uzlaşma→uzlaşma+1 | 0,5 | 551/626 | -0,20 | 0,50 | -11,5 | -5,9 | 1,5 | 1,00 | – | – | kullanılamaz |
| T16 | R2 | ES_res (t−1, bayat) | uzlaşma→uzlaşma+1 | 1,0 | 253/310 | -0,47 | 0,98 | -16,0 | 1,4 | 3,6 | 1,00 | – | – | kullanılamaz |
| T17 | R2 | ES_res (t−1, bayat) | uzlaşma→uzlaşma+3 | 0,5 | 268/289 | 1,50 | 0,53 | 15,1 | 1,3 | 17,9 | 0,97 | – | – | kullanılamaz |
| T18 | R2 | ES_res (t−1, bayat) | uzlaşma→uzlaşma+3 | 1,0 | 145/178 | 1,21 | 1,07 | 25,6 | 17,6 | 31,2 | 0,86 | – | – | kullanılamaz |
| T19 | R4 | ES3 | uzlaşma→uzlaşma+1 | 0,5 | 585/598 | 2,25 | 0,34 | 5,1 | -7,2 | 8,9 | 0,84 | evet | 0,85 | kullanılamaz |
| T20 | R4 | ES3 | uzlaşma→uzlaşma+1 | 1,0 | 264/305 | 0,71 | -0,33 | -2,3 | -13,7 | 1,6 | 1,00 | – | – | kullanılamaz |
| T21 | R4 | ES3 | uzlaşma→uzlaşma+3 | 0,5 | 251/273 | 1,28 | -0,57 | 15,8 | -21,2 | 6,5 | 1,00 | – | – | kullanılamaz |
| T22 | R4 | ES3 | uzlaşma→uzlaşma+3 | 1,0 | 127/146 | 0,24 | -0,10 | -5,6 | -12,7 | 0,6 | 1,00 | – | – | kullanılamaz |
| T23 | R4 | TUR3 | uzlaşma→uzlaşma+1 | 0,5 | 414/403 | 0,66 | 1,02 | -4,0 | 1,0 | 8,5 | 0,97 | – | – | kullanılamaz |
| T24 | R4 | TUR3 | uzlaşma→uzlaşma+1 | 1,0 | 179/166 | 0,24 | 1,50 | -6,3 | 16,9 | 14,9 | 0,97 | – | – | kullanılamaz |
| T25 | R4 | TUR3 | uzlaşma→uzlaşma+3 | 0,5 | 206/199 | 1,30 | -0,44 | 19,0 | -20,6 | 9,6 | 1,00 | – | – | kullanılamaz |
| T26 | R4 | TUR3 | uzlaşma→uzlaşma+3 | 1,0 | 111/98 | 1,82 | 1,14 | 45,6 | 22,1 | 44,6 | 0,53 | – | – | kullanılamaz |
| T27 | R1K | dev karşı | açılış→uzlaşma | 0,5 | 512/481 | -2,36 | -0,78 | -29,0 | -17,7 | -13,6 | 0,53 | – | – | kullanılamaz |
| T28 | R1K | dev karşı | açılış→uzlaşma | 1,0 | 239/177 | -0,92 | -0,75 | -22,9 | -23,6 | -13,2 | 0,97 | – | – | kullanılamaz |
| T29 | R1K | gap karşı | açılış→uzlaşma | 0,5 | 629/478 | -2,45 | -0,68 | -26,7 | -16,9 | -12,5 | 0,53 | – | – | kullanılamaz |
| T30 | R1K | gap karşı | açılış→uzlaşma | 1,0 | 298/189 | -0,98 | -0,80 | -21,0 | -26,0 | -12,9 | 0,97 | – | – | kullanılamaz |

Kıyaslar `b2_aile30.csv`'de: her gün uzun (aynı pencere) `always_long_bps_all`, yön isabeti ve taban oranı `hit_all`/`base_hit_all`, en büyük düşüş `mdd10_pct_all`, yıllara göre zamanlama değeri `tv_by_year`. Rastgele long/short kıyası (2p−1)·E[r] her testte 1,3 bps'nin altında.

## IS'te seçilenler ve OOS Holm
| # | IS t | OOS t | OOS tek yönlü p | Holm p | OOS net10 | ön/son açılış net10 | tv OOS yıl + | geçen kriter |
|---|---|---|---|---|---|---|---|---|
| T06 EEM_res c1,0 | 2,10 | 0,84 | 0,201 | 0,80 | -1,5 | 4,4 / 4,7 | 60% | 2/7 |
| T09 ASIA_on c0,5 | 3,70 | 0,45 | 0,328 | 0,85 | -7,0 | 12,4 / -8,8 | 100% | 3/7 |
| T10 ASIA_on c1,0 | 3,51 | 0,57 | 0,284 | 0,85 | -4,5 | 26,4 / -8,6 | 80% | 3/7 |
| T19 ES3 c0,5 | 2,25 | 0,34 | 0,368 | 0,85 | -7,2 | 1,6 / -5,0 | 80% | 3/7 |

Hiçbir seçilen test OOS Holm ölçütünü geçmedi. Etiket: 30 testin hepsi **kullanılamaz**. Gerekçe: OOS'ta anlamlı değil ve/veya 10 bps sonrası net ≤ 0. En iyi 10 işlem çıkarılınca OOS net10 her testte negatif.

## R5: kullanıcının ham kuralı (gösterim, işlenemez)
"S&P t günü yükseldiyse BIST t kapanışında al, t+1 kapanışında sat." S&P t günü 20:00/21:00 UTC'de kapanır, BIST ise 15:10 UTC'de. Yani kural, alım anında henüz olmamış bir bilgiyi kullanıyor.

| sürüm | n | brüt bps/işlem | t | isabet | net10 bps | her gün uzun bps | yıllık log % (brüt / net10) |
|---|---|---|---|---|---|---|---|
| R5 ham: S&P t↑ → XU100 kapanış t→t+1 (İLERİYE BAKAR) | 1273 | 22,4 | 4,90 | 58% | 12,4 | 10,6 | 29,4 / 16,3 |
| ayrıştırma: aynı günlerin gece/gap payı (kapanış t→açılış t+1) | 1273 | 31,4 | 16,88 | 81% | 21,4 | 20,1 | 41,1 / 28,0 |
| ayrıştırma: gün-içi payı (açılış t+1→kapanış t+1) = S&P'yi bildikten sonra işlenebilir kısım | 1273 | -8,9 | -2,17 | 48% | -18,9 | -9,5 | -11,7 / -24,8 |
| İşlenebilir bayat: S&P t−1↑ → XU100 kapanış t→t+1 | 1272 | 14,3 | 3,30 | 55% | 4,3 | 10,6 | 18,7 / 5,6 |
| R5 ham al/sat (ileriye bakar) | 2342 | 13,8 | 4,05 | 54% | 3,8 | 10,6 | 33,3 / 9,2 |
| F_XU030 ham: S&P t↑ → uzlaşma t→t+1 (İLERİYE BAKAR) | 1254 | 12,7 | 2,63 | 53% | 2,7 | 2,1 | 16,3 / 3,4 |
| F ayrıştırma: uzlaşma t→açılış t+1 | 1254 | 13,3 | 9,91 | 68% | 3,3 | 5,4 | 17,2 / 4,3 |
| F ayrıştırma: açılış t+1→uzlaşma t+1 (işlenebilir kısım) | 1269 | -0,0 | -0,01 | 50% | -10,0 | -3,2 | -0,0 / -13,1 |
| F işlenebilir bayat: S&P t−1↑ → uzlaşma t→t+1 | 1256 | 7,6 | 1,58 | 51% | -2,4 | 2,3 | 9,8 / -3,1 |
| R5 ham IS | 657 | 14,9 | 2,73 | 58% | 4,9 | 6,9 | 20,3 / 6,6 |
| R5 işlenebilir (açılış t+1→kapanış) IS | 657 | -12,4 | -2,53 | 48% | -22,4 | -11,0 | -16,9 / -30,6 |
| R5 ham OOS | 616 | 30,5 | 4,10 | 57% | 20,5 | 14,2 | 38,4 / 25,8 |
| R5 işlenebilir (açılış t+1→kapanış) OOS | 616 | -5,2 | -0,78 | 47% | -15,2 | -8,0 | -6,6 / -19,2 |
| R5 ham, TL taşıması (r−q) düşülmüş (İLERİYE BAKAR) | 1271 | 13,8 | 3,03 | 55% | 3,8 | 2,1 | 18,1 / 5,0 |
| İşlenebilir bayat, TL taşıması düşülmüş | 1270 | 6,1 | 1,41 | 53% | -3,9 | 2,1 | 8,0 / -5,1 |

Neden harika görünüyor:
- (i) **Getirinin tamamı gece gap'inde.** Spot gap payı +31,4 bps (t 16,9, isabet %81). Bu fiyat, S&P'yi öğrendiğiniz anda çoktan oluşmuş oluyor.
- (ii) Bilgiyi öğrendikten sonra işlenebilen kısım, yani açılış t+1 → kapanış, **-8,9 bps**. F_XU030'da -0,03 bps.
- (iii) **Spot getiride TL drift'i var.** Her gün uzun 10,6 bps/gün. Taşıma (r−q) düşülünce ham kural 13,8 bps'ye iniyor.
- **Bilinen bilgiyle yapılan bayat sürüm** (S&P t−1): taşıma düşülmüş 6,1 bps, t 1,41; F_XU030'da net10 -2,4 bps. Artıklaştırılmış hâli T15/T16'dır; t 0,27/0,42.

## Spot XU100 (bilgi amaçlı; keşif ailesinde sayıldı)
TL taşıması F_XU030 bazından (r−q) çıkarıldı: ln(F/XU030)/vadeye gün, 20 günlük medyan, bir gün gecikmeli. Yıllık medyanlar: 2017 %11,2, 2018 %14,9, 2019 %19,7, 2020 %3,3, 2021 %11,5, 2022 %28,3, 2023 %29,4, 2024 %36,9, 2025 %32,2, 2026 %26,0. Baz, teorik değerin altında işlediği için bu oran TLREF'in altında kalabilir; düşülen faiz bu yüzden muhafazakâr değil, iyimser. R1 gün-içidir, faiz düşülmez. Zamanlama = ort pos·(r − yıl ortalaması).

| # | spot sinyal / işlem | brüt bps (ham → TL taşıması düşülmüş) | t (ham → düşülmüş) | OOS t | zamanlama bps | yıl + |
|---|---|---|---|---|---|---|
| T01 | R1 ES_res c0.5 açılış→uzlaşma | -1,2 → -1,2 | -0,25 → -0,25 | 0,11 | 2,0 | 40% |
| T02 | R1 ES_res c1.0 açılış→uzlaşma | 0,9 → 0,9 | 0,13 → 0,13 | 0,22 | 1,3 | 60% |
| T03 | R1 TUR_res c0.5 açılış→uzlaşma | -8,5 → -8,5 | -1,49 → -1,49 | -1,45 | -9,2 | 44% |
| T04 | R1 TUR_res c1.0 açılış→uzlaşma | -9,0 → -9,0 | -0,94 → -0,94 | -1,26 | -10,8 | 33% |
| T05 | R1 EEM_res c0.5 açılış→uzlaşma | -0,1 → -0,1 | -0,03 → -0,03 | 0,54 | 1,0 | 40% |
| T06 | R1 EEM_res c1.0 açılış→uzlaşma | 9,6 → 9,6 | 1,61 → 1,61 | 1,01 | 8,5 | 70% |
| T07 | R1 EU_res c0.5 açılış→uzlaşma | 4,8 → 4,8 | 1,14 → 1,14 | 1,10 | 6,5 | 60% |
| T08 | R1 EU_res c1.0 açılış→uzlaşma | 10,4 → 10,4 | 1,72 → 1,72 | 1,36 | 12,4 | 90% |
| T09 | R1 ASIA_on(spot τ) c0.5 açılış→uzlaşma | 2,8 → 2,8 | 0,74 → 0,74 | 0,41 | 4,4 | 70% |
| T10 | R1 ASIA_on(spot τ) c1.0 açılış→uzlaşma | 6,4 → 6,4 | 1,11 → 1,11 | 0,81 | 7,8 | 80% |
| T11 | R2 ASIA_day c0.5 uzlaşma→açılış+1 | -0,7 → -1,2 | -0,37 → -0,59 | 0,15 | -2,0 | 40% |
| T12 | R2 ASIA_day c1.0 uzlaşma→açılış+1 | -5,0 → -5,8 | -1,55 → -1,80 | -0,38 | -7,4 | 30% |
| T13 | R2 ASIA_day c0.5 uzlaşma→uzlaşma+1 | 1,9 → 1,6 | 0,44 → 0,36 | 0,98 | 0,8 | 50% |
| T14 | R2 ASIA_day c1.0 uzlaşma→uzlaşma+1 | 8,7 → 7,9 | 1,29 → 1,18 | 0,54 | 3,7 | 70% |
| T15 | R2 ES_res(t-1, bayat) c0.5 uzlaşma→uzlaşma+1 | -0,5 → -1,2 | -0,10 → -0,25 | 0,23 | -1,0 | 50% |
| T16 | R2 ES_res(t-1, bayat) c1.0 uzlaşma→uzlaşma+1 | 1,8 → 1,9 | 0,24 → 0,25 | 1,28 | 2,5 | 50% |
| T17 | R2 ES_res(t-1, bayat) c0.5 uzlaşma→uzlaşma+3 | 5,4 → 4,4 | 0,42 → 0,35 | -0,13 | 2,5 | 60% |
| T18 | R2 ES_res(t-1, bayat) c1.0 uzlaşma→uzlaşma+3 | 27,8 → 26,3 | 1,62 → 1,54 | 1,28 | 27,9 | 70% |
| T19 | R4 ES3 c0.5 uzlaşma→uzlaşma+1 | 7,4 → 6,3 | 1,52 → 1,30 | 0,05 | 6,5 | 80% |
| T20 | R4 ES3 c1.0 uzlaşma→uzlaşma+1 | 1,6 → 1,6 | 0,22 → 0,22 | -0,04 | 3,9 | 60% |
| T21 | R4 ES3 c0.5 uzlaşma→uzlaşma+3 | 4,5 → 0,0 | 0,35 → 0,00 | -0,56 | -0,4 | 50% |
| T22 | R4 ES3 c1.0 uzlaşma→uzlaşma+3 | 3,5 → 2,9 | 0,24 → 0,20 | 0,30 | 5,3 | 60% |
| T23 | R4 TUR3 c0.5 uzlaşma→uzlaşma+1 | 9,8 → 11,0 | 1,58 → 1,78 | 1,38 | 12,4 | 67% |
| T24 | R4 TUR3 c1.0 uzlaşma→uzlaşma+1 | 13,1 → 14,5 | 1,27 → 1,41 | 1,61 | 31,3 | 78% |
| T25 | R4 TUR3 c0.5 uzlaşma→uzlaşma+3 | 7,5 → 8,0 | 0,51 → 0,54 | -0,51 | -0,1 | 44% |
| T26 | R4 TUR3 c1.0 uzlaşma→uzlaşma+3 | 39,7 → 41,1 | 2,04 → 2,17 | 1,44 | 34,4 | 89% |
| T27 | R1K dev c0.5 (karşı) açılış→uzlaşma | -1,3 → -1,3 | -0,27 → -0,27 | -1,15 | -6,9 | 20% |
| T28 | R1K dev c1.0 (karşı) açılış→uzlaşma | -2,5 → -2,5 | -0,30 → -0,30 | -0,78 | -6,0 | 40% |
| T29 | R1K gap c0.5 (karşı) açılış→uzlaşma | 1,5 → 1,5 | 0,30 → 0,30 | -0,55 | -4,8 | 20% |
| T30 | R1K gap c1.0 (karşı) açılış→uzlaşma | 2,2 → 2,2 | 0,27 → 0,27 | -0,14 | -2,2 | 40% |

## Keşif ailesi
123 test (diğer sürücüler 18, spot 30, eşik ızgarası 75). BH q < 0,10 olan yok. En küçük p: R1 ASIA_on c0.75 açılış→uzlaşma (t 3,05, OOS t 0,72, q 0,28). Tablo `b2_kesif_ailesi.csv`.

## Dosyalar
`b2_aile30.csv`, `b2_kesitler_dolum.csv`, `b2_tur_kur_duyarlilik.csv`, `b2_r5_gosterim.csv`, `b2_spot_bilgi.csv`, `b2_kesif_ailesi.csv`, `b2_rw_null_t.parquet`, `b2_meta.json`, `b2_birim_testi_sizma.csv`. Yeniden üretim: `python3 -I b2_test_sizma.py && python3 -I b2_calistir.py && python3 -I b2_not_yaz.py` (tohum 20261130).
