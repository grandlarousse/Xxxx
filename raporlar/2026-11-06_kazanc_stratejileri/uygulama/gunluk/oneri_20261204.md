# Günlük öneri — Cum 04.12.2026 kapanışı (üretim 04.12.2026 21:21 TSİ)

Sonraki BIST seansı: **Pzt 07.12.2026**. Hesap büyüklüğü (durum.json): 1,0 mn TL. Bilgi amaçlıdır; yatırım tavsiyesi değildir. Kurallar: PLAN_BIST.md, PLAN_ABD.md, LEADLAG_UYGULAMA.md, 2026-11-04_kapanis_1-3gun/PRATIK_LISTE.md.

> **Uyarı:** makro.json 18 gündür güncellenmedi (son 2026-11-16) → M1/M2/KRİZ (c, d)/K6 BAYAT olabilir.

## 0. BUGÜN NE YAPILIR (sonraki seans için, öncelik sırasıyla)

1. **Kural 0 teyitsiz** → Pzt 07.12.2026 için bütün VİOP sinyalleri ve kayıtları **KÂĞIT** (K1, XU030 bazı, TUPRS, Koza, altın); yalnız spot kollar (burada K4) canlı açılabilir. Aracı kurumun yazılı cevabı gelince makro.json 'kural0_teyit': true.
2. K4 **ENERY AL (spot)** — Pzt 07.12.2026 18:01–18:05 kapanış seansı limitli alış, limit min(16,09; P_son × 1,03); iz-stop (E1) kapanış ≤ girişten beri en yüksek kapanış × 0,85 (bugünkü kapanışla ≈ 12,90); boyut 12 bin TL (stop mesafesi %15 ile; 1,0 mn TL hesap, r₀ %0,25); çıkış iz-stop ya da 120 gün
3. ABD rejimi **SARI** (03.12 kapanışı) → pilot izinli: 16:45–17:15 TSİ bekleyen emir, işlem başı %0,25 risk, yakın bölgede tek pozisyon (PLAN_ABD §2.2)
4. KÂĞIT kaydı için TradingView alarmları (Pzt 07.12.2026 17:45–18:15; Kural 0 yazılı teyidi yok (makro.json kural0_teyit = false; PLAN_BIST §6.1): VİOP kolu canlı açılmaz): XU030D1!/XU030 oranı < 1,0176 AL / > 1,0265 SAT (18:08–18:15; std120 43 bps); TUPRS z (tuprs_alarm.pine, sabah); Koza TRMET ≥ 113,45 / ≤ 102,30 (kâğıt); altın 17:55 TVC:GOLD dünkü 17:55'e göre ±%1,70 (kâğıt); RYGYO ≥ 41,83 / ≤ 39,37 (bar kapanışı; K4 RYSAS filtresi, kâğıt)

**Yarın tetiklenebilecekler** (tetiğe ≤ %3; seviye = Pzt 07.12.2026 kapanışı için kesin fiyat; 'aynı gün' satırları kararı o günün uzlaşmasında ister → 17:45–17:55 TradingView alarmı, bkz. ../TRADINGVIEW_ALARMLARI.md; **KÂĞIT** satırları canlı işlem değildir):

| Kol | Enstrüman | Koşul | Tetik | Bugün | Gereken | Tetiklenirse | Zaman |
|---|---|---|---|---|---|---|---|
| ABD | S&P 500 | kapanış < yarının 200 GHO | 7.367,61 | 7.405,98 | −%0,5 | 2 kapanış üst üste altında → KIRMIZI (b), sayım yeniden | ABD kapanışı (00:00 TSİ) |

## 1. BIST rejimi ve KRİZ kesicisi (PLAN_BIST §2)

