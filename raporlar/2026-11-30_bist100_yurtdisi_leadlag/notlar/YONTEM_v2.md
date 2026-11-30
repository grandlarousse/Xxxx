# Yöntem şartnamesi v2 (DONDURULDU): BIST 100 ← yurt dışı endeksler

_30.11.2026 · v1 + C1 denetimi (notlar/C1_yontem_denetimi.md) + A1/A2/A4 olguları · doğrulayıcı aile hesaptan önce donduruldu · yatırım tavsiyesi değildir_

## 0. Olgular ve veri düzeltmeleri

**Olgular (A4):**
- BIST kapanışı 2016-11-14'ten beri 15:10 UTC. Öncesinde 17:40 TSİ: yazın 14:40 UTC, kışın 15:40 UTC.
- VİOP akşam seansı 2020-01-17'den beri 19:00–23:00 TSİ (16:00–20:00 UTC). Yalnız endeks vadelilerinde, Cuma dahil. Yarım günlerde yok.
- F_XU030 seans sonu ~2023-02-15'ten beri 18:10. Uzlaşma = 18:00–18:10 miktar ağırlıklı ortalama (öncesinde 18:05–18:15).
- VİOP açılış seansı 2022-09-23'ten beri: emir toplama 09:20–09:25.
- XU100 vadelisi yok. İşlenebilir araç F_XU030. Likit BIST 30/100 ETF'i yok.

**Ana ajanın uyguladığı düzeltmeler (kod/veri/zaman.py ve hazirla.py; paneller yeniden üretildi):**
- Seans tablosu: 2015-11-30 → 2016-11-11 arası kesim 09:15, kapanış 17:40. 2016-11-14'ten beri kesim 09:40, kapanış 18:10.
- Tokyo, Seul ve Tayvan 'bilinmiyor' kuralından muaf.
- 2023-02-08 takvimden çıkarıldı: 02-07 → 02-15 tek pencere.
- `XU100_islem_yok` bayrağı eklendi (C == önceki C).

**Hesap ajanlarının uygulayacakları:**
- (i) 2008 öncesi gap ve gün-içi kullanılmaz. Bayat açılış ve işlem yok bayraklı günler gap ve id analizlerinden çıkarılır.
- (ii) Yarım günler, saatlik veriden ya da bilinen arife takviminden tespit edilip R2 ve saatlik kurallardan çıkarılır.
- (iii) Saatlik XU100@p1500 sütununun `_yas_dk` > 0 olduğu günlerde (Kasım–Mart, 14:30 fiyatı) yurt dışı anlık görüntü aynı yaşa çekilir ya da gün atılır. İki sürüm de raporlanır; XU030 saatlikle çapraz kontrol yapılır.
- (iv) BZ=F ve GC=F roll günleri düzeltilir ya da dışlanır.
- (v) Bütün β, σ, ridge ve küme seçimleri yalnız t−1'e kadarki veriyle yapılır. σ'ya o günün getirisi girmez. Bu, kodda bir birim testiyle sınanır.

## 1. Sinyaller (karar anında bilinen bilgi)
- **Günlük panelin X_on sütunu** yurt dışının close-to-close getirisidir ve BIST'in t gününü de kapsar. Yalnız 'ham referans' olarak raporlanır.
- **Ana günlük sinyaller:**
  - `ES_res_t` = ES=F_on(t+1 penceresi) − β̂·XU100_cc_t. β̂ geçmiş 250 günle hesaplanır. Bu, BIST kapanışından sonraki ABD hareketinin vekilidir.
  - `TUR_res_t` = TUR_cc_t − β̂₁·XU100_cc_t − β̂₂·ΔUSDTRY_t. Kur kaynağının zaman damgası ve taşıma maliyeti belgelenir; duyarlılık iki kaynakla yapılır.
  - `EEM_res`, `EU_res` (Euro Stoxx 50) aynı biçimde kurulur.
  - `ASIA_on`: BIST açılışından önce kapananlar. Spot için Tokyo, Seul, Tayvan, Sidney. Vadeli τ için 2024-11-05'ten beri Tokyo ve Seul yok; Tayvan ve Sidney var.
  - `ASIA_day`: BIST seansı içinde kapananlar (HK, Şanghay, Hindistan). Yalnız R2'de, kapanışta bilinir.
