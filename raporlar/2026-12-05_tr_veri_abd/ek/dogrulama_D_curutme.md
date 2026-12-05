araç: 17/40

# Doğrulama D: P10a/P10b/P11 premarket sonucu fırsat mı, ölçüm yanılsaması mı?

Kod: `kod/dogrulama/curutme.py` (tek komut `python3 -I kod/dogrulama/curutme.py`, ~4 sn). Çıktı: `kod/dogrulama/curutme_sonuclar.csv`. Panel backtest2.py ile aynı kuruldu; orijinal sayılar birebir yeniden üretildi (P10a 0,895 / t 16,8; P11 −0,614 / t −13,4; OOS brüt 97,6 ve 97,8 bps).

## Hüküm
- **P10a / P10b (TUR): kullanılamaz (yanılsama).** TUR premarket fiyatı ~%1,5–1,7 genişlikte bir alış-satış aralığında sıçrıyor; etki bu sıçramanın kendisi. Sinyalden sonraki ilk gerçek işlemde giriş yapınca brüt kazanç yarıya iniyor ve maliyetin altında kalıyor.
- **P11 (TKC): canlı kotasyonla doğrulanmadan kullanılamaz (olası fırsat).** Piyasa emriyle (sonraki işlemde) giriş yapınca etki büyük ölçüde kayboluyor. Sinyal fiyatına bekleyen limit alış emri, ancak fiyat limitin altına inerse dolmuş sayılırsa, OOS dönemde günlerin %45'inde doluyor ve brüt +72 bps bırakıyor. Bu sonuç Yahoo'nun saatlik yüksek/düşük fiyatına dayanıyor, kotasyon verisi yok.
- Üçü de Holm ailesinde "aday" sayılmamalı. P11 için aşağıdaki 20 günlük, para riske etmeyen protokol geçilmeden işlem yapılmaz.

