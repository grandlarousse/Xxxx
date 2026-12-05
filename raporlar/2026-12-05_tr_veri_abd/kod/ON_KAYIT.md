# Ön kayıt: Türkiye → ABD testleri (2026-12-05)

Hesaptan önce yazıldı. Eşikler, dönemler, maliyetler ve başarı ölçütleri sonradan değiştirilmez. Değişiklik gerekirse ayrı "sapma" notu olarak yazılır ve sonuç "ön kayıt dışı" etiketi alır.

## Veri

- Konum: `/tmp/claude-0/s/050335524268/scratchpad/data/{daily,h1,m5,m5pp,h1pp}/<SYM>.parquet`, meta: `data/meta/<SYM>.json`.
- Sütunlar: `o,h,l,c,adj,v`; index = bar BAŞLANGICI (UTC); `ldate` = borsa yerel tarihi. Saatlik bar kapanış anı = başlangıç + 60 dk (son bar kısa olabilir; ör. BIST 15:00 UTC barı kapanış seansıdır).
- Semboller: TUR, TKC, XU100.IS, XU030.IS, TCELL.IS, TRY=X (USD/TRY), SPY, EEM; günlükte ayrıca HEPS, MRT.
- Yeni veri gerekiyorsa `kod/ydl.py` ile indir (kullanıcı Yahoo erişimine izin verdi). Başka kaynak gerekmez.
- Zaman: Türkiye kalıcı UTC+3. BIST sürekli işlem 07:00–15:00 UTC, kapanış seansı ~15:10 UTC. ABD açılışı kışın (EST) 14:30 UTC, yazın (EDT) 13:30 UTC; kapanış 21:00/20:00 UTC.
- BIST yarım günleri (son bar 15:00 UTC'den önce biten günler), iki piyasadan birinin kapalı olduğu günler ve temettü/bölünme günlerinin ±1 günü dışarıda. Getiriler log getiri. Regresyonlarda %1/%99 winsorize ve ham sonuç birlikte raporlanır.
- BIST_USD(t) = XU100(t) / USDTRY(t), USDTRY aynı ana en yakın ÖNCEKİ saatlik/5 dk TRY=X değeri. Birincil endeks XU100, sağlamlık XU030.

## Bakış önyargısı kuralı

Sinyal yalnızca kapanış anı ≤ sinyal anı olan barları kullanır. Giriş fiyatı sinyal anındaki fiyattır (sinyal barının kapanışı); giriş için sinyal anından önceki bir fiyat kullanılmaz.

## Testler (birincil aile, Holm düzeltmesi bu 7 test üzerinde)

| Kod | Soru | Veri | Sinyal (sinyal anı) | Sonuç değişkeni | Beklenen işaret |
|---|---|---|---|---|---|
| P1a | TUR, BIST'in gün içi hareketini geç mi yansıtıyor? | saatlik 2024–2026 | M = r(BIST_USD: BIST kapanışı t−1 → BIST kapanışı t) − r(TUR: 15:30 UTC t−1 → 15:30 UTC t). Sinyal anı 15:30 UTC (her iki mevsimde TUR saatlik bar sınırı). | r(TUR: 15:30 UTC → ABD kapanışı t) | + |
| P1b | Aynı, ertesi gün | saatlik | aynı M | r(TUR: 15:30 UTC t → ABD kapanışı t+1) | + |
| P3 | TUR, BIST kapanışından sonraki (ABD öğleden sonrası) hareketine aşırı tepki verip ertesi gün düzeliyor mu? (Levy–Lieberman türü) | günlük 2008–2026 | x = r(TUR kapanış t−1→t) − r(BIST_USD kapanış t−1→t). Kontrol: r(SPY t). | r(TUR kapanış t → t+1) | − |
| P4a | TKC (ADR) Turkcell paritesinden saptığında ADR mi düzeltiyor? | saatlik | d = ln(TKC × USDTRY / (2,5 × TCELL)) − son 20 günün ortalaması. TCELL = BIST kapanış fiyatı t, TKC ve USDTRY = 15:30 UTC. ADR oranı 2,5 (araştırma ajanı doğruluyor; meta splits ile kontrol et). | r(TKC: 15:30 UTC → ABD kapanışı t) | − |
| P4b | Aynı, ertesi gün | saatlik | aynı d | r(TKC: 15:30 UTC t → ABD kapanışı t+1) | − |
| P5a | TCMB PPK günü: BIST'in tepkisi TUR'da ABD açılışından sonra sürüyor mu? | saatlik 2024–2026 + günlük betimleyici | E = r(BIST_USD: BIST kapanışı t−1 → ABD açılışından önceki son BIST bar kapanışı) − r(TUR: 15:30 UTC t−1 → aynı an; TUR işlem görmüyorsa önceki kapanış) | r(TUR: ABD açılışından sonraki ilk saat bar kapanışı → ABD kapanışı) | + |
| P5b | TÜİK TÜFE günü, aynı tasarım | aynı | aynı | aynı | + |

Ek (aileye girmez): P1 ve P4'ün 5 dakikalık veride (son 60 gün) tam senkron sürümü (BIST kapanışı 15:10 UTC, giriş 15:15 UTC) — yalnız betimleyici. Plasebo: P1 sinyalinin SPY ve EEM'in aynı penceredeki getirisini tahmini (Türkiye'ye özgü değilse burada da çıkar). P3'ün EEM'li sürümü.

Olay tarihleri: PPK karar günleri TCMB basın duyurularından (en az 2024–2026; mümkünse 2010'dan). TÜFE: TÜİK ayın 3'ünde 10:00 TSİ yayımlar; 3'ü BIST'in kapalı olduğu güne denk gelirse ilk işlem günü olay günüdür. Kaynağı ve kuralı sonuç dosyasına yaz.

## Dönemler

- Saatlik testler: ilk %50 işlem günü örneklem içi (IS), son %50 örneklem dışı (OOS).
- Günlük P3: IS 2008-04-01–2017-12-31, OOS 2018-01-01–2026-12-04.
- Eşikler yalnız IS'ten: sinyalin IS %20 ve %80 yüzdelikleri. OOS'ta değişmez.

## İşlem kuralı ve maliyet

- Uzun/kısa: sinyal üst %20 dilimdeyse beklenen işaret yönünde işlem, alt %20 dilimdeyse ters yönde; aradaysa işlem yok. Uzun-yalnız sürüm ayrıca raporlanır (Türk aracı kurumlarda açığa satış kısıtlı olabilir).
- Gidiş-dönüş maliyet senaryoları: TUR 10 / 25 / 50 bps; TKC 25 / 50 / 80 bps. "Gerçekçi" seviye: TUR 25, TKC 50 bps (araştırma ajanının bulduğu komisyon ve spread'e göre ana ajan değiştirebilir; değişirse not edilir).
- Ölçüler: işlem başına ortalama net getiri (bps), isabet oranı, işlem sayısı, yıllık Sharpe, blok bootstrap %95 güven aralığı (blok 5 gün), regresyon katsayısı ve Newey–West t (gecikme 5).

## Başarı ölçütü (hepsi gerekli)

1. Tam örneklem regresyonunda Holm düzeltmeli p < 0,05 ve beklenen işaret.
2. OOS'ta aynı işaret ve katsayının IS değerinin en az yarısı.
3. Gerçekçi maliyette OOS işlem başına net ortalama > 0 ve bootstrap alt sınırı > −(maliyetin yarısı).
4. Plasebo (SPY/EEM) aynı büyüklükte etki göstermiyor.

Geçemeyen test raporda "kullanılamaz" diye yazılır. Geçen test ikinci, bağımsız yeniden üretimden sonra "aday" olur.

## Betimleyici istatistikler (karar tablosu için)

- Son 12 ayda medyan günlük dolar hacmi: TUR, TKC, HEPS, MRT.
- Corwin–Schultz (yüksek-düşük) spread tahmini, son 12 ay: TUR, TKC.
- TUR–BIST_USD eşzamanlı korelasyon (5 dk, son 60 gün) ve TUR'un BIST kapanışından sonraki saatlerde ne kadar oynadığı (BIST kapanışı → ABD kapanışı getirisinin standart sapması / günlük toplam).

---

# Ek ön kayıt (2026-12-05, kullanıcı "ABD'deki Türk şirketlerine de bak" dedikten sonra; yeni testlerin hiçbiri hesaplanmadan yazıldı)

## Yeni veri

- Saatlik ve 5 dk: HEPS, MRT, BBVA, XBANK.IS, GARAN.IS; saatlik AKBTY. Günlük: OTC ADR'ler (AKBTY, TKGBY, KHOLY, TKHVY, TRKNY, AEBZY) ve yerel karşılıkları (AKBNK.IS, GARAN.IS, KCHOL.IS, THYAO.IS, TTKOM.IS, AEFES.IS), KSPI, BBVA. ARCAY Arçelik DEĞİL (Arcadis); kullanma. KSPI saatlik indirilemedi (HTTP 422).

## Yeni birincil testler

| Kod | Soru | Veri | Sinyal (15:30 UTC) | Sonuç | Beklenen işaret |
|---|---|---|---|---|---|
| P6a | HEPS, BIST ve TL'nin gün içi hareketini ABD seansında geç mi yansıtıyor? | saatlik | S = β·r(BIST_USD: BIST kapanışı t−1 → t) − r(HEPS: 15:30 UTC t−1 → 15:30 UTC t). β: IS döneminde aynı pencerelerin OLS eğimi (OOS'ta sabit). | r(HEPS: 15:30 UTC → ABD kapanışı t) | + |
| P6b | Aynı, ertesi gün | saatlik | aynı S | r(HEPS: 15:30 UTC t → ABD kapanışı t+1) | + |
| P7a | MRT, aynı tasarım | saatlik | aynı yapı | r(MRT: 15:30 UTC → ABD kapanışı t) | + |
| P7b | MRT, ertesi gün | saatlik | aynı | r(MRT: 15:30 UTC t → ABD kapanışı t+1) | + |
| P9 | BBVA ADR, BIST bankalarının gün içi hareketini geç mi yansıtıyor? | saatlik | S = β·r(XBANK_USD: BIST kapanışı t−1 → t) − r(BBVA: 15:30 UTC t−1 → 15:30 UTC t), β IS'ten | r(BBVA: 15:30 UTC → ABD kapanışı t) | + |

- Holm düzeltmesi artık 12 birincil testin (P1a, P1b, P3, P4a, P4b, P5a, P5b, P6a, P6b, P7a, P7b, P9) tamamı üzerinde uygulanır. İlk 7 testin kendi içindeki Holm sonucu ayrıca raporlanır.
- Dönem, eşik, işlem kuralı ve başarı ölçütleri ilk ön kayıttakiyle aynı. Gerçekçi gidiş-dönüş maliyet: HEPS 80 bps (senaryolar 50/80/150), MRT 150 bps (100/150/300), BBVA 10 bps (5/10/25). Plasebo: aynı sinyalin SPY getirisini tahmini.
- Kapasite: her test için "gerçekçi işlem büyüklüğü" = medyan günlük dolar hacminin %1'i; raporda yazılır.

## Betimleyici (aileye girmez)

- OTC ADR'ler: medyan günlük dolar hacmi, hacmi 0 olan gün oranı, ADR paritesine göre sapmanın dağılımı (araştırma ajanının doğruladığı oranlarla). Medyan dolar hacmi 50 bin $'ın altındaysa "işlem yapılamaz" etiketi; sapma tablosu yine verilir.
- HEPS ve MRT'nin günlük verisinde (2021/2023'ten) P3 türü ertesi gün tersine dönme testi.
- KSPI ile HEPS günlük getiri korelasyonu.

## Sapma (düzeltme)

- P5b TÜFE günleri: ilk ön kayıttaki "ayın 3'ü" kuralı olgusal olarak yanlış (TÜİK 2026'da 4 Mayıs, 5 Haziran gibi günlerde yayımladı). Asıl tanım "TÜİK'in TÜFE'yi yayımladığı gün"dür; gerçek yayın tarihleri kullanılır ve sonuç iki tanımla da raporlanır. PPK günleri de resmi TCMB takviminden doğrulanır.

---

# Ek ön kayıt 2: ABD seans öncesi (premarket) testleri (2026-12-05; ilk 7 testin sonucu görüldükten sonra, bu iki test hesaplanmadan yazıldı)

Gerekçe: BIST 07:00–15:10 UTC açıkken TUR ve TKC ABD'de yalnız premarket'te (09:00 UTC'den itibaren) ince işlem görür. Midas premarket'e limit emirle erişim veriyor (11:00 TSİ = 08:00 UTC'den). Türkiye→ABD yönünde en doğrudan pencere budur.

| Kod | Soru | Veri | Sinyal (13:00 UTC; kışın açılıştan 90 dk, yazın 30 dk önce) | Sonuç | Beklenen işaret |
|---|---|---|---|---|---|
| P10a | TUR premarket fiyatı, BIST'in sabahki hareketinin gerisinde mi? | h1pp TUR, saatlik BIST/TRY | M = r(BIST_USD: BIST kapanışı t−1 → 13:00 UTC t) − r(TUR: 15:30 UTC t−1 → 12:00–13:00 UTC premarket barının kapanışı t) | r(TUR: premarket bar kapanışı → normal seans ilk saat bar kapanışı) | + |
| P10b | Aynı, daha uzun | aynı | aynı | r(TUR: premarket bar kapanışı → 15:30 UTC t) | + |
| P11 | TKC premarket fiyatı Turkcell paritesinden sapınca düzeliyor mu? | h1pp TKC, saatlik TCELL/TRY | d = ln(TKC_pre × USDTRY / (2,5 × TCELL)) − önceki 20 günün d ortalaması; TCELL ve USDTRY 13:00 UTC'ye kadar kapanan son bar | r(TKC: premarket bar kapanışı → 15:30 UTC t) | − |

- Sapma (hesaptan önce): Yahoo uzatılmış seans hacmini 0 veriyor (h1pp'de 08:00–13:00 UTC barlarının tamamında v=0), bu yüzden "hacim > 0" kuralı uygulanamaz. Yerine: 12:00–13:00 UTC premarket barı VAR olan günler (Yahoo bu barı işlem olduğunda oluşturur; TUR 364/730, TKC 671/730 gün). Sağlamlık: yalnız barın içinde fiyatın oynadığı günler (h>l ya da o≠c). Giriş fiyatı o barın kapanışı. Bar yoksa gün dışarıda; kaç gün düştüğü raporlanır.
- Gerçekçi gidiş-dönüş maliyet: TUR ve TKC premarket için 50 bps (senaryolar 25/50/100). Premarket spread'i normal seanstan geniştir.
- Holm ailesi 15 teste çıkar: P1a, P1b, P3, P4a, P4b, P5a, P5b, P6a, P6b, P7a, P7b, P9, P10a, P10b, P11. Önceki aileler (7 ve 12 test) ayrıca raporlanır.
- Dönem, eşik, işlem kuralı, başarı ölçütleri ilk ön kayıttakiyle aynı.