- **Saatlik sinyal:** X(τ)/X(15:10 UTC önceki gün) anlık görüntüleri. Seri 2023-12'den, vadeliler 2024-07'den başlar.

## 2. Analiz A: önem sıralaması (betimsel, karar vermez)
- **Küme temsilcileri:**
  - ABD (ES / ^GSPC / NQ / YM / RTY'den biri, en iyisi IS'te seçilir).
  - TUR-artık.
  - Gelişen piyasalar (EEM).
  - Avrupa (STOXX50E / DAX).
  - Asya-gece (N225 / KS11).
  - Asya-gün (HSI / Şanghay).
  - VIX.
  - Emtia ve dolar (Brent, altın, DXY, ^TNX).
  - Gelişen piyasa emsalleri (EWZ / EZA / EPOL / GREK).
- **Ölçüler:**
  - Saatlik örneklemde gap korelasyonu ve yön isabeti, taban oranla birlikte.
  - Günlük örneklemde (2016-11-14+, ayrıca 2010–2016) artık sinyal korelasyonu.
  - ES kontrolünde kısmi korelasyon ve ΔR².
  - Kayan 3 yıllık β ve korelasyon; yıllara göre tablo.
  - Eşzamanlı bağ: saatlik 15:10→15:10 UTC getirileri.
- **Kullanıcıya verilecek liste** en çok 8 satır. Beşli dilim tablosu: "ES gece hareketi şu dilimdeyken ortalama gap, id ve cc".

