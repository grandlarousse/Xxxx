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
