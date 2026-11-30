# A4 piyasa yapısı: defter doğrulaması

araç: 21/40 · 20 satır kontrol edildi · 16 doğru, 4 düzeltildi, 0 yanlış, 0 doğrulanamadı

| no | karar | kontrol edilen kaynak | not / düzeltme |
|---|---|---|---|
| 1 | doğru | VİOP Prosedürü PDF (rev.70, 01/07/2026) Ek-3 | "09:20-18:10 & 19:00-23:00 / 09:20-12:40". Akşam seansı yalnız listedeki sözleşmelerde (BIST30, Likit Banka, Banka Dışı Likit 10, Sürd.25, metaller). |
| 3 | doğru | VİOP Prosedürü md. 9.5 | "gerçekleştirilen işlemlerin bir sonraki normal seans işlemi olarak değerlendirildiği seanstır" |
| 6 | doğru | VİOP Prosedürü, BIST30 vadeli (D bölümü) | son 10 dk miktar ağırlıklı ortalama; <10 işlemse son 10 işlem; yedek yöntemler var |
| 7 | doğru | VİOP Prosedürü, BIST30 vadeli | baz fiyat = normal seans uzlaşması; ±%15 / ±%3 |
| 8 | doğru | VİOP Prosedürü, BIST30 vadeli | 10 adet dayanak; tik 1,00; Şubat…Aralık çift aylar (+ Aralık her zaman açık) |
| 9 | doğru | GCM Yatırım duyurusu 27.11.2024 | 02/12/2024'ten itibaren 0,25 → 1,00 (BIST30, Banka Dışı Likit 10, Likit Banka, Sürd.25) |
| 11 | düzeltildi | Gedik duyurusu | Karar 14/02/2023 tarihli BIST duyurusu; deprem kapanışı nedeniyle piyasa 15.02.2023'te açıldı, 18.10/12.40 uygulaması fiilen 15.02.2023'ten. Önceki seans sonu 18:15 idi. |
| 13 | doğru | Bigpara 15.01.2020 | 17 Ocak 2020; 19.00–23.00; ilk etapta yalnız endeks vadelileri (BIST30, Banka, Sınai, Likit Banka, BDL10). O tarihte normal seans 18:15'te bitiyordu. |
| 14 | doğru | Borsa İstanbul duyuru 11541 | 09:40 emir toplama, sürekli 17:30→18:00, seans sonu 18:10; VİOP 09:30 açılış, pay vadelisi 18:10, diğer 18:15; 14/11/2016 |
| 15 | düzeltildi | BloombergHT (eski saatleri vermiyor) + Akbank duyurusu (bağımsız) | Eski düzen: açılış 09:15–09:35, kapanış 17:30–17:37 + kapanış fiyatından işlemler 17:37–17:40; VİOP 09:10–17:40/17:45. Kaynak Akbank olarak değiştirilmeli. |
| 17 | doğru | Borsavegündem 01.10.2019 | 4 Ekim 2019 Cuma; 10.00–18.00 kesintisiz |
| 19 | doğru | Sporx | 2016/9154 BKK, RG 08/09/2016 no 29825. Not: saat 27.03.2016'dan beri zaten UTC+3; karar 30.10.2016'da geri dönüşü kaldırdı. |
| 20 | doğru | BIST SSS PDF (endeksten 0 atılması) | 27 Temmuz 2020; büyüklük 100→10; tik 0,025→0,25 |
| 21 | doğru | BIST SSS VİOP | pay endeksi sözleşmeleri her iki taraftan hacmin %0,004'ü |
| 22 | doğru | Garanti BBVA VİOP formu | azami binde 1,05; BSMV %5 ifadesi ve VİOP muameleleri BSMV istisnası ifadesi ikisi de var |
| 24 | düzeltildi | Habertürk + bağımsız arama | 08.02.2023 11:00 kapanış, o günün tüm işlemleri iptal; "14 Şubat akşamına kadar" 5 iş günü. 15.02 09:40 yeniden açılış bağımsız haberlerle teyit (kaynak sayfada değil). |
| 25 | doğru | BloombergHT + bağımsız (halkarz, rotaborsa) | 09:55:19 birinci EBDK; ikinci (2. seviye) 14:08:10 (BloombergHT "14:09" yazıyor); XU100 −%8,72, 9.860,29 |
| 26 | doğru | SPK basın duyurusu 23.03.2025 + arama | 24.03–25.04.2025; uzatmalarla 29.08.2025 seans sonu; bu tarihte uzatılmadı. Açık: aramalar Mart–Haziran 2026'da yeni geçici tedbir dönemine işaret ediyor; doğrulanmadı. |
| 27 | doğru | SPK basın açıklaması 30.06.2020 | 28.02.2020 ve 02.03.2020 kararları; 01.07.2020'den itibaren yalnız BIST-30 paylarında kaldırıldı (diğerlerinde sürdü) |
| 29 | düzeltildi | JPX haber 05.11.2024 | 30 dk uzatma ve kapanış müzayedesi 05.11.2024'te başladı; "15:30" sayfada açık yazmıyor ama 15:00+30 dk = 15:30 JST. |

## Özet
Prosedür kaynaklı satırlar (1,3,6,7,8) PDF rev.70 ile birebir tuttu. Düzeltmeler küçük: yürürlük günü (11: 15.02.2023), kaynak değişikliği (15: Akbank), kaynakta olmayan ek bilgi (24 yeniden açılış, 29 saat). Yanlış satır yok. Açık kalan: 2026 açığa satış/geçici tedbir dönemi (satır 26 dışı) lead-lag örnekleminde kontrol edilmeli.
