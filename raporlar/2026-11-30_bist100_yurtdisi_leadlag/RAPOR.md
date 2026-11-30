# BIST 100'ü yurt dışı endekslerle yordamak ve ABD endeksleri ↔ altın: lead-lag testi

_30.11.2026 · veri 27.11.2026 kapanışına kadar · yatırım tavsiyesi değildir; kaldıraçlı vadelide sermayenin tamamı kaybedilebilir_

## Kısa yanıt

- Yurt dışı, özellikle ABD vadelisi (ES), BIST'in **ertesi sabahki açılış boşluğunu (gap)** güçlü biçimde yordar. ES'nin BIST kapanışından sonraki hareketi ile VİOP BIST 30 vadelisinin açılış boşluğu arasındaki korelasyon 0,61.
- Ama bu bir işlem fırsatı değil. Bilgi, sizin işlem yapabildiğiniz her anda fiyata zaten yansımış oluyor: BIST kapanışında, VİOP akşam seansında, sabah açılışta ve 1–3 günlük tutuşta. Test edilen 30 ön kayıtlı kuraldan ve yaklaşık 250 keşif kuralından maliyet sonrası geçen yok.
- "BIST geriden geliyor" izlenimi saat farkından doğuyor. BIST 18:10'da, ABD 23:00/24:00'te kapanıyor. Aradaki fark ertesi sabah açılışta tek seferde kapanıyor; açılıştan sonra BIST geride değil.
- Sizin kuralınız ("yurt dışı yükseldi → akşam al → ertesi gün sat") geçmişte işlem başına ~+20 bps kazandırmış gibi görünür. Ama bu hesap ileriye bakıyor. İşlem yapılabilir sürümü (VİOP akşam seansında almak) işlem başına yaklaşık −16 bps.
- Altın ↔ ABD endeksleri: saatlik ya da günlük öncülük yok (40 kuralın hiçbiri geçmedi). İlişki aynı dakikalarda yaşanıyor ve rejime göre değişiyor: 2005–2026 korelasyonu 0,08, 2026'da 0,44.

## Ne yapmalıyım

1. **Yurt dışını strateji olarak değil, sabah açılış beklentisi ve risk aracı olarak kullanın.** 09:00–09:20 TSİ arasında, VİOP açılış seansı 09:20–09:25'te emir topluyor, şu üçüne bakın:
   - S&P vadelisinin 18:10'dan bu yana değişimi: `CME_MINI:ES1!`
   - Türkiye ETF'inin ABD kapanışı: `NASDAQ:TUR`
   - Nikkei ve KOSPI: `TVC:NI225`, `KRX:KOSPI`

   Bunlardan sonra açılışın ne kadar yukarı ya da aşağı olacağını 3. bölümdeki tablodan okuyun. Bu bilgi şunlara yarar: açılış emrinin limit fiyatı, açılışta boşluğu kovalamamak, eldeki pozisyonun riskini ayarlamak.
2. **"Akşam al, sabah sat" kuralını işletmeyin.** VİOP akşam seansı fiyatı ABD'yi zaten izliyor. Ertesi açılışı belirleyen şey akşam seansı kapandıktan sonraki ABD gecesi, yani siz alırken bilinmeyen kısım.
3. **18:00'de "yurt dışı yükseldi, BIST geride kaldı" diye almayın.** O ana kadar bilinen yurt dışı hareketin ertesi güne katkısı sıfır (t 0,03).
4. **Açılıştan sonra "BIST henüz yetişmedi" diye almayın.** ABD gece hareketi ile gün içi getiri arasındaki korelasyon sıfır (−0,02 ile +0,03 arası).
5. **Kendi maliyetinizi öğrenin.** F_XU030'da 1 fiyat adımı ~0,7 bps. Ama bazı bankalarda komisyon tavanı binde 1,05, yani gidiş-dönüş ~21 bps. Bulunan bütün zayıf etkiler 10 bps'nin altında; yüksek komisyonla hiçbiri yaşamaz.
6. **Akşam seansını kendiniz izlemek isterseniz:** `kod/b3_saatlik/aksam_topla.py`'yi her akşam 23:30 TSİ'den sonra çalıştırın. Betik İş Yatırım'dan akşam seansı fiyatlarını biriktirir. Yaklaşık 250 gün sonra test yeniden yapılabilir. Bugünkü örneklem yalnız 62 gün.
7. **Altın:** S&P'ye bakarak altın al-sat yapmayın; öncülük yok, tepki aynı 5 dakika içinde bitiyor. Altını çeşitlendirici olarak tutun. Ama "S&P çökerse altın kurtarır" diye güvenmeyin: Mart 2020'de ve Mart 2026'da ikisi birlikte düştü, 2026'da korelasyon pozitif (0,44).

