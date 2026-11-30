# G4 · Altın kolu, gün-içi: ES ↔ GC saatlik kurallar (H1–H5)

_30.11.2026 · kod/veri ajanı · şartname: notlar/YONTEM_altin_v2.md (DONDURULDU) · yatırım tavsiyesi değildir_

## Kısa sonuç
- **16 saatlik kuralın hiçbiri karar ölçütünü geçmedi.** Hiçbirinde IS t ≥ 2 (pozitif) yok; en küçük BH q 0,12. OOS'ta tek yönlü t ≥ 1,65 veren kural da yok. Etiket: hepsi **kullanılamaz**.
- **H1 (1 saat) "etki yok".** Güç yeterli: OOS'ta saptanabilir en küçük etki 1,0–2,1 bps/işlem. Maliyeti (2 bps) karşılayacak bir etki %95 güvenle dışlandı.
- **H2–H5 "güç yetersiz".** Saptanabilir en küçük etki 4–29 bps/işlem ve maliyetin çok üstünde. "Kanıt yok" burada "etki yok" anlamına gelmez.
- **İlişki eşzamanlı ve rejime bağlı.** Saatlik ES–GC korelasyonu IS'te 0,00 (2025Ç2'de −0,14), OOS'ta 0,38 (2026Ç2'de 0,61).
- **5 dk'da mikro gecikme yok.** Tepki aynı 5 dk barı içinde: gecikme 0'da ρ = 0,42, ±1 barda (5 dk) ≈ 0.

## 0. Veri düzeltmeleri
Betik: `kod/altin_gunici/veri_v2.py`. Çıktı: `veri/altin/saatlik_utc_v2.parquet`. Okuma: `ortak_altin.panel_v2()` / `getiri_v2()`; eski `getiri()` değişmedi.

| seri | eski roll | (i) takvim | (ii) boşluk | (iii) 16:00 baz | **roll_v2** | sıçrama_v2 (ex-ante) | baz olayı |
|---|---|---|---|---|---|---|---|
| GC | 171 | 1.657 | 171 | 816 | **2.194** | 53 | 24 |
| ES | 873 | 1.056 | 73 | 672 | **1.492** | 54 | 13 |
| NQ | 873 | 1.056 | 75 | 600 | **1.406** | 83 | 12 |
| YM | 861 | 1.056 | 63 | 648 | **1.382** | 37 | 13 |
| RTY | 1.081 | 1.056 | 302 | 600 | **1.687** | 72 | 11 |

Birim: saatlik bar (≈ 20.900 bar, 2024-07-10 → 2026-11-30).

**2026 roll'ları: 10/10 yakalandı.**
- ES/NQ 16.03, 15.06 ve 14.09: kaynak i+iii.
- GC 28.01, 27.03 ve 29.07: kaynak i+iii. GC 27.05: i+ii+iii.
- Eski bayrak yalnız 27.05'i yakalıyordu. Baz sıçramaları: ES +74/+97/+92, GC +63/+63/+77/+148 bps.

Diğer düzeltmeler:
- **CME arası (17–18 ET):** artık maske değil. 24 saatlik geçerli getiri sayısı GC'de 0'dan 8.859'a çıktı.
- **Yahoo'nun 18:00 ET açılış barı:** hacimsiz (v=0) geliyor ama fiyatı gerçek, bu yüzden taze sayıldı.
- **Sıçrama ölçeği:** yalnız geçmişe bakan medyan kullanılıyor (`shift(1)`, bfill yok). Ana sonuç sıçrama barları **dahil**; hariç sürüm ikincil tabloda.
- **Veri hatası:** ≥ 4 vadelide aynı anda oluşan boşluklar `veri_hata` olarak işaretlendi (13 bar; 30.10 ve 05.11.2026 dahil). Her zaman çıkarılır. 10.04.2025 08:00 ET de bu kümede ve gerçek olabilir (1 bar).
- **Özel günler:** 30 tatil, 7 yarım gün ve 30 tatil dönüşü işaretlendi (`ozel_gun`; işlem günü bazında) ve tüm kurallardan çıkarıldı.

## 1. Betimsel bulgular (karar ölçütü değil)

**Çapraz korelasyon**, ρ(ES_t, GC_t+k); k > 0 ES'nin önde olduğu anlamına gelir.
- **Saatlik:** gecikme 0'da IS 0,000 ve OOS 0,378. ±1…±6 saatte |ρ| ≤ 0,057. IS'te −6 (0,057) ve +2 (0,041) eşik 0,029'u geçiyor ama OOS'ta tekrarlamıyor; çoklu bakışta gürültü.
- **5 dk** (yalnız 46 geçerli gün var, 60 değil): gecikme 0'da 0,418; +1'de −0,003, −1'de −0,008.
- **Yorum:** 5 dk ve üzerinde mikro gecikme yok. Uyum aynı 5 dk içinde tamamlanıyor. Yalnız +3'te (15 dk; −0,033) ve +12'de (0,031) eşik 0,018 aşılıyor; 25 testte bu beklenen düzeyde.

