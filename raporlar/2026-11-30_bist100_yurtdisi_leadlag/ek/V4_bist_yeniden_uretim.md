# V4 · BIST ana sayılarının bağımsız yeniden üretimi ve çürütme denemesi

Betikler: `kod/dogrulama/v4_bist.py` (ana), `kod/dogrulama/v4_bist_ek.py` (ek varyantlar). Ortak kütüphane kullanılmadı; girdiler yalnız ham Yahoo parquet (daily, h1), `veri/viop_endeks_ve_usdtry.parquet` (tüm vadeler, kendi ön vade kuralım) ve İş Yatırım ham akşam verisi (`isy_aksam/h60.csv`, `m5.csv`).
Çalıştırma: `python3 -I kod/dogrulama/v4_bist.py <scratchpad>/data veri/viop_endeks_ve_usdtry.parquet`

## Kendi tanımlarım
- XU100 gap = O_t / C_{t−1} − 1 (Yahoo günlük O = açılış seansı fiyatı; 2008+ O ≠ önceki C, veri sağlam), gün içi id = C/O − 1. 2026-11-30 (kapanmamış gün) atıldı.
- F_XU030 ön vade: vadesi işlem gününden **sonra** olan en yakın kontrat (vade günü bir sonrakine geçilir). gap = bülten açılış / önceki uzlaşma − 1, id = uzlaşma / açılış − 1. Bülten "açılış" = sabah açılış fiyatı (2026-11-27'de `open` = `os_price` = 13790; akşam seansı 16:00 fiyatı değil). |gap| > %10 gün yok.
- ES saatlik: T anında bilinen = bitişi (başlangıç + 1 sa) ≤ T olan son tam :00 barının kapanışı. ES_on = ES(t 06:30) / ES(t−1 15:10) − 1 → pratikte 15:00 ve 06:00 bar kapanışları.
- Yahoo XU100 saatlik: barlar :30 başlangıçlı (ilk bar 06:55–07:30). **14:30 barı Aralık–Şubat'ta hiç yok, Kasım'da 62 günün 21'inde, Mart'ta 2 günde var** — kış kapanışı saatlikten alınırsa yanlış olur; ben kapanışı hep günlükten aldım.

## Yeniden üretim
| # | İddia | Rapor | Benim | Karar |
|---|---|---|---|---|
| 1a | corr(ES_on, XU100 gap), 2024-07-11..2026-11-27 | 0,455 | 0,462 (n 597) | tuttu |
| 1b | Yön isabeti / taban | 0,633 / 0,507 | 0,637 / 0,509 (bağımsızlık tabanı p_ES·p_gap + …) | tuttu |
| 1c | corr(ES_on, F_XU030 gap) | 0,617 | 0,614 | tuttu |
| 2 | corr(ES_on, gün içi) | ≈ −0,02 | XU100 +0,025 (t 0,60); F_XU030 +0,007 (t 0,16) | tuttu (≈0; işaret rapordakinden farklı ama ikisi de sıfır) |
| 3a | corr(S&P_{t−1}, gap_t) 2016-11-14+ | 0,189 | 0,183 (n 2510) | tuttu |
| 3b | corr(S&P_{t−1}, id_t) | −0,030 | −0,035 | yakın |
| 3c | corr(S&P_t, cc_t) | 0,237 | 0,227 (n 2431) | tuttu |
| 4a | R5 brüt/işlem, 2010–2026 | 22,4 bps (t 4,9) | 20,3 bps (t 6,45; n 2227) | yakın (bps); t benimde daha yüksek |
| 4b | R5 gap / gün içi payı | +31,4 / −8,9 | +27,2 / −6,8 (gün içi t −2,35) | yakın / gün içi −%24 sapma |
| 5a | Akşam β / corr (taze günler) | 0,37 / 0,76 | 0,370 / 0,755 (84 kontrat-gün, 63 gün, 2026-08-31..11-27) | tuttu |
| 5b | Akşam kuralı 10 bps net | −16,6 (n 61) | işaretli al/sat, gün başı 1 kontrat: −15,7 (t −3,62; n 62); yalnız-long: −17,8 (n 27) | yakın (n 61 → rapordaki kural büyük olasılıkla al/sat, "yükseldiyse al" değil) |
| 6 | R1 IS / OOS net | +0,6 / −8,1 | +2,0 (t 0,27, n 581) / −6,6 (t −0,85, n 658) | yakın (ikisi de sıfır/negatif, anlamsız) |
| 7 | corr(gap, id) | dönmüyor, hafifçe sürüyor | XU100 Pearson −0,048 (t −2,41), Spearman +0,030, %1 kırpılmış +0,011; |gap|>%1 olan 211 günde −0,134. F_XU030 Pearson −0,038 (t −1,86), Spearman +0,059, id|gap>0 +5,1 bps vs id|gap<0 −12,5 bps | kısmen: tipik günlerde hafif süreklilik (sıra korelasyonu), **büyük gaplarda hafif dönüş**; Pearson negatif |

R1 notu: ES gece sinyali uzun dönemde saatlik veri olmadığından günlük ES (Yahoo ldate, kapanıştan kapanışa, BIST t'den önceki son ES günü) − β̂·XU100_cc(t−1) ile kuruldu; β̂ ve z geçmiş 250 gün, bir gün gecikmeli.

Taban notu: gapların %67,3'ü pozitif. "Hep yukarı" tahmini 0,673 isabet verir; ES yönüyle isabet 0,637 bundan düşüktür. ES yukarı günlerde gap>0 oranı 0,794, ES aşağı günlerde gap<0 oranı yalnız 0,462. Korelasyon (0,46) güçlü bir eşzamanlı fiyatlanmayı gösterir; yön isabeti tabanı 0,507 seçimine bağlı olarak etkileyici görünür.

## Çürütme denemesi (önceden yazılı 4 test)
İstatistik: ES işaretiyle al/sat, 10 bps gidiş-dönüş maliyet. p iki yönlü (brüt ortalama ve korelasyon için ayrı).

| Test | corr (t) | n | Brüt bps (t) | Net bps (t) |
|---|---|---|---|---|
| (a) ES 15:10→06:20 → F_XU030 açılış→uzlaşma, 2024-07+ | 0,007 (0,16) | 593 | 7,7 (1,14) | −2,3 (−0,33) |
| (b) XU100 giriş 07:30 UTC barının kapanışı (08:30 UTC = 11:30 TSİ; 10:00–11:00 TSİ barı Yahoo'da yok, barlar :30 başlangıçlı) → kapanış; sinyal ES 15:10→08:30 | −0,004 (−0,10) | 589 | 1,4 (0,33) | −8,6 (−1,95) |
| (c) Tatil dönüşleri hariç (önceki BIST gününe > 3 takvim günü; 8 gün çıktı) → F_XU030 açılış→uzlaşma | 0,014 (0,35) | 585 | 8,5 (1,25) | −1,5 (−0,21) |
| (d) |ES gece| > %1 → F_XU030 açılış→uzlaşma | −0,113 (−0,95) | 72 | 10,6 (0,55) | +0,6 (0,03) |

Holm (4 test): en küçük p brüt 0,212 (c), korelasyon 0,340 (d); hiçbiri tek başına %5'te anlamlı değil, Holm gerekmedi ve hiçbiri reddedilmedi.

Ek (önceden yazılmamış, keşif amaçlı; toplam test sayısını 9'a çıkarır): (b') sinyal 06:30 ES: net −5,4; (c') XU100 id: net −0,8; (d') XU100 id: net −2,7; (c'') günlük 2016-11+, S&P_{t−1}→XU100 id tatil hariç: corr −0,041 (t −2,05), net −10,7; (d'') günlük |S&P_{t−1}|>%1: corr −0,089 (t −2,18, n 605), brüt −9,3, net −19,3. Bu iki negatif korelasyon **ters yönde** (büyük ABD hareketinden sonra gün içi hafif dönüş). Ters işlem brüt ≈ +9 bps < 10 bps maliyet; 9 testlik Holm'da en küçük p ≈ 0,03 > 0,0056. İşlenebilir değil.

## Sonuç
Ana sayılar bağımsız kodla tuttu ya da ±%20 içinde (R5 gün içi payı −6,8 vs −8,9 sınırda; t değerim daha yüksek). "Yurt dışı bilgiden işlenebilir kalıntı yok" sonucu 4 önceden yazılı alternatif tanımla bozulamadı: tüm korelasyonlar |r| ≤ 0,11 ve anlamsız, net getiriler −8,6…+0,6 bps. Raporda düzeltilmesi önerilenler: (1) 7. madde "hafifçe sürüyor" yalnız sıra korelasyonunda geçerli; Pearson hafif negatif ve büyük gaplarda hafif dönüş var. (2) Akşam kuralı n 61 ile al/sat (iki yönlü) olarak tanımlanmalı. (3) Yön isabetinin "hep yukarı" tabanı 0,673'tür.