## Gerekçe ve kanıt

### 1. Varsayımların düzeltilmesi

| Sizin gözleminiz | Veri ne diyor |
|---|---|
| "S&P ile BIST inanılmaz koreli" | Aynı gün kapanıştan kapanışa korelasyon orta: 2010–16 0,35, 2016-11 sonrası 0,24, 2022'den beri 0,18. Saatleri eşleştirilince (15:10→15:10 UTC) 0,35. |
| "S&P BIST'i yordamakta" | Yalnız ertesi sabahın açılışını: corr(S&P dün, BIST bugünkü açılış gap'i) 0,19 (2022+ 0,23). Gün içini yordamıyor: corr −0,03. |
| "BIST daha geriden gidiyor" | Geride kalan kısım ertesi açılışta tek seferde kapanıyor. Açılış sonrası kalıntı yok. |
| "Akşam alayım, ertesi gün kârımı edeyim" | Hisse ve endeks akşam kapalı. VİOP akşam seansı açık ama fiyat ABD'yi zaten izliyor. Kural akşam seansında işlem başına ~−16 bps. |

Saat farkının etkisi:
- ES'nin BIST kapanışından (18:10) ABD kapanışına kadar olan hareketi ertesi gap'le 0,24 korele.
- ABD kapanışından ertesi sabaha kadar olan hareket 0,43 korele.
- İkisi birlikte 0,46 korele.
- BIST'in kendi seansında zaten gördüğü kısmın ertesi güne katkısı 0,00–0,03.

**Sizin kuralınızın neden harika göründüğü.** "S&P t günü yükseldiyse BIST'i t kapanışında al, t+1 kapanışında sat" kuralı, 2010–2026'da işlem başına brüt yaklaşık +20–22 bps getiriyor (t 4,9–6,5). Kazancın tamamı gece boşluğunda (+27–31 bps) oluşuyor. Bu boşluk S&P kapanmadan, yani siz bilgiyi öğrenmeden fiyatlanıyor. Bilgiyi öğrendikten sonra yakalanabilen gün-içi kısım −7 ile −9 bps. Aynı kural VİOP'ta ≈ 0. Spot hesapta ayrıca TL'nin nominal yükselişi var: her gün tutmak bile günde ~10,6 bps getiriyor.

### 2. Hangi yurt dışı endeksler önemli?

Ölçüt: BIST kapanışından sonraki hareketin ertesi açılış boşluğuyla bağı. "ES'e ek" sütunu, S&P vadelisine baktıktan sonra o endeksin ek bilgi taşıyıp taşımadığını gösterir (kısmi korelasyon). Saatlik örneklem 2024-07 → 2026-11, günlük 2016-11 → 2026-11.

| Endeks (TradingView) | Önem | Bağ | Ne zaman bakılır (TSİ) |
|---|---|---|---|
| S&P 500 vadeli (`CME_MINI:ES1!`) | **Ana gösterge** | XU100 gap 0,46, VİOP gap 0,61 | 09:00–09:20, 18:10'dan beri değişim |
| MSCI Türkiye ETF (`NASDAQ:TUR`) | **Önemli** | ES'e ek: 0,15 (XU100), 0,33 (VİOP); 2022'den beri güçleniyor | ABD kapanışı 23:00 (kışın 24:00) |
| Nikkei / KOSPI (`TVC:NI225`, `KRX:KOSPI`) | **Önemli** | Nikkei saatlik 0,46, ES'e ek 0,28 | 09:30'da kapanıyor: spot açılışta (09:40–09:55) biliniyor, VİOP açılış seansında (09:20–09:25) henüz bilinmiyor |
| Hang Seng sabahı (`TVC:HSI`) | Zayıf ama anlamlı | ES'e ek 0,12 | 09:00–09:30 |
| VIX (`CBOE:VIX`) | Orta, kararsız | Tek başına −0,19; ES'e eklenince işaret değişiyor | Ek bilgi sayılmamalı |
| Brent (`TVC:UKOIL`), USD/TRY gece | Belirsiz (keşif) | Yalnız 2024+ saatlik veride, günlükte yok | Olay kaynaklı olabilir |
| Euro Stoxx 50 / DAX (`TVC:SX5E`, `XETR:DAX`) | Gereksiz | ES varken ek bilgi yok (−0,08) | — |
| Gelişen piyasalar (`AMEX:EEM`), Brezilya, G. Afrika, Polonya, Yunanistan | Gereksiz | ES'e ek ≈ 0 | — |

Notlar:
- Tablo betimseldir: 757 test, BH düzeltmeli.
- Avrupa ve gelişen piyasaların "önemsiz" çıkması, bilgilerinin ES'te zaten bulunmasındandır.
- TUR'un önemi Türkiye'ye özgü bilgiden geliyor: ABD'de işlem gören Türkiye ETF'i, BIST kapandıktan sonra gelen Türkiye haberlerini fiyatlıyor.

### 3. Ertesi sabahı ne kadar yordar?

ES'nin BIST kapanışından ertesi sabaha kadar olan hareketi beş eşit gruba ayrıldı (2024-07 → 2026-11). Her grupta XU100'ün ortalama açılış boşluğu:

| ES gece hareketi | Ortalama açılış boşluğu |
|---|---|
| −%0,39'dan kötü | **−32 bps** (açılışların ~%63'ü aşağı) |
| −%0,39 … −%0,09 | +13 bps |
| −%0,09 … +%0,14 | +11 bps |
| +%0,14 … +%0,44 | +20 bps |
| +%0,45'ten iyi | **+49 bps** (açılışların ~%84'ü yukarı) |