**Granger** (HAC NW 6; p = 3 ve 6):

| yön | IS p | OOS p | tüm dönem p |
|---|---|---|---|
| ES→GC | 0,16 / 0,14 | 0,22 / 0,45 | 0,27 / 0,36 |
| GC→ES | 0,56 / 0,43 | 0,63 / 0,77 | 0,36 / 0,36 |

**Seans mevsimselliği** (GC, saat başı bps; t gün bazında HAC):
- **Asya** (18–03 ET): IS +0,12 (t 0,26), OOS +0,95 (t 1,52).
- **Londra:** IS +0,93 (t 1,99), OOS +0,38.
- **ABD** (08–17 ET): IS +0,24, OOS **−1,33 (t −2,06)**.

OOS deseni StoneX'in "Asya alır, ABD satar" gözlemiyle uyumlu, ama IS'te yok.

**Olay takvimi:** Kural ve bellekten kuruldu: 28 CPI, 28 NFP, 19 FOMC; 2025 kapanma gecikmeleri dahil. BLS sayfası 403 döndü, bu yüzden 2026 BLS tarihleri resmî takvimle **doğrulanmadı**. Veri kontrolünde olay barı |getiri| ≥ 2 × saat medyanı oranları: CPI %79, NFP %71, FOMC %79. Ayrıntı `g4_olay_takvimi_kontrol.csv`.

## 2. Saatlik kurallar (birincil ailenin 16'lık kısmı; BH bu 16 üzerinde, **kısmi aile**)

Tablo tanımları:
- **p:** max(HAC p, gün katlı dairesel kaydırma null p). Kaydırma null'ı k = 5…N−5 gün, 284–290 kaydırma.
- **Net:** vadeli 2 bps gidiş-dönüş, işlem başı. Stres (4 bps) ve CFD (2 bps + swap 1,75) `g4_kurallar.csv`'de.
- **brüt:** saat dilimi ortalaması düşülmüş brüt getiri, bps/işlem. **MDE:** OOS'ta saptanabilir en küçük etki, bps.

| kural | n IS/OOS | brüt IS | t IS | p | BH q | t OOS | net IS / OOS | alfa t IS | MDE | etiket |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 ES→GC c=0,5 | 2202/2996 | −0,44 | −0,91 | 0,38 | 0,57 | 1,12 | −1,93/−0,80 | −0,88 | 1,0 | etki yok |
| H1 ES→GC c=1 | 967/1405 | −1,27 | −1,27 | 0,25 | 0,57 | −0,06 | −2,98/−1,67 | −1,32 | 2,1 | etki yok |
| H1 GC→ES c=0,5 | 2610/3115 | 0,67 | 1,19 | 0,26 | 0,57 | 0,57 | −0,82/−1,28 | 1,16 | 1,3 | etki yok |
| H1 GC→ES c=1 | 1262/1449 | 0,93 | 1,10 | 0,28 | 0,57 | 1,41 | −0,79/−1,00 | 1,07 | 2,0 | etki yok |
| H2 ES→GC 4s 0,5 | 556/761 | −1,49 | −0,78 | 0,47 | 0,57 | 1,59 | −2,94/+1,88 | −0,80 | 4,1 | güç yetersiz |
| H2 ES→GC 4s 1 | 256/349 | −1,74 | −0,59 | 0,61 | 0,61 | 0,36 | −3,53/−0,78 | −0,61 | 6,2 | güç yetersiz |
| H2 GC→ES 4s 0,5 | 665/783 | 2,35 | 0,72 | 0,53 | 0,57 | −0,83 | +0,86/−2,47 | 0,64 | 7,5 | güç yetersiz |
| H2 GC→ES 4s 1 | 321/402 | 3,74 | 1,29 | 0,20 | 0,57 | −0,77 | +2,03/−2,88 | 1,24 | 6,5 | güç yetersiz |
| H3 ES→ES | 43/62 | 4,88 | 0,75 | 0,47 | 0,57 | −1,14 | +2,82/−7,17 | 0,86 | 13,4 | güç yetersiz |
| H3 GC→ES | 52/61 | 8,35 | 1,28 | 0,22 | 0,57 | −1,00 | +6,16/−6,52 | 1,17 | 15,0 | güç yetersiz |
| H3 ES→GC | 38/56 | −3,78 | −0,63 | 0,53 | 0,57 | −0,19 | −5,88/−3,00 | −0,65 | 12,3 | güç yetersiz |
| H4 ES→GC | 31/43 | −27,2 | −1,98 | 0,05 | 0,39 | 0,70 | −29,4/+14,8 | −1,94 | 29,0 | güç yetersiz (işaret döndü) |
| H4 GC→ES | 44/60 | −25,2 | −2,68 | 0,01 | 0,12 | 0,92 | −27,4/+3,8 | −2,52 | 20,1 | güç yetersiz (IS ters, OOS döndü) |
| H5 z<−2→GC 1s | 169/198 | 1,51 | 0,73 | 0,52 | 0,57 | −0,66 | +0,35/−3,24 | 0,77 | 4,7 | güç yetersiz |
| H5 z<−2→GC 4s | 117/153 | 3,17 | 0,62 | 0,54 | 0,57 | −0,31 | +2,31/−3,16 | 0,48 | 11,2 | güç yetersiz |
| H5 z<−2→GC 16ET | 82/110 | 5,90 | 0,65 | 0,51 | 0,57 | −1,69 | +7,49/−19,3 | 0,69 | 19,4 | güç yetersiz |

