# C1 — Yöntem denetimi (eleştirmen): YONTEM_v1

_30.11.2026 · hesap öncesi denetim · araç: 8/25 · yatırım tavsiyesi değildir_

## Özet
Şartnamenin iskeleti doğru: R5 işlenemez diye etiketlenmiş, ileriye bakma kuralları yazılı, FDR ve plasebo testleri var. Yine de sonucu değiştirecek dört zayıflık var. Dördü de verideki kısa kontrollerle doğrulandı.

1. **Günlük "_on" sinyali gerçek kapanış sonrası bilgiyi ölçmüyor.** Yurt dışı close-to-close getirisi BIST'in kendi işlem gününü de kapsıyor. Saatlik örneklemde (n=576) ES 15:00→06:50 anlık görüntüsünün gap korelasyonu 0,460. Günlük ES=F_on ile korelasyon 0,272, ^GSPC_on ile 0,267, STOXX50E_on ile 0,092. Bu hâliyle önem sıralaması (Analiz A) Avrupa'yı ve Asya'yı sistematik olarak küçük gösterir ve sinyali seyreltir.
2. **2023-02-08 satırı bozuk.** O günün işlemleri iptal edildi. Satırda O=4186 var, C ise önceki kapanışa eşit. Sonuç: gap −%7,35, id +%7,35, cc 0. Bu satır bayat açılış bayrağına takılmıyor.
3. **Hedeflerin işlenebilirliği zayıf.**
   - XU100 spotunun likit bir aracı yok (ZPX30 "No trades").
   - F_XU030 açılış seansı çok sığ: medyan 97,5 kontrat, günlük 231 bin kontrat (≈%0,04).
   - Vadeli açılış emir toplaması 06:20–06:25 UTC'de bitiyor. Tokyo ve Seul 06:30 UTC'de kapanıyor. Yani vadeli açılışında "Asya aynı gün" bilgisi bilinmiyor.
   - Açılış seansı fiyatı yalnız 2022-09-23'ten beri var. Bu yüzden R1'in vadeli versiyonu tamamen OOS'a düşüyor.
4. **TL drift'i ve faiz.**
   - Spot long-only stratejiler TL faizini (günde ~10–14 bps) çıkarmadan değerlendirilirse "yılların ≥%65'i pozitif" kriteri drift sayesinde kendiliğinden geçer.
   - Kullanılabilir kuralı drift'ten arındırılmış zamanlama değeri üzerinden kalibre edilmeli.

Ek olarak:
- Test ailesi yazıldığı hâliyle yaklaşık **1.500–1.600 test** üretiyor (aşağıda hesap). Ölçülebilir güç ise sınırlı. Full dönemde t≥2 için yıllık Sharpe ≥0,49 gerekiyor. OOS'ta t≥1,5 için ≥0,53, saatlik örneklemde t≥2 için ≥1,3. Çözüm: hiyerarşik, önceden kayıtlı ve küçük bir doğrulayıcı aile; geri kalanı keşif.
- Bayat açılışın gün-içi hedefe mekanik "az tepki" taşıyıp taşımadığına baktım: corr(XU100_id, ES_on) = −0,03 ile 0,00 arasında, yani sorun görünmüyor. Yine de bayrak filtresi zorunlu kalmalı.

## Değişiklik listesi