- BIST açılışlarının ~%67–73'ü yukarı; ortalama boşluk +20 bps. Yön tahmini için "hep yukarı" demek ES'ye bakmaktan bile isabetli: %67'ye karşı %64. ES'nin değeri büyüklükte ve büyük düşüş günlerinde yönü çevirmesinde.
- Açılıştan sonraki gün içi getiri gruplara göre sistematik değişmiyor. Tutarlı bir devam ya da dönüş yok; büyük boşluklarda hafif bir dönüş eğilimi var (korelasyon −0,13), ama maliyeti karşılamıyor.

### 4. İşlem yapılabilir mi? Bütün rotalar

Araç olarak VİOP BIST 30 vadelisi (F_XU030) kullanıldı. BIST 100 vadelisi yok, likit BIST 30/100 ETF'i de yok. Maliyet gidiş-dönüş 10 bps.

| Rota (ne zaman alırsınız) | O anda bilinen | Sonuç | Hüküm |
|---|---|---|---|
| Kullanıcının ham kuralı (BIST kapanışında al) | S&P kapanışı **bilinmiyor** | +20–22 bps, ama ileriye bakıyor | İşlenemez |
| 18:00'de al (kapanış/uzlaşma) | ES, Avrupa, TUR'un 18:00'e kadarki hareketi | ES: t 0,03, −9,8 bps (n 216); TUR beklenenin ters yönünde | Kullanılamaz |
| VİOP akşam seansında al (~22:45–23:00) | ES'nin 23:00'e kadarki hareketi | Akşam fiyatı ES'yi izliyor (korelasyon 0,76). Kural −16 bps/işlem (62 gün) | Kullanılamaz |
| Sabah açılışta al (09:30) | ABD kapanışı, ES gece, Asya | ABD artığı: IS +0,6 / OOS −8,1 bps. Asya sinyali 2022-09'a kadar güçlüydü (t 3,7), VİOP açılış seansı başlayınca çöktü (−9 bps) | Kullanılamaz |
| 1–3 gün tut | 3 gecelik ES ve TUR toplamı | En iyi IS varyantı OOS'ta t 0,34 | Kullanılamaz |
| Seans içi (son saat → sonraki saat) | ES, Euro Stoxx | \|t\| ≤ 1,34 | Kullanılamaz |
| Açılış aşırı tepkisine karşı işlem (Asya literatürü) | Açılış boşluğu | Ters işaretli, OOS zayıf | Kullanılamaz |

