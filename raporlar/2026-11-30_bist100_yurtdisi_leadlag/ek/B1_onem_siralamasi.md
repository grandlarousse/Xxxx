# B1 · Analiz A: BIST 100 için hangi yurt dışı endeksler önemli? (betimsel)

_30.11.2026 · şartname YONTEM_v2 §2 · kod `kod/b1_onem/` (b1_veri.py, b1_analiz.py) · sonuçlar `ek/b1_res/` · keşif ailesi, karar vermez · yatırım tavsiyesi değildir_

**Kısaltmalar:** gap = önceki kapanıştan açılışa, id = açılıştan kapanışa, cc = kapanıştan kapanışa getiri. Artık sinyal: X'in BIST kapanışından sonraki hareketinin vekili, yani X_on − β̂·XU100_cc(t−1); β̂ yalnız geçmiş 250 günle hesaplandı (birim testi geçti). Kısmi korelasyon: ES ya da S&P etkisi çıkarıldıktan sonra kalan bağ. ΔR²: ES'e eklenince açıklanan varyanstaki artış. Saatlik örneklem: X(09:30 TSİ) / X(önceki gün 18:00 TSİ). Vadeliler 2024-07'den, nakit seriler 2024-01'den başlar; n ≈ 560.

## 1. Kullanıcının izlenimi: "S&P ile BIST çok koreli, S&P BIST'i yordar"