## 3. Analiz B: doğrulayıcı aile (DONDURULDU, 30 test, yalnız F_XU030)
Ortak tanımlar:
- Araç: F_XU030 ön vade, bülten 2017-03 → 2026-11.
- Kural: sign(z), |z| > c, al ya da sat. z = sinyal / t−1'e kadarki 250 günlük std.
- Örtüşmeyen işlemler. Roll içeren işlem atlanır.
- Giriş ve çıkış fiyatları:
  - Açılış = ACILIS FIYATI (2022-09-23'ten beri açılış seansı fiyatına eşit; öncesi ilk sürekli işlem fiyatı; iki dönem ayrıca raporlanır).
  - Uzlaşma = UZLASMA FIYATI.

| # | Rota | Sinyal (τ'da bilinen) | İşlem | c | Test |
|---|---|---|---|---|---|
| 1–10 | **R1 sabah** | ES_res, TUR_res, EEM_res, EU_res, ASIA_on(vadeli τ) | açılış(t+1) → uzlaşma(t+1) | 0,5; 1 | 10 |
| 11–14 | **R2 kapanış (günlük vekil)** | ASIA_day_t | uzlaşma(t) → açılış(t+1) ve → uzlaşma(t+1) | 0,5; 1 | 4 |
| 15–18 | **R2 kapanış (günlük vekil)** | ES_res_{t−1} (BIST t'yi de kapsayan bayat bilgi; "geride kalma" testi) | uzlaşma(t) → uzlaşma(t+1) ve → uzlaşma(t+3) | 0,5; 1 | 4 |
| 19–26 | **R4 çok günlü** | ES_res ve TUR_res, 3 günlük toplam (t−2..t) | uzlaşma(t) → uzlaşma(t+1) ve → uzlaşma(t+3) | 0,5; 1 | 8 |
| 27–30 | **R1 karşı-kural (aşırı tepki / gün-içi dönüş, Fung-Lam-Lam)** | açılış gap'inin ES_res ile ima edilen gap'ten sapması (gap − β̂·ES_res), ayrıca kıyas olarak yalnız gap | açılış(t+1) → uzlaşma(t+1) | 0,5; 1 | 4 |

**Bilgi amaçlı rotalar (aileye girmez, en çok "bilgi amaçlı / aday" etiketi alır):**
- R2-saatlik (2024-07+): ES, STOXX ve TUR'un 15:00 UTC'ye kadarki hareketi → uzlaşma(t) → açılış(t+1) / uzlaşma(t+1).
- R3 akşam seansı (İş Yatırım saatlik akşam fiyatları, 2026; yaklaşık 225 gün):
  - Aynı kontrat içinde: akşam son fiyatı (~20:00 UTC) → ertesi açılış ve uzlaşma.
  - Sinyal: ES'nin 15:10 → 20:00 UTC hareketi, ya da akşam fiyatının ES'nin ima ettiği değerden sapması.
  - Yaz ve kış ayrı raporlanır.
- R6 seans içi: ES ya da STOXX'un son 60 dakikası → XU030'un sonraki 60 dakikası; en çok 6 test.
- R5: kullanıcının ham kuralı ileriye bakar, işlenemez. Yalnız gösterim amaçlı hesaplanır.

**Keşif ailesi:** diğer sürücüler, spot XU100, USD hedefi, eşik ızgaraları. Hepsi sayılır, BH ile raporlanır, karar vermez.

## 4. İstatistik
- **Doğrulayıcı aile (30 test):**
  - Ana düzeltme: dairesel kaydırmalı (tam gün katları, ≥ 20 gün, en az 1000 tekrar) Romano–Wolf / max-t.
  - İkincil: BH.
  - HAC gecikmesi ≥ ufuk.
- **IS ve OOS:**
  - IS 2017-03 → 2021-12, OOS 2022-01 → 2026-11.
  - IS'te rota başına en çok 3 varyant seçilir: IS t ≥ 2 ve doğru işaret.
  - OOS'ta seçilenler Holm ile test edilir (tek yönlü p < 0,05).
- **Zamanlama değeri:**
  - Long-only kurallarda E[r·1{s>0}] − p·E[r] ve aynı gün sayısında rastgele long.
  - Al/sat kurallarında yıl içi drift düzeltmesi.
  - Yön isabeti taban oranla birlikte.
  - Spot gece tutuşlarında TL faizi düşülür (bilgi amaçlı).
- **Maliyet (F_XU030, gidiş-dönüş):** 3, 6, 10, 20 bps. Orta senaryo 10 bps. Her kural için başabaş maliyeti raporlanır.
- **Dolum duyarlılığı:**
  - Açılış seansı yerine ilk sürekli işlem fiyatı.
  - Uzlaşma yerine kapanış fiyatı.
  - Kapasite: R1'de açılış seansı miktarının %10'u.
- **Ek kesitler:** 2017–19, 2020–21, 2022–23, 2023-06 sonrası, 2025–26. Olay günleri (2018-08, 2021-12, 2023-02, 2025-03-19/21, 2026 fon krizi) çıkarılarak; en iyi 10 işlem çıkarılarak.
- **Güç:** gereken en küçük yıllık Sharpe (C1): tam dönem t ≥ 2 için ≥0,49; F_XU030 (9,7 yıl) için ≥0,64; saatlik örneklem için ≥1,3. Saatlik R2 ve R3 baştan bilgi amaçlıdır.

## 5. Karar kuralı ("kullanılabilir", yalnız F_XU030)
Bir kuralın "kullanılabilir" sayılması için hepsi gerekir:
- IS'te seçildi.
- OOS'ta Holm sonrası tek yönlü p < 0,05, aynı işaret.
- Romano–Wolf düzeltmeli tam dönem p < 0,10.
- 10 bps ile net > 0.
- OOS'ta ≥ 150 işlem.
- En iyi 10 işlem çıkarılınca da pozitif.
- OOS yıllarının ≥ %65'inde pozitif zamanlama değeri.
- Bağımsız yeniden üretim net bps ve HAC t'de ±%20 içinde, aynı işaret.
- Çürütme turundan sağ çıkar (önceki çalışmadaki i–vii şablonu).

Diğer etiketler:
- **"Bilgi amaçlı":** açılış beklentisi ya da risk için yararlı (ör. gap tahmini), işlenemez.
- **"Kullanılamaz":** gerekçesiyle.
