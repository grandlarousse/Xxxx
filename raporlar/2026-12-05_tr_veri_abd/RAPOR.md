# Türkiye verisi ve BIST kapanışı ABD piyasalarında avantaj sağlar mı? (05.12.2026)

Yatırım tavsiyesi değildir. Bütün sayılar bu oturumda indirilen veriden ya da doğrulanmış kaynaklardan gelir; kaynağı olmayanlar "doğrulanmadı" diye işaretlidir.

## Kısa yanıt

- Bugün para yatırılabilecek, kanıtlanmış bir Türkiye→ABD stratejisi yok. 15 ön kayıtlı testin 12'si tutmadı. Kalan 3'ünün ikisi incelemede yanılsama çıktı.
- Varsayımında bir düzeltme gerekiyor. Türkiye verisi (TÜFE 10:00, PPK 14:00) ve BIST'in büyük kısmı ABD normal seansı açılmadan biter. TUR ETF ve Turkcell ADR (TKC) bu bilgiyi ABD açılışına kadar fiyatlıyor. Bilgi ağırlıkla ters yönde, ABD'den Türkiye'ye akıyor.
- Tek açık aday var: TKC'de ABD açılışından önce (premarket), BIST'teki Turkcell fiyatına göre ucuz kalan ADR'ye limit alış emri. Bu yalnızca Yahoo'nun saatlik işlem fiyatlarıyla görüldü. Gerçek alış-satış kotasyonuyla 20 gün para koymadan sınanmadan işlem yapılmamalı.
- ABD'deki Türk şirketleri: borsada yalnız TKC, HEPS ve MRT var. HEPS ve MRT çok sığ (günde 0,46 mn $ ve 0,06 mn $). 17 OTC ADR'nin hiçbirinde anlamlı işlem yok.

## Ne yapmalıyım

1. **Türkiye→ABD yönünde gerçek parayla işlem açma.** TUR, TKC, HEPS, MRT, BBVA ve OTC ADR'lerde test edilen hiçbir sinyal maliyet sonrası örneklem dışında (OOS) kazanç bırakmadı (tablo aşağıda).
2. **TKC premarket fikrini 20 işlem günü kağıt üstünde dene** (protokol aşağıda, "Tek açık aday" bölümü). Her gün 16:00 TSİ'de Midas'tan TKC'nin alış (bid) ve satış (ask) fiyatını, TCELL fiyatını ve USDTRY'yi not et. Dört ölçütün hepsi tutarsa küçük tutarla (birkaç bin $) dene. Biri tutmazsa fikri bırak.
3. **TUR'u premarket'te alıp satma.** TUR'un premarket'teki tahmini alış-satış farkı %1,5–1,7. Normal seansta bu fark %0,13.
4. **Zaman farkından yararlanmak istiyorsan yön ABD→Türkiye.** Bunu önceki iki raporumuz inceledi (`raporlar/2026-11-02_viop_leadlag/RAPOR.md`, `raporlar/2026-11-04_kapanis_1-3gun/PRATIK_LISTE.md`). Orada da çoğu etki açılışta fiyatlanıyor; TUPRS ve EREGL istisnaları rehberlerde.
5. **Vergi farkını hesaba kat.** BIST'te bireysel pay kazancında stopaj %0. ABD'de alıp sattığın payın kazancı ise yıllık beyanla %15–40 gelir vergisine girer ve kur farkı da vergilenir. Aynı şirkete (Turkcell, Garanti, Koç) BIST'ten girmek hem daha likit hem vergide daha avantajlı.
6. **TUR'u uzun vadeli Türkiye pozisyonu olarak tutacaksan:** düşük sabit ücretli kurum (Midas 1,5 $/işlem), normal seans ve limit emir kullan. MSCI'nin Ekim 2026'daki Türkiye kararlarını izle (aşağıda "Riskler").

## Gerekçe ve kanıt

### 1. Saatler: Türkiye bilgisi ABD açılışından önce geliyor

