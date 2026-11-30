# Yöntem şartnamesi v1: BIST 100 ← yurt dışı endeksler lead-lag ve işlem rotaları

_30.11.2026 · ana ajan taslağı · hesaptan önce eleştirmen denetimine gider · yatırım tavsiyesi değildir_

## 0. Kullanıcının sorusu ve hipotezi
"S&P 500 BIST 100'ü yordamakta. BIST yurt dışından geriden geliyor. Yurt dışı yükseldiyse akşam alayım, ertesi gün kâr edeyim." İstenenler:
(a) BIST 100'ün yönü için önemli yurt dışı endeksleri bulmak ve sıralamak,
(b) geçmiş veride test etmek: hangisi işe yarıyor, hangisi yaramıyor,
(c) uygulanabilir bir lead-lag işlem stratejisi.

Önceki çalışmalar (depoda): `raporlar/2026-11-02_viop_leadlag/RAPOR.md` ve `raporlar/2026-11-04_kapanis_1-3gun/notlar/k_dis*.md`. Bulguları:
- ES (S&P vadeli) gece hareketi → XU030 açılış gap'i korelasyonu 0,45–0,47. TUR kapanış sonrası → XBANK gap 0,36.
- Açılıştan sonra gün içinde kalıntı yok (612 gün-içi testte FDR 0).
- VİOP akşam seansı fiyatı bültende yok. ES vekiliyle modellenen akşam girişinde alfa yok (t ≤ 1,1).
- Çok günlük ES/EEM/TUR → F_XU030 testlerinde FDR'den geçen yok. TUR t-1 → XU030 t 2,0–2,5.

Bu çalışmanın yenileri:
- Hedef BIST 100 endeksi (ve onunla işlenebilir F_XU030).
- Geniş yurt dışı endeks evreni ve önem sıralaması.
- Kullanıcının kuralının her uygulanabilir rotada açık testi.
- Uzun günlük örneklem (2005/2010+).

## 1. Zaman çizelgesi (UTC; A4 doğrular, tarihli değişiklikleriyle)
- Türkiye 2016-09'dan beri sabit UTC+3. Öncesinde yaz saati vardı.
- BIST pay piyasası: açılış seansı 09:40–09:55 TSİ, sürekli işlem 10:00 TSİ (07:00 UTC), kapanış 18:00 TSİ (15:00 UTC), kapanış seansı ~18:00–18:10.
- VİOP: gün seansı ~09:30–18:15 TSİ, akşam seansı 19:00–23:00 TSİ (16:00–20:00 UTC), yalnız endeks vadelileri ve bazı ürünlerde.
- ABD nakit piyasası: 13:30–20:00 UTC (EDT) / 14:30–21:00 UTC (EST). ABD her zaman BIST kapanışından sonra kapanır.
- Avrupa nakit kapanışı 15:30 UTC (yaz) / 16:30 UTC (kış), yani BIST kapanışından 30–90 dk sonra.
- BIST açılışından önce kapananlar (aynı gün bilgisi açılışta biliniyor): Tokyo ~06:30 UTC, Seul 06:30, Tayvan 05:30, Sidney 05:00/06:00.
- BIST açıldıktan sonra kapananlar: Şanghay 07:00 UTC, Hong Kong 08:00, Hindistan 10:00. Bunların aynı gün getirisini açılış girişinde kullanmak ileriye bakmadır.

## 2. Veri
- **BIST tarafı:**
  - XU100.IS ve XU030.IS günlük OHLC (Yahoo, 2000+), İş Yatırım endeks verisiyle çapraz kontrol.
  - Saatlik XU100/XU030 (Yahoo 60 dk, ~730 gün).
  - F_XU030 ön vade (Borsa İstanbul VİOP günlük bülteni, 2017-03+): uzlaşma, açılış, açılış seansı fiyatı, kapanış.
  - F_USDTRY uzlaşması.
