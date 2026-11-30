# B3 · Bilgi amaçlı rotalar: R2-saatlik, R3 (akşam seansı), R6 (seans içi)

_30.11.2026 · YONTEM_v2 (DONDURULDU) · kod: `kod/b3_saatlik/` · sonuçlar: `ek/b3_res/` · yatırım tavsiyesi değildir_

## Kısa sonuç
- **Üç rotada da kullanılabilir ya da aday sinyal yok.** 128 testin (R2 96, R3 24, R6 6, keşif 2) hiçbiri BH q < 0,10 eşiğini geçmiyor (en küçük q 0,995). Aile içi max-t (kaydırma) p < 0,10 olan bir test var (R3 kış, n = 18). Bunu aşağıda gerekçesiyle eledim.
- **R3 (kullanıcının "yurt dışı yükseldiyse akşam al, ertesi gün sat" kuralı):** Gerçek akşam fiyatlarıyla 62 gün var. Akşam fiyatı ES'yi yakından izliyor (günlük korelasyon 0,76, kışın 0,90). Akşam girişinden sonra ES yönünde kalıntı **yok**, işaret hafifçe ters. Kural 10 bps maliyetle işlem başına −16,6 bps (t −1,8).
- **R2-saatlik ("kapanışta al"):** BIST kapanışında bilinen yurt dışı hareketin (artık) ertesi açılışa ya da uzlaşmaya taşıdığı bilgi sıfıra yakın. ES → F_XU030 açılış: t 0,03, net −9,8 bps.
- **R6 (seans içi):** ES ya da STOXX'un son saati, XU030'un sonraki saatini öngörmüyor (|t| ≤ 1,34).
- Etiket: üç rota da **"kullanılamaz"**; R3'teki izleme ölçüleri yalnız **"bilgi amaçlı"**.

