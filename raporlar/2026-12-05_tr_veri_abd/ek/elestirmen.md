araç: 16/25

# Eleştirmen notu: RAPOR.md (Türkiye verisi → ABD), tek tur

Kontrol hesabı: `kod/dogrulama/curutme.py` kopyası, P11 limit dolumu için ek çıktı (`/tmp/claude-0/s/050335524268/scratchpad/elest/c2.py`, satırlar "XX"). Orijinal dosyalar değiştirilmedi. Kendi hesabımdan çıkan P11 sayıları: IS eşikleri q20 = −0,97 %, q80 = +1,09 %. OOS 290 gün. OOS uzun (alış) sinyali 34 gün, sıkı dolum 13 (%38). Dolan alışlarda brüt ortalama 76,5 bps, sd 101, SE 28. Dolmayan alış sinyallerinde brüt 115,5 bps. 13 dolumun sıralı brütü: −115, −53, −25, 59, 67, 70, 74, 78, 102, 107, 164, 218, 249.

### 1. TKC canlı protokolü 20 günde sonuç veremez · önem: yüksek
- **İtiraz:** (d) ölçütü "en az 6 dolan işlem" istiyor. Backtest sıklığıyla 20 işlem gününde beklenen alış sinyali ~2,3, beklenen dolum ~0,9. 6 dolum olasılığı pratikte sıfır. Protokol bu hâliyle her zaman "fikri bırak" sonucuna varır. Kullanıcı fikrin çürütüldüğünü sanır, oysa test yalnız yetersiz kalmıştır. (c) ölçütü de (dolum ≥ %35) 2–3 sinyalle anlamsız.
- **Kanıt:** kendi hesabım: OOS uzun sinyal 34/290 gün (%11,7), sıkı dolum 13/34. 20 gün × 0,117 × 0,38 ≈ 0,9 dolum. Taslakta RAPOR.md:15, 118–123; kaynak ek/dogrulama_D_curutme.md:41.
- **Önerilen düzeltme:** Süreyi "6 dolum olana kadar (tahminen 6–8 ay)" diye yaz. Daha verimlisi, geçmiş premarket kotasyon (NBBO) verisini bir kez satın alıp P11'i geriye dönük sınamak. Bunu 20 günlük elle not almanın önüne koy.

### 2. "Tek açık aday" fazla iddialı; ekonomik değeri ve kapasitesi abartılı · önem: yüksek
- **İtiraz:** Limit emir sonucu ön kayıt dışında. Birçok varyant denendikten sonra bulundu: gecikmeli giriş ×3, hareketli/tek fiyatlı bar, dokunma/sıkı dolum, TUR/TKC. Sonuç yalnız 13 OOS dolumuna dayanıyor: brüt t ≈ 2,7, net (~16 bps çıkış maliyeti sonrası) t ≈ 2,1, çoklu test düzeltmesi yok. Ön kayıtlı sağlamlık sürümleri de geçmiyor: P11_hareketli OOS net +10,7 bps, alt sınır −39; 100 bps maliyette net −2,3. Kapasite olarak yazılan ~74 bin $ tam günlük hacmin %1'i. Premarket hacmi ise bilinmiyor (Yahoo 0 gösteriyor); gerçek sınır bid'deki kotasyon miktarı. Kaba yıllık değer: ~10 dolum/yıl × ~%0,6 net × 5.000 $ ≈ 300 $/yıl. Bu, vergiden (%15–40) önce ve her gün 16:00'da takip karşılığında. 74 bin $ gibi gerçek dışı bir boyutta bile ≈ 4,4 bin $.
- **Kanıt:** kendi hesabım (yukarıda). ek/backtest2_sonuclar.md:35 (P11_hareketli), 131 (net @100 bps −2,3); ek/dogrulama_D_curutme.md:70 ("çoklu test düzeltmesine tabi tutulmadı"). Taslak RAPOR.md:9, 98, 123 (74 bin $).
- **Önerilen düzeltme:** Kısa yanıtta ve 4. bölümde dolum sayısını (13), t değerini, ön kayıt dışı olduğunu ve beklenen yıllık kazancı (yüzlerce $) yaz. Kapasiteyi "premarket'te bid'deki miktar, muhtemelen birkaç bin $" diye düzelt.