| Olay | TSİ | ABD doğu saati (kış / yaz) |
|---|---|---|
| TÜİK TÜFE | 10:00 (genelde ayın 3'ü; 2026'da 4 May, 5 Haz gibi kaymalar var) | 02:00 / 03:00 |
| BIST sürekli işlem | 10:00–18:00, kapanış seansı 18:00–18:10 | 02:00–10:10 / 03:00–11:10 |
| ABD premarket başlar | kış 12:00, yaz 11:00 | 04:00 |
| TCMB PPK kararı | 14:00 (2026: 22 Oca, 12 Mar, 22 Nis, 11 Haz, 23 Tem, 10 Eyl, 22 Eki, 10 Ara) | 06:00 / 07:00 |
| ABD normal seans açılır | kış 17:30, yaz 16:30 | 09:30 |
| ABD kapanır | kış 00:00, yaz 23:00 | 16:00 |

BIST ile ABD normal seansı kışın yalnız ~40 dakika, yazın ~100 dakika üst üste biniyor. Türkiye'ye özgü bilginin hemen hepsi ABD normal seansı açılmadan ortaya çıkıyor. Ölçtüğümüz kadarıyla:

- TUR ile dolar bazında BIST'in 5 dakikalık getirileri, iki piyasanın birlikte açık olduğu dakikalarda 0,71 korelasyonlu (30 dakikalıkta 0,91).
- BIST kapandıktan sonra TUR'un günlük oynaklığının (varyans) yalnız ~%6'sı gerçekleşiyor. Yani TUR'un o günkü hareketinin neredeyse hepsi BIST açıkken oluyor.
- iShares TUR'un NAV'ında "fair value" (kapanış sonrası düzeltme) uygulanıyor. Örneğin 20 Kasım 2026'da düzeltmeli NAV 29,91 $, düzeltmesiz 30,14 $ idi. 4 Aralık'ta fark yoktu, yani düzeltme her gün büyük değil. Bu yüzden "BIST kapanışı bayat kalır, ben farkı yakalarım" fikri ETF tarafında da zayıf.
- Literatür aynı şeyi söylüyor. Levy ve Lieberman (2013) TUR'u da içeren örneklemde, NAV'daki ve önceki günkü prim/iskontodaki düzeltmenin neredeyse tamamının ABD açılışında yapıldığını buldu. Ev piyasası kapalıyken ETF'i S&P 500'ün sürüklediğini gördüler.

### 2. ABD'de işlem gören Türk şirketleri ve Türkiye'ye açık şirketler