### ZORUNLU
**Z1. Kapanış sonrası bilgiyi doğru ölç (sızma ve seyrelme).**
- Sorun: Panelde `X_on` yurt dışı close-to-close getirisi. ABD için 20:00 t-1 → 20:00 t aralığını kapsıyor, yani BIST t gününün tamamını içeriyor. Avrupa için yalnız 15:10→15:35 kısmı gerçekten kapanış sonrası.
- Kanıt: ES 15:00→06:50 için 0,460; ES_on için 0,272; STOXX_on için 0,092.
- Neden önemli: Önem sıralaması bu hâliyle yanlış çıkar ve kullanıcının "S&P yordu" izlenimini eşzamanlılıkla karıştırır.
- Düzeltme:
  - (a) Saatlik örneklemde sinyal = X(τ) / X(BIST kapanışı t, 15:10 UTC anlık görüntüsü).
  - (b) Uzun günlük örneklemde ana sinyal artık getiri olsun: X_on − β̂·BIST_cc_t, β̂ yalnız geçmiş 250 günle tahmin edilir. Buna ek olarak ABD açılış→kapanış (O→C) vekili kullanılsın.
  - (c) Close-to-close sürümü yalnız "ham" referans olarak raporlansın.
  - (d) TUR primi = ln TUR_C,t − ln(XU100_C,t / USDTRY_15:10,t). USDTRY için F_USDTRY uzlaşması kullanılsın, taşıma maliyeti düzeltmesiyle.

**Z2. Bozuk ve bayat günleri dışla.**
- Atılacak günler:
  - 2023-02-08 (iptal edilen gün). Ayrıca 2023-02-07→02-15 geçişi tek pencere sayılsın.
  - O==prevC ya da O==C olan günler. 2020–2026'da bunlar yılda %0,4–1,6.
  - 2015 bütünüyle (bayat oranı %9,5) ya da en azından o yıldaki bayraklı günler.
  - 2016'da gap ve id için bayraklı günler.
- Genel kural: C==prevC ve hacim/H=L kontrolüyle "işlem olmayan gün" bayrağı ekle.
- Gap ve id analizleri 2008'den önce kullanılmaz (şartname 2010+ diyor, iyi).

**Z3. Her rota ve her araç için τ'yu ayrı tanımla.**
- Spot açılış müzayedesi: 06:40–06:55 UTC. Tokyo, Seul, Tayvan ve Sidney o anda biliniyor.
- F_XU030 açılış müzayedesi: 06:20–06:25 UTC.
  - Tokyo/Seul (06:30 UTC) bilinmiyor. 2024-11-05 öncesinde Tokyo 06:00 UTC'de kapandığı için biliniyordu.
  - 2022-09-23 öncesinde "açılış" sürekli işlemin ilk fiyatı (06:30 UTC).
  - Vadeli R1'i iki alt dönemde ayrı raporla.
- Uzlaşma: 15:00–15:10 UTC VWAP (2023-02 öncesi 15:05–15:15). Sinyal en geç 15:00 UTC'de donmalı.
- Spot kapanış emir toplama 15:01–15:05 UTC.
- Yarım günlerde (kapanış 12:40 TSİ = 09:40 UTC) R2 ve saatlik 15:00 kuralı geçersiz. Yarım gün takvimini ekle, bu günleri dışla ya da ayrı ele al.

**Z4. Saatlik R2'de BIST'in kendi fiyatını aynı saate eşle.**
- Sorun: Kasım–Mart döneminde günlerin %38'inde XU100@1500 aslında 14:30 fiyatı.
- Neden önemli: Bu günlerde yurt dışının 14:30→15:00 hareketi "BIST geride kaldı" gibi görünür ve sahte bir yetişme (catch-up) sinyali üretir.
- Düzeltme: `@p1500_yas_dk` > 0 olan günlerde yurt dışı anlık görüntüyü de aynı yaşa çek ya da bu günleri at. Sonucu iki biçimde de raporla.

**Z5. Rota bazında işlenebilir araç kuralı.**
- "Kullanılabilir" etiketi yalnız F_XU030 sürümüne verilebilir. XU100 TRY/USD spot sonuçları "bilgi amaçlı" etiketiyle kalır, çünkü likit BIST 100 ya da BIST 30 ETF'i yok.
- Açılış müzayedesinde dolum yalnız küçük boyutta gerçekçi. Kapasite olarak os_qty'nin %10'unu raporla.
- Dolum duyarlılığı için iki ek fiyat kullan:
  - Açılış seansı fiyatı yerine ilk sürekli işlem fiyatı.
  - Uzlaşma yerine son işlem ya da kapanış fiyatı.