### 3. Protokolde 20 günlük ortalama yerine 0 kullanmak sinyali bozar · önem: yüksek
- **İtiraz:** Backtest'te sapma, önceki 20 günün premarket parite ortalamasından ölçülüyor. Protokol ortalama oluşana kadar 0 (parite 1,0) kullanmayı söylüyor. Bu ortalama 20 günlük denemenin sonuna kadar hiç oluşmuyor. Çeyreklik medyan parite 0,984 ile 1,010 arasında, yani ln cinsinden −%1,6 ile +%1,0 arasında geziyor; bu, −%1 eşiğiyle aynı büyüklükte. 2026 4. çeyrekte medyan 1,010. 0 kullanılırsa normal bir günde sapma ≈ +%1 çıkar. Gerçek −%1 sinyali ancak ~−%2 uçta görünür ve sinyaller backtest'tekinden de seyrekleşir. Dönem 2024 2. çeyrek gibi olsaydı tam tersi olur, neredeyse her gün sahte sinyal çıkardı. Ayrıca kullanıcının USDTRY'si (Midas alış/satış) Yahoo TRY=X orta kurundan sistematik olarak farklı olabilir. Bu fark da ancak aynı kaynaktan kurulan ortalamayla sıfırlanır.
- **Kanıt:** kod/dogrulama/curutme_sonuclar.csv, "P11 parite ... ceyrek medyan" satırları (0,998; 0,984; 0,991; 0,990; 0,996; 1,008; 1,005; 1,007; 1,003; 1,004; 1,007; 1,010). Taslak RAPOR.md:114; ek/dogrulama_D_curutme.md:37 ("1,0 kullan").
- **Önerilen düzeltme:** Başlangıç ortalamasını veriden hesaplayıp sayı olarak ver (son 20 premarket gününün ln parite ortalaması, şu an ≈ +%1,0). Kullanıcıya her gün aynı USDTRY kaynağını, alış-satış ortasını kullanmasını söyle.

### 4. TKC'de de ters seçilim var; rapor "TUR'dan farklı" diyor · önem: orta
- **İtiraz:** TKC alış sinyallerinde limitin dolmadığı günler daha çok kazandırıyor (115 bps), dolduğu günler daha az (76 bps). Bu, TUR'daki ters seçilimin aynısı, yalnız daha hafif. Ayrıca "OOS günlerinin %45'inde doluyor" ifadesi yanlış. %45, uzun-kısa sinyal işlemlerinin (67) dolum oranı. Yalnız alışta oran %38 (13/34). Açığa satış yokken geçerli olan sayı budur.
- **Kanıt:** kendi hesabım ("OOS long ... unfilled mean 115,5"). curutme_sonuclar.csv "2L SIKI dolum OOS" P11 satırı, n = 67. Taslak RAPOR.md:96–98.
- **Önerilen düzeltme:** "Limit alış, alış sinyali günlerinin ~%38'inde doluyor. Dolan işlemler dolmayanlardan az kazandırıyor (76'ya karşı 115 bps), yani ters seçilim TKC'de de var ama dolanlar hâlâ artıda" yaz.

### 5. TUR ters seçilim sayısı iki farklı tanımı karıştırıyor · önem: orta
- **İtiraz:** "45 bps'e karşı 120 bps" iki farklı ölçüyü karşılaştırıyor. 45, sıkı dolum tanımıyla ve OOS'ta. 120,4 ise dokunma tanımıyla ve tam örneklemde. Aynı tanımla karşılaştırma 71,5'e karşı 120,4 (dokunma, tam örneklem). Sonuç değişmiyor, ama sayı dayanağıyla tutmuyor.
- **Kanıt:** curutme_sonuclar.csv satır 44 ("2L dolan / dolmayan ... P10a, 71.5 / 120.4") ve "2L SIKI dolum OOS ... P10a 0.33 / 45.3". Taslak RAPOR.md:94; ek/dogrulama_D_curutme.md:27.
- **Önerilen düzeltme:** "Dolan günler 72 bps, dolmayanlar 120 bps (tam örneklem)" yaz ya da iki sayıyı aynı tanımdan ver.

### 6. Protokolün pratik adımları eksik ya da yanıltıcı · önem: orta
- **İtiraz:**
  - (i) Dolumu ölçmek için 16:00–17:30 arasındaki işlemleri görmek gerekiyor. Midas'ın premarket işlem geçmişi (zaman ve satış) gösterip göstermediği doğrulanmadı.
  - (ii) Backtest dolumu Yahoo'nun saatlik en düşük fiyatına dayanıyor. Bir sentlik adımda limitin altındaki tek bir küçük lot (odd-lot) ya da hatalı baskı "dolum" sayılıyor. Bu risk ek dosyada var, gövdede yok.
  - (iii) 4,21 $ fiyatta 1 sent = 24 bps, 2 sent = 48 bps. (a) ölçütü (≤ 40 bps) fiilen "medyan spread tek adım" demek; bu açıkça yazılmalı.
  - (iv) Kotasyon miktarı not ediliyor ama hiçbir ölçütte kullanılmıyor. Pozisyon üst sınırı olarak bağlanmalı.
  - (v) Backtest'te TCELL fiyatı 12:30 UTC'de biten bardan (30 dk eski). Protokolde canlı fiyat kullanılıyor. Sinyal backtest'tekiyle birebir aynı değil.
  - (vi) BIST verisinin Midas'ta gecikmesiz olduğu kontrol edilmeli.
