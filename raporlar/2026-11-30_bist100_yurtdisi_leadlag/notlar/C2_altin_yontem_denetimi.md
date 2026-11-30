# C2 · Yöntem denetimi: ABD endeksleri ↔ XAUUSD şartnamesi (v1)

_30.11.2026 · eleştirmen · hesap öncesi · girdiler: YONTEM_altin_v1.md, G2_altin_veri.md, G1 özeti, veri/altin panelleri (7 kısa kontrol)_

## Özet
Şartname zaman tuzaklarını doğru tanımlıyor ama veri katmanında **üç sessiz hata** var. Hesap bunlar düzeltilmeden başlamamalı.
1. **2026 roll'ları bayraksız.** ES/NQ 16.03, 15.06 ve 14.09.2026'da Pazar açılışında kontrat değiştirdi; GC 28.01, 27.03, 27.05 ve 29.07.2026'da değiştirdi. 29.07'de değişim bar içinde oldu: 03:00 ET barı +155 bps. Sıçramalar 64–150 bps ve hiçbiri bayraklı değil. Neden: tespit yalnız "açılış − önceki kapanış" boşluğuna bakıyor, 18:00 ET seans açılışını da dışarıda bırakıyor.
2. **`getiri()` CME günlük arasını geçen her pencereyi siliyor.** 24 saatlik getiri 0 geçerli gözlem veriyor; bitişi 18–21 ET olan 4 saatlik pencere de 0. "ABD kapanışı → altın gece" ve 1 günlük ufuk bu araçla hesaplanamıyor.
3. **^GSPC/^NDX saatlik barları :30'da başlıyor.** Saat başı ızgarada 30 dk bayat kalıyorlar; 09:30 açılış baskısı da bayat. Bu, sahte öncülük üretir.

Yöntem tarafındaki ana riskler:
- **Altının güçlü trendi.** Saatlik dönemde GC +%43 log getiri, ES +%26. Bu trend, uzun ağırlıklı her kurala "alfa" gibi görünür.
- **Gün içi saat mevsimselliği.** Hem altının ortalama getirisi hem de oynaklığı saate göre değişiyor; z eşiği bu yüzden saat seçicisine dönüşür.
- **Dairesel kaydırma null'u** saat yapısını bozarsa anlamlılık şişer.
- **Rejim.** Saatlik veri tamamen 2022 sonrası rejimde. Günlük OOS ise iki rejimi karıştırıyor.
- **Maliyet senaryoları** enstrümana göre gerçekçi değil.
- **Test ailesi** yazıldığı hâliyle yaklaşık 250–320 kural; kayda değer bir şeyin FDR'den geçme olasılığı düşük.

Öneri: birincil aile ES (günlükte ^GSPC) üzerinde yaklaşık 40 kural olsun. NQ, YM ve RTY ikincil doğrulama ailesine gitsin.

## Değişiklik listesi

### ZORUNLU
1. **Bayraksız roll'lar.** Kontrol: ES−GSPC ve GC−GLD 16:00 ET baz sıçramaları.
   - ES/NQ: 16.03 (+72/85), 15.06 (+95/102), 14.09.2026 (+90/101 bps), snaproll=False.
   - GC: 28.01 (+66), 27.03 (+64), 27.05 (+75), 29.07.2026 (+150 bps).
   - 29.07'de değişim bar içinde: 03:00 ET barı o=4039,9 → c=4102,6.
   - **Düzeltme:** roll bayrağını üç kaynağın birleşimi yap: (i) takvim penceresinin tamamı, (ii) 18:00 ET açılış boşlukları da dahil boşluk tespiti, (iii) bar içi getirinin referansla farkı (GC↔GLD ve ES↔^GSPC, ABD saatlerinde 5×MAD). Referans yoksa (Asya saatleri) takvim penceresi günlerini maskele. Snaproll'u da bu birleşik bayraktan yeniden üret. Ya da baz sıçramasından geriye ayarlı (back-adjusted) seri kur.
2. **CME arası maskesi.** 17–18 ET arası fiyat boşluğu değil, duraklamadır.
   - **Düzeltme:** `getiri()` içinde `cme_ara` yalnız roll bayrağıyla birlikte geçersiz saysın. 1 günlük ufuk düzeltilmiş snapshot'tan hesaplansın. Hafta sonu maskesi kalabilir.