| Sembol | Ne | Borsa | Medyan günlük işlem (son 12 ay) | İşlem yapılabilir mi | Test sonucu |
|---|---|---|---|---|---|
| TUR | iShares MSCI Turkey ETF (AUM 153 mn $, gider %0,59) | Nasdaq | 7,1 mn $ | Evet; spread %0,13 | Gecikme yok (P1, P3, P5, P10) |
| TKC | Turkcell ADR (2 ADR = 5 pay, Citibank) | NYSE | 7,5 mn $ | Evet; tahmini spread ~%0,24 (4,2 $'da 1 sent) | Normal seansta yok (P4); premarket'te olası (P11) |
| HEPS | Hepsiburada (Kaspi.kz oy haklarının %85,17'si; TL ve IAS 29 ile raporluyor) | Nasdaq | 0,46 mn $ | Çok sığ; %1 hacim ≈ 4,6 bin $ | Yok (P6) |
| MRT | Marti (gelirinin neredeyse tamamı Türkiye'den; USD raporluyor) | NYSE American | 0,06 mn $ | Pratikte hayır; %1 hacim ≈ 640 $ | Yok (P7) |
| OTC ADR'ler (AKBTY, TKGBY, KHOLY, TKHVY, TRKNY, AEBZY, ACKAY, ERELY, FOVSY, TAVHY, TKKYY, EKIVY, KOZAY, TKYVY, TKFHY, UELKY, AELIY) | Akbank, Garanti, Koç, THY, Türk Telekom, Efes, Arçelik, Ereğli, Ford Otosan, TAV, Şişecam, Enka, Koza, Vakıfbank, Tekfen, Ülker, Anadolu Hayat | OTC | En yükseği TAVHY ~40 bin $; çoğunda günlerin %70'inden fazlasında hiç işlem yok | Hayır | Fiyatlar bayat; işlem yapılabilir fırsat değil |
| BBVA | Garanti BBVA'nın sahibi; Türkiye 2026'nın ilk 9 ayında grup kârının ~%8,7'si (789 mn € / 9,07 mr €) | NYSE ADR | 36 mn $ | Evet | Gecikme yok (P9) |
| KSPI | Kaspi.kz (HEPS'in sahibi) | Nasdaq | 38 mn $ | Evet | HEPS ile korelasyon 0,18; Türkiye etkisi küçük |

Notlar:
- Türk kökenli kurucuların ABD şirketleri (Udemy, Chobani) Türkiye verisine duyarlı değil. Udemy 11 Mayıs 2026'da Coursera ile birleşip borsadan çıktı. Chobani hâlâ halka kapalı.
- Trendyol, Insider, Getir, Dream Games ve Papara için ABD'de kamuya açık halka arz başvurusu bulunamadı. Yeşil Global Enerji (PWRU) Mart 2026'da başvurdu ama fiyatlanmadı.
- "ARCAY" Arçelik değil, Hollandalı Arcadis. Arçelik'in OTC sembolü ACKAY.

### 3. Test sonuçları (karar tablosu)

Testler hesaptan önce yazıldı (`kod/ON_KAYIT.md`). Saatlik testler 2024-02 → 2026-12 dönemini kapsıyor; ilk yarı örneklem içi, ikinci yarı örneklem dışı (OOS). Günlük test 2008 → 2026, OOS 2018'den itibaren.

Bir testin "aday" sayılması için dört ölçütün hepsi gerekli:
- 15 testin birlikte düzeltildiği p değeri (Holm) 0,05'in altında,
- OOS'ta etkinin aynı yönde ve en az yarı büyüklükte sürmesi,
- gerçekçi maliyetten sonra OOS'ta kazanç kalması,
- aynı sinyalin SPY gibi ilgisiz bir varlıkta (plasebo) etki göstermemesi.

"bps" yüzde birin yüzde biridir (100 bps = %1).

| Test | Soru | Sonuç | Karar |
|---|---|---|---|
| P1a | TUR, BIST'in gün içi hareketini BIST kapandıktan sonra geç mi yansıtıyor? | Katsayı 0,10, t 2,3; Holm p 0,23. OOS brüt 6 bps, 25 bps maliyetle net −19 bps | Kullanılamaz |
| P1b | Aynısı, ertesi güne kadar | Holm p 1,0; OOS net +8 bps ama güven aralığı [−13; +32] | Kullanılamaz |
| P3 | TUR, ABD öğleden sonrasındaki hareketine aşırı tepki verip ertesi gün düzeliyor mu? (2008–2026) | Katsayı −0,02, t −0,7 | Kullanılamaz |
| P4a, P4b | TKC, Turkcell paritesinden saptığında ADR kendini düzeltiyor mu? (normal seans) | Etki yok; net −50 / −60 bps | Kullanılamaz |
| P5a, P5b | PPK ve TÜFE günlerinde BIST'in tepkisi ABD açılışından sonra TUR'da sürüyor mu? | 24 ve 27 olay; anlamsız (gerçek TÜFE tarihleriyle de) | Kullanılamaz (örnek küçük) |
| P6a, P6b | HEPS, BIST ve TL hareketini geç mi yansıtıyor? | p 0,43 / 0,45; net −56 / −30 bps (80 bps maliyetle) | Kullanılamaz |
| P7a, P7b | MRT, aynı soru | P7b ham p 0,007 ama Holm 0,09; OOS'ta etki sıfıra iniyor (0,26 → 0,01); net −192 bps | Kullanılamaz |
| P9 | BBVA ADR, BIST bankalarını geç mi yansıtıyor? | Katsayı −0,01, p 0,72 | Kullanılamaz |
| P10a, P10b | TUR'un premarket fiyatı BIST'in sabahki hareketinin gerisinde mi? | Biçimsel olarak geçti (t 16,8; OOS net +48 bps). İncelemede yanılsama çıktı (aşağıda) | Kullanılamaz |
| P11 | TKC'nin premarket fiyatı Turkcell paritesinden sapınca düzeliyor mu? | Biçimsel olarak geçti (t −13,4; OOS net +48 bps). Gecikmeli girişte çöküyor; limit emirle olası | Canlı kotasyonla sınanmadan kullanılamaz |

Kapasite, yani medyan günlük hacmin %1'i: TUR ~71 bin $, TKC ~74 bin $, HEPS ~4,6 bin $, MRT ~640 $, BBVA ~368 bin $.

### 4. Premarket bulgusu neden yanılsama, TKC neden hâlâ açık?

Premarket'te TUR ve TKC çok seyrek işlem görüyor. TUR'da 12:00–13:00 UTC (15:00–16:00 TSİ) arasında günlerin yalnız yarısında işlem var, TKC'de %93'ünde. Bu saatte son işlem fiyatı ile BIST'in ima ettiği değer arasındaki fark (standart sapma ~85 bps), ABD normal seansının ilk saatinin sonuna kadar ~%87 kapanıyor. Ama farkın tamamı premarket'teki son işlem ile ABD açılışı arasında kapanıyor; açılıştan sonra kalan etki yok (katsayı ~0, net −43 bps).

Soru, o son işlem fiyatından gerçekten alıp satılabilir mi? İki bağımsız ajan sınadı. Biri bütün testleri ayrı koddan yeniden üretti; sayılar %20'den az farkla tuttu, hata ve bakış önyargısı (ileriyi görme) bulunmadı. Diğeri sonucu çürütmeye çalıştı.

- **TUR:** Kazanç, son işlem fiyatının alış ve satış kotasyonu arasında gidip gelmesinden geliyor (bid-ask bounce).
  - TUR'un premarket'teki tahmini alış-satış farkı 155–174 bps. Fırsatın kendini taşıdığı sınır ise 85–170 bps. Fark bu sınırın üstünde ya da sınırında.
  - Sinyalden sonraki ilk gerçek işlemde girilince OOS brüt kazanç 84 bps'den 40 bps'e, 13:00 UTC bar kapanışında girilince 23 bps'e düşüyor.
  - Sinyal fiyatına bekleyen limit emir günlerin yalnız %33'ünde doluyor. Dolan günler, dolmayanlardan çok daha az kazandırıyor (45 bps'e karşı 120 bps). Buna ters seçilim denir: emrin dolduğu günler, fiyatın aleyhine gittiği günlerdir.
  - Karar: kullanılamaz.
- **TKC:** Gecikmeli girişte de etki çöküyor (katsayı −0,13, t −1,5). Ama tablo TUR'dan farklı:
  - TKC'nin tahmini premarket spread'i ~35 bps, yani daha dar.
  - Limit alış emri OOS günlerinin %45'inde doluyor ve dolan işlemlerde brüt +72 bps bırakıyor.
  - Bu, Yahoo'nun saatlik en yüksek/en düşük fiyatlarına dayanan bir tahmin; gerçek kotasyon verisi yok.
  - Karar: canlı kotasyonla sınanmadan kullanılamaz.
- ABD'de piyasa yapıcıların premarket'te kotasyon verme yükümlülüğü yok. TUR'un gün içi gösterge değeri (iNAV) normal seansta yayımlanıyor. Bu da premarket fiyatlarının neden gürültülü olduğunu açıklıyor.

### Tek açık aday: TKC premarket için 20 günlük kağıt üstü deneme

Emir verme, yalnız not al. Saatler TSİ ve her iki mevsimde aynı (13:00 UTC).

1. **16:00'da (ABD açılışından kışın 90, yazın 30 dk önce) Midas'tan not al:**
   - TKC'nin alış (bid) ve satış (ask) fiyatı, son işlem fiyatı ve kotasyon miktarları,
   - TCELL'in BIST'teki son fiyatı,
   - USDTRY.
2. **Sapmayı hesapla:**
   - Orta fiyat = (bid + ask) / 2.
   - Parite = orta fiyat × USDTRY / (2,5 × TCELL). Aynı hesabı son işlem fiyatıyla da yap.
   - Sapma = ln(parite) − son 20 günün ortalaması. İlk günlerde ortalama yerine 0 kullan; parite tarihsel olarak 0,98–1,01 arasında.
3. **Kağıt üstü alış:** Sapma −%1 ya da daha düşükse (ADR, Turkcell'e göre en az %1 ucuzsa), bid fiyatına ve en çok son işlem fiyatına limit alış yaz. Sapma pozitifse bir şey yapma; açığa satış yok.
4. **Dolum:** ABD açılışına kadar (kış 17:30, yaz 16:30) TKC limitinin altında işlem görürse emir doldu say ve saatini not et.
5. **Çıkış:** 18:30 TSİ'de bid fiyatından kağıt üstü sat. Net getiri = ln(çıkış bid / limit) − komisyon (2 × 1,5 $ / pozisyon tutarı).
6. **Başarı ölçütleri (hepsi gerekli):**
   - (a) 16:00'daki TKC spread'inin medyanı ≤ 40 bps.
   - (b) Orta fiyatla hesaplanan sapmanın |−%1|'i aştığı gün sayısı, son işlem fiyatıyla hesaplanınkinin en az yarısı. Değilse sapma sıçramadan geliyordur.
   - (c) Sinyal günlerinin en az %35'inde dolum.
   - (d) Dolan işlemlerde ortalama net ≥ +30 bps ve en az 6 dolan işlem.
7. **Biri tutmazsa fikri bırak.** Hepsi tutarsa ilk gerçek işlemleri küçük tut. Kapasite üst sınırı medyan günlük hacmin %1'i, ~74 bin $.

### 5. Dolaylı kanallar: hepsi zayıf

- **Gelişen piyasa endeksleri:** Türkiye'nin MSCI Gelişen Piyasalar endeksindeki ağırlığı %0,4 (30 Ara 2025). Araştırmada görülen "%5,74" bölgesel EM EMEA endeksine ait. EEM/VWO üzerinden Türkiye etkisi ihmal edilebilir. Gelişen piyasa dolar tahvili ETF'i EMB'de Türkiye ~%4,1–4,2 (iShares, 2026). Başka bir kaynaktaki %4,62 doğrulanamadı.
- **BBVA:** Türkiye kârın ~%8,7'si. 19 Mart 2025 şokunda Garanti %9'dan fazla düşerken BBVA Madrid'de yalnız %1,03 düştü (tek kaynak). BBVA Madrid'de BIST kapanışından sonra da işlem görüyor. Testimizde (P9) ADR'de gecikme yok.
- **Altın:** Türkiye'nin 2026 3. çeyrek yatırım talebi 12,6 ton. Aynı dönemde küresel külçe ve sikke talebi 268 ton, merkez bankası alımları 321 ton. Türkiye verisi altını günlük ölçekte hareket ettirmez.
- **Türk yatırımcıların ABD hisse akımları:** ABD fiyatlarını etkileyecek büyüklükte değil. Yurt dışı hisse varlığının 4,77 mr $ olduğu bilgisi ikincil kaynakta, yılı belirsiz; doğrulanmadı.

### 6. Maliyet ve vergi (Türkiye'de yaşayan bireysel yatırımcı)

- **Komisyon:** Midas'ta ABD hissesi 1,5 $/işlem; 5.000 $'lık pozisyonda gidiş-dönüş ~%0,06. Garanti BBVA Yatırım'da binde 3 komisyon ve binde 5 döviz çevirme ücreti; gidiş-dönüş bu tek başına ~%0,6–1 eder.
- **Spread:** asıl maliyet. TUR normal seansta %0,13, premarket'te tahminen %1,5–1,7. TKC normal seansta ~%0,24, premarket'te tahminen ~%0,35.
- **Premarket erişimi:** Midas uzatılmış seansı 11:00–16:30 ve 23:00–03:00 TSİ olarak veriyor; ek ücret yok, limit emirle işlem. Bu saatler yaz saatine karşılık geliyor; kışın bir saat sonraya kayması beklenir (doğrulanmadı). Midas'ta açığa satış doğrulanamadı.
- **Vergi:**
  - Yurt dışında işlem gören payın kazancı yıllık beyanla %15–40 gelir vergisine tabi; istisna ya da beyan sınırı yok.
  - Alış ve satış o günlerin kuruyla TL'ye çevrilir; kur farkı da vergilenir.
  - Enflasyon düzeltmesi (Yİ-ÜFE) yalnız elde tutma döneminde artış %10 ve üstündeyse uygulanır; kısa vadeli işlemde fiilen yok.
  - BIST'te bireysel pay kazancı stopajı %0.
  - Döviz alımında BSMV binde 2.
- **ABD kuralı:** FINRA'nın "pattern day trader" kuralı (25.000 $ asgari) 4 Haziran 2026'dan itibaren kaldırıldı. Aracı kurumların geçiş süresi Ekim 2027'ye kadar.

### 7. Riskler

- **MSCI kararı:** 15 Ekim 2026'da Türkiye için endeks artışlarını dondurdu ve Haziran 2027'ye kadar ilerleme görülmezse Türkiye'yi gelişen piyasalardan çıkarma istişaresini gündeme getirdi. TUR için yapısal risktir. Bu bir sinyal değil, takvim olayıdır.
- **Yakın tarih:** Bir sonraki PPK 10 Aralık 2026. PPK günlerinde TUR'da bir avantaj bulamadık (24 olay).

## Emin olunmayanlar ve doğrulama kapsamı

- **Defter doğrulaması:**
  - 38 iddia kaynağından kontrol edildi: 29 doğru, 8 kısmen doğru (düzeltmeler metne işlendi), 1 doğrulanamadı (EMB %4,62; yerine iShares'teki ~%4,1–4,2 kullanıldı).
  - Ayrıca 1 iddia sentezde düzeltildi: MSCI EM'de Türkiye %5,74 değil, %0,4.
  - Kısmen doğru olanlar: TUR'un 1 Aralık primi görülemedi; fair value farkı her gün büyük değil; PPK listesine 22 Ocak eklendi; Petajisto'nun %7'si maliyet öncesi ve ikincil özetten; Kaspi'nin %85,17'si oy hakkı payı; Midas'ta "yalnız limit emir" ifadesi kesin değil.
- **Backtest:**
  - 15 ön kayıtlı test, Holm düzeltmesi, örneklem içi/dışı ayrımı, maliyet senaryoları ve plasebo uygulandı.
  - P1a, P10a, P10b ve P11 ayrı koddan bağımsız yeniden üretildi; sapma %20'nin altında, hata yok.
  - Premarket testleri için ayrıca çürütme denemesi yapıldı.
  - Uygulama sapmaları `ek/backtest_sonuclar.md` ve `ek/backtest2_sonuclar.md` içinde. Örnekleri: BIST kapanışı günlük resmi kapanıştan alındı; TÜFE tarihleri 2024–2025'te kural bazlı.
- **Sınırlar:**
  - Saatlik veri yalnız ~2,8 yıl; OOS yarısı ~1,4 yıl.
  - Kotasyon (bid/ask) ve premarket hacmi yok; Yahoo premarket hacmini 0 gösteriyor.
  - P5 olay sayıları küçük.
  - HEPS'te Kaspi'nin kalan paylar için çağrı ya da squeeze-out planı olup olmadığı 13D belgesinden okunamadı.
  - TKC'nin normal seans spread'i doğrudan ölçülmedi; günlük en yüksek/en düşük fiyattan tahmin edildi.
  - Yokluk iddiaları kesin değil: kaldıraçlı Türkiye ETF'i yok, ABD halka arzı başvurusu yok gibi.

## Kaynaklar

- iShares TUR ürün sayfası: https://www.ishares.com/us/products/239689/ishares-msci-turkey-etf
- Turkcell 20-F (ADR oranı): https://www.sec.gov/Archives/edgar/data/1071321/000110465922046077/tkc-20211231x20f.htm
- Levy ve Lieberman (2013), JBF 37(5): https://ideas.repec.org/a/eee/jbfina/v37y2013i5p1412-1421.html ; çalışma kâğıdı: https://econ.biu.ac.il/sites/econ/files/shared/riedp_1-13.pdf
- Petajisto (2017), FAJ: https://rpc.cfainstitute.org/research/financial-analysts-journal/2017/inefficiencies-in-the-pricing-of-exchange-traded-funds
- Turkcell fiyat keşfi (Aşçıoğlu ve diğ. 2015): https://ideas.repec.org/a/mes/emfitr/v51y2015i1p247-258.html
- BIST seans saatleri: https://www.isbank.com.tr/bist-islem-saatleri-ve-seans-aciklamalari
- PPK 2026 takvimi: https://finans.cnnturk.com/finans-haberler/tcmb-2026-ppk-toplanti-tarihlerini-acikladi-2378789
- MSCI EM bilgi kâğıdı: https://www.msci.com/downloads/web/msci-com/indexes/group/emerging-markets-indexes/MSCI%20Emerging%20Markets-cbr-en.pdf
- MSCI Türkiye dondurma haberi: https://whbl.com/2026/10/15/msci-freezes-certain-turkey-index-changes-warns-of-potential-market-downgrade/
- BBVA 2026 3. çeyrek sonuçları: https://www.bbva.com/en/economy-and-finance/earnings-3q2026/
- Kaspi 13D (HEPS): https://ir.kaspi.kz/media/Schedule_13D_10062026.pdf
- Marti 20-F: https://ir.marti.tech/sec-filings/all-sec-filings/content/0001213900-26-042974/ea0284871-20f_marti.htm
- Midas ücretler: https://www.getmidas.com/destek/profil-ve-hesap-bilgileri/ucretler-ve-komisyon/komisyon-oranlari-nelerdir
- Garanti BBVA Yatırım ücretler: https://www.garantibbvayatirim.com.tr/tr/ucret-ve-komisyonlar
- Yabancı hisse vergisi 2026 (Yapı Kredi): https://www.yapikredi.com.tr/medium/file/yabanci-hisse-senedi-gelirlerinde-2026-yili-vergi-durumu_71999/view
- FINRA Regulatory Notice 26-10: https://www.finra.org/rules-guidance/notices/26-10
- Ayrıntılı defterler: `ek/r1`–`ek/r5`, doğrulamalar `ek/dogrulama_A`–`D`, kod ve sonuçlar `kod/`.

## Devam notu

1. Soru: Türkiye verisi/BIST kapanışı ABD'de avantaj sağlar mı; ABD'deki Türk şirketleri dahil. Cevap: kanıtlanmış strateji yok; tek açık aday TKC premarket limit alışı (P11).
2. Ön kayıt `kod/ON_KAYIT.md`; hesap `kod/backtest.py` ve `kod/backtest2.py`, bağımsız kontrol `kod/dogrulama/`. Veri Yahoo'dan `kod/ydl.py` ile yeniden indirilir (veri repoda yok).
3. Sonuç tabloları `ek/backtest_sonuclar.md`, `ek/backtest2_sonuclar.md`; çürütme ve canlı protokol `ek/dogrulama_D_curutme.md`.
4. Açık iş: TKC canlı kotasyon protokolünün 20 günlük sonucu. Kullanıcı not aldığı tabloyu getirirse ölçütler (spread ≤40 bps, dolum ≥%35, net ≥+30 bps, ≥6 işlem) hesaplanır.
5. Önceki ilgili raporlar: `2026-11-02_viop_leadlag` (ABD→BIST öncülükleri), `2026-11-04_kapanis_1-3gun` (pratik liste).