Ek istatistikler:
- **Blok bootstrap p** (durağan, blok ≈ 5 gün): kaydırma p'leriyle aynı sırada. En küçükleri H4 GC→ES 0,011 ve H4 ES→GC 0,036.
- **BY q:** en küçüğü 0,40.
- **Deflated Sharpe** (N = 250): 16 kuralın hepsinde ≈ 0.
- **H4 bulgusu:** GC→ES IS'te ters ilişki (t −2,68) gösteriyor: ABD seansında GC düşünce ES gece yükseliyor; kısa tarafta −49,6 bps. OOS'ta işaret dönüyor. Bu bulgu kullanılamaz.

## 4. Kıyaslar
- **Her zaman uzun** (aynı pencereler): GC saatlik IS +0,35 bps/sa (t 1,18), OOS −0,08. GC gece (H4) IS +6,1 bps (t 0,98), OOS +6,0 bps (t 0,72).
- **Aynı uzun/kısa oranlı rastgele sinyal:** IS t'nin %97,5 yüzdeliği 1,0–2,2. Hiçbir kural bunu pozitif yönde aşmıyor.
- **"Yalnız saat dilimi" kuralı** (Asya uzun, diğer saatler düz): IS günlük +1,06 bps (t 0,26), net −0,94. OOS +8,2 bps (t 1,52), net +6,2. IS'te yok, OOS'ta var; seçilemez.

## İkincil aile (seçim için kullanılmaz)
Ayrıntı `g4_ikincil.csv`'de. Hiçbir sürümde "IS t ≥ 2 ve OOS t ≥ 1,65" yok:
- **Sıçrama hariç:** en büyük |t IS| H4 GC→ES'de −2,41.
- **Olay pencereleri hariç:** en büyük |t IS| H4 ES→GC'de −2,17.
- **NQ / YM / RTY:** en büyük |t IS| sırasıyla −2,90 / −2,56 / −2,34, hepsi H4'te ve hepsi negatif. OOS t 0,2–0,7.
- **DXY'ye ortogonalleştirilmiş GC** (β = −0,87): en büyük |t| 1,72.

**m5'te 5 dk gecikmeli giriş** (10 hafta): H1'de fark ≤ 0,3 bps. H5 1s'te (n = 50) 0,58'den 3,82 bps'ye çıkıyor ama n küçük.

## Uygulanabilirlik (`g4_uygulanabilirlik.csv`; maliyetler doğrulanmadı)

| kural | GC/MGC | CFD | VİOP ons altın (15 bps) |
|---|---|---|---|
| H1, H2, H5a/b (GC hedef) | evet, 1–2 bps | evet; H2 swap | kısmen (yalnız VİOP saatlerindeki sinyaller) |
| H3 ES→GC, H4 ES→GC, H5c | evet | evet; H4/H5c swap | hayır (şartname) |
| ES hedefli kurallar | ES/MES 1–2 bps | endeks CFD | — |

## Sapmalar ve açık kalanlar
1. **Saatlik ızgarada 09:30 yok.** H3'te sinyal 18:00 → 09:00 ET, hedef 09:00–10:00 ET (09:30 açılışını içeren bar). H4'te 09:00–16:00 → ertesi 09:00 ET.
2. **H3'te Pazartesiler düştü.** Pazar 18:00 başlangıcı hafta sonu maskesine takılıyor.
3. **H5c'nin ufku** "T'den sonraki ilk 16:00 ET" olarak tanımlandı.
4. **EWMA yarı ömrü** 20 gözlem; önceden sabitlendi.
5. **p birincil** = max(HAC, kaydırma).
6. **ES maliyeti** (1–2 bps) şartnamede yok; varsayıldı.
7. **Günlük 24 kural bu ajanın dışında.** 40'lık tam aile BH'si birleştirmede yeniden hesaplanmalı. Kısmi BH ile hiçbir kural q ≤ 0,10'a yaklaşmadığı için sonuç değişmez.
8. Bağımsız yeniden üretim yapılmadı. Betikler `kod/altin_gunici/`, sonuçlar `ek/altin_res/g4_*.csv`.
