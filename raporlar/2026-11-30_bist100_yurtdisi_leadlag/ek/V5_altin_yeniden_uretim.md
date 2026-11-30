# V5 · Altın kolu: bağımsız yeniden üretim ve iki veri şüphesi

_30.11.2026 · doğrulayıcı · proje kütüphaneleri import edilmedi, kodları kopyalanmadı. Girdi yalnız ham Yahoo parquet (scratchpad/data/altin/) ve 30.11 tarihli taze Yahoo indirmesi. Panel dosyalarından yalnız `ek/altin_res/g3_guvenli_liman_epizotlar.csv` epizot tarihlerini karşılaştırmak için okundu._

Betikler (`kod/dogrulama/`, `python3 -I` ile):
- `v5_altin_gunluk.py`: madde 1–3
- `v5_altin_saatlik.py`: madde 4
- `v5_veri_supheleri.py`: şüphe (a) yerel veri, şüphe (b)
- `v5_yahoo_taze.py`: şüphe (a), taze Yahoo indirmesi (5 ve 20 Kasım, günlük ve saatlik)

## Kısa sonuç
- Raporun 10 sayısından 8'i birebir, 2'si yakın çıktı. Hiçbiri tutmamazlık göstermiyor.
- Birebir eşleşme için bir yöntem seçimini uygulamak gerekiyor: **tatil dönüşü ve yarım günler dışlanıyor.** Bu günler şartnamede yalnız "sinyal ve giriş günü olamaz" diye geçiyor, ama korelasyon ve güvenli liman hesabından da dışlanmış. Seçim olmadan sayılar biraz değişiyor (aşağıda "A ham" sütunu).
- **Güvenli liman bulgusu kırılgan; raporda "aykırı bulgu" diye öne çıkarılmamalı.**
  - Sonuç yalnız epizodun ilk günü alınınca negatif. Bütün kuyruk günleri sayılınca %1'de işaret dönüyor (+1,4 bps).
  - Hiçbir kuyrukta anlamlı değil: %5'te t ≈ −1,8, %1'de t ≈ −1,4.
- **Veri şüphesi (a): tutarlı.** 5 ve 20 Kasım 2026 düşüşleri ^GSPC, SPY, ES=F, ^DJI/DIA, ^NDX/QQQ, NQ/YM ve VIX'te aynı yönde ve aynı büyüklükte. Taze Yahoo indirmesi yerel dosyayla aynı. Saatlik yol gün içine yayılmış; tek bir hatalı tick yok.
- **Veri şüphesi (b): GC=F günlük kapanışı 13:30 ET uzlaşması.** 48 günde 5 dk kapanışa medyan fark 1,2 bps. 17:00 kapanışına fark 14 bps. Tek istisna 25.11 roll günü (−90 bps, kontrat karışması).

## 1. GLD–^GSPC günlük log getiri korelasyonu (16:00 ET; GLD adj)

| Dönem | Rapor | A ham (tüm günler) | B tatil dönüşü + yarım gün hariç |
|---|---|---|---|
| 2005-01 → 2026-11-27 | 0,084 | 0,076 | **0,084** |
| 2022–2026 | 0,202 | 0,187 | **0,202** |
| 2026 | 0,443 | 0,420 | **0,443** |
| 2008 / 2020 (ek bilgi) | – | −0,001 / 0,162 | 0,001 / 0,168 |

- Basit getiri ya da Spearman sonucu değiştirmiyor (0,075 / 0,078).
- GLD'de adj = c; dağıtım yok.
- Dışlanan günler benim kuralımla: tatil dönüşü 202 (rapor 204), yarım gün 46 (rapor 47). Yarım gün kuralım yaklaşık: Şükran sonrası Cuma, 24 Aralık, 3 Temmuz.

## 2. Güvenli liman (S&P en kötü günleri, 2005+)
Epizot: 3 işlem günü içindeki kuyruk günleri tek epizot; temsilci epizodun ilk günü. +15g = t kapanışından t+15 işlem günü kapanışına GLD getirisi.