| Ölçü | 2010–16 | 2016-11+ | 2022+ | Saatlik |
|---|---|---|---|---|
| corr(S&P_t, XU100 cc_t), TL | 0,35 | 0,24 | 0,18 | 0,20 |
| Aynı, USD; kur F_USDTRY uzlaşması (15:10 UTC'ye hizalı) | – | 0,24 | 0,18 | – |
| Aynı, USD; kur TRY=X 00:00 UTC (hizasız) | 0,42 | 0,24 | 0,19 | – |
| **Eşzamanlı ES 15:10→15:10 UTC ~ XU100 cc**, TL / USD | – | – | – | **0,35 / 0,35** |
| corr(S&P_{t−1}, XU100 cc_t) | 0,12 | 0,05 (p 0,10) | 0,08 | 0,13 |
| corr(S&P_{t−1}, **gap_t**) | 0,25 | 0,19 | 0,23 | – |
| corr(S&P_{t−1}, **id_t**) | 0,00 | −0,03 | −0,02 | – |
| S&P_{t−1}'in BIST'in t−1'de gördüğü kısmı → cc_t | −0,01 | 0,01 | 0,03 | – |
| ES'in BIST kapanışından sonraki kısmı (ES_res) → gap_t | 0,27 | 0,16 | 0,21 | – |

ES'i pencerelere bölünce (saatlik örneklem) şu tablo çıkıyor:
- **15:10→20:00 UTC (t−1)**, yani ABD'nin BIST kapanışından sonraki saatleri: gap ile korelasyon 0,24.
- **20:00→06:30 UTC**, yani ABD kapanışı ile BIST açılışı arası: gap ile 0,43.
- BIST seansı içindeki ES hareketi: id ile 0,29 (eşzamanlı).
- ES 15:00→06:30 toplamı: gap ile 0,455. C1'in 0,460 değeri, bayraksız ve @0650 ile birebir yeniden üretildi.
- corr(S&P_t, cc_t) kovaryansının payları: %59'u gece penceresinden, %55'i ortak seanstan, **−%14'ü** BIST kapandıktan sonraki ABD saatlerinden geliyor.

**Yorum.**
- Aynı gün bağı orta düzeyde (2016'dan beri 0,18–0,24), "inanılmaz" değil. Saatleri eşleyince 0,35'e çıkıyor. Kur dönüşümü bu bağı değiştirmiyor.
- Hizasız kur (00:00 UTC), 2010–16'da korelasyonu yapay olarak şişiriyor (0,35 → 0,42).
- "S&P yordar" izleniminin tamamı saat farkından geliyor. Bilgi, ABD'nin BIST kapanışından sonra ve gece işlem gördüğü saatlerden açılış gap'ine akıyor. BIST'in zaten gördüğü kısmın yordama gücü sıfır (0,00–0,03).
- Açılıştan sonra kalıntı yok: id korelasyonu ≈ 0.

## 2. Önem tablosu (küme temsilcisi: 2016-11 → 2021 IS dönemindeki en iyi |corr(gap)|)

| Küme (temsilci) | Etiket | Günlük 2016-11+ gap: corr / kısmi / ΔR² | 2022+ kısmi | Saatlik gap: corr / kısmi / ΔR² | Saatlik F_XU030 gap: corr / kısmi | Saatlik isabet / taban |
|---|---|---|---|---|---|---|
| ABD (^GSPC; saatlikte ES) | **önemli** | 0,17 / – / – | (corr 0,21) | **0,455** / – / – | **0,62** / – | 0,63 / 0,51 |
| TUR-artık (TUR) | **önemli** | 0,15 / 0,12 / 1,5% | 0,18 | 0,25 / 0,15 / 1,8% | 0,41 / **0,33** (ΔR² 6,5%) | 0,57 / 0,50 |
| Asya-gece (^KS11; N225 daha güçlü) | **önemli** | 0,33 / 0,30 / 8,6% | 0,22 | 0,32 / 0,16 / 2,0% (N225: 0,46 / 0,28 / 6,2%) | 0,38 / 0,17 | 0,62 / 0,53 |
| Asya-gün (^HSI, sabah hareketi) | önemli (sınırda) | önceki gün kapanışı: −0,07 / −0,10 | −0,06 | 0,27 / 0,12 / 1,1% | 0,32 / 0,08 | 0,58 / 0,50 |
| VIX | orta (işaret kararsız) | −0,20 / −0,13 / 1,7% | −0,10 | −0,19 / **+0,20** / 3,2% | −0,36 / +0,13 | 0,41 / 0,47 |
| Emtia-dolar (^TNX; Brent ayrı) | orta (kararsız) | −0,08 / −0,12 / 1,3% | +0,01 | 0,06 / 0,10 / 0,7% | 0,03 / 0,07 | 0,51 / 0,50 |
| Avrupa (^STOXX50E) | orta (küçük, negatif) | 0,01 / −0,08 / 0,7% | −0,08 | 0,03 / −0,08 / 0,6% | 0,09 / −0,06 | 0,55 / 0,50 |
| GP (EEM) | zayıf | 0,10 / −0,02 / 0% | 0,01 | 0,20 / −0,02 / 0% | 0,34 / 0,06 | 0,56 / 0,50 |
| GP-emsal (EZA; saatlikte ^BVSP) | zayıf | 0,11 / 0,02 / 0% | 0,03 | 0,14 / −0,03 / 0% | 0,22 / −0,01 | 0,54 / 0,49 |

**Etiket kuralı** (kod içinde yazılı):
- ABD için: |corr| ≥ 0,30 ise "önemli".
- Diğer kümeler için ölçü, ES kontrollü kısmi korelasyondur. BH < 0,05 ve ΔR² ≥ %1 ise "önemli"; ΔR² ≥ %0,3 ise "orta".
- Sonuçlar görüldükten sonra bir **kararlılık koşulu** eklendi: günlük P1, günlük P2, saatlik gap ve saatlik F gap kısmi korelasyonlarının işareti aynı değilse etiket bir kademe düşürülür. Bu koşul VIX'i ve TNX'i "önemli"den "orta"ya indirdi. Ham etiket `etiket_kural` sütunundadır.

**Ortak regresyon** (bütün temsilciler birlikte, standart katsayı ve HAC t):
- Günlük 2016-11+: KS11 0,29 (t 5,7), VIX −0,15 (−4,4), STOXX −0,09 (−3,3), TUR 0,09 (2,7), ^GSPC 0,11 (2,1); R² 0,15.
- Günlük 2022+: TUR 0,17 (3,9), KS11 0,22 (3,6), VIX −0,12 (−2,9).
- Saatlik gap: ES 0,41 (5,4), TUR 0,16 (3,0), N225 0,23 (2,2), USDTRY −0,11 (−3,7), TNX 0,11 (3,4); R² 0,34.
- Saatlik F gap: ES 0,56 (7,4), TUR 0,27 (2,7), Brent −0,21 (−4,2), N225 0,12 (2,6); R² 0,53.

**Bilgi katanlar:** TUR-artık (Türkiye'ye özgü kapanış sonrası bilgi) ve Asya gecesi. Asya-gece etkisinin bir kısmı, günlük ES vekilinin ABD kapanışında durmasından geliyor. Saatlikte ES 09:30'a kadar ölçülünce kısmi korelasyon 0,30'dan 0,16–0,28'e iniyor.

Avrupa, EEM ve GP emsalleri ES'in ötesinde bilgi katmıyor. Hiçbir küme id'yi anlamlı yordamıyor (|corr| ≤ 0,05).

TUR için kur kaynağı duyarlılığı: kur F_USDTRY'ye (15:10 UTC'ye hizalı) bağlanınca TUR-artık daha güçlü çıkıyor (2016-11+ kısmi 0,21, ΔR² 4,4%).

## 3. Beşli dilim: ES'in BIST kapanışından sonraki hareketi (ortalama, bps)

| Dilim | ES_res aralığı 2016-11+ | gap / id / cc | F gap | P(yön doğru) | Saatlik ES aralığı (2024-07+) | gap / id / cc | P(yön doğru) |
|---|---|---|---|---|---|---|---|
| 1 | ≤ −0,56% | +3 / −12 / −8 | −6 | 0,42 | ≤ −0,39% | **−32** / −49 / −81 | 0,63 |
| 2 | −0,56…−0,11 | +12 / −6 / +6 | +1 | 0,31 | −0,39…−0,09 | +13 / −18 / −5 | 0,33 |
| 3 | −0,11…+0,19 | +23 / −8 / +15 | +6 | 0,61 | −0,09…+0,14 | +11 / +7 / +18 | 0,58 |
| 4 | +0,19…+0,68 | +25 / −3 / +22 | +8 | 0,77 | +0,14…+0,44 | +20 / −15 / +5 | 0,77 |
| 5 | ≥ +0,68% | **+34** / −13 / +21 | +17 | 0,81 | ≥ +0,45% | **+49** / +10 / +59 | 0,84 |

- XU100 gap'inin güçlü bir pozitif kayması (drift) var: ortalama +15–20 bps, P(gap>0) ≈ 0,73. Bu yüzden günlük vekilde en alt dilimde bile ortalama gap pozitif.
- Günlük vekilde id dilimlere göre düz; aşırı tepki ya da dönüş (Fung-Lam-Lam) izi yok.
- Saatlik 1. dilimde id −49 bps görünüyor; ama corr(ES gece, id) = 0,05 (p 0,32). n = 114 ve birkaç olay gününe dayanıyor.
- TUR-artık tablosu da benzer: 2022+ dilim 1 → 5 gap −7 → +43 bps, F gap −27 → +35 bps (`b1_3_besli_dilim.csv`).

## 4. Kararlılık (`b1_4_yillik.csv`, `b1_4_kayan_3y.png`, `b1_4_kirilim.csv`)

- **corr(gap, ES_res) yıllara göre:** 2010–14 0,28–0,43; 2015–16 0,10–0,15; 2019–21 0,12 / 0,09 / −0,07; 2022 0,30; 2023 0,08; 2024 0,20; 2025 0,33; 2026 0,19.
- **TUR-artık:** 2015–17 negatif ya da sıfır; 2022'den beri 0,20–0,37. 2025–26'da ES'i geçiyor; 3 yıllık β 0,28'e karşı ES 0,19.
- **Chow testi** (gap ~ ES_res):
  - β 2016-11-14'te 0,21 → 0,10 (p 0,010).
  - 2018-08'de p 0,008.
  - 2020-03'te 0,22 → 0,07 (p 0,001). sup-Wald en büyük değeri burada: 11,0 > 8,85.
  - 2021-12 (p 0,92) ve 2023-06 (β 0,12 → 0,17, p 0,30) kırılım değil.
- Aynı gün S&P bağı oynak: 2020'de 0,51, 2023'te 0,03, 2025'te 0,05, 2026'da 0,34.

## 5. Çoklu karşılaştırma

- Keşif ailesinde **757 test** var:
  - günlük 442, saatlik 148, izlenim 50, ortak regresyon 51, yıllık 61, kırılım 5.
- BH sonucu: q < 0,05'te 312 test, q < 0,10'da 355 test geçiyor (`b1_5_kesif_testleri_BH.csv`).
- IS seçim satırları sayılmadı; yalnız seçim için kullanıldı.

## 6. Kullanıcı listesi (en çok 8 satır)

Etki ölçüsü: saatlik örneklem, ES kontrollü. TradingView kodları bu oturumda doğrulanmadı.

| Endeks | TradingView kodu | Ne zaman (TSİ) | Etki | Neyi yordar |
|---|---|---|---|---|
| S&P 500 vadeli | CME_MINI:ES1! | 09:00–09:35; BIST kapanışından (18:10) bu yana değişim | corr 0,46 (XU100 gap), 0,62 (VİOP gap); dilim 5 − dilim 1 ≈ 80 bps | Açılış gap'i; gün içini yordamaz |
| iShares MSCI Türkiye | NASDAQ:TUR | ABD kapanışı 23:00 (kış 24:00) | ES'e ek: kısmi 0,15 / 0,33 (VİOP); güçleniyor | Açılış gap'i |
| Nikkei 225 / KOSPI | TVC:NI225 / KRX:KOSPI | 09:00–09:30 (Tokyo kapanışı 09:30) | ES'e ek: kısmi 0,28 / 0,16 | Açılış gap'i |
| Hang Seng / Şanghay sabahı | TVC:HSI / SSE:000001 | 09:00–09:30 | ES'e ek: kısmi 0,12–0,14 (ΔR² ≈ 1%) | Açılış gap'i (zayıf) |
| VIX | TVC:VIX | ABD kapanışı | corr −0,19; ES'e ek bilgi işareti kararsız | Açılış gap'i; ES varken ek bilgi yok sayılmalı |
| Brent | TVC:UKOIL | 09:00 | Saatlikte kısmi −0,23 / −0,36 (VİOP); günlükte ≈ 0 → olay kaynaklı olabilir (keşif) | Açılış gap'i (2024+) |
| USD/TRY gece | FX:USDTRY | 09:00 | Saatlikte kısmi −0,14 (keşif; Yahoo saatlik kur zayıf) | Açılış gap'i |
| Euro Stoxx 50 / DAX | TVC:SX5E / XETR:DAX | – | ES varken bilgi katmıyor (kısmi −0,08) | Bakmaya gerek yok |

## Notlar, sapmalar, açık kalanlar

- **Dışlananlar:**
  - Bayat açılış, işlem yok, O = C ve aşırı değer bayrakları; 2008 öncesi.
  - Yarım günler: saatlik dönemde kesin olarak, öncesinde yaklaşık (ertesi hafta içi tatilse) tespit edildi; 163 gün.
  - BZ=F ve GC=F'de |r| > 4σ olan roll şüpheli günler: 34 ve 30 gün.
- **Saatlik eşleme (iii):** BIST fiyatları hep günlük O/C'den alındı. XU100@p1500 kullanılmadı, bu yüzden 14:30 sorunu yok.
- **Şartnameyle olası tutarsızlık:** KOSPI 06:30 UTC'de kapanıyor. VİOP açılış seansı ise 2022-09-23'ten beri 06:20 UTC'de. Bu yüzden F hedefinde KS11'i 2022-09-23'ten itibaren dışladım; şartname Tokyo ve Seul için 2024-11-05 diyor.
- **Asya-gün:** günlük sinyal (önceki günün kapanışı) ile saatlik sinyal (sabah hareketi) farklı büyüklükler. Etiket saatlik sinyalle verildi.
- **Taşıma maliyeti:** F_USDTRY'den çıkan medyan yıllık taşıma %21 (2023'te %28, 2026'da %27).
