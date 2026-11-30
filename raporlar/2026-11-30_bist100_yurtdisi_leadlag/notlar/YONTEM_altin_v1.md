# Yöntem şartnamesi v1 (ek kol): ABD endeksleri ↔ XAUUSD, işlem için

_30.11.2026 · kullanıcının ek isteği · hesaptan önce eleştirmen denetimine gider · yatırım tavsiyesi değildir_

## 0. Soru
ABD hisse endeksleri (S&P 500, Nasdaq 100, Dow, Russell 2000; vadelileri ES, NQ, YM, RTY; VIX) ile ons altın (XAUUSD) arasındaki ilişki nedir? Bu ilişki işlem için kullanılabilir mi?

Alt sorular:
1. Eşzamanlı bağ: korelasyon ve beta, yıllara ve rejime göre (2000–2026; 2008, 2011, 2013, 2020-03, 2022 faiz artışları, 2024–26 ortak yükseliş).
   - Güvenli liman testi: S&P'nin en kötü %5 ve %1 günlerinde altının getirisi (Baur–Lucey tarzı).
2. Öncülük: hangisi önden gidiyor?
   - Frekanslar: 5 dk, 15 dk, 1 saat, günlük. Her iki yön.
   - Özel pencereler:
     - Asya/Londra seansında (ABD nakit kapalı) altın ve ES hareketi → ABD nakit açılışı.
     - ABD nakit kapanışından sonra → altın gece.
     - Büyük hisse düşüşü (|z| > 2) → altın sonraki 1 saat, 1 gün ve 3 gün (güvenli liman mı, teminat satışı mı: 2020-03 tipi).
3. Kontrol: ilişki dolar (DXY), ABD 10 yıl faizi (^TNX; mümkünse reel faiz vekili TIP) ve VIX kontrol edilince kalıyor mu?
4. İşlem kuralları (önceden kayıtlı aile):
   - (a) İşaret ya da eşik kuralı: X'in son penceredeki getirisi → Y'nin sonraki penceresi (1 sa, 4 sa, 1 gün). |z| > 0,5 ve > 1. Her iki yön (hisse → altın, altın → hisse).
   - (b) Büyük hisse düşüşü sonrası altın (ve tersi).
   - (c) S&P/altın oranı: 20 ve 60 günlük z ile ortalamaya dönüş ya da momentum (haftalık tutma).
   - (d) Korelasyon rejimi filtresi: son 60 günlük korelasyon işaretine göre (a)'nın koşullu sürümü.
   - (e) Riskten korunma: bir altın pozisyonunun ES ile hedge oranı ve risk azaltımı (bilgi amaçlı, alfa değil).
   - Kıyaslar: her zaman uzun altın, rastgele/dairesel kaydırılmış sinyal.
5. Uygulama araçları: XAUUSD spot/CFD, COMEX GC/MGC vadelisi, VİOP ons altın vadelisi (akşam seansı var).
   - Maliyet senaryoları (gidiş-dönüş): 2, 5, 10 bps.

## 1. Zaman tuzakları (ZORUNLU kontrol)
- **Yahoo GC=F günlük kapanışı** COMEX uzlaşması (13:30 ET) mı, 17:00 ET son işlem mi? ES=F/NQ=F günlük kapanışı ne? ^GSPC 16:00 ET'de kapanır.
  - Saatlik veriyle hangi anlık görüntüye denk geldiğini doğrula.
  - Kapanış saatleri farklıysa günlük öncülük sahte çıkar. Günlük analiz ortak bir UTC anlık görüntüsüyle (ör. 20:00 ya da 21:00 UTC) saatlik veriden yapılır. Uzun günlük örneklemde ancak kapanış saatleri eşlenmiş serilerle yapılır: GLD (16:00 ET) ↔ ^GSPC (16:00 ET).
- **Vadeli roll sıçramaları:** GC=F yaklaşık iki ayda bir, ES/NQ üç ayda bir. Yahoo sürekli serisi düzeltilmemiş olabilir; roll günleri bayraklanır ve çıkarılır ya da düzeltilir.
- **Saatlik bar damgası** bar başlangıcıdır. T anında bilinen fiyat = bitiş zamanı ≤ T olan son barın kapanışı.
- **CME günlük ara (21:00/22:00 UTC) ve hafta sonu boşlukları:** getiriler bu boşluklar üzerinden hesaplanmaz ya da ayrı işaretlenir.
- **DXY (DX-Y.NYB) ve ^TNX** saatlik verisinin kapsama saatleri kontrol edilir.

## 2. Veri
- **Günlük (2000+):** GC=F, GLD, IAU, SI=F, ^GSPC, ^NDX, ^DJI, ^RUT, ES=F, NQ=F, YM=F, RTY=F, ^VIX, DX-Y.NYB, ^TNX, TIP, TLT. Varsa spot XAUUSD sembolü (XAUUSD=X ya da XAU=X denenir; yoksa GC=F + GLD).
- **Saatlik (730 gün):** GC=F, SI=F, ES=F, NQ=F, YM=F, RTY=F, ^GSPC, ^NDX, ^VIX, DX-Y.NYB, ^TNX, GLD.
- **5 ve 15 dk (60 gün):** GC=F, ES=F, NQ=F, DX-Y.NYB.
- **VİOP F_XAUUSD uzlaşması:** bültenden, isteğe bağlı.

## 3. İstatistik ve karar kuralı
- Newey–West HAC t, BH-FDR (aile bazında), dairesel kaydırma null'u, deflated Sharpe.
- **Örneklemler:**
  - Günlük: IS 2005–2016, OOS 2017–2026.
  - Saatlik: ilk yarı IS, ikinci yarı OOS.
  - 5 dk: yalnız mikro gecikme kontrolü; strateji kararı için kullanılmaz.
- **"Kullanılabilir" etiketi:** orta maliyetle (5 bps) net ortalama > 0, tam dönem HAC t ≥ 2, OOS'ta aynı işaret ve t ≥ 1,5, yılların ≥ %65'i pozitif, FDR'den geçer, bağımsız yeniden üretim ve çürütme turundan sağ çıkar.
- **"Bilgi amaçlı":** risk ya da hedge için yararlı, alfa değil.
- **"Kullanılamaz":** diğerleri, gerekçesiyle.
