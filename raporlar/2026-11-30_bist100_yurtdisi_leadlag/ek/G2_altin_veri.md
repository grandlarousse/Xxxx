# G2 · Altın kolu veri notu (ABD endeksleri ↔ XAUUSD)

_30.11.2026 · veri ajanı · analiz/backtest yok · kaynak: Yahoo chart API (ham: scratchpad/data/altin)_

## Kapsama
- **Günlük** (bugünkü yarım satır atıldı, son gün 27.11.2026): GC=F/SI=F 2000-08-30; ES/NQ 2000-09-18; YM 2002-04; RTY 2017-07; GLD 2004-11-18; IAU 2005-01; TIP 2003-12; ^GSPC/^NDX/^DJI/^RUT/^VIX/DXY/^TNX 2000-01.
- **Spot altın yok:** XAUUSD=X ve XAU=X → HTTP 404. Vekil: GC=F + GLD.
- **Saatlik:** vadeliler ve DXY 2024-07-10'dan; ^GSPC/^NDX/GLD 2024-01-03'ten; ^VIX 2024-02'den; ^TNX 2024-07-09'dan. Hepsi 30.11.2026 14:00 UTC'ye kadar (son yarım bar atıldı).
- **5/15 dk:** 2026-09-21 → 2026-11-30.

## Zaman doğrulaması
Yöntem: Yahoo günlük kapanış ile saatlik/5 dk veriden "o anda bilinen son fiyat" karşılaştırıldı. Tablo: medyan |fark| (bps), ±2 bps eşleşme oranı. Tüm satırlar `veri/altin/zaman_tablosu_altin.csv` ve `zaman_detay_altin.csv` dosyalarında.

| Seri | Günlük kapanışın anı | Medyan fark | ±2 bps | Not |
|---|---|---|---|---|
| GC=F | **13:30 ET COMEX uzlaşması** | 1,2 (5 dk) | %81 | 16:00 ET'de fark 22 bps; 17:00 ET'de 15,5 bps |
| ES/NQ/YM/RTY=F | 16:00 ET (CME uzlaşması) | 1,2–1,8 | %52–73 | 17:00 ET'de 5–8 bps |
| ^GSPC, ^NDX, GLD | 16:00 ET | 0,8–1,1 | %76–86 | |
| ^VIX | 16:15 ET | 4,9 | %45 | 16:00 ET'de 45 bps |
| DX-Y.NYB | **15:00 ET** | 0,3 | %86 | yalnız 2024–26 doğrulandı |
| ^TNX | 15:00 ET (saatlik veri 15:00 ET'de bitiyor) | 0,0 | %71 | |
| SI=F | **belirsiz** | ≥54 | %2 | günlük seri başka kontrat (aşağıda) |

- **UTC korelasyon (saatlik, 17–23 UTC):** GC=F 18 UTC'de en yüksek (0,976), 20–23 UTC'de 0,88–0,92. ES=F, NQ=F ve ^GSPC 20–21 UTC'de en yüksek (0,97–1,00).
- **Tarih etiketi doğru:** kaydırma 0 eşleşmesi baskın; D−1 ve D+1 her seride ≤ %6.
- **Sonuç:** GC_settle1330 ile ^GSPC kapanışı arasında 2,5 saat fark var. Ham günlük GC ↔ endeks öncülüğü sahte çıkar. Ölçüt: 16:00 ET snap ile uzlaşma getirisi arasındaki korelasyon 0,92, medyan fark 18 bps.

## Roll bulguları
- **Equity vadelileri:** Kontrat vade Cuması değişiyor. Sıçrama saatlikte 16:00 ET tek fiyatlık barda (+97…+286 bps) ya da Pazar açılışında. Günlük baz sıçramalarının %71–89'u vade takvimine ≤4 gün.
- **Gidip gelme:** Roll haftasında saatlik seri iki kontrat arasında bar bar gidip geliyor (ES/NQ/YM/RTY 2025-12-16/17 ±75–98 bps; GC 2024-07-30 ±198 bps).
- **GC=F:** Şub/Nis/Haz/Ağu/Ara kontratına, önceki ayın son günlerinde; 1–2 hafta geri dönüş olabiliyor.
- **Bayraklar:** `roll_*` (takvim penceresi ya da gidip gelme; equity'de vade Cuması 16:00 ET → ertesi işlem günü 17:00 ET), `sicrama_*` (diğer boşluklar). Günlükte aynı adlar takvim + saatlik tespit + baz sıçramasından.

## Kalite sorunları
1. **SI=F günlük yakın dönemde kullanılamaz:** hacim medyanı 137 (GC 154.811), saatlikten 35–83 bps sapıyor; sığ başka kontrat. Gümüşte saatlik ya da `snap1600_SI` kullan.
2. 2026-10-30 15:00 ET ve 2026-11-05 13:00 ET: tüm vadelilerde aynı anda boşluk; muhtemel veri hatası, `sicrama`.
3. 27.11.2026 tatil dönüşü boşlukları (GC +139, SI +464 bps) bayraklı, getiriden çıkar.
4. ^VIX, DXY, ^TNX saatliği hacimsiz; tazelik bar varlığından. ^TNX 08:20–15:00 ET.
5. 7 yarım gün (`yarim_gun`): 16:00 ET snap'i eşzamanlı değil.

## Kullanım
- Kod `kod/altin_veri/`: `ydl.py` → `zaman_dogrula.py` → `panel_uret.py` (`python3 -I`).
- `ortak_altin.py`: `panel('saatlik'|'gunluk'|'m5_m15')`; `getiri(h, sym, adim, pre)` bayraklara uyan log getiri (NaN = kullanma).
- Günlük 2024+: `snap1600_*` ortak 16:00 ET görüntüsü; `snaproll_*`, `yarim_gun` satırlarını çıkar.
- Günlük 2000+: yalnız eşli 16:00 ET serileri (GLD_1600 ↔ GSPC/NDX/DJI/RUT/TIP/TLT). GC_settle1330 ↔ ES_settle1600 aynı güne eşlenirse altın 2,5 saat önde kapanmış olur.
- Saatlik `T` = bitişi ≤ T olan son bar; ABD nakit barları :30'da başlar, 16:00 ET'de kesilir.
