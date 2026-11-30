# Yöntem şartnamesi v2 (DONDURULDU): ABD endeksleri ↔ XAUUSD

_30.11.2026 · v1 + C2 denetimi (notlar/C2_altin_yontem_denetimi.md) · bu kural listesi hesaptan önce donduruldu, sonradan kural eklenmez · yatırım tavsiyesi değildir_

## 0. Veri düzeltmeleri (hesaptan önce, ZORUNLU)
1. **Roll bayrağı yeniden kurulur.** Üç kaynağın birleşimi:
   - (i) takvim penceresi,
   - (ii) 18:00 ET seans açılışı dahil boşluk tespiti,
   - (iii) bar içi getirinin GLD ve ES↔^GSPC referansına göre 5×MAD sapması.
   - 2026 roll'ları (ES/NQ 16.03, 15.06, 14.09; GC 28.01, 27.03, 27.05, 29.07) yakalanmalı. snaproll yeniden üretilir.
2. **CME günlük arası (17–18 ET) maske değildir.** Yalnız roll bayrağıyla birlikte geçersizdir. Hafta sonu maskesi kalır. 1 günlük ufuk düzeltilmiş 16:00 ET anlık görüntüsünden hesaplanır.
3. **Gün içi testlerde ^GSPC/^NDX kullanılmaz.** Bu barlar :30'da başlar, saat başında bayattır. Yerine ES/NQ kullanılır. ^GSPC yalnız günlük 16:00 ET'de.
4. **Sıçrama maskesi ex-ante olmalı.** rolling(...).bfill() gibi geleceği kullanan işlem yok. Sonuçlar sıçrama barları dahil ve hariç ikişer kez raporlanır. Nisan 2025 kuyruk günleri gerçek kabul edilir.
5. **Yarım günler ve tatil dönüşleri** tüm kurallardan çıkarılır ve ayrı sayılır.
6. **Günlük analiz 2005-01'den başlar.** GLD ve ^GSPC 16:00 ET'de eşzamanlıdır. GC_settle1330 günlük öncülük testinde kullanılmaz.
7. **Kontrol değişkenleri:**
   - FRED DFII10 (10 yıllık reel faiz) ve T10YIE (başabaş enflasyon).
   - DX-Y.NYB: uzun dönemde 15:00 ET günlük, 2024+ snap1600_DXY.

## 1. Betimsel analiz (test ailesine girmez, karar ölçütü değil)
- **Eşzamanlı bağ:**
  - Korelasyon ve beta: yıllara göre, kayan 60 ve 250 gün.
  - Rejimler: 2008, 2011, 2013, 2020-03, 2022, 2024–26, 2026-03.
  - DXY ve reel faiz kontrollü kısmi korelasyon.
- **Güvenli liman (Baur–Lucey):** S&P'nin en kötü %5 ve %1 günlerinde GLD'nin aynı gün ve sonraki 1, 5, 15 günlük getirisi. Bootstrap epizot bazında; 3 gün içindeki olaylar tek olay sayılır.
- **Öncülük fonksiyonu (çapraz korelasyon):**
  - Günlük: −5…+5 gün.
  - Saatlik (ES ↔ GC): −6…+6 saat.
  - 5 dk (60 gün): −12…+12.
  - Granger testi (HAC).

## 2. Birincil test ailesi: 40 kural (BH q = 0,10, IS p-değerleriyle)
Genel tanımlar:
- z = sinyal / t−1'e kadarki EWMA oynaklık. Saatlik kurallarda oynaklık saat dilimine göre ayrıdır.
- İşlem yönü sign(z), eşik |z| > c. Al ve sat ikisi de var. Uzun ve kısa taraf ayrı raporlanır.
- Hedef getiriden, IS'te tahmin edilen saat dilimi ortalaması düşülür (yalnız saatlik kurallarda).

**Günlük (GLD ↔ ^GSPC/SPY, 16:00 ET; uygulama gecikmesi zorunlu: sinyal t kapanışında, giriş t+1 açılışında):**
- D1. S&P_t → GLD açılış(t+1) → kapanış(t+1); c ∈ {0,5; 1}: 2 kural.
- D2. GLD_t → SPY açılış(t+1) → kapanış(t+1); c ∈ {0,5; 1}: 2 kural.
- D3. D1'in 3 günlük sürümü: açılış(t+1) → kapanış(t+3), örtüşmeyen; c ∈ {0,5; 1}: 2 kural.
- D4. D2'nin 3 günlük sürümü: 2 kural.
- D5. S&P_t z < −2 → GLD (t+1 açılış → t+1, t+3, t+5 kapanış), alım: 3 kural.
- D6. S&P_t z > +2 → GLD aynı ufuklar, satım: 3 kural.
- D7. GLD_t z < −2 / > +2 → SPY t+1 ve t+3, ters ya da aynı yön önceden yazılmaz. İşaret = sinyal yönü: 4 kural.
- D8. S&P/GLD log oran z (20 ve 60 gün):
  - Ortalamaya dönüş ve momentum.
  - Cuma yeniden dengeleme, haftalık tutma.
  - Oynaklık eşitlemeli iki bacak; oran IS'te sabitlenir.
  - 4 kural.
