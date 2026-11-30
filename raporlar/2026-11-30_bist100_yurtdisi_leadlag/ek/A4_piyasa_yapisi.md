# A4 · Piyasa yapısı olguları (zaman hizalama + maliyet)
araç: 47/35 (devam: son çağrılar her seferinde yeni resmi olgu getirdi — VİOP 18:10 değişikliği, tik 1,00, borsa payı)
Ham dosyalar: /tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/A4/ (VİOP Prosedürü rev.70 01/07/2026 = viop.txt; 2019 pay seans çizelgesi = pay2019.txt; duyuru 11326, 42281, 15626; endeksten sıfır atma SSS = sifir.txt)

## Önemli düzeltmeler (önceki raporlara göre)
1. **VİOP endeks vadelisi 18:15'te değil 18:10'da kapanıyor** — 14.02.2023 BIST kararıyla tüm VİOP sözleşmelerinde seans sonu 5 dk kısaldı (tam gün 18:10, yarım gün 12:40). 23.09.2022–~14.02.2023 arası tüm sözleşmeler 18:15'ti; 14.11.2016–22.09.2022 arası pay vadelisi 18:10, diğerleri 18:15. Güncel prosedür (rev.70) Ek-3: tüm sözleşmeler 09:20–18:10, akşam seansı 19:00–23:00. 2023 sonrası "XU030 18:15" varsayan önceki kodlar düzeltilmeli. (Yürürlük günü büyük olasılıkla 15.02.2023, depremden sonraki yeniden açılış; resmi duyuru metni 15151'e erişilemedi.)
2. **XU030 vadelisinde tik 1,00 puan** (02.12.2024'ten beri; önce 0,25). Sözleşme büyüklüğü 10 × endeks → 1 tik = 10 TL.
3. **VİOP'ta BIST 100 endeks vadelisi yok.** Prosedür Ek-1 listesinde yalnız BIST 30, Likit Banka, Banka Dışı Likit 10, Sürdürülebilirlik 25 endeks vadelileri var. BIST 100 yönü için araç XU030 vadelisi (F_XU030) ya da spot/ETF.
4. Açığa satış yasağı 2020'de de vardı (28.02.2020'den; 01.07.2020'de BIST 30 için kalktı).

## Seans tablosu (TSİ)
Bkz. session_table (aynı metin aşağıda).

| Dönem | Pay piyasası | Kapanış (UTC) | VİOP |
|---|---|---|---|
| ≤2012-07-15 | İki seans; ayrıntı doğrulanmadı (yaygın bilgi 09:30–12:30 / 14:00–17:30) | — | — |
| 2012-07-16 | 2. seans, kapanış ve tek fiyat saatleri değişti (saatler doğrulanmadı) | — | — |
| 2013-04-05 | 1. seans saatleri değişti (saatler doğrulanmadı) | — | — |
| 2015-11-30 (BISTECH) | Tek seans; gün ortası 12:30–13:30 duraklama (12:30–13:25 tek fiyat emir toplama), dosyalar 17:40 sonrası | — | — |
| 2016-03-28 | Gün ortası 13:00–14:00'e kaydı (haber kaynağı) | — | — |
| ≤2016-11-11 | Açılış 09:15–09:35; sürekli işlem …–17:30; kapanış 17:30–17:40 | yaz (UTC+3) 14:40, kış (UTC+2) 15:40 | 09:15?–17:45? (doğrulanmadı) |
| 2016-09-07/08 | Türkiye kalıcı UTC+3 (Bakanlar Kurulu 2016/9154, RG 29825, 08.09.2016) | — | — |
| 2016-11-14 | Açılış 09:40–09:55; sürekli 10:00–13:00 / 14:00–18:00; kapanış 18:00–18:10 | 15:10 | 09:30–18:10 (pay vadeli) / 18:15 (diğer) |
| 2019-10-04 | Öğle arası kalktı: sürekli 10:00–18:00 kesintisiz | 15:10 | aynı |
| 2020-01-17 | — | — | Akşam seansı başladı 19:00–23:00 (yalnız endeks vadelileri) |
| 2022-09-23 | — | — | VİOP açılış seansı (09:20–09:30), pay vadeli seans sonu 18:15'e çıktı → tümü 18:15 |
| ~2023-02-15 | — | — | Tüm VİOP seans sonu 18:10 / yarım gün 12:40 |
| 2026 (güncel) | Açılış emir toplama 09:40–09:55 (+30 sn rastgele); sürekli 10:00–18:00; 18:00–18:01 marj; 18:01–18:05 kapanış emir toplama (+30 sn rastgele); 18:07/08–18:10 kapanış fiyatından işlem. Yarım gün: sürekli 10:00–12:30, son 12:40 | 15:10 (kapanış fiyatı ≈15:05–15:08) | Açılış 09:20–09:25(+30 sn), sürekli 09:30–18:10; uzlaşma ilanı 18:45+; akşam 19:00–23:00 (16:00–20:00 UTC) |

## VİOP
- Akşam seansı kontratları (rev.70): BIST 30, Likit Banka, Banka Dışı Likit 10, Sürdürülebilirlik 25 endeks vadelileri; USD/ons altın, gümüş, platin, paladyum; USD/ton bakır. Pay vadelileri ve USD/TL yok.
- Akşam seansı işlemleri "bir sonraki normal seans işlemi" sayılır → bültende ve uzlaşmada ertesi işlem günü. Akşam baz fiyatı = normal seans uzlaşması; akşam limiti ±%3 (normal ±%15).
- Akşam seansı yapılmayan günler: yılın son işlem günü; yarım iş günü (tablo yalnız 09:20–12:40); 2020'de sıfır atma geçişinden önceki gün; vade sonu sözleşmede (aracı kurum rehberi, doğrulanmadı). Cuma günü için istisna kuralı yok → Cuma akşam seansı var (2020-01-17 Cuma ilk akşam seansıydı).
- Günlük uzlaşma = seans sonundan önceki son 10 dk işlemlerinin miktar ağırlıklı ortalaması (bugün 18:00–18:10); <10 işlem ise son 10 işlem. Vade sonu uzlaşma (XU030) = spot son 30 dk zaman ağırlıklı endeks ort. %80 + kapanış %20.
- Devre kesici 17:30 sonrası tetiklenirse endeks/pay türevleri durur, 18:08:00'de sürekli işlemle yeniden başlar; aksi halde 20 dk durur.
- F_XU030: dayanak BIST 30 fiyat endeksi; çarpan 10 TL; tik 1,00 (=10 TL); vadeler Şub/Nis/Haz/Ağu/Eki/Ara (çift aylar), son işlem günü ayın son iş günü; nakdi uzlaşma; T+1. Mini kontrat yok (prosedürde yok). Teminat: Takasbank belirler — bu oturumda bulunmadı.

## Maliyet
- Borsa payı (pay endeksi vadelileri): işlem hacminin %0,004'ü, her iki taraftan (0,4 bps/yön).
- Aracı kurum: örnek Garanti BBVA azami binde 1,05 (10,5 bps/yön); İş Bankası onbinde 10 + BSMV, hacim skalasıyla düşer. Kurumsal/online kanallarda onbinde 0,5–2 tipik (önceki rapor; doğrulanmadı).
- BSMV: aracı kurum formları komisyon üzerinden %5 diyor; aynı Garanti formu GVK 29/1-p ile VİOP muamelelerinin BSMV istisnası olduğunu yazıyor → çelişki, kurum bazında teyit gerek.
- Stopaj: pay ve pay endeksine dayalı VİOP kazancı %0.
- Tik/makas: XU030 ≈ 13.000–15.000 aralığında 1 tik ≈ 0,7–0,8 bps (endeks düzeyi bu oturumda doğrulanmadı); likit ön vadede tipik makas 1 tik.
- Pay piyasası kapanış seansı: tek fiyatlı müzayede, makas yok ama piyasa etkisi var; açılış seansı hacmi küçük (önceki rapor: toplamın onbinde 1–7'si).
- ETF (Z30EA, ZPX30): yönetim ücreti %0,25/yıl; makas/hacim verisi bulunamadı, TradingView ZPX30'da "no trades" görüldü → illikit, işlem aracı olarak uygun değil.

## Kırılmalar ve olaylar
- 2020-07-27: BIST pay endekslerinden iki sıfır atıldı (geçmiş değerler 100'e bölündü); VİOP endeks sözleşme büyüklüğü 100→10, tik 0,025→0,25. 24.07.2020 akşam seansı yapılmadı.
- 2023-02-06 açığa satış yasağı; 2023-02-08 saat 11:00'de pay piyasası ve VİOP pay/endeks türevleri kapatıldı, 8 Şubat işlemleri iptal; 2023-02-15 09:40 yeniden açılış (+%6,2). Yani 2023-02-08…14 veri yok/iptal.
- Açığa satış yasakları: 2020-02-28 (gün için) → 02.03.2020 süresiz uzatma → 01.07.2020 BIST 30'da kalktı; 2023-02-06 → BIST 50'de 02.01.2025 kalktı; 2025-03-24–2025-04-25, sonra 29.08.2025 seans sonuna uzatıldı (sonrası doğrulanmadı).
- Devre kesici: 2025-03-19 09:55:19 (1. seviye, 10:30'da açılış) ve 14:08:10 (2. seviye); XU100 −%8,72; 2025-03-21 bir daha. Önceki rapor: 2026-09-16 13:04 UTC devre kesici.
- Bayram/yarım günler: yarım günde pay piyasası 12:40, VİOP 12:40, akşam seansı yok (ör. 28.10.2026 yarım gün, 29.10 kapalı).

## Yabancı piyasalar (UTC; yaz/kış)
- NYSE/Nasdaq 16:00 ET → 20:00/21:00 UTC = 23:00/00:00 TSİ (2016-09 sonrası).
- Xetra 17:30 CET (kapanış müzayedesi ~17:35) → 15:30/16:30 UTC; LSE 16:30 UK → 15:30/16:30 UTC; Euro Stoxx 50 17:30 CET.
- Tokyo: 2024-11-05'e kadar 15:00 JST (06:00 UTC), sonra 15:25–15:30 kapanış müzayedesi (06:30 UTC). KOSPI 15:30 KST (06:30 UTC), Şanghay 15:00 CST (07:00 UTC), Hong Kong 16:00 HKT (08:00 UTC).
- Hizalama notu: 2016-11-14 sonrası BIST kapanışı 15:10 UTC sabit → ABD seansının yazın ~1,5 saatini, kışın ~0,5 saatini görüyor; Avrupa kapanışını yazın göremiyor (15:30 UTC > 15:10). ABD kapanışı her zaman BIST kapanışından sonra → t günü ABD getirisi BIST t+1 ile eşlenmeli. Akşam seansı 20:00 UTC'de bittiği için ABD kapanışını (kışın 21:00 UTC) kışın göremiyor, yazın tam kapanışta bitiyor.