| | Rapor | A ham | B hariç (rapor tanımı) | B, epizot değil tüm kuyruk günleri |
|---|---|---|---|---|
| %5 eşik | −179,4 bps | −179,6 | −179,4 | |
| %5 epizot sayısı | 175 | 180 | **175** | 265 gün |
| %5 aynı gün GLD | −23,6 | −19,1 | **−23,6** (se 13,1) | −12,8 |
| %5 +15g GLD | +66,6 (koşulsuz 57,4) | +66,6 (57,4) | **+66,6** (koşulsuz B'de 56,6) | |
| %1 epizot sayısı | 33 | 36 | **33** | 53 gün |
| %1 aynı gün GLD | −58,1 | −38,9 | **−58,1** (se 41,9) | **+1,4** |
| %1 +15g GLD | – | −41,2 | −17,5 | |

- Epizot listesi karşılaştırması (A ile rapor): fazladan 8 tarihim var, hepsi tatil dönüşü ya da yarım gün (örn. 2009-02-17, 2018-04-02, 2024-09-03, 2026-01-20). Raporda olup bende olmayan 3 tarih (2015-12-18, 2021-11-30, 2022-01-21): dışlanan gün yüzünden epizodun ilk günü kayıyor.
- **Kırılganlık.**
  - %1'deki −58 bps, epizodun ilk günü seçimine ve tatil dışlamasına bağlı: A'da −39, tüm kuyruk günlerinde +1.
  - %1'de +15g koşulsuzun altında (−17,5'e karşı +56,6). Yani %5'teki "+15g toparlanma" %1'de yok.
  - %5'te 95 GA sıfırı içeriyor. Bu, raporun kendi GA'sıyla (−50…+2) uyumlu.

**Alt dönemler (B, tüm dönem eşiği):**

| Alt dönem | Kuyruk | Epizot | Aynı gün (epizot) | +15g (epizot) | Tüm kuyruk günleri, aynı gün |
|---|---|---|---|---|---|
| 2008-01 → 2009-06 | %5 | 37 | −14,7 | −20,1 | −7,4 (72 gün) |
| 2008-01 → 2009-06 | %1 | 11 | −86,8 | +54,7 | **+54,1** (22 gün) |
| 2020-02 → 2020-06 | %5 | 7 | −4,8 | −6,0 | +13,2 (22 gün) |
| 2020-02 → 2020-06 | %1 | 4 | +10,0 | −60,4 | **−63,3** (9 gün) |

- 2008'de krizin en sert günlerinde GLD gün bazında yükseliyor (+54 bps), ama epizot ilk günleri düşüş gösteriyor. Bu, Baur–Lucey'nin "aşırı düşüşte güvenli liman" bulgusuyla kısmen uyumlu.
- Mart 2020'de, nakde kaçış (teminat satışı) günlerinde GLD de düşmüş.
- Önerilen ifade: "aynı gün güvenli liman tepkisi istatistiksel olarak görülmüyor; işaret tanıma duyarlı". Literatürle çelişki diye sunmak fazla güçlü.

## 3. D1 kuralı (z = r/EWMA σ, λ 0,94, σ t−1'e kadar; |z| > 0,5; ertesi gün GLD açılış→kapanış; 2 bps)

| | Rapor | A ham | B hariç |
|---|---|---|---|
| IS 2005–2016, bps/işlem | +0,39 (t 0,16), 1548 işlem | −0,29 (t −0,13), 1649 | +0,43 (HAC t 0,18), 1528 |
| OOS 2017–2026, bps/işlem | +1,37 (t 0,70) | +1,86 (t 1,00) | **+1,37 (HAC t 0,70)**, 1278 |

- IS'teki küçük fark (20 işlem) yarım gün takvimimin yaklaşık olmasından.
- Sonuç her sürümde aynı: etki yok.
- Brüt getiri işlem başına IS +2,4, OOS +3,4 bps; maliyetten sonra sıfıra yakın.

## 4. ES=F – GC=F eşzamanlı saatlik korelasyon