## Kanıt
**1. Bayatlık mı, sıçrama mı? (m5pp, son ~60 gün, n küçük).** TUR'un 12:00–13:00 barında son işlem medyan 12:42'de. Son işlemden sonra BIST'te olan hareket M'nin varyansının yalnız %11'ini oluşturuyor (TKC'de %33). Etkinin çoğu son işlem anında zaten var olan sapmadan geliyor (y ~ x − post: 0,78, t 3,3). Yani asıl kaynak saat içi bayatlık değil, fiyatın kendi gürültüsü. Tam örnekte de y ~ (12:00'ye kadarki sapma) 0,87 ve (12–13 BIST) 0,92 çıkıyor; ikisi eşit ağırlıkta. Yahoo'nun 5 dk ve saatlik premarket kapanışları ancak %62–67 oranında birbirini tutuyor; ölçümün kendisi de güvenilmez.

**2. Gecikmeli giriş (aynı sinyal, giriş 13:00'ten sonraki ilk gerçek işlemde).**

| | Katsayı (t) | OOS brüt U-K bps | Aynı günler, orijinal |
|---|---|---|---|
| P10a | 0,45 (3,7) | 40 | 84 |
| P10a, 13:00 bar kapanışı | 0,27 (2,8) | 23 | 84 |
| P10a, m5pp ilk işlem (n=12) | −0,25 (−4,2) | −16 | 148 |
| P11 (o13 ≠ 12:00 kapanışı) | −0,13 (−1,5) | 22 | 67 |
| P11, 13:00 bar kapanışı | −0,23 (−3,8) | 19 | 97 |

TKC'de 13:00 barının açılışı günlerin %78'inde 12:00 kapanışına eşit (TUR %19). Bu Yahoo dolgusu ya da 1 sentlik adım (~20 bps). Ham açılışla P11 −0,51'de kalıyordu; bu sonuç yanıltıcı.

**Limit emir (13:00'te sinyal fiyatından, açılışa kadar; fiyat limiti aşarsa dolmuş sayılır):** TUR'da OOS dolum %33, dolan işlemlerde brüt 45 bps, dolmayanlarda 120 bps (ters seçilim). TKC'de OOS dolum %45, brüt 72 bps; yalnız alışta 76,5 bps.

**3. Simetri ve tek fiyatlı barlar.** TUR'da kazanç satış tarafında daha büyük (OOS 128'e karşı alış 76 bps). Midas'ta açığa satış doğrulanmadı. Yalnız alışta net @50 bps: 26,5. Barların %50'si tek fiyatlı; bu barlar da hareketli barlar kadar kazandırıyor (110'a karşı 102). TKC'de tek fiyatlı barlar daha çok kazandırıyor (138'e karşı 100). En iyi 5 işlem toplamın %27–29'u; etki birkaç uç değere dayanmıyor.

**4. Ekonomik mantık.** iNAV (gün içi gösterge değeri) yöntem belgelerinde normal seansta yayımlanıyor (ör. VIIV: 9:30–16:00 ET). Piyasa yapıcı (lead market maker) yükümlülükleri ise çekirdek seansa ve açılış/kapanış müzayedelerine bağlı. Uzatılmış seansta kotasyon vermek gönüllü (NYSE American). TUR'un premarket'te BIST'e göre sıkı kotasyonla izlendiğine dair kanıt bulunmadı. TCELL BIST'te açık ve TKC 5 USD'de 1 sentlik adımla işlem görüyor; bu yüzden fiyatı adım adım gecikerek izliyor.

**5. Başabaş spread (alış-satış aralığı).** OOS brüt, normal seans çıkış maliyetinden (TUR 12,5, TKC 16 bps) arındırıldı. Başabaş spread, işlem fiyatı aralığın ortasındaysa (k=0,5) TUR'da 170, TKC'de 164 bps. Fiyat karşı kotasyondaysa (k=1) TUR'da 85, TKC'de 82 bps. TUR'un tahmini premarket spread'i ise başabaşın üstünde ya da sınırında: Roll tahmini 174 bps, regresyondan çıkan gürültü-eşdeğer spread 155 bps, hareketli 12:00 barlarında yüksek-düşük farkı 63 bps. TKC'nin Roll tahmini 35 bps; bu düzeyde marj kalıyor.

## Canlı doğrulama protokolü (P11/TKC, 20 işlem günü, emir verilmez)
1. **15:55–16:00 TSİ (13:00 UTC; yazın aynı UTC saati):** Midas'ta not al: TKC premarket alış (bid), satış (ask), son işlem fiyatı ve kotasyon miktarları; TCELL son fiyatı; USDTRY. İsteğe bağlı: TUR'un bid/ask'ı.
2. **Adil değer ve sapma:** d = ln(TKC_orta × USDTRY / (2,5 × TCELL)). Orta = (bid+ask)/2. Aynı hesabı son işlem fiyatıyla da yap (d_son). Sinyal: s = d − önceki 20 günün d ortalaması. Ortalama oluşana kadar 1,0 kullan (çeyreklik medyan parite 0,98–1,01).
3. **Kağıt üstünde emir:** s ≤ −%1 ise bid fiyatına ve en çok o anki son işlem fiyatına limit alış yaz. s ≥ +%1 ise satış yazılmaz (açığa satış yok).
4. **Dolum kuralı:** Normal seans açılışına kadar (kışın 17:30, yazın 16:30 TSİ) TKC limitin altında işlem görürse emir dolmuş sayılır. Midas işlem geçmişinden saatini not et.
5. **Çıkış:** 18:30 TSİ'de (15:30 UTC) bid fiyatından kağıt üstünde satış. Net = ln(çıkış bid / limit) − 2 × 1,5 USD / pozisyon.
6. **Başarı ölçütü (hepsi gerekli):** (a) Saat 16:00'da TKC premarket kotasyon spread'inin medyanı ≤ 40 bps. (b) Sapmanın büyük kısmı orta fiyatta da görülmeli: |s_orta| ≥ %1 olan gün sayısı, |s_son| ≥ %1 olan gün sayısının en az yarısı. Aksi hâlde sapma sıçramadan geliyordur. (c) Sinyal günlerinin ≥ %35'inde dolum. (d) Dolan işlemlerde ortalama kağıt üstü net ≥ +30 bps ve en az 6 dolan işlem. Biri tutmazsa P11 kullanılamaz.

## Sayı defteri
| sayı | dosya/CSV | değer |
|---|---|---|
| P10a yeniden üretim katsayı / t | curutme_sonuclar.csv | 0,895 / 16,8 (n 289) |
| P11 yeniden üretim katsayı / t | aynı | −0,614 / −13,4 (n 580) |
| P10a gecikmeli (o13≠c12) katsayı / OOS brüt | aynı | 0,450 / 40,3 bps (orijinal 84,0) |
| P10a 13:00 bar kapanışı OOS brüt | aynı | 23,1 bps |
| P10a m5pp ilk işlem katsayı (n 12) | aynı | −0,250 (orijinal 0,749) |
| P11 gecikmeli (o13≠c12) katsayı / OOS brüt | aynı | −0,127 (t −1,5) / 21,6 bps |
| P11 13:00 bar kapanışı OOS brüt | aynı | 19,2 bps |
| TKC o13 = 12:00 kapanışı oranı | betik çıktısı (curutme.py dışı tanı) | 0,78 (TUR 0,19) |
| P10a sıkı dolum OOS oran / brüt | curutme_sonuclar.csv | 0,33 / 45,3 bps |
| P11 sıkı dolum OOS oran / brüt / alış | aynı | 0,45 / 72,1 / 76,5 bps |
| TUR Roll premarket spread (5 dk) | aynı | 174 bps (n 133) |
| TKC Roll premarket spread (5 dk) | aynı | 35 bps (n 572) |
| P10a gürültü-eşdeğer spread | aynı | 155 bps |
| P10a başabaş spread k=0,5 / k=1 | aynı | 170 / 85 bps |
| P11 başabaş spread k=0,5 / k=1 | aynı | 164 / 82 bps |
| m5pp son işlemden sonraki dayanak hareketinin varyans payı | aynı | TUR 0,11 / TKC 0,33 |
| P10a OOS alış / satış brüt | aynı | 76,5 / 128,3 bps |
| P10a tek fiyatlı bar oranı ve U-K brüt | aynı | 0,50 / 109,6 bps |
| m5 ile h1 12:00 kapanışlarının uyumu | aynı | TUR 0,67 / TKC 0,62 |

## Açık kalanlar
- Gerçek premarket kotasyon (NBBO) verisi yok. Tüm spread tahminleri işlem fiyatından türetildi (Roll yalnız son 60 gün).
- TKC limit dolumu Yahoo saatlik yüksek/düşük fiyatına dayanıyor. Odd-lot (100 hisse altı) ya da hatalı işlem fiyatları dolumu olduğundan iyi gösterebilir; 5 dk ile saatlik verinin yaklaşık üçte biri uyuşmuyor.
- Kaynaklarda TUR iNAV'ının premarket'te yayımlandığı ya da yayımlanmadığı açıkça yazmıyor. ICE bazı iNAV'ları günde 23,5 saat hesaplıyor; iShares'in TUR için seçimi doğrulanmadı.
- Midas'ta açığa satış yok sayıldı (doğrulanmadı). P11'in limit emir sonucu kendi içinde çoklu test düzeltmesine tabi tutulmadı (ön kayıt dışı tanı).
- Kaynaklar: Gabelli VIIV methodology (gabelli.com/wp-content/uploads/2025/06/ETF-VIIV-Methodology-PRELIM.pdf), ICE iNAV (ice.com/inav), NYSE American extended-hours MM (nyse.com/publicdocs/.../Extended_Hours_Trading_Options_Market_Makers.pdf), Schwab international ETF price discovery (schwabassetmanagement.com/content/international-etfs-and-price-discovery-mechanism).
