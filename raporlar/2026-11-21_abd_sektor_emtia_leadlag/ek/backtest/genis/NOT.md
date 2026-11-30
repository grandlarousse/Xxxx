# Bütün ABD hisseleri arasında öncü → takipçi taraması (30.11.2026)

Betik: `kod/tarama_genis.py` (adımlar: hazirla, tara, yuruyen, endustri, guc). Veri: `kod/indir_genis.py` (depoda değil, `veri_genis/`).

## Evren

- Nasdaq listesindeki 7.372 satırdan tercihli hisse, varant, birim ve tahvil çıkarılınca 5.883 adi hisse/ADR kaldı; 5.785'inin verisi indi. Ayrıca 240 ETF (kaldıraçlı hariç) ve 151 yabancı hisse, yabancı endeks, vadeli, kur ve kripto serisi. 2007-01-03 … 2026-11-27.
- İşlenebilir hedef: o gün kapanış ≥ 5 $ ve 60 günlük medyan dolar hacmi ≥ 10 mn $. Günde ortalama 860 (2010), 1.450 (2018), 2.450 (2026) hisse/ETF bu koşulu sağlıyor. En az 300 işlenebilir günü olan 2.588 hedef var; taramada 2.539'u, öncü olarak 4.157 seri kullanıldı.
- Hayatta kalma yanlılığı: borsadan çıkmış hisseler yok.

## Tarama (bütün çiftler)

Öncünün t günü piyasadan (SPY) arındırılmış, oynaklığa ölçeklenmiş getirisi → hedefin t+1 günü (h1) ya da t+1…t+3 (h3) aynı biçimde getirisi. Çift başına White t; aynı gün artık korelasyonu > 0,9 olan ikizler dışarıda.

| Tasarım | Ufuk | Geçerli çift | Seçimde \|t\| ≥ 4 | Şansla beklenen | BH ile seçilen | Sınamada tutan |
|---|---|---|---|---|---|---|
| A (seçim 2008–2018, sınama 2019–2026) | 1 gün | 3.266.279 | 319 | 207 | 2 | 0 |
| A | 3 gün | 3.264.606 | 171 | 207 | 0 | — |
| B (seçim 2019–2022, sınama 2023–2026) | 1 gün | 5.076.779 | 173 | 322 | 0 | — |
| B | 3 gün | 5.076.523 | 47 | 322 | 0 | — |

Kalibrasyon (A, 1 gün): seçim döneminde |t| 4–5 olan 309 çiftin sınama dönemindeki ortalama hizalı t'si 0,30 (|t| < 1 olanlarda 0,01). Yani en güçlü görünen çiftlerin etkisinin ~%93'ü sonradan kayboluyor; kalan küçük süreklilik çoğunlukla Asya ADR'lerinden (PKX, HMC) ve tahvil/belediye tahvili fonlarından (EMB, MUB) geliyor. Sınamada tutan 12 çiftin hiçbiri ertesi açılış girişinde kazandırmıyor: ADR'nin kapanış fiyatı, ev piyasası açılınca güncelleniyor.

Not: 3 günlük ufukta önce düz ağırlıklı HAC kullanıldı; bazı çiftlerde varyans sıfıra yaklaşıp t 15–25'e şişti. Newey–West ağırlığına geçildi; tablo düzeltilmiş hâli.

## Yürüyen seçim (gerçek zamanlı uygulanabilirlik)

Her yıl başında önceki 4 yılla her hedef için |t| ≥ 4 olan en iyi en çok 5 öncü seçildi; o yıl sinyal ≥ 1 ise ertesi gün için alındı (2012–2026, maliyetli).

| Dilim | AL işlem | Brüt bps | Net bps | t |
|---|---|---|---|---|
| Hepsi | 44.784 | +7,8 | −1,2 | −0,6 |
| Büyük (≥ 100 mn $) | 18.988 | +7,3 | +2,3 | 1,0 |
| Orta (20–100 mn $) | 20.720 | +7,5 | −2,5 | −1,0 |
| Küçük (10–20 mn $) | 5.076 | +12,3 | −7,7 | −2,0 |

SAT sinyallerinden sonra hisseler ortalama +3,4 bps yükseldi; AL ile SAT arasındaki fark ~4 bps. |t| ≥ 3 eşiğiyle (706 bin işlem) sonuç aynı: net −2,9 bps.

## Endüstri içinde büyükten küçüğe yayılım

Nasdaq endüstri sınıflaması (en az 6 üye). Endüstrinin en yüksek hacimli 3 üyesinin ortalama artık hareketi ≥ 1 → diğer üyeleri al. Bütün likidite dilimlerinde sürüklenme düzeltilmiş net eksi (büyük: −8 bps, orta: −12, küçük: −18; 1 gün). "Geride kalanı al" biçimi de eksi. Günlük ufukta büyükten küçüğe yayılım yok; varsa hafif tersine dönüş.

## Güç testi

Gerçek verideki rastgele 300 çifte bilinen büyüklükte öncülük eklendi:

| Eklenen etki (öncü 1 sd → hedef ertesi gün) | 2%'lik oynaklıkta yaklaşık | BH ile bulunma |
|---|---|---|
| 0,03 sd | ~6 bps | %0 |
| 0,05 sd | ~10 bps | %0 |
| 0,10 sd | ~20 bps | %34 |
| 0,15 sd | ~30 bps | %91 |

Çürütücünün düzeltmesi: etki hedefin Z'sine eklenip bütün hizalama ve maskelerden geçirilince 0,10 sd'lik etkinin bulunma oranı %34 değil %14. Ayrıca 0,05 sd'lik bir etki gerçekte olsaydı işlenebilirdi (öncü z ≥ 2 olduğunda brüt 32–41 bps, net +21–31 bps), ama tek bir çiftte 8 yılda t ≈ 1,1 verir: veriden seçilemez. Doğru gerekçe "bulunamayan etkiler işlenemez" değil, "böyle etkiler varsa bile önceden seçilemiyor; seçilenler de sınamada maliyeti karşılamıyor".

## Sonuç

~6.000 ABD hisse/ETF ve 150 yabancı seri arasında, kapanışta alıp 1–3 gün tutarak işlenebilir öncü → takipçi ilişkisi bulunamadı. Küçük bir ilişki var (seçimde güçlü görünen çiftler sınamada da hafif aynı yönde; ilk N çiftlik havuzlar sınamada artık getiride t 2–4), ama yalnız alımlı portföye çevrilince fazla brüt getiri 0–3 bps; maliyetten sonra −5 ile −9 bps.

Çürütücünün ek testleri (`kod/curutme_genis.py`, `ek/dogrulama/CURUTME_GENIS.md`): sektörden de arındırma, yalnız büyük öncü hareketleri (|z| ≥ 2 ve ≥ 3), hedefin sakin olduğu günler, ilk 50/200/1.000/5.000 çiftlik havuzlar, Asya ADR'lerinin ABD hareketini ertesi gün yakalaması, ikiz kâğıtlar arasında fark kapanması, yarıiletken/bellek grubu: hiçbirinde işlenebilir aday yok. MU → WDC (yalnız alım, kapanışta giriş, korumasız): 2008–18 +21 bps (t 1,7), 2019–22 +26 (t 1,0), 2023–26 +34 (t 1,2); yön tutarlı ama hiçbir dönemde anlamlı değil, kazancın çoğu gecede.

Bağımsız yeniden üretim (`ek/dogrulama/YENIDEN_URETIM_GENIS.md`): sayılar tutuyor (2.134 ortak çiftte t korelasyonu 0,9999); sonucu değiştiren hata yok. 