3. **^GSPC/^NDX saatlik zamanlaması.** Barlar :30'da başlıyor (5074/5081). 09:30 açılışı açılmamış hisselerin dünkü fiyatını taşır.
   - **Düzeltme:** gün içi testlerde endeks yerine ES/NQ kullan. ^GSPC'yi yalnız günlük 16:00 ET'de kullan. "Asya/Londra → nakit açılış" penceresinde hedef, ES'nin 09:30–10:30 getirisi olsun.
4. **Uygulama gecikmesi (günlük).** ^GSPC kapanışı 16:00'dan sonra kesinleşiyor; GLD de 16:00'da kapanıyor. Sinyali GLD'nin 16:00 kapanışından alıp aynı fiyattan girmek ileriye bakmaktır.
   - **Düzeltme (iki seçenek):** (a) sinyal ES 15:45–15:55'ten, giriş GLD 16:00'da; (b) sinyal ^GSPC 16:00'dan, giriş GC 17:00 ET (2024+) ya da GLD ertesi açılışında. Uzun örneklemde (b) şart.
   - Saatlikte ana sonuç T anında girişle hesaplansın. m5 örnekleminde (10 hafta) 5 dk gecikmeli giriş duyarlılığı raporlansın.
5. **Altın trendi.** Kıyas olarak yalnız "her zaman uzun" yetmez.
   - **Düzeltme:** net getiriyi (i) uzun ve kısa tarafta ayrı, (ii) altın getirisine regresyonun sabitiyle (alfa) ve (iii) aynı uzun/kısa oranına sahip rastgele sinyale karşı raporla. "Kullanılabilir" etiketi için alfa t ≥ 2 şart olsun.
6. **Gün içi mevsimsellik ve z.** Saatlik |z| eşiği sabit oynaklıkla normalize edilirse sinyaller ABD açılış saatlerinde kümelenir. Altının ortalama getirisi de saate göre değişiyor (StoneX: Asya +, ABD −).
   - **Düzeltme:** z'yi saat-of-day'e göre geçmişe dönük oynaklıkla hesapla (EWMA, t−1'e kadar). Y getirisinden IS'te tahmin edilen saat ortalamasını düş. Kıyasa "yalnız saat dilimi" kuralını (Asya uzun, ABD düz) ekle; hisse sinyalinin bunun üstüne katkısı test edilsin.
7. **Null tasarımı.** Saat cinsinden rastgele dairesel kaydırma, sinyalin saat dağılımını ve ortak oynaklık kümelenmesini bozar; null daralır, p küçülür.
   - **Düzeltme:** kaydırmayı tam işlem günü katlarıyla yap (≥ 5 gün, ±5 günü dışla). Böylece saat yapısı korunur. Ek olarak her iki seriyi birlikte örnekleyen durağan blok bootstrap kullan (blok ≈ 1 hafta).
8. **2022 rejim kırılması.** Günlük OOS (2017–2026) iki rejimi karıştırıyor. Saatlik verinin tamamı 2022 sonrası.
   - **Düzeltme:** OOS'u 2017–2021 ve 2022–2026 olarak ayrı raporla; ikisinde de aynı işaret gereksin. Yalnız saatlikte test edilebilen kurallar en fazla "aday (rejim koşullu)" etiketi alsın; günlük karşılığı tutmuyorsa "kullanılabilir" olamaz.
9. **Test ailesi ve FDR'nin tanımı.** Aile yazıldığı hâliyle ~250–320 kural. Endeksler ~0,9 korelasyonlu.
   - **Düzeltme:** hesaptan önce kural listesini dondur.
     - Birincil aile (~40 kural; BH q=0,10): ES (günlükte ^GSPC), GC (günlükte GLD), 2 yön, 3 ufuk, 2 eşik; (b), (c), (d) ve 3 özel pencere.
     - İkincil aile: NQ/YM/RTY/VIX; yalnız birincilde geçenleri teyit eder.
     - Maliyet senaryoları ayrı test sayılmaz.
     - Deflated Sharpe'ta N = toplam kural sayısı (~250).
     - BH bağımlılık altında da geçerli kabul edilir; duyarlılık için BY raporlansın.
10. **Örtüşen pencereler.** Saatlik ızgarada her saat ölçülen 4 saatlik getiri, (c)'nin günlük sinyalle haftalık tutuşu ve (b)'nin 3 günlük ufku örtüşüyor.
    - **Düzeltme:** NW gecikmesi ≥ ufuk (4 saat için ≥ 4; 1 hafta için ≥ 5). Tercihen örtüşmeyen örnekleme: (c) yalnız Cuma yeniden dengeleme. (b)'de olay kümele: 3 gün içindeki ardışık olaylar tek olay; %1 günlerinde bootstrap epizot bazında.
11. **"Kullanılabilir" kuralının kalibrasyonu.**
    - "Tam dönem t ≥ 2" OOS'u da içerdiği için çifte sayım yapar. Doğrusu: IS t ≥ 2 ve FDR (IS p'leriyle), OOS'ta aynı işaret ve tek yönlü t ≥ 1,65; parametreler OOS'ta yeniden optimize edilmez.
    - "Yılların ≥ %65'i pozitif" saatlikte anlamsız (2,4 yıl). Saatlikte bunun yerine "çeyreklerin ≥ %65'i" kullanılsın. Olay kurallarında yalnız ≥ 5 işlemli yıllar ya da çeyrekler sayılsın.
    - 5 bps "orta maliyet" enstrüman bağımsız olamaz (aşağıda).
    - Minimum işlem sayısı: IS ve OOS'ta ≥ 30.