İstatistik:
- Doğrulayıcı aile 30 testten oluşuyor; 2017-03 → 2026-11, IS 2017–2021, OOS 2022–2026. Düzeltme yöntemi Romano–Wolf (dairesel kaydırma, 1.000 tekrar).
- En küçük düzeltilmiş p 0,10 (Asya sinyali). IS'te seçilen 4 varyantın hiçbiri OOS'ta geçmedi (Holm p ≥ 0,80).
- Keşif ailesi: B2'de 123, B3'te 128 test. BH q < 0,10 olan yok.
- Bağımsız çürütme denemesi önceden yazılmış 4 alternatif tanım denedi (saatlik ES, 11:30'da giriş, tatil hariç, yalnız büyük günler). En küçük p 0,21.

Akşam seansı ayrıntısı (gerçek fiyatlar, İş Yatırım saatlik, F_XU0301226, 2026-08-27 → 11-25, taze fiyatlı 62 gün):
- Akşam fiyatı ES'nin 18:00 → 23:00 hareketini β 0,37 ile izliyor; korelasyon 0,76, kışın 0,90.
- Akşamdan sonra ES yönünde kalıntı yok; işaret hafif ters (β −0,10, t −1,1).
- Ertesi açılışı, akşam kapanışından sonraki ABD gecesi belirliyor (t 4,2). Bu kısım giriş anında bilinmiyor.
- Kışın akşam seansı ABD kapanışından 1 saat önce bitiyor. Yazın ikisi aynı anda kapanıyor.
- Ön vadede akşam makası ~2 bps; ikinci vadede ~10 bps.

### 5. Neden böyle? Literatürle uyum

- **Klasik bulgu:** ABD'deki yenilik diğer piyasalara hızla geçer (Eun & Shim 1989). ABD gündüz getirisi, kapalı piyasanın gece getirisiyle korelelidir; 1987 çöküşü sonrası dönem dışında gecikmeli taşma yoktur (Lin, Engle & Ito 1994).
- **Japonya:** ertesi gün öngörülebiliyor, ama işlem maliyeti ve vergiden sonra kâr kayboluyor (Becker, Finnerty & Gupta 1990).
- **Türkiye:**
  - S&P'nin İMKB'yi 4 güne kadar etkilediği bulunmuş (Berument & Ince 2005, 1987–2004). Ama o dönemde kapanış saatleri eşlenmemişti.
  - 2013–2023'te aynı gün BIST–S&P koşullu korelasyonu ortalama ~0,20 (Esen, ODTÜ tezi).
  - BIST'te örneklem dışı öngörü ekonomik kazanca çevrilemiyor (Demirer & Yüksel 2025).
- **Ülke ETF'leri:** kapalı piyasaların gece boşluğunu öngörüyor (Kansoy 2025; 31 ülkede FOMC anlarında katsayı 0,197). Türkiye'nin bulunduğu grupta katsayı küçük ve anlamsız (0,068). Bizim TUR bulgumuz 2022'den beri güçleniyor.
- **Aşırı tepki:** Asya vadelilerinde uç ABD hareketinden sonra gün içi dönüş görülmüş (Fung, Lam & Lam 2010). Kore'de bu aşırı tepki 2009'da gece vadelisi açılınca kaybolmuş (Han, Hwang & Ryu 2015). VİOP akşam seansı 17.01.2020'de başladı. BIST'te ABD artığının açılış boşluğuna geçiş katsayısı 2020-03'te 0,22'den 0,07'ye düştü (Chow p 0,001). Bu, Kore örneğiyle uyumlu ama kanıt değil: aynı dönemde COVID ve rejim değişimi de var.

### 6. ABD endeksleri ↔ XAUUSD (ek istek)

**Veri tuzağı.** Yahoo'nun altın vadelisi (GC=F) günlük "kapanışı" 13:30 ET'deki COMEX uzlaşması, S&P ise 16:00'da kapanıyor. Bu 2,5 saatlik fark düzeltilmezse sahte bir "S&P altını öncülüyor" bulgusu çıkar. Bu yüzden günlük testler 16:00'da kapanan GLD ile yapıldı.

**Bağ, rejime göre** (GLD–S&P günlük korelasyonu; bağımsız kodla birebir yeniden üretildi):

| Dönem | Korelasyon |
|---|---|
| 2005–2026 | 0,08 |
| 2022–2026 | 0,20 |
| 2026 | 0,44 (60 günlük tepe 0,81, 24.06.2026) |
| Saatlik ES–altın, 2024-07 → 2025-08 | ≈ 0,02 |
| Saatlik ES–altın, 2025-09 → 2026-11 | 0,38 |

- 2022'deki pozitif bağ, dolar ve reel faiz kontrol edilince eksiye dönüyor (−0,14).
- 2024–26'daki bağ kontrollere dayanıklı (0,25). Yani bugün altın ve S&P'yi ortak bir risk iştahı birlikte hareket ettiriyor.

**Öncülük yok.**
- 40 kuraldan oluşan ön kayıtlı aile test edildi: günlük 24 (2005–2026), saatlik 16 (2024-07 → 2026-11).
  - Kurallar: S&P → ertesi gün altın ve tersi, büyük düşüş sonrası altın, S&P/altın oranı, korelasyon rejimi filtresi, Asya gecesi → ABD açılışı.
  - 40 kural birlikte düzeltildiğinde en iyi q değeri 0,30, o kuralın da işareti ters.
- Gücün yeterli olduğu yerde sonuç "etki yok", "kanıt yetersiz" değil. Günlük ana kurallarda saptanabilir en küçük etki işlem başına 7–10 bps, saatlikte 1–2 bps. Maliyeti karşılayacak bir etki dışlandı.
- 5 dakikalık veride eşzamanlı korelasyon 0,42, bir bar önce ya da sonra ≈ 0. Altın S&P'ye aynı 5 dakika içinde tepki veriyor (Baur & Kuck 2020 ile uyumlu).
- Granger testleri anlamsız: günlükte en küçük p 0,074, saatlikte ≥ 0,14.

**Güvenli liman mı?**
- S&P'nin en kötü %5 günlerinde GLD'nin aynı gün ortalaması tanıma göre −24 ile −13 bps arasında; en kötü %1 günlerinde −58 ile +1 bps arasında. Hiçbiri anlamlı değil.
- 2008–09 kriz günlerinde altın yükseldi (+54 bps). 2020'deki nakde kaçışta düştü (−63 bps).
- Mart 2026'da S&P −%5,2, GLD −%11,7. Altının 2013'ten beri en kötü ayıydı; WGC bunu kaldıraç azaltmaya bağlıyor.
- Literatür de etkinin kısa sürdüğünü söylüyor: altın aşırı şoklardan sonra yalnız ~15 işlem günü güvenli liman. Şokun ertesi günü altın alan yatırımcı yaklaşık 15 gün sonra kaybediyor (Baur & Lucey). Hisse ve altın aylık gözlemlerin %17'sinde birlikte düşmüş (Erb & Harvey 2013).

**Sonuç:** Altın–S&P ilişkisi işlem sinyali değil. Hedge oranı ve risk bilgisi olarak kullanılabilir: bugünkü pozitif korelasyon, altının hisse riskini eskisi kadar azaltmadığı anlamına geliyor.

## Emin olunmayanlar ve doğrulama kapsamı

**Sınırlar:**
- **Akşam seansı:** gerçek fiyatlı yalnız 62 gün ve tek kontrat var (ücretsiz geçmiş veri yok). Sonuç ön vade sonuçlarıyla ve modelle yapılan önceki çalışmayla uyumlu, ama yaz/kış ayrımında güç yetersiz.
- **Saatlik örneklem ~2,4 yıl.** "Kullanılabilir" eşiğini geçmek için yıllık Sharpe ≥ 1,3 gerekirdi; küçük etkiler görünmez kalabilir.
- **VİOP açılış seansı fiyatı ancak 2022-09-23'ten beri var.** Öncesinde açılış, sürekli işlemin ilk fiyatı. Asya sinyalinin IS gücü buna bağlı çıktı.
- **Spot XU100 için likit araç yok.** Spot sonuçlar bilgi amaçlıdır ve TL taşıması düşülerek okunmalıdır.
- **Türkiye CDS ve eurobond verisi ücretsiz bulunamadı.** Kapanış sonrası Türkiye'ye özgü bilgi yalnız TUR üzerinden ölçüldü.
- **Brent ve USD/TRY gece hareketi** yalnız 2024+ saatlik veride bilgi taşıyor; olay kaynaklı olabilir (keşif).
- **Yahoo verisinin zaman tuzakları düzeltildi:**
  - Kur serisi bir gün geç.
  - Altın uzlaşması 13:30 ET.
  - Kışın 14:30 saatlik barı eksik.
  - Vadeli roll sıçramaları.
  - 2023-02-08'de iptal edilen işlem günü.
  - Kalan bilinmeyen hata riski yeniden üretimle sınırlandı.

**Doğrulama kapsamı:**
- **Yöntem denetimi:** hesaptan önce iki eleştirmen çalıştı (BIST ve altın). BIST'te 10, altında 12 zorunlu düzeltme uygulandı. Örnekler: günlük sinyalin BIST gününü kapsaması, deprem günü satırı, kış 14:30 barı, TL drift'i, 2026 roll'ları, CME arası maskesi.
- **Defter doğrulaması:** 55 literatür ve piyasa yapısı iddiası kaynağına karşı kontrol edildi. 44'ü doğru, 10'u düzeltildi (çoğu kapsam ya da tarih ayrıntısı), yanlış ya da doğrulanamayan yok.
- **Bağımsız yeniden üretim:** ajanların kodunu kullanmadan ham veriden yazılan kodla 24 ana sayı yeniden hesaplandı. 16'sı tuttu, 7'si ±%20 içinde kaldı, 1'i tutmadı.
  - Tutmayan iddia "boşluk gün içinde hafifçe sürüyor" idi; rapordan çıkarıldı.
  - "Yön isabeti" ifadesi "hep yukarı" tabanına göre düzeltildi.
  - Altının güvenli liman bulgusu tanıma duyarlı olduğu için anlamsız diye raporlandı.
- **Veri kontrolü:** Kasım 2026'daki iki büyük S&P düşüşü (05.11 −%4,45, 20.11 −%3,77) SPY, ES, Dow ve Nasdaq'ta da aynı. Veri hatası değil.
- **Test sayısı:**
  - BIST: 30 doğrulayıcı, ~250 işlem kuralı keşif testi, 757 betimsel test, 9 çürütme testi.
  - Altın: 40 birincil kural ve ikincil doğrulama ailesi.
- **Çift doğrulama (yeniden üretim ve çürütme):** ilk elemeden geçen kural olmadığı için kural bazında gerekmedi. Bunun yerine "kalıntı yok" sonucunun kendisi çürütülmeye çalışıldı.

## Kaynaklar

Veri:
- Yahoo Finance (günlük 2000+, saatlik ~730 gün, 5 dk 60 gün).
- Borsa İstanbul VİOP günlük bülteni (2017-03 → 2026-11, 2.442 gün).
- İş Yatırım endeks geçmişi ve VİOP saatlik akşam fiyatları.
- FRED DFII10/T10YIE.

Piyasa yapısı:
- VİOP Prosedürü rev.70 (01.07.2026): https://borsaistanbul.com/files/borsa-istanbul-as-vadeli-islem-ve-opsiyon-piyasasi-proseduru.pdf
- BIST seans saatleri duyurusu (14.11.2016): https://borsaistanbul.com/duyuru/11541/borsa-istanbul-seans-saatleri-degisiyor
- VİOP akşam seansı başlangıcı (17.01.2020): https://bigpara.hurriyet.com.tr/borsa/haber/viopta-aksam-seansi-basliyor_ID1459655/

Literatür (BIST ve küresel öncülük):
- Berument & Ince (2005): https://repository.bilkent.edu.tr/items/59540919-299e-40f9-818d-a7df294d3eb9
- Esen, ODTÜ tezi: https://open.metu.edu.tr/bitstream/handle/11511/108307/thesis.pdf
- Demirer & Yüksel (2025): https://avesis.tedu.edu.tr/yayin/a4dcbb97-932f-4c2d-a1cc-7b5d91e81a57/do-industries-lead-the-stock-market-evidence-from-an-emerging-stock-market
- Kansoy (2025): https://ora.ox.ac.uk/objects/uuid:ff7cb246-7307-4650-88fb-cc40a229622a/files/sbk128d32q
- Levy & Lieberman: https://econ.biu.ac.il/sites/econ/files/shared/riedp_1-13.pdf
- Becker, Finnerty & Gupta (1990): https://ideas.repec.org/a/bla/jfinan/v45y1990i4p1297-1306.html
- Lin, Engle & Ito (1994): https://www.nber.org/papers/w3911
- Fung, Lam & Lam (2010): https://scholars.hkbu.edu.hk/en/publications/do-the-prices-of-stock-index-futures-in-asia-overreact-to-us-mark/
- Han, Hwang & Ryu (2015): https://ideas.repec.org/a/taf/applec/v47y2015i54p5868-5885.html
- Li, Sakkas & Urquhart (2022): https://ideas.repec.org/a/eee/finmar/v57y2022ics138641812100001x.html

Literatür (altın):
- Baur & Lucey (2010): https://econpapers.repec.org/RePEc:bla:finrev:v:45:y:2010:i:2:p:217-229 ve çalışma kâğıdı https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp198.pdf
- Erb & Harvey (2013): https://people.duke.edu/~charvey/Research/Published_Papers/P113_The_golden_dilemma.pdf
- Hauptfleisch, Putniņš & Lucey (2016): https://ideas.repec.org/a/wly/jfutmk/v36y2016i6p564-586.html
- Baur & Kuck (2020): https://ideas.repec.org/a/eee/finlet/v33y2020ics1544612319301448.html
- WGC (2026): https://www.gold.org/goldhub/research/gold-strategic-asset-2026-edition/20448
- Kitco (Mart 2026): https://www.kitco.com/news/article/2026-04-08/dissecting-what-really-happened-and-what-didnt-during-golds-iran-war

Önceki çalışmalar (bu depo): `raporlar/2026-11-02_viop_leadlag/RAPOR.md`, `raporlar/2026-11-04_kapanis_1-3gun/notlar/k_dis*.md`.

## Dosyalar

- `notlar/`: yöntem şartnameleri (v1 ve dondurulmuş v2, BIST ve altın) ve iki yöntem denetimi.
- `ek/`: ajan notları.
  - A1–A4: veri, literatür, piyasa yapısı.
  - B1–B3: önem sıralaması, günlük rotalar, saatlik ve akşam.
  - G1–G4: altın kolu.
  - V4–V5: bağımsız yeniden üretim.
  - `defterler/`: iddia defterleri ve doğrulamaları.
  - `b1_res`, `b2_res`, `b3_res`, `altin_res`: sonuç tabloları.
- `veri/`: işlenmiş paneller (günlük ve saatlik, VİOP ön vade, altın).
- `kod/`: bütün betikler. Paneller `kod/veri/hazirla.py` ile yeniden üretilir; ham veri scratchpad'deydi ve repoda yok.
- `kod/b3_saatlik/aksam_topla.py`: VİOP akşam fiyatlarını her gün biriktirme betiği.

## Devam notu

1. Bulgu: yurt dışı (ES, TUR, Nikkei/KOSPI) BIST'in yalnız açılış boşluğunu yordar. İşlenebilir kalıntı yok: 30 doğrulayıcı test ve ~250 keşif testi, bağımsız çürütme dahil.
2. Altın ↔ S&P: öncülük yok (40 kural). Korelasyon rejime bağlı, 2026'da 0,44.
3. Ana dosyalar: bu `RAPOR.md`, `notlar/YONTEM_v2.md`, `notlar/YONTEM_altin_v2.md`, `ek/B1_onem_siralamasi.md`, `ek/B2_gunluk_rotalar.md`, `ek/B3_saatlik_aksam.md`, `ek/G3_altin_gunluk.md`, `ek/G4_altin_gunici.md`, `ek/V4_bist_yeniden_uretim.md`, `ek/V5_altin_yeniden_uretim.md`.
4. Açık iş: `aksam_topla.py` ile akşam seansı verisini ~250 güne çıkarıp R3'ü yeniden test etmek. TUR-artığının 2022 sonrası güçlenmesini ayrıca izlemek.
5. Ham veriyi yeniden indirmek için: `kod/veri/ydl.py`, `kod/viop/` (bülten), `kod/altin_veri/ydl.py`. Ardından `kod/veri/hazirla.py`.

---
Maliyet: Seviye L · 18 alt ajan, hepsi opus (kullanıcı isteği):
- 11 üretici.
- 2 eleştirmen (yöntem denetimi).
- 5 doğrulayıcı (3 defter, 2 bağımsız yeniden üretim ve çürütme).
- 2 üretim dalgası (her kolda veri/araştırma → hesap) ve 2 doğrulama turu.
- Kontrol noktasını geçen 3 ajan: A2 42/40 (bülten indirmesinin bitmesi beklendi), A3 36/35 (son dosya yazımı), A4 48/35 (resmî seans olguları yeni bilgi getiriyordu).
- Sınır aşılmadı.
