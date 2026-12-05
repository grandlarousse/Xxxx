araç: 18/40

# Türkiye → ABD ön kayıtlı testler: sonuçlar

Betik: `kod/backtest.py` (tek komut `python3 -I backtest.py`, aynı tohumla aynı CSV'ler; iki çalıştırmada `sonuc_testler.csv` özeti birebir aynı çıktı). CSV'ler: `kod/sonuc_testler.csv`, `sonuc_maliyet.csv`, `sonuc_islemler_oos.csv`, `sonuc_betimleyici.csv`, `sonuc_5dk.csv`, `sonuc_olaylar.csv`, `sonuc_takvim_tani.csv`, `sonuc_bakis_onyargisi_kontrol.csv`.

## Özet

Yedi testin yedisi de ön kayıtlı dört ölçütü birlikte geçemedi; hepsi "kullanılamaz". Aday çıkan test yok.

- Ölçüt 1 (Holm düzeltmeli p < 0,05 ve beklenen işaret): hiçbiri geçmedi. En iyisi P1a (BIST'in gün içi hareketi TUR'a geç yansıyor): winsorize edilmiş NW t = 2,32, ham p = 0,021, Holm p = 0,144. Winsorize edilmemiş sürümde p = 0,0026 (Holm yaklaşık 0,018); yani ham veride P1a tek başına ölçüt 1'i geçer, ama ön kayıtlı birincil sürüm winsorize edilmiştir. Diğer altı testte ham p ≥ 0,10.
- Ölçüt 2 (OOS işaret ve en az yarı büyüklük): P1b, P3 geçti; P1a (OOS 0,063 < IS 0,148 / 2 = 0,074) ve diğerleri kaldı.
- Ölçüt 3 (gerçekçi maliyette OOS net > 0 ve bootstrap alt sınırı > −maliyet/2): hiçbiri geçmedi. P1b'de net +8,2 bps ama alt sınır −13,0 bps (eşik −12,5), yani sınırın hemen dışında; 10 bps maliyette P1b net +23,2 bps, alt sınır +0,8 olurdu, ama ön kayıtlı gerçekçi maliyet 25 bps.
- Ölçüt 4 (plasebo): SPY/EEM aynı büyüklükte etki göstermedi; yedi testin hepsi bu ölçütü geçti (P4a'da EEM'de ters yönde p = 0,047 var, ölçütü etkilemez).
- Brüt işlem başına edge küçük: P1a 6,3 bps, P1b 33,2 bps, P3 8,8 bps; TUR spread'i (Corwin–Schultz yaklaşık 10,5 bps) ve 25 bps gerçekçi maliyet bunu yer.
- P5 (PPK/TÜFE günü) örneklem çok küçük (24 ve 27 olay, OOS'ta 7 ve 3 işlem): sonuç bilgi taşımıyor.
- Sinyal mantığına en yakın bulgu P1 (BIST_USD ile TUR arasındaki gecikmeli yayılım) ve onun ertesi güne uzanan hali (P1b); yönü doğru, ama maliyeti aşmıyor ve çoklu test düzeltmesinde duruyor.

## Sonuç tablosu

Katsayılar %1/%99 winsorize (IS yüzdeliklerinden) edilmiş. IS/OOS: saatlik testlerde IS son günü 2025-07-22; P3'te 2017-12-31. "OOS net" gerçekçi maliyette (TUR 25, TKC 50 bps), uzun–kısa. Bootstrap: OOS işlem başı net ortalamanın %95 aralığı (bps), blok 5 gün, 2000 tekrar (P5'te blok 1). Plasebo: aynı sinyalin SPY / EEM getirisini tahmini (katsayı, p).

| test | N gün / işlem | katsayı | NW t | ham p | Holm p | IS katsayı | OOS katsayı | OOS işlem başı brüt bps | OOS net bps @gerçekçi | bootstrap %95 | plasebo (SPY; EEM) | karar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1a | 587 / 158 | +0,0974 | 2,32 | 0,0205 | 0,144 | 0,1485 | 0,0629 | 6,3 | −18,7 | [−26,5; −9,6] | 0,088 (p 0,24); 0,048 (p 0,47) | kullanılamaz (ölç. 1,2,3 kaldı) |
| P1b | 535 / 148 | +0,3216 | 1,64 | 0,1008 | 0,605 | 0,2144 | 0,3961 | 33,2 | +8,2 | [−13,0; +32,3] | −0,103 (p 0,43); 0,019 (p 0,91) | kullanılamaz (ölç. 1,3 kaldı) |
| P3 | 3826 / 402 | −0,0240 | −0,67 | 0,500 | 1,000 | −0,0193 | −0,0202 | 8,8 | −16,2 | [−51,9; +14,6] | 0,002 (p 0,91); 0,0001 (p 0,996) | kullanılamaz (ölç. 1,3 kaldı) |
| P4a | 628 / 99 | −0,0235 | −0,72 | 0,473 | 1,000 | −0,0404 | −0,0005 | −0,2 | −50,2 | [−60,4; −40,4] | 0,019 (p 0,40); 0,037 (p 0,047) | kullanılamaz (ölç. 1,2,3 kaldı) |
| P4b | 582 / 91 | −0,1291 | −1,27 | 0,205 | 1,000 | −0,2646 | +0,0596 | −10,0 | −60,0 | [−96,1; −24,4] | 0,048 (p 0,32); 0,078 (p 0,20) | kullanılamaz (ölç. 1,2,3 kaldı) |
| P5a (PPK) | 24 / 7 | −0,0425 | −0,41 | 0,687 | 1,000 | −0,0104 | −0,2361 | −35,1 | −60,1 | [−126,8; −8,0] | 0,001 (p 0,99); 0,0001 (p 0,999) | kullanılamaz (ölç. 1,2,3 kaldı; N çok küçük) |
| P5b (TÜFE) | 27 / 3 | +0,0192 | 0,69 | 0,496 | 1,000 | +0,0285 | −0,0051 | −6,3 | −31,3 | [−174,4; +50,7] | −0,069 (p 0,09); −0,080 (p 0,03) | kullanılamaz (ölç. 1,2,3 kaldı; N çok küçük) |

Aile dışı (betimleyici, Holm'a girmez; `sonuc_testler.csv`): P1a XU030 (katsayı 0,080, t 2,56, ham p 0,011, OOS net −15,8 bps), P1b XU030 (0,297, t 1,88, OOS net −14,0), P5 tüm günler (0,0217, t 1,38), P3 EEM'li (0,0045, t 0,28), P3 yalnız 2024+ (−0,177, t −1,49).

Ek ölçüler (gerçekçi maliyet, uzun–kısa): isabet oranı P1a %22,8; P1b %48,6; P3 %46,6; P4a %12,1; P4b %34,1. Yıllık Sharpe (net, günlük seri): P1a −4,07; P1b +0,52; P3 −0,34; P4a −6,28; P4b −2,58. Uzun-yalnız sürümler ve 10/50 bps (TUR), 25/80 bps (TKC) senaryoları `sonuc_maliyet.csv`'de; hiçbirinde net pozitif ve bootstrap alt sınırı birlikte anlamlı değil (tek istisna: P1b 10 bps'de net +23,2, aralık [+0,8; +45,7], ama 10 bps gerçekçi değil ve ölçüt 1 zaten kaldı).

## Betimleyici

| ölçü | değer | N | not |
|---|---|---|---|
| Medyan günlük dolar hacmi, son 12 ay: TUR | 7,13 mn USD | 251 gün | günlük kapanış × hacim |
| TKC | 7,45 mn USD | 251 | |
| HEPS | 0,46 mn USD | 251 | |
| MRT | 0,064 mn USD | 251 | |
| Corwin–Schultz spread, TUR | ort. 10,5 bps; medyan 0 bps | 250 | negatif tahminler 0'a çekildi; günlük yüksek–düşük yöntemi gürültülü, medyanın 0 çıkması yöntem sınırıdır |
| Corwin–Schultz spread, TKC | ort. 23,9 bps; medyan 0 bps | 250 | aynı not |
| TUR–BIST_USD eşzamanlı korelasyon, 5 dk getiri (son 60 gün, yalnız çakışma penceresi) | 0,713 | 495 | |
| aynı, 30 dk getiri | 0,908 | 62 | |
| TUR: sd(15:30 UTC → ABD kapanışı) / sd(günlük kapanış–kapanış), 2024–2026 | 0,245 (varyans bazında 0,060) | 718 gün | BIST kapandıktan sonra TUR günlük oynaklığın yaklaşık %6'sı (varyans) kadar oynuyor |
| aynı, 15:10 UTC'den, son 60 gün 5 dk | 0,296 | 46 gün | |
| 5 dk eşzamanlı P1a (giriş 15:15; betimleyici) | katsayı 0,151, t 0,68, p 0,50 | 53 gün | plasebo SPY katsayı 0,157, p 0,63: anlamlı değil |
| 5 dk eşzamanlı P4a (giriş 15:15) | katsayı −0,237, t −0,80, p 0,43 | 39 gün | |
| P4 pariteyi doğrulama: medyan TKC×USDTRY/(2,5×TCELL) | 1,0019 | saatlik dönem | ADR oranı 2,5 doğrulandı (iki sembolün meta'sında bölünme yok) |

## Sayı defteri

CSV satır numarası başlık = 1. `testler` = `kod/sonuc_testler.csv` (satırlar: P1a 2, P1b 3, P1a_XU030 4, P1b_XU030 5, P4a 6, P4b 7, P5a 8, P5b 9, P5_tumgun 10, P3 11, P3_EEM 12, P3_2024+ 13). `maliyet` = `kod/sonuc_maliyet.csv`. `betim` = `kod/sonuc_betimleyici.csv` (satır 2 = TUR hacmi).

| sayı | dosya:satır / sütun | değer |
|---|---|---|
| P1a katsayı / NW t / ham p | testler:2 coef, nw_t, p_raw | 0,0974 / 2,32 / 0,0205 |
| P1a Holm p | testler:2 holm_p | 0,144 |
| P1a ham (winsorize yok) katsayı, t, p | testler:2 coef_unwins, t_unwins, p_unwins | 0,126 / 3,03 / 0,0026 |
| P1a IS / OOS katsayı | testler:2 coef_is, coef_oos | 0,1485 / 0,0629 |
| P1a OOS brüt / net bps (25 bps) | testler:2 oos_brut_bps, oos_net_bps | 6,25 / −18,75 |
| P1a işlem sayısı, isabet | testler:2 n_islem, isabet | 158, %22,8 |
| P1a net bps @10 bps | maliyet: P1a uzun-kisa 10 | −3,75 [−11,1; +5,6] |
| P1b katsayı / ham p / Holm p | testler:3 coef, p_raw, holm_p | 0,3216 / 0,1008 / 0,605 |
| P1b IS / OOS katsayı | testler:3 coef_is, coef_oos | 0,2144 / 0,3961 |
| P1b OOS brüt / net (25 bps) | testler:3 | 33,2 / +8,2 |
| P1b bootstrap %95 (net, 25 bps) | testler:3 boot_lo, boot_hi | −13,0 / +32,3 |
| P1b net @10 bps ve aralık | maliyet: P1b uzun-kisa 10 | +23,2 [+0,8; +45,7] |
| P3 katsayı / ham p / Holm p | testler:11 | −0,0240 / 0,500 / 1,000 |
| P3 işlem, brüt, net | testler:11 | 402, 8,8, −16,2 bps |
| P4a katsayı / ham p; OOS net (50 bps) | testler:6 | −0,0235 / 0,473; −50,2 bps |
| P4b katsayı / ham p; OOS net | testler:7 | −0,1291 / 0,205; −60,0 bps |
| P5a N, işlem; ham p | testler:8 n_full, n_islem, p_raw | 24 olay, 7 işlem; 0,687 |
| P5b N, işlem; ham p | testler:9 | 27 olay, 3 işlem; 0,496 |
| P5 kullanılan olay sayısı (PPK / TÜFE) | sonuc_olaylar.csv kullanildi | 24/26 ve 27/34 |
| IS/OOS ayrım (saatlik) | sonuc_takvim_tani.csv satır 6 | 2025-07-22 |
| TUR medyan dolar hacmi | betim:2 | 7,13 mn USD |
| TKC / HEPS / MRT dolar hacmi | betim:3-5 | 7,45 / 0,46 / 0,064 mn USD |
| TUR / TKC Corwin–Schultz ortalama | betim:6, 8 | 10,5 / 23,9 bps |
| 5 dk korelasyon TUR–BIST_USD | betim:10 | 0,713 (N 495) |
| TUR BIST sonrası sd oranı | betim:12 | 0,245 (varyans 0,060) |
| P1a XU030 ham p, OOS net | testler:4 | 0,011; −15,8 bps |
| Bakış önyargısı denetimi | sonuc_bakis_onyargisi_kontrol.csv | 11 assert, hepsi geçti |

## Sapmalar

Eşik, dönem, maliyet, başarı ölçütü değiştirilmedi. Aşağıdakiler uygulama ayrıntısıdır; hepsi "ön kayıt dışı uygulama kararı" etiketi taşır.

1. **BIST kapanışı = günlük resmi kapanış (bar 'c'), zaman damgası 15:10 UTC.** Sebep: Yahoo saatlik XU100/TCELL barlarında kış günlerinde (8 barlı günler, 270 gün) 14:30 UTC barı yok; son saatlik bar kapanışı günlük kapanıştan medyan ~23 bps (XU100) sapıyor. Günlük kapanış her durumda ≤ 15:10 UTC ≤ sinyal anı (15:30). BIST'in gün içi (P5) sinyalinde ise saatlik barlar kullanıldı (bitişi ≤ ABD açılışı).
2. **BIST yarı günü:** saatlik dönemde "son bar başlangıcı 13:30 UTC'den önce" kuralı (7 gün). Saatlik öncesi (P3, 2008–2023) için hacim vekili (hacim < 0,5 × önceki 20 gün medyanı); 2024+ doğrulamada 7/7 yakaladı, 5 yanlış alarm (fazladan dışlama, muhafazakâr).
3. **ABD yarı günü:** 2024+ saatlik kuralla (SPY seansı tam değil: 9 gün). 2008–2023 için takvim kuralı (Şükran ertesi, 24 Aralık Pzt–Per, 3 Temmuz Pzt–Per); 2024+ doğrulamada 7/9 yakaladı, 0 yanlış alarm. Kaçan ~%20 yarı günün 2008–2023'te P3'e sızmış olması mümkün (etki küçük).
4. **P3'te USDTRY = günlük TRY=X açılışı (00:00 UTC).** Günlük kapanışı kullanmak ABD kapanışından sonrasına bakar (bakış önyargısı); saatlik kur 2008–2023'te yok. Bedeli: BIST_USD ölçümünde kur ~15 saat bayat, gürültü ekler (önyargı değil). Bu yüzden P3'ün gücü düşük olabilir.
5. **P3 bir günlük getirisi "bitişik" günler arası:** iki piyasadan birinin kapalı olduğu gün arada kalırsa o gözlem atıldı (t ve önceki birleşik-takvim günü geçerli olmalı). Aynı kural P1b/P4b'nin ertesi gün çıkışı için.
6. **Temettü ±1 gün:** adj/kapanış oranı değişiminden (> 1e-4) türetildi. TCELL.IS 'adj' erken yıllarda negatif (kaynak kusuru) olduğundan yalnız pozitif adj satırları kullanıldı (P4 yalnız 2024+).
7. **P5, E'nin TUR bacağı:** ön kayıt "TUR 15:30 UTC t−1 → aynı an; işlem görmüyorsa önceki kapanış" olarak yorumlandı: TUR bacağı = ln(kapanış(t−1) / fiyat 15:30(t−1)); ABD öncesi (pre-market) veriye bakılmadı (h1pp kullanılmadı). P5 giriş: açılış barının kapanışı (açılış + 60 dk), çıkış: ABD kapanışı.
8. **P5 bootstrap bloğu 1** (olaylar seyrek; blok 5 anlamsız). Eşikler IS'teki 13–14 olaydan; OOS'ta 3–7 işlem: istatistiksel güç yok.
9. **Ölçüt 3 yorumu:** "bootstrap alt sınırı > −(maliyetin yarısı)" OOS işlem başı net ortalamanın %95 aralığının alt ucuna uygulandı. **Ölçüt 4 yorumu:** plasebo "aynı etki" = beklenen işaretle, ham p < 0,10 ve hedef katsayının en az yarısı büyüklüğünde katsayı. Ölçüt 2'de IS işareti de beklenen yönde olmalı.
10. **Holm:** winsorize edilmiş birincil p-değerleri üzerinde; iki yönlü Student-t (statsmodels/scipy kurulu değil: NW ve t dağılımı elle yazıldı, Bartlett ağırlıkları, gecikme 5, df düzeltmesi yok).
11. **Kontrol değişkeni:** P3 regresyonunda SPY(t) getirisi kontrol; diğerlerinde yok (ön kayıtta yalnız P3 için belirtilmişti).
12. **PPK tarihleri:** TCMB basın duyuruları sayfalarından (2024, 2025, 2026 listeleri; "Faiz Oranlarına İlişkin Basın Duyurusu" kayıtlarının toplantı günü). 10 Ara 2026 veri sonrası olduğundan kullanılmadı. 2010–2023 tarihleri alınmadı (saatlik veri yok, P5 yalnız 2024+; günlük betimleyici yapılmadı). **TÜFE** ön kayıt kuralıyla (ayın 3'ü, BIST kapalıysa ilk işlem günü) kuruldu; TÜİK'in fiili yayın günü bazı aylarda kaydı (araştırma ajanı: 4 May, 5 Haz, 5 Oca 2026): bu aylarda olay günü yanlış olabilir; resmi takvim ayrıca doğrulanmadı.
13. **5 dk eşzamanlı sürüm:** BIST kapanışı olarak son 5 dk barı (≈15:00), giriş 15:15; 53 / 39 gün, yalnız betimleyici.
14. **Geçersiz günler:** olay günlerinden 2'si PPK (26 Ara 2024, 19 Haz 2025) ve 7'si TÜFE örneğe girmedi (BIST/ABD yarı gün, bir önceki günün geçersizliği ya da veri boşluğu, bkz. `sonuc_olaylar.csv`).

## Açık kalanlar

- Bağımsız yeniden üretim yapılmadı (aday çıkan test olmadığından gerekmedi).
- ABD yarı gün kuralı 2008–2023'te 2 olası kaçak içeriyor (2024+ doğrulamada 7/9); tam NYSE takvimi kullanılmadı.
- 2024 öncesi için TUR saatlik/5 dk verisi yok: P1, P4, P5 yalnız 2024-02-19'dan itibaren (≈2,8 yıl); IS/OOS yarıları yaklaşık 1,4 yıl, güç sınırlı.
- TÜFE yayın günleri resmi TÜİK takviminden doğrulanmadı (kural bazlı).
- P5 örnekleri çok küçük (24, 27 olay); olay çalışması için 2010+ PPK günleri ve BIST/ABD günlük verisi ile genişletme mümkün ama gün içi bilgiyi vermez.
- Corwin–Schultz günlük yüksek–düşük tahmini sıklıkla 0'a çöküyor; gerçek spread için tick/kote verisi yok.
- TUR NAV "fair value" düzeltmesi ve opsiyon verisi bu testlere girmedi.