| Kod | Koşul | Değer | Durum |
|---|---|---|---|
| T1 | XU100 > SMA200 | 10.922 vs 13.338 (−%18,1) | 0 |
| T2 | XU100 12 ay > nakit (max TLREF, PPF %45,5) | −%1,0 vs TLREF +%47,0; eşik ~16.225 | 0 |
| T3 | son 5 kapanış > SMA50 | SMA50 11.586 (−%5,7) | 0 |
| M1 | net rezerv 3 hafta artış (makro.json) | 30,8 → 24,3 → 27,4 mlr $ | 0 |
| M2 | aylık TÜFE < %2, 2 ay (makro.json) | 2026-10: 2,58 | 0 |
| M4 | CDS < 230 ve düşüyor (teyitli) | 248 (teyitli H) | 0 |
| M5 | XBANK > SMA200 | 14.357 vs 16.614 (−%13,6) | 0 |

**Durum: KAPALI** (0/7 açık) → K4 r₀ %0,25, K9 (yalnız plan dışı yeni fikir, fikir kartı) risk %0,25; eski lead-lag sinyalleri K9 değil: toplam ≤ %0,5, K4 sonda bütçesinden (§3); ertesi işlem gününden geçerli.

**KRİZ kesicisi:**
| Tetik | Değer | Tetiklendi |
|---|---|---|
| a XU100 5 gün ≤ −%8 | −%0,5 | — |
| b USDTRY 10g yıllık > %35 | +%23,9 | — |
| c CDS > 300 (teyitli) | 248 (teyitli: H) | — |
| d net rezerv 2 hafta ≤ −5 mlr $ ya da < 0 | −6,5 / 3,1 mlr $/hafta | — |
| e F_USDTRY ön ay ima > politika + 5 | %32,4 | — |
| f MSCI danışma | hayır | — |

Makro: makro.json (güncellendi 2026-11-16, 18 gün önce → BAYAT).

## 2. Plan kuralları (bist_sinyal.py mantığı)

### K1 SAHOL↔AKBNK (60 gün ln oran z, |z| ≥ 2, ertesi gün giriş, 20 gün) ve K2 KCHOL/sepet (kâğıt)
| Kol | z | Son \|z\|≥2 kesişimi | Not |
|---|---|---|---|
| K1 | 1,15 | 2026-11-17 | sinyal yok |
| K2 | 0,48 | 2026-11-09 | yalnız yeni kesişimde; varsayılan kâğıt |

K1 tam tetikler (öbür bacak sabit; SAHOL 76,40, AKBNK 57,95): z=+2 → SAHOL ≥ 78,87 ya da AKBNK ≤ 56,14; z=−2 → SAHOL ≤ 68,31 ya da AKBNK ≥ 64,81. Kapı: Kural 0 yazılı teyidi (makro.json kural0_teyit) = H, komisyon = — bps (≤ 5 gerekir) → K1 **kâğıt**.

TradingView oran alarmı (BIST:SAHOL/BIST:AKBNK, 1G, 'Bar kapanışında'): **≥ 1,3609** (z=+2 → F_SAHOL SAT + F_AKBNK AL) ya da **≤ 1,1788** (z=−2 → F_SAHOL AL + F_AKBNK SAT); bugünkü oran 1,3184. Seviyeler her akşam bu rapordan güncellenir; giriş ertesi gün 17:55.

### K4 kırılım (evren: ilk 75 likit; likidite 100 hissede)

| Hisse | Kapanış | RS | Lik. | Küme/Blok | Stop | Boyut bin TL | Engel (sonraki seans) |
|---|---|---|---|---|---|---|---|
| ENERY | 15,18 | 98 | 33 | ENERJİ_DAĞITIM/Diğer | %15 | 12 | — |

