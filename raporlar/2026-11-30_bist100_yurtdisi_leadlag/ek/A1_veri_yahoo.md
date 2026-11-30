# A1 · Yahoo verisi: indirme, zaman hizalama, kalite (30.11.2026)

## Ne indirildi
- **Günlük (2000+), 42 sembol:** XU100/XU030/XBANK + 39 yurt dışı (şartnamedeki liste eksiksiz; alternatif gerekmedi). Kısa geçmişliler: RTY=F 2017-07, GREK 2011-12, EPOL 2010-05, ^NSEI 2007-09, BZ=F 2007-07, ^STOXX50E 2007-03, TUR 2008-03, TRY=X 2005-01.
- **Saatlik (60 dk):** 18 şartname sembolü + YM=F, RTY=F, ^FCHI, 000001.SS, ^NSEI, ^TWII, ^AXJO, DX-Y.NYB, ^TNX, ^BVSP, ^MXX. Nakit seriler 2023-12/2024-01'den, vadeli/emtia/TRY=X 2024-02/07'den başlıyor (Yahoo 730 gün sınırı).
- **5 dk (60 gün):** XU100.IS, ES=F, TUR (2026-09-07 → 2026-11-30).
- Bitmemiş gün (30.11) atıldı. Son tam BIST günü 2026-11-27.

## Zaman doğrulaması (günlük kapanış ↔ anlık görüntü, getiri korelasyonu, ABD yaz/kış)
| Sembol | Atanan kapanış (UTC yaz/kış) | h1 korelasyon yaz/kış | Not |
|---|---|---|---|
| ES=F, NQ=F, YM=F | 20:00/21:00 (16:00 ET) | 0,99/0,99 | 5 dk 0,999; kapanış ≈ 16:00 ET uzlaşması, 17:00 değil |
| ^GSPC, ^NDX, EEM | 20:00/21:00 | 1,00/1,00 | |
| TUR | 20:00/21:00 | 0,997/0,994 | 5 dk: 0,997 |
| ^GDAXI, ^STOXX50E, ^FTSE | 15:35/16:35 | 0,99 | yerel 17:35 (FTSE 16:35) |
| ^N225 | 06:30 (2024-11-05 öncesi 06:00) | 0,995 | |
| ^HSI | 08:10 | 1,00 | seans içinde |
| 000001.SS | 07:00 | 0,99 | seans içinde |
| ^KS11 / ^TWII | 06:30 / 05:30 | 0,98 | saatlikte son yarım saat eksik |
| GC=F / BZ=F | 13:30 / 15:00 ET | 0,97 / 0,88–0,96 | uzlaşma saatleri; BZ=F zayıf (sözleşme farkı) |
| TRY=X | ldate 00:00 UTC | 0,90/0,73 | seviye farkı en küçük 00:00'da; 00–06 UTC ayırt edilemiyor |
| XU100 | 15:10 | 0,99/0,94 | 5 dk: 0,996. Kış düşüklüğü eksik 14:30 barından |

Tam tablo: `veri/zaman_tablosu.csv`. Muhafazakâr (geç) atamalar: DX-Y.NYB 17:00 ET, BZ=F 15:00 ET, ^BVSP 18:00 yerel; sınıf değişmiyor.

**BIST seansı:** 5 dk veride açılış seansı barı 06:55, sürekli işlem 07:00–15:00 UTC, kapanış seansı fiyatı ≈ 15:10. **2015-11-30 öncesi saatler doğrulanmadı.** Tablo `zaman.BIST_SEANS`'ta (09:30–17:40 yerel). O dönemde kesime 45 dakikadan yakın kapanışlar "bilinmiyor" sayılıyor ve gün-içi pencereye yazılıyor (`X_n_unk`). Etkilenen gün sayısı: N225 2262, KS11 2255, AXJO 2103, Şanghay 1484. Seans tarihçesi gelince `BIST_SEANS` güncellenip `hazirla.py` yeniden çalıştırılır.

## Kalite bulguları ve düzeltmeler
- **2020-07-27 bölünmesi:** Yahoo serisi zaten sürekli (eski değerler 100'e bölünmüş; 24.07 1192,0 → 27.07 1195,7). Kodda otomatik denetim var, düzeltme gerekmedi.
- **Bayat açılış (O = önceki C):** 2000–2006 arasında %96–100, 2007'de %70, 2008–2014'te %0, 2015'te %9,5, 2016'da %2, sonrasında %0–1,6. **gap/id 2008 öncesi kullanılamaz**, 2015–2016 dikkatli kullanılmalı. Bayrak: `XU100_bayat_acilis`.
- **Günlük O = açılış seansı fiyatı** (5 dk açılış barıyla 0,0 bp). Saatlik ilk barın açılışı bayat (= önceki C). **Açılış için günlük O kullanılmalı.**
- **Saatlik XU100'de 14:30 barı yok:** Kasım–Mart aylarında, günlerin %38'inde. Bu günlerde `@1500` değeri 14:30 fiyatıdır (`_yas_dk` = 30).
- **Eksik günler:** yılda 6–15 hafta içi gün (bayramlar); XU030 takvimi 14 günde ayrışıyor.
- **Aşırı değer:** rejime bağlı eşik (±%20 → 2020-03-13'ten sonra ±%10) hiçbir günü yakalamadı.
- **Yurt dışı:**
  - Tatil kopyası satırlar atıldı; 12σ filtresi ≤4 gün.
  - **Vadeli roll sıçraması** (Mar/Haz/Eyl/Ara, medyan %0,9): roll günlerinde nakit endeks getirisi kullanıldı (ES 71, NQ 63, YM 72, RTY 48 gün).
  - ETF'lerde adj kullanıldı; BZ=F/GC=F roll'ları düzeltilmedi.
- **Saatlik 24 saatlik seriler:** Hafta sonu dışında 6 saatten eski fiyat NaN yapıldı (Yahoo boşluğu; ES'de 342 hücre).

## Kullanım
```python
import sys; sys.path.insert(0,'/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri'); import ortak
g = ortak.load_panel('gunluk'); h = ortak.load_panel('saatlik')
```
- **`panel_gunluk`** (6731 × 216, 2000-01-04 → 2026-11-27):
  - `XU100_O/H/L/C`, `_gap/_id/_cc`, `_bayat_acilis`, `_asiri`.
  - Her X için `X_on`, `X_day`, `X_n_on`, `X_n_day`, `X_n_unk`.
  - `X_on` = kapanışı (BIST kapanış d-1, kesim d) aralığına düşen log getirilerin toplamı. Kesim, açılış seansının başlangıcıdır (09:40 yerel = 06:40 UTC).
  - n = 0 → 0; pencerede NaN varsa NaN.
  - ABD/Avrupa → `X_on`. N225/KS11/TWII/AXJO/TRY=X → `X_on`. HSI/Şanghay/NSEI → `X_day`.
- **`panel_saatlik`** (746 × 789, 2023-12-01+):
  - `SYM@pHH00` (önceki BIST günü HH:00 UTC), `SYM@HH00`, `@0630`, `@0650`.
  - Değer: bitişi ≤ T olan son barın log kapanışı (nakit borsada son bar kapanışta biter).
  - `XU100.IS@0700` önceki kapanışa eşittir (ilk bar 07:30'da biter). Açılış için `panel_gunluk.XU100_O` kullanılmalı.
- **Kod (`kod/veri/`):** ydl.py, zaman.py, ortak.py, hazirla.py, dogrula_zaman.py.