- D9. Rejim filtresi: 60 günlük korelasyon (t−1'e kadar) işaretiyle D1 ve D2 (c = 1).
  - Negatif korelasyonda sinyal ters çevrilir.
  - |ρ| < 0,1 ise işlem yok.
  - 2 kural.
- Günlük toplam: 24.

**Saatlik (ES ↔ GC, 2024-07 → 2026-11; en çok 'aday (rejim koşullu)' etiketi alabilir):**
- H1. ES son 1 saat → GC sonraki 1 saat; GC son 1 saat → ES sonraki 1 saat; c ∈ {0,5; 1}: 4 kural.
- H2. Aynısı 4 saatlik pencere ve ufuk, örtüşmeyen ızgara (00, 04, 08, … UTC): 4 kural.
- H3. Asya/Londra penceresi (CME açılışı 18:00 ET → 09:30 ET):
  - ES → ES 09:30–10:30 ET.
  - GC → ES 09:30–10:30.
  - ES → GC 09:30–10:30.
  - c = 1: 3 kural.
- H4. ABD nakit seansı (09:30–16:00 ET):
  - ES → GC 16:00 ET → ertesi 09:30 ET.
  - GC → ES aynı pencere.
  - c = 1: 2 kural.
- H5. ES saatlik z < −2 → GC sonraki 1 sa, 4 sa ve ertesi 16:00 ET: 3 kural.
- Saatlik toplam: 16.

**Uygulama ve maliyet (kural × enstrüman tablosu; doğrulanmadı):**
- GC/MGC vadeli: 1–2 bps gidiş-dönüş.
- CFD: 2 bps + günlük swap 1,5–2 bps.
- GLD/SPY ETF: 2 bps.
- VİOP ons altın: 15 bps; seansı ABD kapanışını ve Asya gecesini kapsamaz, bu nedenle H3/H4 uygulanamaz.
- Stres senaryosu: maliyet ×2.
- Maliyet her pozisyon değişiminde ve iki bacaklı kurallarda iki bacağa kesilir.

## 3. İkincil (yalnız doğrulama) aile
Seçim için kullanılmaz:
- NQ, YM, RTY ve ^NDX, ^DJI, ^RUT ile tekrar.
- VIX t−1 seviyesi ya da VIX > 30 stres bölmesi.
- DXY'ye ortogonalleştirilmiş altın.
- Olay günleri hariç sürüm: CPI/NFP 08:00–11:00 ET, FOMC 14:00–16:00 ET.
- Ay ve çeyrek sonu.
- 5 dk gecikmeli giriş duyarlılığı (m5).

## 4. Kıyaslar ve null
- **Kıyaslar:**
  - Her zaman uzun.
  - Aynı uzun oranlı rastgele sinyal.
  - 'Yalnız saat dilimi' kuralı.
  - Strateji getirisinin altın (ya da S&P) getirisine regresyonunun alfası: trend kontrolü.
- **Null dağılımı:**
  - Tam işlem günü katlarıyla dairesel kaydırma (≥ 5 gün, ±5 gün dışlanır).
  - Ayrıca iki seriyi birlikte örnekleyen durağan blok bootstrap (blok ≈ 1 hafta).
- **HAC:** Newey–West gecikmesi ≥ ufuk.
- **Deflated Sharpe:** N ≈ 250.
- **BY duyarlılığı** raporlanır.

## 5. Karar kuralı
**"Kullanılabilir":**
- IS t ≥ 2 ve birincil ailede BH q ≤ 0,10 (IS p-değerleriyle).
- OOS'ta yeniden optimizasyon yok; aynı işaret ve tek yönlü t ≥ 1,65. Günlükte 2017–21 ve 2022–26 alt OOS'larının ikisinde de aynı işaret.
- Alfa t ≥ 2: trend kontrolü.
- IS'te ve OOS'ta en az 30 işlem.
- Enstrüman maliyetinden sonra net > 0.
- Bağımsız yeniden üretim ve çürütmeden sağ çıkar.

**Diğer etiketler:**
- Yalnız saatlik kurallar: en çok "aday (rejim koşullu)".
- "Güç yetersiz" ile "etki yok" ayrımı yapılır: saptanabilir en küçük etki önceden hesaplanır.
- "Bilgi amaçlı": hedge oranı, risk ayarı.

**Örneklemler:**
- Günlük: IS 2005–2016, OOS 2017–2021 ve 2022–2026-11.
- Saatlik: IS 2024-07 → 2025-08, OOS 2025-09 → 2026-11.
- Saatlik kurallarda 'yılların %65'i' yerine 'çeyreklerin %65'i' ölçütü kullanılır.