## R3 · VİOP akşam seansı (gerçek fiyat)
**Veri.** İş Yatırım ChartData verisi (period=60 ve 5), yaşayan üç sözleşme: F_XU0301226 (2026-01-02'den beri), 0227 (08-31'den beri), 0427 (11-02'den beri). İş Yatırım yalnız işlem olan saat için bar üretiyor. Ön vadede gündüz saatlerinin hemen hepsi dolu, akşamdaki boş saatler işlem olmadığını gösteriyor.

**Taze fiyatın tanımı:** Son akşam barı 19:00–20:00 UTC aralığında olmalı. 5 dakikalık veride ön ve ikinci vadede son işlem, medyan olarak son 5 dakikada.

| sözleşme | sıra | gün | akşam işlemi olan | taze | günlük adet (medyan) | işlem sayısı (medyan) | 5 dk'da son işlem, 20:00'a kalan dk (medyan) |
|---|---|---|---|---|---|---|---|
| 1226 | 1 | 22 | 22 | 22 | 307.798 | 100.254 | 0 |
| 1226 | 2 | 43 | 43 | 43 | 6.743 | 3.350 | 0 |
| 0227 | 2 | 22 | 22 | 22 | 3.708 | 2.050 | 0 |
| 1226 | 3 | 49 | 41 | 23 | 134 | 102 | 2,5 |
| 0227 | 3 | 40 | 31 | 19 | 109 | 97 | 50 |
| 0427 | 3 | 20 | 20 | 12 | 114 | 101 | 22,5 |
| 1226 | 4 | 110 | 91 | 50 | 50 | 43 | – |

**Analiz örneklemi:** Her gün için taze ön vade alındı; ön vade taze değilse taze ikinci vade. Yarım günler (28 Ekim) atıldı. Sonuçta **62 gün kaldı (2026-08-27 → 2026-11-25), hepsi F_XU0301226** (20 gün ön vade, 42 gün ikinci vade). Bunların 44'ü yaz (ABD kapanışı akşam seansı sonuyla aynı anda, 20:00 UTC), 18'i kış (ABD kapanışı 1 saat sonra). Sıra 3 ve sonrası bayat ve likit değil, analize alınmadı.

**Akşam fiyatı ES'yi ne kadar izliyor (bilgi amaçlı):**

| ölçü | β | t (HAC) | korelasyon | n |
|---|---|---|---|---|
| saatlik akşam Δp ~ aynı saatte ES, ön vade | 0,42 | 10,4 | 0,66 | 85 |
| aynısı, ikinci vade | 0,53 | 7,4 | 0,60 | 235 |
| aynısı, sıra 3+ (bayat) | 0,41 | 2,7 | 0,20 | 185 |
| ln(akşam son / uzlaşma t) ~ ES 15:00→20:00 | 0,37 | 8,9 | 0,76 | 62 |
| yaz / kış | 0,38 / 0,40 | 3,9 / 11,7 | 0,59 / 0,90 | 44 / 18 |
| uzlaşma t → açılış t+1 ~ ES 15:00→20:00 | 0,27 | 2,6 | 0,45 | 62 |
| **akşam son → açılış t+1 ~ ES 15:00→20:00 (kalıntı)** | **−0,10** | **−1,1** | −0,20 | 62 |
| akşam son → açılış t+1 ~ ES 20:00→06:20 (girişte bilinmez) | 0,45 | 4,2 | 0,57 | 61 |

**Yorum.** Akşam seansı, ES'nin akşamki hareketini kendi β'sı ölçüsünde fiyatlıyor ve sonrasına bir şey bırakmıyor. Ertesi açılışa kadar bu hareketin yaklaşık dörtte biri geri veriliyor (0,37 → 0,27). Bu, Fung-Lam-Lam'ın aşırı tepki bulgusuyla uyumlu ama anlamlı değil (t −1,1). Açılışı belirleyen, akşamdan sonraki ABD gecesi (t 4,2), ve bu giriş anında bilinmiyor.

**Etkin makas (Roll, 5 dk):** ön vadede gündüz 2,7 bps, akşam 2,1 bps; ikinci vadede akşam 9,9 bps. Bu yüzden 10 bps gidiş-dönüş maliyeti ön vade için ihtiyatlı, ikinci vade için gerçekçi.

**Kurallar** (c = 0, gidiş-dönüş 10 bps; p dairesel kaydırmadan, tam gün katları, küçük örneklemde bütün kaydırmalar tek tek sayıldı):

| kural | hedef | n | brüt bps | net10 | t | 1. yarı t / 2. yarı t | p | p (max-t) |
|---|---|---|---|---|---|---|---|---|
| ES_ev yönünde (kullanıcı) | açılış t+1 | 61 | −6,6 | −16,6 | −1,82 | −1,81 / −0,92 | 0,21 | 0,68 |
| ES_ev yönünde | uzlaşma t+1 | 61 | −56,0 | −66,0 | −1,91 | −1,21 / −1,53 | 0,21 | 0,64 |
| sapmaya karşı | açılış t+1 | 47 | 11,2 | 1,2 | 2,17 | 1,24 / 1,82 | 0,18 | 0,29 |
| sapmaya karşı | uzlaşma t+1 | 47 | 55,7 | 45,7 | 2,20 | 0,22 / 3,11 | 0,14 | 0,29 |
| sapmaya karşı, yalnız kış | uzlaşma t+1 | 18 | 135,3 | 125,3 | 4,38 | – | 0,077 | 0,077 |

Kış hücresini elememin dört nedeni var: 18 gün (tek ay, Kasım 2026, 1226 ön vadeyken); yazda aynı eğimin işareti ters (t +3,0 / −3,7); kaydırma p'si 18 gözlemde 1/13 = 0,077'nin altına inemiyor; BH q 0,995. Sapma, β geçmiş verisiyle genişleyerek kestirildiği için ilk 15 gün dışarıda kalıyor (n = 47).

**Bayat fiyat tehlikesi (gösterim).** Sıra 3+ ve bayat günlerde (n = 174) "akşam son → açılış ~ sapma" eğimi t −2,05 çıkıyor. Taze örneklemde aynı eğim t −1,25. Filtre olmasa sahte bir "akşam fiyatı geri döner" sinyali görülecekti.

## R2-saatlik · kapanışta al
Sinyal: X(15:00 t)/X(15:00 t−1) − β̂·BIST (aynı pencere). β̂ yalnız geçmiş 250 günle (en az 60). Kural: |z| > 0,5 iken sinyal yönünde pozisyon. Üç sürüm var: V0 BIST günlük kapanış; V1 kışın yurt dışı anlık fiyatı 14:30'a çekilmiş; V2 yaşı 0 olmayan günler atılmış. Bunlara artık yerine ham sinyalin V0'ı eklendi. Hedefler: F_XU030 uzlaşma → açılış ve uzlaşma, spot XU100 kapanış → açılış ve kapanış (TL taşıması düşüldü).

**Çapraz kontrol** (Yahoo saatlik pencere ile günlük kapanış, aynı gün):

| seri | yaş 0 gün: korelasyon / medyan fark | yaş 30 dk gün: korelasyon / medyan fark |
|---|---|---|
| XU100 | 0,994 / 9 bps (n = 438) | 0,944 / 35 bps (n = 268) |
| XU030 | 0,993 / 10 bps | 0,940 / 37 bps |

Kışın Yahoo'da 14:30–15:10 barı eksik. Sorun gerçek ve V0 sürümü bunu çözüyor. ABD ETF'leri (TUR, EEM) kışın 15:00'te henüz açılmamış oluyor; V1'de bunların anlık fiyatı önceki ABD kapanışı.

| test | n | brüt | net10 | t | yarılar t | p | p max-t | BH q |
|---|---|---|---|---|---|---|---|---|
| ES artık V0 → F açılış | 216 | 0,2 | −9,8 | 0,03 | −0,57 / 0,61 | 0,98 | 1,00 | 0,99 |
| ES artık V1 / V2 → F açılış | 220 / 114 | −2,1 / −1,8 | −12,1 / −11,8 | −0,36 / −0,29 | – | 0,73 / 0,77 | 1,00 | 0,99 |
| STOXX artık V0 → F açılış | 333 | 0,1 | −9,9 | 0,03 | −0,22 / 0,22 | 0,98 | 1,00 | 0,99 |
| TUR artık V0 → F açılış (en küçük p) | 293 | −11,8 | −21,8 | −2,55 | −1,62 / −1,99 | 0,014 | 0,19 | 0,99 |

96 testin 4'ünde |t| > 2 çıkıyor; tesadüfen beklenen yaklaşık 5. En güçlü bulgu TUR'da ve işareti beklenenin tersi (ters dönüş). Aile düzeltmesinden geçmiyor. TUR'un 15:00 değeri kışın bir gün öncesine ait olduğu için de yorumu zayıf. Güç: saatlik örneklemde gereken yıllık Sharpe 1,3 ve üzeri. Gözlenen net Sharpe'lar −2,7 ile +0,6 arasında.

## R6 · seans içi saatlik öncülük
Hedef XU030'un [h:30, h+1:30] UTC barı. Sinyal ES ya da STOXX'un [h−1:00, h:00] barı: Yahoo'da yurt dışı barları :00'da, BIST barları :30'da başlıyor, giriş 30 dk gecikmeli. Dilim ortalaması ve σ yalnız geçmiş günlerle düşüldü. Örneklem 2024-07-10 → 2026-11-27, 592 gün.

| test | işlem | brüt | net10 | t | yarılar t | p | p max-t |
|---|---|---|---|---|---|---|---|
| ES ham | 1.775 | −0,4 | −10,4 | −0,32 | −1,47 / 1,35 | 0,80 | 1,00 |
| ES artık | 1.558 | −0,5 | −10,5 | −0,51 | −1,43 / 0,90 | 0,57 | 0,99 |
| STOXX ham | 1.480 | −0,4 | −10,4 | −0,30 | −0,36 / −0,08 | 0,78 | 1,00 |
| STOXX artık | 1.462 | −0,5 | −10,5 | −0,35 | −0,02 / −0,48 | 0,74 | 1,00 |
| ES ham, ABD açılış saatleri | 407 | −2,8 | −12,8 | −1,34 | −1,34 / −0,50 | 0,15 | 0,67 |
| ES artık, ABD açılış saatleri | 424 | −1,4 | −11,4 | −0,69 | – | 0,50 | 0,97 |
| keşif: m5 tam pencere ES ham / artık (2026-09+) | 151 / 80 | −2,6 / 2,6 | −12,6 / −7,4 | −0,52 / 0,52 | – | 0,56 / 0,55 | 0,82 |

Holm sonrası en küçük p 0,92. Saatlik brüt getiriler 10 bps maliyetin çok altında kalıyor.

## Hatalar ve düzeltmeler (bu çalışmada)
1. `panel_saatlik` anlık fiyatları **log fiyat**. İlk R2 koşusunda ln(a/b) kullanılmıştı; X@1500 − X@p1500 olarak düzeltildi. z ölçeksiz olduğu için sonuç değişmedi, çapraz kontrol farkları düzeldi.
2. R6'nın ilk sürümünde hedef bir saat kaymıştı ve artıkta hedef barın kendisi kullanılıyordu (ileriye bakma). Düzeltildi. Düzeltmeden önce ES t +2,2 çıkıyordu, düzeltmeden sonra −0,32.
3. Küçük örneklemde kaydırma boş dağılımı rastgele çekilişle 1/1001'e kadar inen p üretiyordu. Artık bütün kaydırmalar tek tek sayılıyor. R3'te kış p'si 0,001'den 0,077'ye çıktı.

## İleriye dönük toplama
`kod/b3_saatlik/aksam_topla.py` yaşayan F_XU030 sözleşmelerini kendisi buluyor, son N günü İş Yatırım'dan çekip CSV'ye ekliyor (istekler arası en az 1 sn). Her akşam 23:30 TSİ'den sonra çalıştırılırsa bir yılda yaklaşık 250 taze ön vade günü birikir. R3 testinin anlamlı gücü için bu kadar veri gerekiyor.

## Açık kalanlar
- Akşam bid-ask verisi yok; makas Roll tahmini.
- Akşam hacminin bültene girip girmediği doğrulanamadı (A2).
- R3 yalnız 62 gün ve tek sözleşme; yaz/kış ayrımı istatistik gücü taşımıyor.