- **Kanıt:** ek/dogrulama_D_curutme.md:68 (odd-lot, 5 dk–saatlik uyumsuzluğu); ek/backtest2_sonuclar.md:152 (TCELL 12:30 barı); data/daily/TKC son kapanış 4,21 $; taslak RAPOR.md:107–123.
- **Önerilen düzeltme:** Dolum kaynağı olarak premarket dahil 1 dakikalık grafiği (ör. TradingView) göster. Ölçütlere "limitin altında en az 100 adetlik işlem" ve "pozisyon ≤ bid miktarı" ekle. (a)'yı "spread çoğu gün 1 sent" diye yaz.

### 7. Atlanan pencere: ABD gece seansı BIST açılışını ve TÜFE anını kapsıyor · önem: düşük
- **İtiraz:** Rapor ABD tarafını kışın 12:00 TSİ'de başlıyor gibi gösteriyor. Oysa Blue Ocean ATS 20:00–04:00 ET çalışıyor; bu, kışın 04:00–12:00, yazın 03:00–11:00 TSİ demek. Midas da "ABD hafta içi 24 saat" ve bir "gece piyasası" sayfası ilan ediyor. BIST'in 10:00 açılışı ve TÜFE açıklaması bu pencerede kalıyor. Türk bilgisinin ABD'de bir mekânla birlikte aktığı tek test edilmemiş an burası. TUR ve TKC orada işlem görüyorsa en doğrudan fırsat burada aranırdı. Premarket'teki seyreklik ve ters seçilim düşünüldüğünde büyük olasılıkla sonucu değiştirmez, ama "her şeye bak" kapsamında bir cümle hak ediyor.
- **Kanıt:** ek/r1_enstruman_saatler.md:16 ("Blue Ocean ATS 20:00-04:00 ET ... TUR'un gece işlem uygunluğu doğrulanmadı"); Midas destek "gece piyasası" sayfası (getmidas.com/destek/amerikan-borsasi/gece-piyasasi; içerik doğrulanmadı). Taslak RAPOR.md:25–34 ve 136.
- **Önerilen düzeltme:** Saat tablosuna "ABD gece seansı (ATS)" satırını ekle. "TUR/TKC'nin gece seansında işlem görüp görmediği ve likiditesi doğrulanmadı; Midas'ta 10:00–12:00 TSİ arasında TKC kotasyonu var mı, bir kez bakılmalı" yaz.

### 8. HEPS'te olay riski ya da fırsatı yetersiz işlenmiş · önem: düşük
- **İtiraz:** Kaspi'nin payı %65,41'den (Ocak 2025) %75,96'ya (Aralık 2025), oradan ~%85–87'ye (2026) çıktı. Kalan azınlık için çağrı, kotasyondan çıkış ya da azınlığı çıkarma olasılığı, HEPS hakkında kullanıcıyı ilgilendiren tek somut olay. Prim de getirebilir, düşük likiditeyle zarar da. Taslak bunu yalnız "13D'den okunamadı" diye geçiyor. Bu bir veri gecikmesi fırsatı değil, sonucu değiştirmez. Yine de HEPS satırındaki "yok" hükmüne bir uyarı gerekiyor.
- **Kanıt:** web araması (forbes.kz, finance.yahoo.com Kaspi haberleri: %65,41 → %75,96 → %85,17/%86,7; çağrı teklifi haberi bulunmadı). Taslak RAPOR.md:47, 165.
- **Önerilen düzeltme:** HEPS notuna "Kaspi payını kademeli artırıyor (%65 → ~%86). Azınlık çağrısı ya da kotasyondan çıkış olasılığı var (doğrulanmadı); sığ hissede bu iki yönlü bir olay riski" ekle.

