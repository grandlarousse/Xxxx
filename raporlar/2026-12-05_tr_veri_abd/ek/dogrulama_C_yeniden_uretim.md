araç: 15/40

# Bağımsız yeniden üretim: P1a, P10a, P10b, P11

Kod: `kod/dogrulama/repro.py` (`python3 -I repro.py`, yaklaşık 1 dk; backtest.py ve backtest2.py okunmadı, içe aktarılmadı). Yalnız `ON_KAYIT.md` ve ham parquet kullanıldı; ilk hesapla karşılaştırma yalnız `backtest_sonuclar.md` ve `backtest2_sonuclar.md` tablolarından yapıldı. Çıktılar: `kod/dogrulama/rep_p1a_gunluk.csv`, `rep_p10_gunluk.csv`, `rep_p11_gunluk.csv` (gün düzeyi sinyal ve getiriler), `rep_sonuc.pkl`, `rep_sonuc_siki.pkl`.

## Özet

- **Sonuç yeniden üretildi.** Ön kayıt tanımına birebir uyan ana hesabımda P1a ölçüt 1, 2, 3'ü geçemiyor (katsayı 0,095, NW t 2,32, Holm 0,146, OOS net −19 bps). P10a, P10b ve P11 dört ölçütü de formal olarak geçiyor (katsayı 0,895 / 0,860 / −0,604; NW t 16,8 / 15,2 / −13,1; OOS net @50 bps +44,9 / +46,2 / +46,8 bps; bootstrap alt sınırı +24 / +22 / +14 bps; SPY ve EEM plasebosunda etki yok).
- **Fark kaynağı tanım farkı, hata değil.** İlk hesap ek olarak ABD yarım günlerini her testten, P1a/P10'da ayrıca t−1 gününün temettü bayrağı ve ABD yarım gününü dışlamış (ön kayıtta yok). Bu "sıkı" dışlamayı eklediğimde N ve sonuçlar neredeyse birebir tutuyor (P1a 587 / 158 işlem, net −18,7; P10a net +47,6; P10b +49,5; P11 N 579).
- Ana tabloda hiçbir ölçü ilk hesaptan %20'den fazla sapmıyor. %20'yi aşan tek yer P11_hareketli ve P10a_hareketli alt kümelerinin OOS net'i (55 ve 29 işlem; bootstrap yarı genişliği 40 bps civarı); karar (ölçüt 3 hareketli P11'de kalıyor) iki hesapta aynı.
- Açılıştan girişte etki yok (P10a −0,007, P10b −0,029, P11 −0,069; OOS net −45 / −44 / −45 bps): "gürültü geri dönüyor, bilgi yok" tanısı da yeniden üretildi.
- Bu yeniden üretim hesabın aritmetiğini ve bakış önyargısı yokluğunu doğrular; fiyatın gerçekten işlem yapılabilir olduğunu (kote, emir defteri) doğrulamaz.

## Karşılaştırma tablosu

