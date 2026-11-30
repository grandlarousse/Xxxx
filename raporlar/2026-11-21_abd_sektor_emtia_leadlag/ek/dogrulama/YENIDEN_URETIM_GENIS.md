# Geniş tarama: bağımsız yeniden üretim

**Sonuç:** Başlık sayıları, ana ajanın kodu kullanılmadan sıfırdan yazılan `kod/yeniden_uretim_genis.py` ile yeniden üretildi. "İşlenebilir bir şey yok" sonucu değişmiyor. Sonucu etkileyen bir hata bulunmadı.

**Bilinçli fark:** Görev tanımı gereği vadeli, kur ve New York endeksi öncülerini (77 seri, örneğin ^GSPC ve CL=F) dışarıda bıraktım. ABD öncü sayısı (4.006 = 4.157 − 151) ve hedef sayısı (2.539) birebir aynı.

| Ölçü | Benim | Ana ajan | Karar |
|---|---|---|---|
| Geçerli çift | 3.170.117 | 3.266.279 | Uyuşuyor (−%2,9; fark o 77 öncüden) |
| Seçimde \|t\| ≥ 4 | 286 | 319 | Ham sayı uyuşmuyor; benim öncü kümeme kısıtlanınca ana ajanda 288, uyuşuyor |
| Normal dağılımda beklenen | 200,8 | 207 | Uyuşuyor |
| BH ile seçilen | 1 (eşik 5,53) | 2 (eşik 5,44) | Fark ^GSPC→VTI çiftinden |
| Kalibrasyon 0–5 dilimleri | 0,010 / 0,029 / 0,059 / 0,109 / 0,265 | 0,010 / 0,029 / 0,061 / 0,112 / 0,302 | Uyuşuyor |
| Kalibrasyon 5–6 dilimi | 0,881 (8 çift) | 0,815 (10 çift) | Fark 0,066; küçük dilim, öncü kümesi farkı |
| Taban oran | 0,0069 | 0,0070 | Uyuşuyor |
| Yürüyen AL, bütün hedefler | 43.070 işlem; brüt 7,7; net −1,3 bps; t −0,65 | 44.784; 7,8; −1,2; −0,59 | Uyuşuyor |
| Yürüyen AL, büyük dilim | 18.198 işlem; net +2,7 bps; t 0,88 | 18.988; +2,3; 0,99 | Uyuşuyor |

(bps = baz puan, yüzde 0,01.)

**Çift bazında:** Ana ajanın parquet dosyasında yalnızca 2.267 dikkat çeken çift var (seçim ya da sınama |t| ≳ 3,5); "rastgele 20" bu alt kümeden.
- 30 çiftin 26'sı bende var (4'ünün öncüsü vadeli ya da ^GSPC). En büyük |Δt| seçimde 0,061, sınamada 0,086. ABD öncülü 23 çiftte n birebir.
- 2.134 ortak çiftte korelasyon 0,99998 (seçim) ve 0,99991 (sınama); medyan |Δt| ABD öncülerinde 0,003, yabancılarda 0,037.

**Bulunan farklar (hata değil, tanım farkı):**
1. Yabancı serilerde ana ajanın n_secim'i pencerenin bütün günleri (^STOXX50E: 2.769); bende 20–75 gün eksik, çünkü yabancı tatilleri NaN bıraktım. Ana ajan büyük olasılıkla tatile 0 getiri yazıyor (`ortak.hizali_getiri`, okunmadı, doğrulanmadı); o gün X = −β·r_SPY/σ, yani yabancı etiketli ABD bilgisi. Etkisi küçük.
2. `kod/tarama_genis.py:105-107`: β'nın paydası SPY'ın bütün günlerdeki varyansı, payı çift bazında geçerli günlerdeki kovaryans; eksik günlü hisselerde farklı günlere dayanıyor. Etkisi önemsiz.
3. BH'nin ikinci çifti ^GSPC→VTI: ^GSPC'nin SPY'a göre artığı fiyat endeksi / toplam getiri ve kapanış zamanı farkından oluşan gürültü; büyük olasılıkla veri yan ürünü (hipotez, doğrulanmadı).