**Z6. TL drift'i, faiz ve kıyas.**
- Spot gece tutuşlarından (gap, cc, R4) günlük TL politika/TLREF faizi × takvim günü çıkarılsın. Vadelide faiz baza gömülü, bu yüzden çıkarılmaz.
- Long-only kurallar için asıl ölçü zamanlama değeridir: E[r·1{s>0}] − p·E[r], yani aynı gün sayısıyla rastgele long kıyası.
- Al/sat kurallarında yıl içi ortalama getiriyle drift düzeltmesi yapılsın (önceki çalışmadaki (iv)).
- Yön isabeti, taban oranla (P(r>0)) kıyaslanarak raporlansın.

**Z7. Test ailesini küçült, doğrulayıcı aileyi önceden kaydet.**
- Sorun: Yazıldığı hâliyle yaklaşık 1.300 strateji testi (Analiz B) ve yaklaşık 280 öncülük testi (Analiz A) var. Yıllık tablolar buna dahil değil.
- Düzeltme:
  - Doğrulayıcı aile ≤ 40 test: 4 rota × en çok 5 sürücü kümesi × 2 kural (işaret/z>1 ve ridge), yalnız F_XU030 ve tek hedef.
  - Sürücüler küme temsilcileriyle seçilsin: ES, TUR-artık, EEM, Avrupa, Asya sepeti, VIX.
  - Aile içi ana düzeltme Romano–Wolf / max-t (dairesel kaydırma) olsun; BH ikincil kalsın.
  - Diğer bütün testler "keşif" etiketiyle sayılır ama karar vermez.
  - Deflated Sharpe'ta deneme sayısı olarak gerçek sayım kullanılsın.

**Z8. Örneklem dışı protokol.**
- IS'te rota başına en iyi ≤ 3 varyant seçilsin. OOS (2019–2026-11) yalnız bunlar üzerinde Holm düzeltmesiyle test edilsin.
- OOS t≥1,5 tek taraflı yaklaşık p 0,067 demek. Çoklu testte yetersiz kalır, bu yüzden Holm ya da OOS içinde max-t uygulanmalı.
- Ek rapor: genişleyen pencereyle ileri yürüyüş (walk-forward); 2016-11-14 seans kırılması öncesi ve sonrası; 2023-06+ "normalleşme" dönemi ayrı.

**Z9. Geleceği kullanan parametreler.**
- β (artık sinyaller), σ (z-skoru), ridge katsayıları ve küme seçimi yalnız t−1'e kadarki veriyle hesaplanır.
- σ hesabına o günün getirisi girmez. LASSO/ridge hiperparametreleri yalnız IS içinde, zaman serisi çapraz doğrulamasıyla seçilir.

**Z10. Güç ve en küçük ölçülebilir etki önceden yazılsın.**
- Full dönem 2010–26, ≈16,9 yıl: t≥2 için yıllık Sharpe ≥0,49.
- OOS 7,9 yıl: t≥1,5 için Sharpe ≥0,53.
- F_XU030 9,7 yıl: Sharpe ≥0,64. F_XU030 OOS 2021+: Sharpe ≥0,62.
- Saatlik ≈2,3 yıl: Sharpe ≥1,3.
- Saatlik R2 ve R3 sonuçları baştan "güç yetersiz → en çok bilgi amaçlı" diye etiketlenebilir.
- Örtüşen tutuşlarda (R4 h>1) örtüşmeyen işlemler kullanılsın ya da HAC gecikmesi ≥ h, blok uzunluğu ≥ h olsun.