"Yeniden üretim" = ön kayıt tanımına birebir ana hesabım. Parantez = ilk hesapla uyumlu "sıkı" dışlama (ABD yarım günü t ve t−1, P1a/P10'da t−1 temettü bayrağı). Fark = ana hesaba göre. OOS net: gerçekçi maliyet, uzun–kısa (P1a 25, P10/P11 50 bps).

| test | ölçü | ilk hesap | yeniden üretim | fark | açıklama |
|---|---|---|---|---|---|
| P1a | N gün / işlem | 587 / 158 | 598 / 161 (587 / 158) | +1,9% | ilk hesap t−1 temettü bayrağı ve ABD yarım gününü de dışlamış; sıkı sürümde birebir |
| P1a | katsayı | 0,0974 | 0,0949 (0,0970) | −2,6% | |
| P1a | NW t | 2,32 | 2,32 (2,31) | 0% | |
| P1a | IS / OOS katsayı | 0,1485 / 0,0629 | 0,1462 / 0,0596 (0,1485 / 0,0623) | −1,5% / −5,2% | ölçüt 2: OOS < IS/2 değil ama 0,0596 < 0,073 (ilk: 0,0629 < 0,074), iki hesapta da kalıyor |
| P1a | Holm (7 / 15 aile) | 0,144 / 0,226 | 0,146 / 0,229 | +1% | diğer testlerin ham p'leri ilk hesap tablosundan alındı |
| P1a | OOS net bps @25 | −18,7 | −19,0 (−18,7) | −0,3 bps | |
| P1a | bootstrap %95 | [−26,5; −9,6] | [−26,3; −10,9] ([−26,6; −10,1]) | | farklı tohum, aynı sonuç |
| P1a | yıllık Sharpe (OOS net) | −4,07 | −4,51 (−4,40) | −11% (−8%) | ilk hesap örneklem yelpazesi belirsiz (OOS/tam); yön aynı |
| P1a | plasebo SPY / EEM katsayı (p) | 0,088 (0,24) / 0,048 (0,47) | 0,084 (0,26) / 0,049 (0,46) | | |
| P1a | ölçüt 1 / 2 / 3 / 4 | K / K / K / G | K / K / K / G | aynı | |
| P10a | N gün / işlem | 289 / 49 | 293 / 51 (288 / 49) | +1,4% | ABD yarım günleri (2025-07-03, 2026-01-30) ve t−1 farkı |
| P10a | katsayı | 0,8947 | 0,8949 (0,8947) | 0% | |
| P10a | NW t | 16,77 | 16,81 (16,78) | 0% | |
| P10a | IS / OOS katsayı | 0,9633 / 0,7837 | 0,9643 / 0,7839 (0,9633 / 0,7837) | 0% | |
| P10a | Holm 15 | 2,6e-43 | 1,4e-43 | | ikisi de ≪ 0,05 |
| P10a | OOS brüt / net bps @50 | 97,6 / 47,6 | 94,9 / 44,9 (97,6 / 47,6) | −5,7% | sıkı sürümde birebir; fark 2 işlem günü |
| P10a | bootstrap %95 (net) | [25,0; 66,6] | [24,2; 64,0] ([25,4; 66,5]) | | |
| P10a | net @100 bps | −2,4 | −5,1 | | ikisi de ≤ 0: 100 bps'de kazanç yok |
| P10a | plasebo SPY / EEM | −0,035 (0,115) / −0,015 (0,588) | −0,035 (0,117) / −0,015 (0,583) | | |
| P10b | N gün / işlem | 289 / 49 | 293 / 51 (288 / 49) | +1,4% | aynı |
| P10b | katsayı | 0,8590 | 0,8604 (0,8588) | +0,2% | |
| P10b | NW t | 15,13 | 15,17 (15,12) | 0% | |
| P10b | IS / OOS katsayı | 0,9103 / 0,7695 | 0,9118 / 0,7727 | +0,2% / +0,4% | |
| P10b | OOS net bps @50 | 49,5 | 46,2 (49,5) | −6,7% | sıkı sürümde birebir |
| P10b | bootstrap %95 | [24,4; 71,8] | [22,3; 68,0] ([24,6; 71,5]) | | |
| P10b | plasebo SPY / EEM | −0,035 (0,291) / 0,002 (0,956) | −0,034 (0,300) / 0,002 (0,955) | | |
| P11 | N gün / işlem | 580 / 78 | 588 / 78 (579 / 77) | +1,4% | ABD yarım günleri (9 gün) ilk hesapta dışlanmış |
| P11 | katsayı | −0,6143 | −0,6036 (−0,6083) | −1,7% | |
| P11 | NW t | −13,41 | −13,07 (−13,18) | −2,5% | |
| P11 | IS / OOS katsayı | −0,6324 / −0,5850 | −0,6198 / −0,5778 (−0,6258 / −0,5793) | −2,0% / −1,2% | |
| P11 | OOS net bps @50 | 47,8 | 46,8 (48,9) | −2,1% | |
| P11 | bootstrap %95 | [15,9; 78,5] | [14,2; 81,4] ([15,7; 81,4]) | | |
| P11 | net @100 bps | −2,3 | −3,2 | | |
| P11 | plasebo SPY / EEM | 0,009 (0,530) / 0,025 (0,128) | 0,009 (0,505) / 0,026 (0,115) | | |
| P10a, P10b, P11 | ölçüt 1 / 2 / 3 / 4 | hepsi G | hepsi G | aynı | formal "aday"; bkz. Uyarı |
| P10a açılıştan giriş | katsayı (NW t) / OOS net | −0,0031 (−0,08) / −43,3 | −0,0065 (−0,17) / −45,3 | mutlak fark ≈ 0 | iki hesapta da sıfırdan ayırt edilemiyor; yüzde farkı anlamsız |
| P10b açılıştan giriş | katsayı (NW t) / OOS net | −0,0274 (−0,71) / −41,4 | −0,0294 (−0,76) / −44,0 | | |
| P11 açılıştan giriş | katsayı (NW t) / OOS net | −0,0765 (−2,24) / −40,7 | −0,0694 (−2,06) / −45,4 | −9% / −12% | p 0,025 vs 0,040; işaret P11 beklenen yönde ama OOS net negatif |
| P10a hareketli bar | katsayı (NW t) / işlem / OOS net | 0,8486 (9,93) / 35 / 30,6 | 0,8378 (9,86) / 29 / 34,8 (sıkı: 143 gün, 28, 40,6) | net +14% (+33%) | ilk hesabın 35 işlemi, yeniden bölünmüş altküme eşiğiyle 29 çıkmıyor; ilk hesap IS bölünmesini/eşikleri tam örneklemden taşımış olabilir (doğrulanamadı) |
| P10b hareketli bar | katsayı (NW t) / OOS net | 0,7949 (9,35) / 33,2 | 0,7878 (9,51) / 39,4 | +19% | aynı neden, küçük örneklem |
| P11 hareketli bar | katsayı (NW t) / işlem / OOS net / alt sınır | −0,5497 (−9,53) / 52 / 10,7 / −39,1 | −0,5425 (−9,38) / 55 / 20,3 / −19,9 (sıkı: N 411, 54 işlem, 22,9, −19,9) | net +9,6 bps | N sıkı sürümde birebir (411); 2–3 işlem farkı; ölçüt 3 iki hesapta da kalıyor (alt sınır < −25) |
| P10 / P11 premarket bar var günleri | TUR / TKC (730 gün) | 364 / 671 | 364 / 671 | 0 | |

## Bulunan hatalar

İlk hesapta sayısal hata bulunmadı; dört test için ana sonuçlar ±%3 içinde (katsayı, NW t) ve OOS net'te en çok %7 içinde yeniden üretildi. Bulunan farklar:

1. **Tanım farkı (hata değil):** ilk hesap, ön kayıtta yazmayan iki ek dışlama uyguluyor: ABD yarım günlerini her testten (ben yalnız P1a'da, çünkü çıkış "ABD kapanışı" tam seans ister) ve P1a/P10'da t−1 gününün temettü ±1 bayrağını. Bunlar daha tutucu ve sonucu değiştirmiyor; ama ön kayıt dışı uygulama kararıdır ve ilk raporun sapma listesinde P10/P11 için ABD yarım günü dışlaması geçmiyor (backtest2'nin sapma 3'ü yalnız P6/P7/P9'u anıyor).
2. **IS/OOS bölme günü:** n//2 kuralıyla bir gün farkı (P10: 2025-05-29 vs 2025-05-28). Önemsiz.
3. **P10 hareketli altküme işlem sayısı:** ilk hesap 35, ben 29 (28). Nedeni doğrulanamadı; büyük olasılıkla eşik/bölme tanımı. Karar etkilenmiyor.
4. **Bakış önyargısı:** hesabımda 39 farklı assert (toplam 12 986 çağrı) geçti: BIST kapanışı (15:10) ≤ sinyal (15:30); BIST ve USDTRY bar bitişleri ≤ referans an; premarket bar bitişi (13:00) ≤ sinyal; giriş = sinyal anı; çıkış > giriş; IS < OOS; eşikler ve winsorize sınırları yalnız IS'ten; P11'de 20 günlük ortalama yalnız önceki günlerden. Önyargı bulunmadı. Önyargı yokken de P10/P11'in büyük katsayısı mekanik: giriş fiyatı (premarket son işlem) hem sinyalde hem sonuçta yer alıyor (ilk hesabın Uyarı 1'i doğru).

## Açık kalanlar

- **Ana ayrım korunuyor:** formal "aday" statüsü, kote verisi olmadan işlem sonucu değildir. Premarket fiyatı gürültü içeriyorsa (son işlem, spread içinde sıçrama) emir bu fiyattan dolmaz; açılıştan girişte kazanç sıfır. Yeniden üretim bunu çürütmedi, aksine doğruladı.
- Ana hesabımda IS yüzdelikleriyle winsorize (x ve y) kullandım; ön kayıt yalnız "%1/%99" diyor. Winsorize edilmemiş sürümde sonuç aynı yönde (P10a 0,874, P10b 0,844, P11 −0,615, P1a 0,125).
- Holm ailesinin diğer 11 testinin ham p'leri ilk hesaptan alındı (yeniden hesaplanmadı); P10/P11 p'leri ≈ 1e-33 ve altında olduğu için sonuç bu varsayıma duyarlı değil.
- P1b, P3, P4, P5, P6, P7, P9 ve OTC/betimleyici tablolar bu görev kapsamında yeniden üretilmedi.
- USDTRY'nin P10'da BIST fiyatının anına (12:30 UTC) göre, P11'de 13:00'e kadar kapanan son bara göre alınması ön kayıttaki iki ifadeden yorumlandı; ters yorum sonucu değiştirmesi beklenmez ama denenmedi.
- Hareketli altküme farkının (P10 işlem sayısı) kesin nedeni ilk hesabın kodunu görmeden belirlenemedi.