### 9. MSCI tarihi geçmişte kalmış · önem: düşük
- **İtiraz:** "Ne yapmalıyım" 6. madde "MSCI'nin Ekim 2026'daki kararlarını izle" diyor. Bu karar 15 Ekim 2026'da verildi ve bugün 5 Aralık 2026. İzlenecek olay Haziran 2027 yıllık piyasa sınıflandırma incelemesi.
- **Kanıt:** RAPOR.md:19 ve 147.
- **Önerilen düzeltme:** "Haziran 2027'deki MSCI piyasa sınıflandırma duyurusunu izle (Türkiye'nin gelişen piyasalardan çıkarılması gündemde)" yaz.

### 10. P1b ve "bilgi ters yönde akıyor" ifadesi · önem: düşük
- **İtiraz:** P1b, OOS'ta net pozitif çıkan tek Türkiye→ABD testi (+8 bps, OOS katsayı 0,40 > IS 0,21). Bootstrap alt sınırında kılpayı kaldı (−13,0'a karşı eşik −12,5). Güç düşük, ve raporda bunu destekleyen uzun örneklem kanıtı söylenmiyor. P3 (2008–2026, 3.826 gün) aynı soruyu günlük veride soruyor ve sıfır buluyor; rapor bunu P1b'nin yanında söylemeli. Ayrıca "bilgi ağırlıkla ABD'den Türkiye'ye akıyor" bu raporda test edilmedi. Dayanağı literatür ve önceki raporlar.
- **Kanıt:** ek/backtest_sonuclar.md:26–27; RAPOR.md:8, 73.
- **Önerilen düzeltme:** P1b satırına "uzun örneklemli günlük eşdeğeri P3 de etki bulmadı" ekle. Kısa yanıtta "ters yönde" iddiasına "(önceki raporlar ve literatür)" dayanağını yaz.

### 11. Telefonda okunabilirlik · önem: düşük
- **İtiraz:**
  - Kısa yanıtta ve ilk bölümlerde "ADR", "parite", "limit emir", "premarket" (ilk geçtiği yerde parantezle), "Holm" ve "plasebo" açıklanmadan kullanılıyor; bps tanımı ilk kullanımın hemen önünde, kısa yanıttan sonra.
  - Protokol her gün ln ve 20 günlük ortalama hesabı istiyor; telefonda zor. ln yerine yüzde fark (parite − 1) yeterli; fark ≤ 1 bps.
  - Kısa yanıt madde 3 tek cümlede üç koşul taşıyor.
- **Kanıt:** RAPOR.md:8–9, 64–66, 111–117.
- **Önerilen düzeltme:** Terimleri ilk geçtikleri yerde tek parantezle açıkla. Protokole hazır bir not tablosu şablonu ve yüzdeli formül koy.

### 12. Diğer aday kanallar sonucu değiştirmez; bir satırla kapatılmalı · önem: düşük
- **İtiraz:**
  - TUR opsiyonları: sığ ve yalnız normal seansta; dayanak zaten gecikmesiz.
  - Türk Eurobondları ve EMB: Türkiye payı ~%4; Londra saatinde fiyatlanıyor; ABD'de Türkiye'ye özgü tahvil ETF'i bulunmadı.
  - USDTRY: ABD'de likit TRY ürünü yok; Türk yatırımcı kuru zaten yurt içinde alıp satabiliyor.
  - CDS: bireysel yatırımcıya kapalı.
  - Kur şoku günleri: 2024–2026'da tek büyük olay var (19 Mart 2025, IS döneminde); istatistik çıkmaz.
  
  Hiçbiri sonucu değiştirmez, ama raporda bunlara bakılıp elendiği yazmıyor.
- **Kanıt:** RAPOR.md:125–130 (dolaylı kanallar yalnız EEM/EMB/BBVA/altın/akımlar).
- **Önerilen düzeltme:** 5. bölüme "Ayrıca bakılıp elenenler" diye tek satır ekle.

## Genel hüküm
Ana sonuç ayakta: ön kayıtlı 12 test ve tanılar, Türkiye→ABD yönünde maliyet sonrası kullanılabilir bir gecikme göstermiyor. Taslaktaki sayılar dayanaklarıyla büyük ölçüde tutuyor.
Zayıf halka "tek açık aday" TKC. Kanıt 13 ön kayıt dışı dolumdan ibaret, beklenen kazanç yılda yüzlerce dolar, ve önerilen 20 günlük protokol tasarımı gereği sonuç veremez (beklenen ~1 dolum, başlangıç ortalaması yanlış).
Düzeltme: TKC'yi "çok zayıf, ekonomik değeri küçük bir olasılık" diye küçült. Protokolü ya 6+ dolum olana kadar uzat ya da geçmiş kotasyon verisiyle tek seferlik bir sınamayla değiştir.