- **Roll kuralı.**
  - Bazı kendim kurdum: ES'nin 15–16 ET barının kapanışı / ^GSPC kapanışı ve GC'nin aynı barı / GLD kapanışı.
  - Baz değişimi > max(6 × robust sd, 20 bps) olan günler işaretlendi: ES'de 11, GC'de 30 gün. GC listesi Ocak–Şubat 2025 EFP oynaklığını da içeriyor, yani aşırı kapsayıcı.
  - İşaretli gün ±1 takvim günü dışlandı.
- Yalnız ardışık 1 saatlik barlar arası getiriler kullanıldı (seans arası boşluk yok).

| | Rapor | Roll dahil | Roll hariç | Spearman (hariç) |
|---|---|---|---|---|
| IS 2024-07 → 2025-08 | 0,00 | 0,016 (n 6270) | 0,040 (n 5171) | 0,056 |
| OOS 2025-09 → 2026-11 | 0,38 | 0,378 (n 6803) | 0,393 (n 5975) | 0,357 |

- Çeyreklik (roll hariç): 2024Ç3 0,23 · Ç4 0,11 · 2025Ç1 0,20 · Ç2 −0,16 · Ç3 0,08 · Ç4 0,23 · 2026Ç1 0,39 · Ç2 0,60 · Ç3 0,46 · Ç4 0,36.
- IS'teki "0,00" aslında +0,23 ile −0,16 arasındaki çeyreklerin ortalaması. Rejim değişimi gerçek.
- **5 dk (2026-09-21 → 11-30).** corr(ES_t, GC_t+k):
  - Roll dahil: k = −2: 0,001 · −1: −0,008 · **0: 0,426** · +1: 0,007 · +2: 0,003.
  - Roll hariç: 0: 0,416, ±1: −0,015 / 0,004.
  - Gecikme yok; rapor tutuyor.

## Veri şüpheleri

### (a) ^GSPC 2026-11-05 ve 2026-11-20: tutarlı

Günlük log getiri, %:

| | ^GSPC | SPY | ES=F | ^DJI | DIA | YM=F | ^NDX | QQQ | NQ=F | ^VIX |
|---|---|---|---|---|---|---|---|---|---|---|
| 05.11 | −4,45 | −4,51 | −4,47 | −3,50 | −3,60 | −3,59 | −6,57 | −6,71 | −6,56 | +52,9 |
| 20.11 | −3,77 | −3,71 | −3,71 | −1,95 | −1,89 | −1,98 | −5,78 | −5,84 | −5,70 | +23,3 |

- Taze Yahoo indirmesi (30.11, günlük ve 1 saatlik) aynı getirileri veriyor.
- Saatlik yol, önceki kapanışa göre:
  - 05.11 ^GSPC açılışta −2,5 → kapanışta −4,3; SPY ve QQQ aynı yolda.
  - 20.11 −0,8 → −3,6.
- Bağımsız işlem gören ETF'ler ve vadeli kontratlar uyumlu. Veri hatası değil.
- Not: 05.11'de yerel ^GSPC h1 dosyasında 12:30 barı eksik, taze indirmede var. Küçük bir boşluk.

### (b) GC=F günlük kapanışı = 13:30 ET uzlaşması: evet

- Günlük c ile 13:25–13:30 ET 5 dk barının kapanışı karşılaştırıldı (48 gün). Medyan |fark| 1,2 bps; 16:55–17:00 kapanışına medyan |fark| 14,4 bps.
- Saatlik tek kontrol (24.11): günlük c 3561,9, 13–14 ET barı içinde (açılış 3566,2, kapanış 3554,5). 17:00 kapanışı ise 3555,1.
- İstisna 25.11 (roll günü): günlük c, 5 dk serisinden 90 bps farklı. Günlük ve gün içi seri farklı kontratlarda. Roll dışlaması bu günü zaten kapsıyor.

## Doğrulama kapsamı
- 10 rapor sayısı yeniden üretildi: 8'i birebir (B tanımıyla), 2'si yakın (D1 IS, saatlik IS ≈ 0).
- Düzeltilmesi gereken sayı yok.
- Yorum düzeltmesi önerisi: güvenli liman bulgusu tanıma duyarlı ve anlamsız. Ayrıca tatil ve yarım gün dışlamasının korelasyona da uygulandığı raporda yazılmalı.