- **Yurt dışı evren (Yahoo; adj kapanış ETF'lerde temettü için):**
  - ABD: ^GSPC, ^NDX, ^DJI, ^RUT, ^VIX, ES=F, NQ=F, YM=F, RTY=F.
  - ABD'de işlem gören ETF'ler: EEM, TUR, EWZ, EZA, EPOL, GREK, EWW, FXI, VGK.
  - Avrupa: ^GDAXI, ^STOXX50E, ^STOXX, ^FTSE, ^FCHI, FTSEMIB.MI, ^IBEX.
  - Asya-Pasifik: ^N225, ^KS11, ^TWII, ^AXJO, ^HSI, 000001.SS, ^NSEI.
  - Diğer: ^BVSP, ^MXX, BZ=F, GC=F, DX-Y.NYB, ^TNX, TRY=X.
  - TRY=X için uyarı: Yahoo günlük kapanışı o günün 00:00 UTC fiyatıdır, yani bir gün geç (önceki çalışma). Yalnız kontrol değişkeni.
- **Saatlik (60 dk, ~730 gün):** ES=F, NQ=F, ^GSPC, ^NDX, EEM, TUR, ^GDAXI, ^STOXX50E, ^FTSE, ^N225, ^HSI, BZ=F, GC=F, TRY=X, XU100.IS, XU030.IS ve gerekirse diğerleri.

## 3. Hizalama kuralları (ileriye bakmayı önler)
- Her yurt dışı günlük kapanışa borsanın yerel saat dilimiyle (DST dahil) bir UTC zaman damgası atanır.
- BIST takviminde her (t, t+1) çifti için pencereler:
  - **gap penceresi:** (BIST kapanış t, BIST açılış t+1].
  - **gün-içi:** (açılış t+1, kapanış t+1].
- Yurt dışı getiri, kapanış damgası pencereye düşen günlük getirilerin toplamıdır. BIST tatilinde biriken yurt dışı günler toplanır. Yurt dışı tatilde sinyal 0 olur, vadeliler varsa onlar kullanılır.
- **Saatlik anlık görüntü:** T anında bilinen fiyat = bitiş zamanı ≤ T olan son barın kapanışı. Yahoo bar damgası bar başlangıcıdır; ABD nakit barları :30'da başlar.
- **Hedefler:**
  - gap_{t+1} = ln(O_{t+1}/C_t)
  - id_{t+1} = ln(C_{t+1}/O_{t+1})
  - cc_{t+1} = ln(C_{t+1}/C_t)
  - Seriler: XU100 TRY (ana), XU100 USD (ikincil; USDTRY 15:00 UTC anlık görüntüsü ya da doğru kaydırılmış seri), F_XU030 (uzlaşma t → açılış seansı t+1 ve uzlaşma t → uzlaşma t+1, aynı kontrat).
- **Veri tuzakları, kontrol edilecek:**
  - XU100'ün 2020-07-27'de 100'e bölünmesi.
  - Yahoo'da bayat açılış (O = önceki C) sıklığı, yıllara göre.
  - Yahoo vadelilerinin günlük bar kesim saati.
  - Tatil kaymaları, aşırı değer temizliği (simetrik), fiyat limitleri.

## 4. Analiz A: önem sıralaması (hangi endeks önemli?)
Her yurt dışı seri X için, ana dönemde, yıllara göre ve son 2 yılda:
1. **Eşzamanlı bağ:** corr ve β(BIST cc_t, X'in aynı zamana hizalı getirisi). Saatlik örneklemde 15:00→15:00 UTC getirileri. Günlük örneklemde kapanış saati farkı nedeniyle t ve t-1 birlikte.
2. **Öncülük (gap):** corr(X'in BIST kapanışından sonraki getirisi, gap_{t+1}). Yön isabeti: P(sign gap = sign X). |X| > 1σ günlerde koşullu ortalama gap.
3. **Artımsal değer:** ES/S&P kontrol edildikten sonra kısmi korelasyon ve ΔR². Önceden kayıtlı adaylar: TUR (Türkiye'ye özgü kapanış sonrası bilgi), EEM, VIX, Avrupa, Asya aynı gün, Brent, DXY, TRY gece.
   - Zaman serisi çapraz doğrulamalı LASSO/ridge ile seçim (yalnız IS'te).
4. **Kararlılık:** yıllık ve 1 yıllık kayan korelasyon. Rejim kırılımı: 2018 kur krizi, 2021–23 KKM, 2025-03, 2026 fon krizi.

## 5. Analiz B: işlem rotaları (kullanıcının kuralının uygulanabilir biçimleri)
Her rota için karar anında bilinen bilgi kümesi (τ) ve işlem:

| Rota | τ (karar anı) | Bilinen | İşlem | Veri |
|---|---|---|---|---|
| R1 sabah girişi | ~06:50 UTC (BIST açılış seansı) | ABD/Avrupa t kapanışı, Asya t+1 (Tokyo/Seul/Tayvan/Sidney), ES gece | açılışta al → kapanışta sat (id_{t+1}). Ayrıca açılışın yurt dışından ima edilen gap'in altında/üstünde kalması (az/aşırı tepki) → gün-içi | günlük 2005+, F_XU030 açılış seansı 2017+ |
| R2 kapanışta al ("akşam al") | 15:00 UTC (BIST 18:00) | Avrupa ve ABD gün içi 15:00'e kadar, ES, Asya t, ABD t-1 | BIST kapanışında / F_XU030 uzlaşmasında al → ertesi açılışta sat (gap) ya da ertesi kapanışta sat (cc) | saatlik ~730 gün (ana); günlük vekil (yalnız t-1 ve Asya t) |
| R3 akşam seansı | ~20:00 UTC (VİOP akşam kapanışı) | ABD gün içi ~20:00'ye kadar | F_XU030 akşam seansında al → ertesi açılış seansında / uzlaşmada sat | akşam fiyatı ücretsiz kaynakta yok. Veri kaynağı aranır; yoksa ES vekiliyle üst sınır ve kullanıcının TradingView dışa aktarımıyla çalışacak betik |
| R4 çok günlü | 15:00 UTC | X'in t-1, t-2, 3–5 günlük toplamı | 1–3 gün tut | günlük |
| R5 kullanıcının ham kuralı | — | X'in t kapanışı (BIST kapanışından sonra) | BIST t kapanışında al → t+1 kapanışında sat | **İşlenemez (ileriye bakma)**. Yalnız neden yanıltıcı olduğunu göstermek için hesaplanır ve böyle etiketlenir |

**Önceden kayıtlı strateji ailesi (her rota × sürücü):**
- (i) İşaret kuralı, yalnız alım (long-only; spot için).
- (ii) |z| > 0,5 ve |z| > 1 eşikleri, al/sat (vadeli için). z = sinyal / geçmiş 250 gün std.
- (iii) Bileşik tahmin: genişleyen pencereyle (walk-forward) tahmin edilen ridge/OLS. Yalnız |tahmin| > maliyet olduğunda işlem.
- Sürücüler: ES/S&P, NQ, EEM, TUR, DAX/Euro Stoxx, VIX, Asya aynı gün sepeti, bileşik.
- Kıyaslar:
  - Aynı tutma penceresinde her gün uzun (TL drift'i ve gece/gün-içi asimetrisi bunu belirler).
  - Al-tut.
  - Dairesel kaydırılmış sinyal (plasebo).

**Maliyet (gidiş-dönüş):**
- F_XU030: 3, 6, 10 bps.
- Spot/ETF (kapanış ve açılış seansı): 10, 20 bps.
- A4 gerçek komisyon, borsa payı, BSMV ve makas ile günceller.

## 6. İstatistik ve karar kuralı
- Newey–West HAC t. Strateji Sharpe'ı için durağan blok bootstrap.
- Aile bazında BH-FDR (q = 0,05) ve tüm testlerin sayımı. En iyi strateji için deflated Sharpe ya da dairesel kaydırma null'u ile ızgara düzeltmeli p.
- **Örneklem:** ana 2010-01 → 2026-11. IS 2010–2018, OOS 2019–2026-11. Parametre seçimi yalnız IS'te. Ayrıca yıllar tablosu ve 2025–26 ayrı. F_XU030 2017-03+ (IS 2017–2020, OOS 2021–2026). Saatlik örneklem yarılara bölünür.
- **"Kullanılabilir" etiketi:** orta maliyetle net ortalama > 0 ve tam dönemde HAC t ≥ 2; OOS'ta aynı işaret ve t ≥ 1,5; yılların ≥ %65'inde pozitif; FDR / ızgara düzeltmesinden geçer; bağımsız yeniden üretim ±%20 içinde tutar; çürütme turundan sağ çıkar.
- **"Bilgi amaçlı":** gap'i öngörür ama işlenemez. Açılış beklentisi, limit emir, risk ayarı için kullanılır.
- **"Kullanılamaz":** diğerleri, gerekçesiyle.

## 7. Çıktılar
- `veri/`: işlenmiş küçük paneller (parquet/csv).
- `kod/`: betikler.
- `ek/`: ajan notları.
- `notlar/`: yöntem ve denetim.
- Sonuç tabloları: `ek/<ajan>/res/*.csv`.
