araç: 17/40

# Ek ön kayıtlı testler (P6–P11) ve ABD'deki Türk şirketleri: sonuçlar

Betik: `kod/backtest2.py` (`python3 -I backtest2.py`, `backtest.py`'yi içe aktarır, onu değiştirmez; 4 s'de çalışır). CSV'ler: `kod/sonuc2_testler.csv`, `sonuc2_holm.csv`, `sonuc2_maliyet.csv`, `sonuc2_islemler_oos.csv`, `sonuc2_otc.csv`, `sonuc2_p5b_tufe.csv`, `sonuc2_p5b_tufe_tarihler.csv`, `sonuc2_premarket_tani.csv`, `sonuc2_betimleyici.csv`, `sonuc2_takvim_tani.csv`, `sonuc2_bakis_onyargisi_kontrol.csv`. İlk 7 testin CSV'leri (`sonuc_*.csv`) değişmedi; Holm yeniden hesabı onların kaydedilmiş Holm p'leriyle birebir tuttu (assert).

## Özet

- **P6a, P6b (HEPS), P7a (MRT), P9 (BBVA): kullanılamaz.** Ham p 0,35–0,72; P7b'nin ham p'si 0,0074 ama 12'lik Holm p 0,089 (ölçüt 1 kalır), OOS katsayısı 0,014 (IS 0,255), OOS net −192 bps. HEPS ve MRT'de gerçekçi maliyet (80 ve 150 bps) uzun–kısa brüt kenarı (en çok +50 bps) aşar (HEPS P6b uzun-yalnız brüt +119 bps, net +39 bps ama aralık sıfırı kapsıyor, 27 işlem); kapasite HEPS için yaklaşık 4,6 bin $, MRT için 640 $. P9'da BBVA ADR'si gecikmeli yayılım göstermiyor (katsayı −0,007).
- **P10a, P10b (TUR premarket) ve P11 (TKC premarket) dört ön kayıtlı ölçütü de geçti** (15'lik Holm p 1e-43 ile 1e-35; OOS net +48 bps; bootstrap alt sınırı +16 ile +25 bps; plasebo yok). Ön kayıt kuralına göre "aday". **Uyarı 1: bu sonuca güvenme.** (a) Giriş fiyatı (premarket barının son işlemi) hem sinyalde hem sonuçta yer alıyor; fiyattaki gürültü beklenen işareti kendiliğinden üretir (katsayı 0,89 ve −0,61, yani "gürültünün tamamı geri dönüyor"). (b) Tanı (ön kayıt dışı): girişi normal seans açılışına kaydırınca etki kayboluyor: P10a katsayı −0,003 (p 0,93), OOS net −43 bps; P11 −0,077, OOS net −41 bps. (c) Yahoo premarket hacmini 0 gösteriyor; son işlem fiyatından emrin dolacağı doğrulanamaz (kote/emir defteri verisi yok). (d) Bar günlerin yalnız %49'unda (TUR) ve %93'ünde (TKC) var. İkinci, bağımsız yeniden üretim (kote verisiyle) yapılmadan işlem sonucu çıkarma.
- **Holm aileleri (7 / 12 / 15):** ilk 7'de en küçük Holm p P1a 0,144; 12'li ve 15'li ailede P1a 0,226; yeni ailede tek anlamlılar P10a, P10b, P11 (Uyarı 1).
- **ABD'deki 17 OTC ADR'nin hiçbiri işlem yapılabilir değil:** en yüksek medyan günlük hacim TAVHY 39,6 bin $ (eşik 50 bin $); 12'sinin hacim-0 günleri %70'in üstünde. ADR paritesinden mutlak sapma medyanı 77–1779 bps.
- **TÜFE:** TÜİK takvimi Ocak–Haziran 2026 için doğrulandı; tek fark kural bazlı 3 Haz yerine gerçek 5 Haz 2026 (Kurban Bayramı). P5b ham p 0,496 → 0,278; hâlâ 27 olay, 3 işlem, bilgi yok. 2024–2025 ve Tem–Ara 2026 resmi takvimden doğrulanamadı.
- HEPS ve MRT günlük "P3 türü" tersine dönme: yok (t −0,66 ve −0,23). KSPI–HEPS günlük getiri korelasyonu 0,18 (son 12 ay 0,06).

## Sonuç tablosu

Katsayılar %1/%99 winsorize (IS yüzdeliklerinden). İşlem: uzun–kısa; "OOS net" gerçekçi maliyette (HEPS 80, MRT 150, BBVA 10, TUR/TKC premarket 50 bps). Bootstrap: OOS işlem başı net ortalamanın %95 aralığı (bps; blok 5 gün, 2000 tekrar). Plasebo: aynı sinyalin SPY (P10/P11'de ayrıca EEM) getirisini tahmini (katsayı, p). Ölç. kalan: sağlanmayan ön kayıt ölçütleri. Holm sütununda "–": o ailede yok. Sondaki 8 satır aile dışı (sağlamlık, tanı, betimleyici). Kapasite: son 12 ay medyan günlük dolar hacminin %1'i.

| test | N gün / işlem | katsayı | NW t | ham p | Holm p (7 / 12 / 15 aile) | IS katsayı | OOS katsayı | OOS brüt bps | OOS net bps @gerçekçi | bootstrap %95 | plasebo | kapasite (%1 hacim, $) | karar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P6a | 611 / 65 | 0,0277 | 0,78 | 0,433 | – / 1,000 / 1,000 | 0,0029 | 0,0747 | 24,3 | -55,7 | [-116,9; 12,7] | SPY 0,007017 p 0,388 | 4,6 bin | kullanılamaz (ölç. kalan: 1,3) |
| P6b | 565 / 59 | 0,0426 | 0,76 | 0,445 | – / 1,000 / 1,000 | 0,0055 | 0,1098 | 49,6 | -30,4 | [-104,2; 41,0] | SPY -0,003105 p 0,851 | 4,6 bin | kullanılamaz (ölç. kalan: 1,3) |
| P7a | 573 / 80 | -0,0426 | -0,93 | 0,354 | – / 1,000 / 1,000 | -0,0052 | -0,1129 | -61,5 | -211,5 | [-276,8; -140,7] | SPY -0,0006287 p 0,925 | 640 | kullanılamaz (ölç. kalan: 1,2,3) |
| P7b | 517 / 74 | 0,1626 | 2,69 | 0,0074 | – / 0,089 / 0,089 | 0,2551 | 0,0142 | -41,6 | -191,6 | [-282,7; -95,7] | SPY 0,008534 p 0,438 | 640 | kullanılamaz (ölç. kalan: 1,2,3) |
| P9 | 589 / 101 | -0,0070 | -0,36 | 0,717 | – / 1,000 / 1,000 | -0,0114 | -0,0015 | -2,3 | -12,3 | [-28,5; 3,6] | SPY 9,324e-05 p 0,994 | 367,9 bin | kullanılamaz (ölç. kalan: 1,2,3) |
| P10a | 289 / 49 | 0,8947 | 16,77 | <0,0001 | – / – / <0,0001 | 0,9633 | 0,7837 | 97,6 | 47,6 | [25,0; 66,6] | SPY -0,03536 p 0,115; EEM -0,01487 p 0,588 | 71,3 bin | "aday" (biçimsel; Uyarı 1) |
| P10b | 289 / 49 | 0,8590 | 15,13 | <0,0001 | – / – / <0,0001 | 0,9103 | 0,7695 | 99,5 | 49,5 | [24,4; 71,8] | SPY -0,03453 p 0,291; EEM 0,001762 p 0,956 | 71,3 bin | "aday" (biçimsel; Uyarı 1) |
| P11 | 580 / 78 | -0,6143 | -13,41 | <0,0001 | – / – / <0,0001 | -0,6324 | -0,5850 | 97,8 | 47,8 | [15,9; 78,5] | SPY 0,008801 p 0,530; EEM 0,02545 p 0,128 | 74,5 bin | "aday" (biçimsel; Uyarı 1) |
| P10a_hareketli | 144 / 35 | 0,8486 | 9,93 | <0,0001 | aile dışı | 0,9086 | 0,7850 | 80,6 | 30,6 | [4,5; 61,2] | SPY -0,06603 p 0,099; EEM -0,01941 p 0,703 | 71,3 bin | betimleyici |
| P10b_hareketli | 144 / 35 | 0,7949 | 9,35 | <0,0001 | aile dışı | 0,8183 | 0,7592 | 83,2 | 33,2 | [6,6; 68,0] | SPY -0,08131 p 0,120; EEM 0,003005 p 0,959 | 71,3 bin | betimleyici |
| P10a_acilistan | 289 / 49 | -0,0031 | -0,08 | 0,935 | aile dışı | -0,0119 | 0,0043 | 6,7 | -43,3 | [-57,0; -30,2] | SPY -0,03536 p 0,115; EEM -0,01487 p 0,588 | 71,3 bin | betimleyici |
| P10b_acilistan | 289 / 49 | -0,0274 | -0,71 | 0,480 | aile dışı | -0,0549 | 0,0030 | 8,6 | -41,4 | [-54,3; -28,3] | SPY -0,03453 p 0,291; EEM 0,001762 p 0,956 | 71,3 bin | betimleyici |
| P11_acilistan | 580 / 78 | -0,0765 | -2,24 | 0,025 | aile dışı | -0,0812 | -0,0710 | 9,3 | -40,7 | [-61,4; -22,9] | SPY 0,008801 p 0,530; EEM 0,02545 p 0,128 | 74,5 bin | betimleyici |
| P11_hareketli | 411 / 52 | -0,5497 | -9,53 | <0,0001 | aile dışı | -0,6094 | -0,4624 | 60,7 | 10,7 | [-39,1; 57,4] | SPY 0,01576 p 0,336; EEM 0,03441 p 0,081 | 74,5 bin | betimleyici |
| HEPS_P3turu | 1130 / 132 | -0,0225 | -0,66 | 0,506 | aile dışı | -0,0042 | -0,0786 | 60,2 | -19,8 | [-82,3; 54,8] | SPY 0,01275 p 0,092 | 4,6 bin | betimleyici |
| MRT_P3turu | 1102 / 316 | -0,0164 | -0,23 | 0,818 | aile dışı | 0,1869 | -0,2025 | 115,7 | -34,3 | [-83,5; 12,7] | SPY -0,004511 p 0,526 | 640 | betimleyici |

**Uyarı 1 (P10/P11).** Bu üç testte "aday" damgası biçimseldir. Tanı sonuçları (`sonuc2_premarket_tani.csv`): P10a'da yalnız BIST hareketi (A) ile pre→açılış getirisi katsayı 0,151 (t 5,4); yalnız TUR'un premarket hareketi (−B) ile 0,061 (t 1,0); ikisinin farkı (sinyal x) 0,873 (t 13,4); girişi açılışa kaydırınca 0,012 (t 0,3). Yani büyük katsayı, premarket son-işlem fiyatının sonradan düzelen gürültüsünden geliyor; BIST bilgisinden gelen kısım küçük (0,15) ve zaten açılışta yok oluyor. P10a ve P10b kışın aynıdır (ilk saat barı 15:30'da biter), yalnız yazın ayrışır. Hareketli-bar sağlamlığı (fiyatın bar içinde oynadığı günler): P10a katsayı 0,85, OOS net +31 bps (bootstrap alt sınır +4,5); P11 katsayı −0,55, OOS net +11 bps, alt sınır −39 (ölçüt 3 kalır).

### Holm düzeltmesi: 7 / 12 / 15 testlik aileler yan yana

| test | ham p | Holm 7 | Holm 12 | Holm 15 | Holm 15 (P5b gerçek TÜFE tarihli) |
|---|---|---|---|---|---|
| P1a | 0,021 | 0,144 | 0,226 | 0,226 | 0,226 |
| P1b | 0,101 | 0,605 | 1,000 | 1,000 | 1,000 |
| P4a | 0,473 | 1,000 | 1,000 | 1,000 | 1,000 |
| P4b | 0,205 | 1,000 | 1,000 | 1,000 | 1,000 |
| P5a | 0,687 | 1,000 | 1,000 | 1,000 | 1,000 |
| P5b | 0,496 | 1,000 | 1,000 | 1,000 | 1,000 |
| P3 | 0,500 | 1,000 | 1,000 | 1,000 | 1,000 |
| P6a | 0,433 | - | 1,000 | 1,000 | 1,000 |
| P6b | 0,445 | - | 1,000 | 1,000 | 1,000 |
| P7a | 0,354 | - | 1,000 | 1,000 | 1,000 |
| P7b | 0,0074 | - | 0,089 | 0,089 | 0,089 |
| P9 | 0,717 | - | 1,000 | 1,000 | 1,000 |
| P10a | <0,0001 | - | - | <0,0001 | <0,0001 |
| P10b | <0,0001 | - | - | <0,0001 | <0,0001 |
| P11 | <0,0001 | - | - | <0,0001 | <0,0001 |

### P5b: TÜFE günleri iki tanımla

| tanım | olay / işlem | katsayı | NW t | ham p | OOS net bps |
|---|---|---|---|---|---|
| kural (ayın 3'ü, kapalıysa ilk işlem günü) | 27 / 3 | 0,0192 | 0,69 | 0,496 | -31,3 |
| gerçek (kural + 5 Haz 2026 düzeltmesi) | 27 / 3 | 0,0282 | 1,11 | 0,278 | -31,3 |

Gerçek tarihler (web aramasıyla doğrulananlar): 5 Oca, 3 Şub, 3 Mar, 3 Nis, 4 May, 5 Haz 2026 ve Ekim verisi için 3 Kas 2026. 5 Haz, Kurban Bayramı nedeniyle kuraldan (3 Haz) farklı tek tarihtir. Kural, 2026 Haziran dışında bu doğrulanan tarihlerle örtüşüyor; 2024–2025 ve 2026 Tem–Eyl, Ara için tarihler kuraldan çıkarıldı, resmi takvimle doğrulanmadı. Gerçek takvim sayfaları (turkiye.gov.tr, veriportali.tuik.gov.tr) yüklenmedi. Hiçbir tanımda sonuç anlamlı değil. Holm 15 tablosundaki son sütun P5b'yi gerçek-tarihli ham p ile değiştirir; karar değişmez.

## ABD'deki Türk şirketleri tablosu

Medyan günlük dolar hacmi ve hacmi 0 gün oranı son 12 ay (251 gün), günlük kapanış × hacim. İşlem yapılabilir: medyan ≥ 50 bin $ ve hacim-0 günleri < %50 (ön kayıt eşiği 50 bin $). Sapma = ln(ADR_USD × USDTRY / yerel), önceki 60 günün medyanından farkı; yalnız ADR'nin işlem gördüğü günler. "Ertesi gün tahmini" (2023-12-05'ten; ADR'nin t ve t+1'de işlem gördüğü günler; winsorize; NW gecikme 5) yalnız betimleyici; negatif katsayı büyük ölçüde ADR kapanış fiyatındaki gürültünün geri dönmesidir ve işlem yapılabilir değildir.

| sembol | borsa | yerel karşılık | medyan günlük $ hacim | hacim 0 gün % | işlem yapılabilir mi | test sonucu özeti |
|---|---|---|---|---|---|---|
| AKBTY | OTC Markets OTCQX | AKBNK.IS | 13,2 bin $ | 4,4 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 187 bps, %90 530 bps (N 231); ertesi gün ADR getirisi ~ sapma: katsayı -0,74, t -14,7, N 696 (betimleyici, işlem yapılabilir değil) |
| TKGBY | OTC Markets OTCQX | GARAN.IS | 1,3 bin $ | 34,3 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 261 bps, %90 705 bps (N 159); ertesi gün ADR getirisi ~ sapma: katsayı -0,57, t -12,7, N 507 (betimleyici, işlem yapılabilir değil) |
| KHOLY | OTC Markets OTCPK | KCHOL.IS | 2,2 bin $ | 48,2 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 132 bps, %90 344 bps (N 127); ertesi gün ADR getirisi ~ sapma: katsayı -0,84, t -11,9, N 397 (betimleyici, işlem yapılabilir değil) |
| TKHVY | OTC Markets OTCPK | THYAO.IS | 0 $ | 77,3 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 142 bps, %90 305 bps (N 56); ertesi gün ADR getirisi ~ sapma: katsayı -0,78, t -5,5, N 44 (betimleyici, işlem yapılabilir değil) |
| TRKNY | OTC Markets OTCPK | TTKOM.IS | 0 $ | 72,9 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 1779 bps, %90 3779 bps (N 65); ertesi gün ADR getirisi ~ sapma: katsayı -0,31, t -2,4, N 63 (betimleyici, işlem yapılabilir değil) |
| AEBZY | OTC Markets OTCPK | AEFES.IS | 1,2 bin $ | 30,7 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 432 bps, %90 1015 bps (N 167); ertesi gün ADR getirisi ~ sapma: katsayı -0,30, t -6,6, N 546 (betimleyici, işlem yapılabilir değil) |
| ACKAY | OTC Markets OTCPK | ARCLK.IS | 0 $ | 80,1 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 259 bps, %90 525 bps (N 49); ertesi gün ADR getirisi ~ sapma: katsayı -0,89, t -5,3, N 34 (betimleyici, işlem yapılabilir değil) |
| ERELY | OTC Markets OTCPK | EREGL.IS | 0 $ | 86,9 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 951 bps, %90 1419 bps (N 32) |
| FOVSY | OTC Markets OTCPK | FROTO.IS | 0 $ | 74,9 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 251 bps, %90 939 bps (N 60); ertesi gün ADR getirisi ~ sapma: katsayı -0,64, t -4,2, N 33 (betimleyici, işlem yapılabilir değil) |
| TAVHY | OTC Markets OTCPK | TAVHL.IS | 39,6 bin $ | 9,2 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 77 bps, %90 206 bps (N 219); ertesi gün ADR getirisi ~ sapma: katsayı -0,60, t -8,0, N 553 (betimleyici, işlem yapılabilir değil) |
| TKKYY | OTC Markets OTCPK | SISE.IS | 0 $ | 98,4 | hayır (<50 bin $ ya da hacim-0 günleri çok) | sapma ölçülemedi (işlem görülen gün 4) |
| EKIVY | OTC Markets OTCPK | ENKAI.IS | 0 $ | 95,6 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 301 bps, %90 1788 bps (N 11) |
| KOZAY | OTC Markets OTCPK | KOZAL.IS | 0 $ | 96,0 | hayır (<50 bin $ ya da hacim-0 günleri çok) | yerel veri yok: sapma ölçülemedi |
| TKYVY | OTC Markets OTCPK | VAKBN.IS | 0 $ | 99,2 | hayır (<50 bin $ ya da hacim-0 günleri çok) | sapma ölçülemedi (işlem görülen gün 2) |
| TKFHY | OTC Markets OTCPK | TKFEN.IS | 0 $ | 97,2 | hayır (<50 bin $ ya da hacim-0 günleri çok) | sapma ölçülemedi (işlem görülen gün 7) |
| UELKY | OTC Markets OTCPK | ULKER.IS | 0 $ | 88,4 | hayır (<50 bin $ ya da hacim-0 günleri çok) | mutlak sapma medyan 608 bps, %90 1433 bps (N 28) |
| AELIY | OTC Markets OTCPK | ANHYT.IS | 0 $ | 100,0 | hayır (<50 bin $ ya da hacim-0 günleri çok) | sapma ölçülemedi (işlem görülen gün 0) |
| TKC | NYSE | TCELL.IS | 7,45 mn $ | 0,0 | evet (düşük likidite) | mutlak sapma medyan 70 bps, %90 192; P4a/P4b ve P11 (bkz. ana tablo); P11: ön kayıt kriterleri geçildi ama açılıştan girişte etki yok |
| TUR | NasdaqGM | XU100 (ETF) | 7,13 mn $ | 0,0 | evet | P1/P3/P5 ve P10 (bkz. ana tablo) |
| HEPS | NasdaqGS | yok (BIST kaydi dogrulanmadi) | 461,7 bin $ | 0,0 | evet | P6a/P6b: kullanılamaz (ham p 0,43; 0,45); P3 türü: yok |
| MRT | NYSE American | yok | 64,0 bin $ | 0,0 | evet | P7a/P7b: kullanılamaz (P7b ham p 0,0074, Holm 12: 0,089, OOS işareti zayıf, net −192 bps); P3 türü: yok |
| KSPI | NasdaqGS | Kaspi.kz (Kazakistan) | 38,32 mn $ | 0,0 | evet | HEPS ile günlük getiri korelasyonu 0,18 (son 12 ay 0,06) |

ARCAY kullanılmadı. KOZAY'ın yerel karşılığı KOZAL.IS Yahoo'da yok (HTTP 404); öbür sekiz yerel sembol indirildi.

## Betimleyici

| ölçü | değer | N |
|---|---|---|
| Medyan günlük $ hacim, son 12 ay: TUR / TKC / HEPS / MRT / BBVA | 7,13 mn / 7,45 mn / 461,7 bin / 64,0 bin / 36,8 mn $ | 251 gün |
| Kapasite (%1): TUR / TKC / HEPS / MRT / BBVA | 71,3 bin / 74,5 bin / 4,6 bin / 640 / 367,9 bin $ | |
| P10 TUR premarket barı VAR gün oranı (geçerli günler içinde) | %48,7 (312 / 641; 329 gün düştü) | 641 |
| P11 TKC premarket barı VAR gün oranı | %92,6 (600 / 648; 48 gün düştü) | 648 |
| P11 parite medyanı TKC_pre × USDTRY / (2,5 × TCELL) | 1,003 | |
| HEPS P3 türü (günlük, 2021-07-07+; IS son gün 2024-03-04) | katsayı −0,0225, NW t −0,66, p 0,506; OOS net −19,8 bps | 1130 gün, 132 işlem |
| MRT P3 türü (günlük, 2021-09-01+; IS son gün 2024-03-22) | katsayı −0,0164, NW t −0,23, p 0,818; OOS net −34,3 bps | 1102 gün, 316 işlem |
| KSPI–HEPS günlük getiri korelasyonu (2024-01-19+ / son 12 ay) | 0,183 / 0,058 | 722 / 251 |
| β (IS OLS eğimi): HEPS / MRT / BBVA-XBANK | 0,357 / 0,356 / 0,108 | IS son gün 2025-07-22 / 2025-07-11 / 2025-07-23 |

## Sayı defteri

`testler` = `kod/sonuc2_testler.csv` (satır: P6a 2, P6b 3, P7a 4, P7b 5, P9 6, P10a 7, P10b 8, P10a_hareketli 9, P10b_hareketli 10, P10a_acilistan 11, P10b_acilistan 12, P11 13, P11_acilistan 14, P11_hareketli 15, HEPS_P3turu 16, MRT_P3turu 17). `holm` = `sonuc2_holm.csv` (P1a 2 … P5b 7, P3 8, P6a 9, P6b 10, P7a 11, P7b 12, P9 13, P10a 14, P10b 15, P11 16). `maliyet` = `sonuc2_maliyet.csv`.

| sayı | dosya:satır / sütun | değer |
|---|---|---|
| P7b ham p / Holm 12 / OOS katsayı | testler:5 p_raw, coef_oos; holm:12 holm_12 | 0,0074 / 0,089 / 0,0142 |
| P7b OOS net (150 bps) | testler:5 oos_net_bps | −191,6 |
| P6a, P6b ham p | testler:2,3 p_raw | 0,433; 0,445 |
| P6b uzun-yalnız brüt (en iyi HEPS varyantı) | maliyet: P6b uzun-yalniz 80 | +119,4 brüt, +39,4 net, aralık [−54,0; +136,5] |
| P9 katsayı / ham p; OOS net (10 bps) | testler:6 | −0,0070 / 0,717; −12,3 |
| P10a katsayı / NW t; Holm 15 | testler:7 coef, nw_t; holm:14 holm_15 | 0,8947 / 16,77; 2,6e-43 |
| P10a OOS brüt / net (50 bps); bootstrap | testler:7 | 97,6 / 47,6; [25,0; 66,6] |
| P10a net @100 bps | maliyet: P10a uzun-kisa 100 | −2,4 |
| P10b katsayı; OOS net | testler:8 | 0,8590; 49,5 |
| P11 katsayı / NW t; Holm 15 | testler:13; holm:16 | −0,6143 / −13,41; 9,1e-35 |
| P11 OOS net; bootstrap; net @100 bps | testler:13; maliyet: P11 uzun-kisa 100 | 47,8; [15,9; 78,5]; −2,3 |
| P10a açılıştan giriş katsayı / OOS net | testler:11 coef, oos_net_bps | −0,0031 / −43,3 |
| P11 açılıştan giriş katsayı / OOS net | testler:14 | −0,0765 / −40,7 |
| P10a hareketli bar: katsayı, OOS net, alt sınır | testler:9 | 0,8486; 30,6; 4,5 |
| P11 hareketli bar: OOS net, alt sınır | testler:15 | 10,7; −39,1 |
| P10a tanı: y~A, y~−B katsayıları | sonuc2_premarket_tani.csv satır 2, 3 katsayi | 0,151; 0,061 |
| P1a Holm 7 / 12 / 15 | holm:2 | 0,144 / 0,226 / 0,226 |
| P5b ham p kural / gerçek | sonuc2_p5b_tufe.csv satır 2, 3 p_raw | 0,496 / 0,278 |
| HEPS / MRT P3 türü katsayı | testler:16, 17 coef | −0,0225; −0,0164 |
| OTC medyan $ hacim AKBTY / TAVHY | sonuc2_otc.csv satır 2, 11 medyan_dolar_hacim | 13 248 / 39 582 |
| TKC mutlak sapma medyanı | sonuc2_otc.csv satır 19 sapma_mutlak_medyan_bps | 70,4 bps |
| KSPI–HEPS korelasyon | sonuc2_betimleyici.csv satır 2 deger | 0,183 |
| Bakış önyargısı denetimi | sonuc2_bakis_onyargisi_kontrol.csv | 16 yeni assert, hepsi geçti |

## Sapmalar

Eşik, dönem, maliyet, başarı ölçütü ve işlem kuralı değiştirilmedi. Aşağıdakiler uygulama kararıdır (backtest.py'deki 1–14 numaralı kararlar aynen geçerli: BIST kapanışı günlük resmi kapanış 15:10 UTC, yarı gün kuralları, temettü ±1 gün, winsorize, NW gecikme 5, Holm, bootstrap 5 / 2000 sabit tohum).

1. **P10/P11 plasebo (ön kayıt dışı uygulama).** SPY ve EEM için premarket verisi yok. Plasebo getirisi: normal seans açılış fiyatından aynı çıkışa (P10a ilk saat barı kapanışı, P10b ve P11 15:30 UTC). Pencere sinyal anından kısa; plasebonun gücü bu yüzden daha düşük olabilir. P6–P9'da plasebo yalnız SPY (ön kayıt), P10/P11'de SPY ve EEM.
2. **IS/OOS bölünmesi her test çiftinin kendi geçerli günlerinin ilk %50'si;** a ve b testleri aynı bölünmeyi kullanır (HEPS 2025-07-22, MRT 2025-07-11, BBVA 2025-07-23, P10 2025-05-28, P11 2025-07-25). β yalnız IS günlerinden (assert: IS son gün ≤ bölünme tarihi); OOS'ta sabit.
3. **P6/P7/P9 sinyali** S = β·r(BIST_USD veya XBANK_USD, kapanış t−1 → t) − r(ADR, 15:30 t−1 → 15:30 t); BIST_USD için backtest.py'deki günlük resmi kapanış ve 15:10 UTC USDTRY. Geçerli gün için SPY'nin 15:30 ve kapanışı da gerekli (plasebo); varlığın saatlik barı olmayan günler dışarıda (MRT'de daha çok).
4. **P10/P11'de BIST fiyatı:** XU100 ve TCELL saatlik barları :30'da başlar; 13:00 UTC'den önce biten son bar 12:30'da biter (en çok 90 dk bayat izin). USDTRY o barın bitişine göre (P11'de TCELL ve USDTRY için 13:00'e kadar kapanan son bar). Premarket barı: 12:00 UTC başlangıçlı bar, kapanışı giriş fiyatı; "bar var" kuralı ön kayıttaki gibi; "hareketli" sağlamlık: h>l ya da o≠c.
5. **P10 önceki gün bacağı:** TUR 15:30 UTC (t−1), bir önceki birleşik takvim günü olmak zorunda; o günün premarket barı gerekmez. P10b çıkışı: aynı gün 15:30 UTC. Kışın ilk saat barı 15:30'da biter, P10a=P10b.
6. **P11:** önceki 20 günün ortalaması yalnız premarket barı olan önceki geçerli günlerden (ön kayıt "önceki 20 gün"ü böyle yorumlandı); ADR oranı 2,5 (parite medyanı 1,003).
7. **Tanı testleri (P10a/b ve P11 açılıştan giriş, tanı regresyonları)** ön kayıt dışıdır, aileye girmez, Holm'u etkilemez; yalnız Uyarı 1 için.
8. **Holm:** ilk 7 testin ham p'leri `sonuc_testler.csv`'den. 15'lik ailede P5b kural bazlı ham p ile; gerçek-tarihli sürüm ayrı sütun. Başlık sonuç (karar) 15'lik aileye göre (c1).
9. **Temettü bayrakları** HEPS, MRT, BBVA için de aynı yöntemle (adj/kapanış farkı).
10. **OTC:** ADR_USD(t) US kapanışı (21:00 UTC), yerel kapanış BIST 15:10 UTC, USDTRY günlük TRY=X kapanışı: zaman uyumsuzluğu var, sapmaya gürültü ekler (ön kayıttaki sabit oran yerine önceki 60 günün medyanına göre; ≥40 gözlem). Sapma dağılımı yalnız son 12 ayda ADR'nin işlem gördüğü (hacim > 0) günlerde; tahmin regresyonu 2023-12-05'ten, ardışık işlem günleri ≤5 takvim günü. OTC "ABD'de işlem yapılabilir" kararı yalnız hacimle verilmiştir (spread, aracı kurum erişimi değil).
11. **HEPS/MRT P3 türü:** IS/OOS bölünmesi kendi geçerli günlerinin ortası (P3'ün 2017 bölünmesi 2021+ örneğe uymaz); MRT verisi 2021-09-01'den başlıyor (ön kayıtta 2023 yazıyordu).
12. **TÜFE:** 5 web çağrısı kullanıldı; Uyarı için yukarıdaki doğrulama kapsamı.

## Açık kalanlar

- P10/P11 için kote (bid/ask) verisi ve gerçek emir dolumu yok; sonuç işlem sonucu değil. Bağımsız yeniden üretim yapılmadı (tanı sonucu zaten etkinin giriş fiyatı gürültüsü olduğunu gösteriyor).
- TÜFE 2024–2025 ve Tem–Ara 2026 yayın tarihleri resmi takvimden doğrulanamadı; PPK takvimi (ön kayıttaki ikinci doğrulama isteği) yeniden doğrulanmadı.
- HEPS'in BIST/KASE karşılığı doğrulanmadı; P6 yalnız XU100'e göre.
- OTC ADR oranları doğrulanmadı (sapma ortanca bazlı); 10 OTC sembolünde işlem görülen gün sayısı <30, sapma istatistiği güvenilmez. KOZAL.IS verisi yok.
- P7b: IS katsayısı 0,255 (t yüksek) ama OOS 0,014; örnek kısa (yaklaşık 1,4 yıl yarıları).