### ÖNERİLİR
**Ö1. Seans tablosu ve Asya sınıflaması (`zaman.py`).**
- BIST_SEANS'ta 2015-11-30 → 2016-11-11 arası kapanış 18:10 yazılmış, doğrusu 17:40. Kesim de 09:40 değil 09:15 olmalı (A4).
- 2016-11-14 satırı eklenmeli, 2015-11-30 ile 2019-10-04 arası öğle arası işlenmeli.
- 45 dakikalık "bilinmiyor" kuralı N225 ve KS11'in (06:00 UTC) yaklaşık 2.250 gününü gün-içine itiyor. 2000–2016 arasında BIST açılış emir toplaması 09:15 TSİ'den önce başlamadı (≥06:15 UTC yazın). Bu yüzden Tokyo ve Seul her dönemde açılıştan önce biliniyor; bu ikisini "gece" penceresine al.
- AXJO'da marj yalnız 5 dakika (06:10 ile 06:15 UTC). AXJO bilinmiyor kalsın ya da 2016-11 öncesi dışlansın.
- Değişiklikten sonra hazirla.py yeniden çalıştırılmalı.

**Ö2. R1 "az/aşırı tepki" rotasına BIST'in kendi gap tepkisi kıyası.**
- Gap→gün-içi dönüş (reversal) zaten bilinen bir etki.
- Artık sinyal (gap − β·yurt dışı), BIST'in kendi gap'inin ötesinde değer katıyor mu? Ayrı kontrol edilmeli: id ~ gap + artık modeli.

**Ö3. Maliyet ızgarası ve başabaş.**
- F_XU030 için 3/6/10 bps'ye 20 bps eklensin. Garanti'de azami binde 1,05 + BSMV yalnız komisyon olarak gidiş-dönüş ≈ 22 bps ediyor.
- Tik maliyeti 1,00 puan ≈ 0,7 bps. Borsa payı 0,4 bps/taraf. Açılış müzayedesinde etki ayrıca eklenmeli.
- Her strateji için başabaş maliyeti raporlansın.
- "Orta maliyet" kullanıcı profiline göre 10 bps alınsın.

**Ö4. R3 için kısmi gerçek veri.**
- İş Yatırım period=60, işlemdeki F_XU0301226 için 2026-01-02'den beri akşam saatlik fiyat veriyor (≈ 225 gün; ertelenmiş vade, aynı kontrat içinde getiri).
- Bu veriyle akşam son fiyatı → ertesi açılış/uzlaşma testi bilgi amaçlı yapılabilir.
- Yaz saatinde (EDT) akşam seansı 20:00 UTC'de, ABD kapanışıyla aynı anda bitiyor. Yani kullanıcının ham kuralının (R5) en yakın işlenebilir biçimi bu.
- Ayrıca ileriye dönük günlük toplama betiği hazırlanmalı.

**Ö5. Rejim ve kararlılık raporu.**
- Kayan 3 yıllık pencerelerle β ve korelasyon.
- Yabancı payı ve KKM dönemi etiketi.
- 2018-08, 2021-12, 2023-02, 2025-03-19 (devre kesici) ve 2026 fon krizi olaylarını çıkarınca sonuç değişiyor mu?

**Ö6. Kur ve USD hedefi.**
- XU100 USD için TRY=X günlük (00:00 UTC) kullanılmasın. Kapanışta F_USDTRY uzlaşması kullanılsın, taşıma maliyetiyle düzeltilsin ((TLREF − SOFR)/365 ≈ 10+ bps/gün).
- Açılışta USDTRY anlık görüntüsü uzun geçmişte yok. USD hedefini yalnız cc ile sınırla ya da ikincil bırak.

**Ö7. BZ=F ve GC=F roll düzeltmesi ya da roll günlerini dışlama.** ^TNX değişimi de sürücü listesine (en azından keşif olarak) eklensin.

**Ö8. Analiz A'da küme temsilcileri.** ES, ^GSPC, YM ve NQ neredeyse aynı serilerdir. Sıralama kısmi korelasyon ve ΔR² ile yapılsın, küme başına tek temsilci "önemli" sayılsın. Kullanıcıya verilecek liste ≤ 8 satır olsun.