Bekleme listesi (tetiğe ≤ %15, şablonun 5 koşulundan ≥ 4'ü):
| Hisse | Kapanış | Tetik (kapanış >) | Gereken | Şablon | RS | Lik. | Küme | Bilanço 9.11 |
|---|---|---|---|---|---|---|---|---|
| THYAO | 317,25 | 348,25 | +%9,8 | ✗✓✓✓✓ | 92 | 2 | HAVACILIK | — |
| CCOLA | 81,25 | 92,35 | +%13,7 | ✗✓✓✓✓ | 95 | 44 | GIDA | — |

### Küme 12 ay RS (K7 filtresi, K4 önceliği; ilk 8)
| Sıra | Küme | Blok | RS 12 ay | rel 3 ay | TL 3 ay | > nakit 3 ay | 126g RS zirvesinden gün | Genişlik 50 |
|---|---|---|---|---|---|---|---|---|
| 1 | RAFİNERİ | Ayrıştırıcı | +%19,4 | −%1,4 | −%23,9 | H | 25 | %0,0 |
| 2 | ÇELİK | Diğer | +%17,6 | −%1,3 | −%23,8 | H | 70 | %42,9 |
| 3 | HOLDİNG | Blok1 | +%14,8 | +%6,1 | −%18,1 | H | 38 | %12,5 |
| 4 | KOZA_ALTIN | Ayrıştırıcı | +%8,2 | −%5,5 | −%27,0 | H | 49 | %0,0 |
| 5 | PERAKENDE | Diğer | +%4,2 | −%7,4 | −%28,6 | H | 36 | %0,0 |
| 6 | SAĞLIK | Blok3 | −%4,0 | −%22,2 | −%39,9 | H | 60 | %20,0 |
| 7 | HAVACILIK | Blok1 | −%5,1 | +%29,4 | −%0,1 | H | 7 | %75,0 |
| 8 | GYO | Blok1 | −%9,3 | +%0,7 | −%22,3 | H | 41 | %0,0 |

### VİOP resmî bülten (uzlaşma; bülten 2026-12-04)
| Kontrat | Gün | Uzlaşma | XU030 | İma basit | İma bileşik | TLREF | Eşik (mevduat neti+3) | Nakit-taşıma |
|---|---|---|---|---|---|---|---|---|
| F_XU0301226 | 27 | 14.023 | 13.720 | %29,9 | %34,4 | %39,0 | %35,6 | kapalı |
| F_XU0300227 | 84 | 14.770 | 13.720 | %33,3 | %37,8 | %39,0 | %35,6 | kapalı |
| F_XU0300427 | 147 | 15.413 | 13.720 | %30,6 | %33,5 | %39,0 | %35,6 | kapalı |

F_USDTRY ön ay F_USDTRY1226: uzlaşma 52,06, spot 50,99, 27 gün → ima TL basit **%32,4** (KRİZ e eşiği %41).

Pay vadelileri (§1.5 long kuralı: mevduat neti − ima ≥ 3 puan, açık poz. ≥ 20.000, hacim ≥ 100 mn TL):
| Kontrat | Gün | Uzlaşma | Spot | İma | Mevduat neti − ima | Hacim mn TL | Açık poz. | Kural |
|---|---|---|---|---|---|---|---|---|
| F_SAHOL1226 | 27 | 78,38 | 76,40 | %35,0 | -2,4 | 673 | 460.862 | H |
| F_SAHOL0127 | 56 | 80,44 | 76,40 | %34,5 | -1,9 | 20 | 6.367 | H |
| F_AKBNK1226 | 27 | 59,56 | 57,95 | %37,6 | -5,0 | 2.424 | 1.028.257 | H |
| F_AKBNK0127 | 56 | 61,23 | 57,95 | %36,9 | -4,3 | 46 | 32.579 | H |
| F_GARAN1226 | 27 | 143,05 | 139,50 | %34,4 | -1,8 | 1.288 | 144.187 | H |
| F_GARAN0127 | 56 | 147,10 | 139,50 | %35,5 | -2,9 | 33 | 7.346 | H |
| F_YKBNK1226 | 27 | 32,58 | 31,64 | %40,2 | -7,6 | 2.738 | 1.614.365 | H |
| F_YKBNK0127 | 56 | 33,49 | 31,64 | %38,1 | -5,5 | 52 | 35.250 | H |
| F_KCHOL1226 | 27 | 193,70 | 188,50 | %37,3 | -4,7 | 1.292 | 213.057 | H |
| F_KCHOL0127 | 56 | 199,05 | 188,50 | %36,5 | -3,9 | 21 | 6.168 | H |
| F_TUPRS1226 | 27 | 344,20 | 334,75 | %38,2 | -5,6 | 2.598 | 138.400 | H |
| F_TUPRS0127 | 56 | 353,95 | 334,75 | %37,4 | -4,8 | 87 | 5.195 | H |
| F_THYAO1226 | 27 | 326,40 | 317,25 | %39,0 | -6,4 | 2.119 | 309.426 | H |
| F_THYAO0127 | 56 | 335,90 | 317,25 | %38,3 | -5,7 | 45 | 6.690 | H |
| F_TRALT1226 | 27 | 36,79 | 35,90 | %33,5 | -0,9 | 937 | 225.054 | H |
| F_TRALT0127 | 56 | 37,71 | 35,90 | %32,9 | -0,3 | 11 | 17.137 | H |
| F_TRMET1226 | 27 | 109,65 | 107,00 | %33,5 | -0,9 | 378 | 40.602 | H |
| F_TRMET0127 | 56 | 112,55 | 107,00 | %33,8 | -1,2 | 15 | 4.971 | H |

**K6 carry kapısı:** KAPALI — 1 net rezerv 2 hf ≥ −2 ve ≥ 20: ✗; 2 yabancı DİBS ≥ −500 mn $: ✓; 3 F_USDTRY ima ≤ politika+5: ✓; 4 USDTRY 10g ≤ %30: ✓; 5 brüt rezerv ≥ 160: ✓; 6 Kural 0 (kural0_teyit): ✗

## 3. Eski lead-lag sinyalleri ve FİLTRE'ler (K9 DEĞİL)

**Bütçe (PLAN_BIST K9 'Eski lead-lag sinyalleri', §3.11):** XU030 bazı, TUPRS ve Koza canlıya geçerse hepsinin **toplam açık riski ≤ %0,5** ve bu bütçe **K4 sondalarından düşülür**; boylar işlem başı ~%0,25 (aynı anda iki sinyal sığsın). Bugün canlı açık eski lead-lag riski %0,00, kalan %0,50. **K9 bu sinyallerin kanalı değildir:** K9 yalnız plan dışı yeni fikirler içindir (fikir kartı 18:45'e kadar, emir ertesi gün kapanış seansında, stop zorunlu, yalnız VİOP-47 hissesi ya da 1x vadeli; risk %0,25). Altın → TRALT ve kredi notu düşük güvenli: **yalnız kâğıt** (altının aynı gün kuralı K9'un ertesi gün emriyle uyuşmaz). SAHOL/AKBNK 1–3G emekli (K1, 20 gün). Kural 0 yazılı teyidi: **H** → bütün VİOP satırları kâğıt.

Karar anı kapanış penceresi (17:50–18:15). Bu rapor 21:05'te çıktığı için **bugün tetiklenen sinyalin kendi giriş anı geçmiştir**; rapor yarının tetik fiyatlarını verir, aynı gün yakalamak için TradingView alarmı gerekir.

| Sinyal | Bugün | Yarın tetik | Tetiklenirse işlem (1 mn TL) | Durum |
|---|---|---|---|---|
| XU030 kapanış bazı sıçraması (KENAR, mikroyapı) | b 218 bps, Δb −20 bps, z −0,48 (std120 dün 43 bps) | 18:08–18:15 F/S oranı **> 1,0265 SAT / < 1,0176 AL** (\|Δb\| > std120 = 43 bps; bugünkü spotla F ≥ 14.083 / ≤ 13.962; spot değişeceği için oranı kullanın) | ucuz kapandıysa XU030D1! AL, pahalıysa SAT; ertesi gün uzlaşmada kapat; 1 mn TL'de en çok 1 kontrat (≈ 140 bin TL nominal); stop yok (1 gün) | TradingView alarmı (canlı 18:10 fiyatı gerekir; bülten kapanış fiyatı yalnız yaklaşık); **KÂĞIT** (Kural 0 teyitsiz) |
| TUPRS ← ABD rafinerileri (VLO, MPC, PSX, PBF − β·SPX; KENAR) | ABD tekil hisse verisi meşru kaynaktan yok | sinyal ABD kapanışında (00:00 TSİ) kesinleşir; 08:30–10:00 sinyal_tuprs.py ya da tuprs_alarm.pine | \|z\|>1: F_TUPRS z yönünde aynı gün 18:00–18:09 limitli, t+2'de kontrol; hedge yok; 1 kontrat F_TUPRS0127 (kontrat başı risk ≈ 2.042 TL = 100 × 353,95 × L %5,8 → %0,2; işlem başı ~%0,25) | TradingView alarmı (tuprs_alarm.pine); **KÂĞIT** (Kural 0 teyitsiz) |
| Koza z3 (TRMET − β·ort(TRALT,TRENJ), 3 gün; KENAR, sönmüş) | z3 −0,21, σ60 188 bps, β_TA 0,71 | TRMET ≥ 113,45 (AL) / ≤ 102,30 (SAT), TRALT ve TRENJ yatayken | z3>+1,5: TRMET1! AL + TRALT1! SAT (1:2,1); 7:15 kontrat (G 122 bin TL, işlem başı ~%0,25); uzlaşmada gir, 2 gün, sinyal sürerse +2 (≤6) | model: pozisyon yok; **KÂĞIT** (NET_LISTE_BIST: IZLE); Kural 0 teyitsiz |
| Altın → TRALT (KENAR, DÜŞÜK; vekil: VİOP F_XAUUSD1226 uzlaşma değişimi) | g −%1,2, z −0,72 (karar σ %1,70 sabit; vekil σ163 %1,52) | yarın 17:55 TVC:GOLD, bugünkü 17:55 fiyatına göre ±%1,70 (VİOP uzlaşmasıyla ≈ 3804,8 / 3677,6) | z>+1: TRALT1! AL + XU030D1! SAT; 1 XU030D : 28 TRALT1! (β 1,36); kâğıt boyu 1 mn TL'de 1 birim; 2 gün | **yalnız KÂĞIT** (düşük güvenli, eski dörde dahil değil; aynı gün kuralı K9'un ertesi gün emriyle uyuşmaz); 17:55 altin.pine alarmı kâğıt kaydı için |
| RYGYO → RYSAS (FİLTRE, kenar adayı; LEADLAG §1.7) | RYGYO 40,58 (+%0,4), sd250 %3,01 → z 0,15 (sinyal yok) | RYGYO kapanışı ≥ 41,83 (z > +1) / ≤ 39,37 (z < −1) (= kapanış × e^(±sd250), sd250 bugün dahil %3,01) | (a) **K4 RYSAS filtresi:** giriş günü RYGYO z < −1 ise o akşam girme (emir 18:01'de: vekil 17:55 canlı değişim ≤ −sd250; K4 ile birlikte test edilmedi). (b) kâğıt kural: z > +1 → RYSAS 18:10–18:15 KFİ'de al, ertesi kapanışta sat | yalnız FİLTRE + kâğıt; **canlı işlem kanalı yok** (RYSAS VİOP-47 değil, K9 emri ertesi güne atar: 1 gün geç giriş −15,8 bps). RYSAS 22,24 |
| SAHOL/AKBNK 1–3G artık z — **kâğıt (emekli)** | z −0,26, β 0,65 | (kâğıt) z=+1,5: SAHOL ≥ 80,98 ya da AKBNK ≤ 53,03; z=−1,5: SAHOL ≤ 73,17 ya da AKBNK ≥ 61,89 | işlem yok: kural emekli, yerine K1 (20 gün; PLAN_BIST §3.11) | kâğıt model: yok, bugün BEKLE |
| Kredi notu kararı → F_XU030 (KENAR, DÜŞÜK; olay) | karar takvimi dosyada yok (ajans/aracı kurumdan teyit) | — | tepki günü uzlaşmasında kararın tersine, 2 gün | **KÂĞIT**; canlı yalnız K9 (fikir kartı tepki gününden önce, stop zorunlu, risk ≤ %0,25, en çok 1 kontrat) ve Kural 0'dan sonra |

**XU030 eşiği std120(Δb)** (sabit 50 bps değil): gunluk/xu030_baz.csv'deki son 120 bülten günü (devir günü Δb boş ama pencerede yer tutar; araştırma tanımı rolling(120).std, bir gün gecikmeli). Bugün std120 **43 bps** (117 gözlem; geçmiş 170 bülten günü, başlangıç 01.04.2026). Pencerede şok: 16.09.2026 Δb −190 bps (F_XU0301026 −%7,4, spot −%5,6) → Cum 05.03.2027 akşamı pencereden çıkar. Şoklar hariç std ≈ **40 bps**: yeni şok olmazsa eşik şoklar çıktıkça buna iner, seviyeler daralır. Alarm seviyelerini her akşam bu rapordan kurun (sabit 50 de sabit 68 de yanlış olur). Not: 4 eksik gün bültenden dolduruldu.

**Altın σ:** karar eşiği sabit %1,70 (rehber σ250, TVC:GOLD 17:55 → 17:55; bu seri izinli kaynakta yok, değiştirmek için altin.pine'ın σ250'si). Vekil (F_XAUUSD uzlaşma değişimi, gunluk/altin_vekil.csv) σ163 = %1,52: yalnız kontrol; 250 güne ulaşınca (≈ Mart 2027) ve fark 0,3 puanı aşarsa altin.pine σ'sıyla karşılaştırın.

Koza kural (kâğıt), son işlemler (spot verisiyle yeniden oynatma): 26.06 +TRMET → 30.06; 24.07 +TRMET → 30.07; 23.09 +TRMET → 25.09

SAHOL/AKBNK 1–3G (kâğıt, emekli) model, son işlemler: 09.10 LONG (z −2,90) → 14.10; 15.10 LONG (z −1,51) → 16.10; 11.11 LONG (z −1,88) → 27.11

## 4. Takvim bayrakları (önümüzdeki 14 gün; statik tablo, PLAN_BIST §3.10/§7, PLAN_ABD §7)

| Tarih | Piyasa | Olay | Kural |
|---|---|---|---|
| 08.12 | ABD | Makro gap-ayarlı ısı kontrolü | Aşan kısım 9.12 MOO. |
| 09.12 | ABD | FOMC 22:00 | Yeni giriş yok. |
| 10.12 | BIST | TCMB PPK (anket %35) | Sürprizsiz indirimde (±25 bp) 11.12'den ~15.03.2027'ye kadar BANKA kümesinde yeni K4/K9 yarım boy, en çok 1 (A7). makro.json 'ppk_10_12_surprizsiz_indirim'. |
| 21.12–23.12 | BIST | Aralık VİOP devir haftası (A10) | Aralık bacakları en geç 23.12 kapanışında devredilir ya da kapanır. |

Otomatik **değil**: temettü (K3/K3b, A6), bedelsiz (A5), ZPAT (K5) pencereleri ve KAP olayları (TVF/birleşme/tedbir). Her Cuma KAP taraması elle; bilançosunu açıklayan isimleri makro.json 'bilanco_aciklayanlar_9_11' listesine, MSCI'dan çıkarılanları 'msci_cikarilanlar' listesine yazın.

## 5. ABD rejimi (PLAN_ABD §2.2–2.6; durum.json)

Hesap günü **03.12.2026** (FRED SP500 son 2026-12-03; CBOE VIX son 2026-12-03). Bu çalışmada işlenen yeni ABD günleri: 2026-11-27, 2026-11-30, 2026-12-01, 2026-12-02, 2026-12-03.

| Girdi | Değer | Koşul |
|---|---|---|
| S&P 500 | 7.405,98 (+%0,1) | — |
| S&P / 200 GHO | 7.365,08 → oran 1,006 | üstünde; yakın bölge (< 1,02) |
| S&P 10 / 20 / 50 GHO | 7.256 / 7.361 / 7.569 | 10 < 20 ✗ |
| Nasdaq-100 10 / 20 GHO | 26.685 / 27.102 (2026-12-03) | 10 < 20 ✗ |
| VIX/VIX3M bugün / önceki | 0,91 / 0,91 | < 1,00 ✓ |
| KIRMIZI (b) S&P 2 kapanış < 200 GHO | hayır | — |
| KIRMIZI (c) S5FI<50 ve S5TH<60 | veri yok (TradingView INDEX:S5FI/S5TH, durum.json 'manuel') | elle |
| Ralli denemesi S&P | dip 6.910,39 (2026-11-20); 1. gün 2026-11-23, bugün 8. gün | FTD 4. günden itibaren |
| Ralli denemesi NDX | dip 25.028,98 (2026-11-20); 1. gün 2026-11-23, bugün 8. gün | — |
| FTD | 2026-11-27 SPX +%1,6 (hacim teyidi: None; durum.json 'ftd_hacim_teyit' true/false); 15 seans içinde 10>20: henüz yok (4. seans); FTD günü dibi (YEŞİL şartı, durum.json abd.ftd.gun_dibi elle): girilmedi | geçerli FTD ya da S&P 10>20 = SARI tetiği |
| SARI sayacı (3 kapanış kuralı) | 3 | 3 → SARI |
| Pilot freni (elle) | yok | aktifse FTD + S&P > 50 GHO ek şartı |

**Durum: SARI** → günde ≤ 2 giriş, ≤ 4 açık, yakın bölgede 1 pozisyon / ısı ≤ %0,5; AI dışı izinli kümeler; durum ertesi günün 16:45 emir bloğundan geçerli.

En erken: KIRMIZI (a) çıkışı Per 03.12.2026 kapanışı; SARI tetiği (FTD/10>20) mevcut; SARI kapanışı Per 03.12.2026; canlı pilot Cum 04.12.2026 16:45–17:15 TSİ (takvim yasakları ayrıca: 17.11, 25.11, 27.11, 9.12). YEŞİL için S5FI ≥ 50 elle teyit edilmeli.

- 2026-11-27: SPX +%1,60 ile FTD ADAYI (ralli 4. gün). Hacim teyidi elle: SPY/QQQ hacmi önceki günden yüksek mi?

Son günler: 11-27 KIRMIZI; 11-30 KIRMIZI; 12-01 TURUNCU; 12-02 TURUNCU; 12-03 SARI

## 6. Veri tazeliği

| Kaynak | Son tarih | Durum | Not |
|---|---|---|---|
| KAP endeks listesi | — | OK | BIST100 100 hisse (KAP) |
| Borsa İstanbul pay piyasası bülteni | 2026-12-04 | OK | 60/60 gün; 60g medyan TL hacim (likidite sırası) ve yedek kapanış |
| FRED SP500 | 2026-12-03 | OK | FRED ~1 iş günü gecikmeli |
| FRED NASDAQ100 | 2026-12-03 | OK | FRED ~1 iş günü gecikmeli |
| CBOE VIX | 2026-12-03 | OK | ABD kapanışı 00:00 TSİ (kış); VIX 00:15 |
| CBOE VIX3M | 2026-12-03 | OK | ABD kapanışı 00:00 TSİ (kış); VIX 00:15 |
| İş Yatırım ChartData (fiyat) | 2026-12-04 | OK | 163/163 seri; bulunamayan: —; 176 istek; eksik geçmiş tekrarı 12 (hâlâ kısa/delikli: ALTNY, BINHO, ENERY, ENTRA, GLRMK, LMKDC, OBAMS, ONRYT, PAHOL, RGYAS …; yeni halka arzlar normal) |
| Borsa İstanbul VİOP bülteni | 2026-12-04 | OK | önceki bülten 2026-12-03; bülten ~20:28–20:49 TSİ'de çıkar |
| XU030 baz geçmişi (gunluk/xu030_baz.csv) | 2026-12-04 | OK | 170 bülten günü (2026-04-01…); std120(Δb) bundan; 4 eksik gün bültenden dolduruldu |
| makro.json (elle) | 2026-11-16 | BAYAT | 18 gün önce |
| durum.json ABD sayaçları | 2026-12-03 | OK | PLAN_ABD §2.3–2.4 |

Çalışma süresi 138 sn. Komut: `python3 kod/gunluk_oneri.py --cikti gunluk --veri <önbellek>`. Ayrıntı: ../OTOMASYON.md.