12. **Maliyet ve uygulama.** Maliyet her pozisyon değişiminde kesilmeli; (c) ve altın→hisse kurallarında iki bacak. Enstrümana göre senaryolar (gidiş-dönüş; kaba tahmin, doğrulanmadı):
    - COMEX GC: ~0,5–1 bps ABD saatlerinde, 1–2 bps Asya'da; MGC ~1–1,5 bps.
    - Spot/CFD: spread ~0,7–1,5 bps; haber anında 5–10 kat. Gecelik swap ~1,5–2 bps/gün.
    - VİOP ons altın: likidite sığ, 10–20 bps varsayılsın. Seanslar ~06:30–15:15 ve 16:00–20:00 UTC; ABD kapanışını (20/21 UTC) ve Asya gecesini kapsamaz, bu yüzden "kapanış sonrası" ve "Asya" kuralları VİOP'ta uygulanamaz.
    - **Düzeltme:** kural × enstrüman uygulanabilirlik tablosu; senaryolar GC 1 / CFD 2 + swap / VİOP 15 bps. Karar, kuralın gerçekten uygulanabildiği en ucuz enstrümanla verilsin; "stres" senaryosu 2 katı.

### ÖNERİLİR
13. **ABD makro saatleri.** 08:30 ET verisi (CPI, NFP; 12:30/13:30 UTC) GC ve ES'nin aynı 08:00–09:00 barına düşer, yani bu ikili için eşzamanlıdır. ^GSPC ise 09:30'da tepki verir, bu da sahte "altın öncü" üretir (madde 3 bunu kapatır). Asıl risk ortak şoka verilen gecikmeli tepkinin (FOMC 14:00 ET sonrası geri dönüş; ör. 29.07.2026'da GC 14:00 barı +153, 15:00 barı −150 bps) öncülük gibi görünmesi.
    - **Düzeltme:** CPI, NFP, FOMC ve PCE günleri için olay takvimi kur (resmî takvimlerden sabit liste). Ana sonuçla birlikte bu günlerin 08:00–11:00 ve 14:00–16:00 ET pencereleri hariç tutulmuş sürümü raporlansın. Sonuç yalnız olay günlerinden geliyorsa "olay kuralı" diye etiketlensin.
14. **Kontrol değişkenleri.**
    - Reel faiz: TIP fiyatı yerine FRED DFII10 ve T10YIE (erişim denendi, 25.11.2026'ya kadar güncel; DFII10 = 2,73). Saat damgası günsonu ~15:30 ET civarı, doğrulanmadı; yalnız eşzamanlı kontrol olarak kullan.
    - DXY_1500 ve TNX_1500, 16:00 serileriyle 1 saat kayık. 2024+ için snap1600_DXY kullan; uzun örneklemde 2 günlük getiriyle duyarlılık yap.
    - Baur–McDermott'a göre USD ortak faktörü: DXY'ye ortogonalleştirilmiş altın getirisiyle tekrarla.
15. **Sıçrama maskesi sonuca bağlı.** `sicrama` bayrağı Y'nin kendi büyük boşluğuyla tetikleniyor. Gerçek kuyruk hareketleri de silinebilir: ES 10–11.04.2025, NQ 07/10/11.04.2025 bayraklı. Bu durum (b) ve güvenli liman testini kuyrukları kırparak yanlı kılar.
    - **Düzeltme:** bayraklı barları gözle sınıflandır. P&L'de yalnız ex-ante bilinen maskeler kullanılsın (takvim, roll). Sonuçlar sıçrama barları dahil ve hariç raporlansın. Ayrıca `rolling(500).bfill()` ilk 50 barda geleceği kullanıyor; küçük ama düzeltilsin.
16. **Uzun örneklemde zaman.** 2000–2004'te GLD yok. GC_settle1330 ↔ ^GSPC eşzamanlı korelasyonunda 2,5 saat kayma korelasyonu zayıflatır.
    - **Düzeltme:** eşzamanlı analiz 2005'ten başlasın, ya da 2000–04 için haftalık (Çar–Çar) getiri kullanılsın. Öncülük testinde 2000–04 kullanılmasın.
17. **Güç analizi.** Saatlik OOS ~1,2 yıl. Tek yönlü t ≥ 1,65 için yıllık Sharpe ≈ 1,5 gerekir. Sonucu önceden yaz: saatlik kurallarda "kanıt yok" büyük olasılıkla "etki yok" değil, "güç yok" anlamına gelir.
18. **VIX zamanlaması.** ^VIX 16:15 ET'de kapanıyor ve saatlik verisi hacimsiz; 16:15'ten sonra bayat. VIX'i yalnız seviye/rejim değişkeni olarak (t−1) kullan, öncülük X'i yapma; ya da ikincil aileye al.

### İSTEĞE BAĞLI
19. Yarım günler (7) ve tatil dönüşleri (27.11.2026) tüm kurallardan çıkarılsın; ayrı sayılsın.
20. (d) rejim filtresinin 60 günlük korelasyonu yalnız t−1'e kadar veriyle; korelasyon işareti 0 civarındayken bölge tanımı (|ρ| < 0,1 → filtre yok) önceden yazılsın.
21. (c)'de oran kuralı iki bacaklı ve oynaklık eşitlemeli olsun; hedge oranı IS'te tahmin edilip OOS'ta sabit tutulsun.
22. Ay ve çeyrek sonu yeniden dengeleme akışı hipotezi (güçlü hisse ayı → altına/altından akış) ikincil aileye eklenebilir.
23. (b)'de stres koşulu (VIX > 30: teminat satışı rejimi) önceden kayıtlı tek ikili bölme olsun (2020-03, 2026-03 tipi).

## Tahmini test ailesi büyüklüğü
- **Yazıldığı hâliyle (kural bazında, maliyet hariç):**
  - (a): 5 X (ES, NQ, YM, RTY, VIX) × 2 yön × 3 ufuk × 3 eşik = 90.
  - (b): 5 × 2 × 3 = 30.
  - (c): 4 × 2 pencere × 2 (ortalamaya dönüş / momentum) = 16.
  - (d): (a)'nın koşullu sürümü, 90–180.
  - Özel pencereler: ~6.
  - **Toplam ≈ 230–320.** Betimsel öncülük korelasyonları ayrıca ~160 (4 frekans × 2 yön × 4 gecikme × 5 X). Etkin bağımsız sayı ~80–110.
- **Önerilen:** birincil aile ~40 (BH q=0,10), ikincil ~120. Deflated Sharpe için N ≈ 250.

## Yapılan kontroller (7)
| # | Kontrol | Bulgu |
|---|---|---|
| 1 | snap1600 baz sıçraması ES−GSPC, NQ−NDX, GC−GLD | 2026 roll'ları bayraksız (madde 1). Tatil günü (26.05, 04.07, 26.11) sıçramaları ^GSPC bayatlığından. |
| 2 | `getiri` geçerli gözlem | adim 1: 12.484; adim 4: 10.607; adim 24: **0**; 4 saatlik pencerede bitişi 18–21 ET olan: **0** |
| 3 | Bar başlangıç dakikası | ^GSPC: :30 = 5074, :00 = 7. ES: :00 = 13.715 |
| 4 | ES 13–15.03.2026 | Cuma 16:00 kapanış 6636 → Pazar 18:00 açılış 6623,5, kapanış 6655,5. Roll Pazar açılışında, bayraksız |
| 5 | GC 28–29.07.2026 | 03:00 ET barı +155 bps bar içi; 18:00 açılış boşluğu −19,6 bps |
| 6 | Trend 2024-07→2026-11 | GC +%43,1, ES +%26,3 (log) |
| 7 | FRED DFII10/T10YIE | erişilebilir (HTTP 200) |