**Ö9. "Kullanılabilir" kuralının netleştirilmesi.**
- "Bağımsız yeniden üretim ±%20" hangi ölçüt için? Net ortalama bps ve HAC t için olsun; işaret aynı kalmalı.
- Ek koşullar: OOS'ta ≥150 işlem, en büyük düşüş ve kapasite raporu, en iyi 10 işlem çıkarılınca da pozitif.
- "Çürütme turu" için önceki çalışmadaki (i)–(vii) listesi şablon olarak yazılsın.

### İSTEĞE BAĞLI
- **İ1. R6, seans içi saatlik öncülük.** ES veya STOXX'un son 60 dakikası → XU030'un sonraki 60 dakikası, 2024-07+. Kullanıcının "BIST geriden geliyor" sezgisinin doğrudan testi. Küçük aile tutulsun (≤ 6 test).
- **İ2. Türkiye 5 yıllık CDS ve eurobond getirisi.** Ücretsiz kaynak bulunursa kontrol değişkeni olarak eklenebilir.
- **İ3. Haftanın günü, tatil sonrası birikmiş pencere ve FOMC/TCMB günleri.** Kontrol kuklası olarak eklenebilir.
- **İ4. Sinyal büyüklüğüne göre beşli dilim tablosu.** Kullanıcı için "ES gece +%1 ise ortalama gap ve id" tablosu, en okunur çıktı olur.

## Tahmini test ailesi
Yazıldığı hâliyle:
- **Analiz A:** 42 seri × 3 hedef (gap/id/cc) × 2 dönem (tam, son 2 yıl) ≈ 252 test, artı 8 artımsal aday × 3 = 24 test. Toplam ≈ 276. Yıllık tablolar (≈2.100) bunun dışında.
- **Analiz B:**
  - R1: 2 hedef × 3 araç × 8 sürücü × 4 kural = 192.
  - R2: 192.
  - R3: 32.
  - R4: 3 gecikme × 3 tutuş × 3 araç × 8 × 4 = 864.
  - Toplam ≈ 1.280.
- **Genel toplam ≈ 1.550.** Maliyet seviyeleri ayrı test sayılmadı.

Önerilen: doğrulayıcı aile ≤ 40 (Z7), keşif ailesi ≈ 300–500. Keşif testleri sayılır ve BH ile raporlanır.

## Doğrulanan kontroller (bu oturum, veri/)
| kontrol | sonuç |
|---|---|
| corr(XU100_gap, ES 15:00→06:50 anlık) ile günlük _on (2023-12+, n=576) | 0,460; ES=F_on 0,272; ^GSPC_on 0,267; ES 15→20 0,238; STOXX50E_on 0,092 |
| 2023-02-08 satırı | O 4186, C 4505,3 (= 02-07 C); gap −0,0735, id +0,0735, cc 0; bayrak False |
| Bayat açılış oranı 2014–2026 | 2015 0,095; 2016 0,02; 2020–26 0,0–0,016 |
| Bayat açılış kaynaklı mekanik id ilişkisi | corr(XU100_id, ^GSPC_on) 2010–16 0,000; 2017–26 −0,034. Kanıt yok |
| F_XU030 açılış kaynağı | acilis_fiyati 1.357 gün, acilis_seansi 1.022 gün; medyan os_qty 97,5 kontrat, qty 231.236 kontrat |
| corr(F gap_open, ES_on) | 2022-09 öncesi 0,186, sonrası 0,300 |
| Saatlik panel | 746 gün (2023-12-01 → 2026-11-27), ES'li 576 gün |
| zaman.py BIST_SEANS | 2015-11-30 satırı 18:10 kapanış veriyor; A4'e göre 2016-11-14'e kadar 17:40 |
