# A2 · Veri: VİOP bülteni ve İş Yatırım (veri ajanı notu)

Kod: `kod/viop/` (01_download → 02_parse → 03_build; 04/05/07 alan testleri; 06 kaynak karşılaştırması).

## 1. Bültenler
- 2017-03-01 → 2026-11-27 arası 2.543 iş günü denendi: **2.442 bülten indi, 101 adet 404** (tatil; tekrar denenmedi). İlk bülten 2017-03-06. Ham dosyalar scratchpad `data/viop/` altında, repoda değil.
- `veri/viop_endeks_ve_usdtry.parquet`: 55.925 satır; XU030, XLBNK, X10XB, XSD25, (2018-12–2020-04 arası) XBANK ve XUSIN endeks vadelileri ile USDTRY vadelileri, tüm vadeler. **XU100 vadelisi bültende yok.** Mini sözleşme kökü bulunmadı (XU030 ve USDTRY'de tek sınıf: DE_BIST30_FUT, DE_USDTRY_FUT).
- **Ölçek düzeltmesi:** 27.07.2020 öncesi XU030 vadelisi “endeks/1000” fiyatlı (24.07.2020 uzlaşma 135,525; 27.07.2020 önceki uzlaşma 1355,25 olarak yeniden yazılmış). Yeni ölçeğe çarpan **10**'dur (önceki çalışmanın ×100 çarpanı yanlıştı; yalnız seviye/bazı etkiler). Düzeltme sonrası medyan baz %0,3–3,3.

## 2. Sürekli ön vade
- `veri/f_xu030_on_vade.parquet` ve `veri/f_usdtry_on_vade.parquet`, 2.442 gün. Kural: vadeye kalan BIST iş günü (d hariç, vade dahil) < 3 ise sonraki vade. XU030'da 58, USDTRY'de 117 geçiş (`roll`).
- Sütunlar: settle_ret = ln(uzlaşma/önceki uzlaşma, aynı sözleşme), gap_open = ln(açılış/önceki uzlaşma), id = ln(uzlaşma/açılış), close, close_settle, hacim, AP, `open_src` bayrağı, `traded`, `bad`, `settle_lvl` (yeni ölçek).
- `open_src`: XU030'da 1.044 gün açılış seansı fiyatı (2022-09-23'ten beri), 1.393 gün ACILIS FIYATI, 5 gün yok. Bu 5 gün 2023-02-08…14 (deprem sonrası işlem durdurma; bülten var, işlem yok, uzlaşma sabit) → `traded=False`.
- USDTRY'de 1 satır |getiri|>%25 nedeniyle `bad` (NaN yapıldı).

## 3. Alan anlamları
- **ACILIS FIYATI vs ACILIS SEANSI FIYATI:** Açılış seansı fiyatı olan her günde ikisi birebir eşit (XU030 1.044/1.044, USDTRY 500/500). Fark yalnızca açılış seansında eşleşme olmadığında çıkar: o zaman ACILIS SEANSI FIYATI boş/0'dır, ACILIS FIYATI sürekli işlemin ilk fiyatıdır (USDTRY'de sık: 1.942 gün). 2022-09-23 öncesi açılış seansı alanı yok.
- **Akşam seansı bültene girmiyor (teyit).** Doğrudan test: İş Yatırım saatlik verisi akşam baskılarını içeriyor (bar UTC 16–19 = 19:00–23:00 TSİ). F_XU0301226 için gündüz baskılarının %100'ü o günün bülten [düşük, yüksek] aralığında; akşam baskılarının yalnız %76'sı T+1 bülteninin, %82'si T bülteninin aralığında (F_XU0300227: %80/%82; F_XLBNK1226: %59/%73). Akşam fiyatları dahil olsaydı ~%100 olmalıydı. Kapanış = gündüz son fiyatı (akşam son baskısıyla eşleşme %0–10). VWAP 2.437 işlem gününün hiçbirinde [düşük, yüksek] dışında değil. Açılış = 09:20–09:30 açılış seansı; gap_open, ES'in T-1 akşam penceresini (UTC 16–20, t=8,2) ve gecesini (t=8,4) fiyatlıyor (R²=0,38) — yani akşam bilgisi açılışa gömülü ama akşam fiyatının kendisi bültende yok. Yahoo saatlik spot ile dolaylı test zayıf (b=0,13, t=3,3, R²=0,04); doğrudan testle çelişmiyor.
- Resmi kural (ikincil kaynaklar): akşam işlemleri ertesi işgününün takasına girer, gün sonu uzlaşma fiyatına girmez; akşam seansı yalnız endeks ve kıymetli maden vadelilerinde (USDTRY'de yok; İş Yatırım saatlik verisinde de USDTRY akşam barı yok). **Akşam hacminin bülten hacmine girip girmediği doğrulanamadı.**

## 4. Akşam seansı fiyatı için ücretsiz kaynak
- BIST'te akşam bülteni bulunamadı (tahmini URL'ler 404; SSS sayfası bülten bilgisi vermiyor).
- **Bulundu (sınırlı):** İş Yatırım `ChartData.aspx/IndexHistoricalAll?period=60&endeks=F_XU0301226` yaşayan sözleşmelerde saatlik son fiyatı akşam seansıyla birlikte veriyor; period=1440 değeri akşam son fiyatıdır (27.11.2026: 14250, bülten kapanışı 14195). Geçmiş yalnız işlemdeki sözleşmeler için (F_XU0301226: 2026-01-02'den beri); vadesi geçmiş sözleşmeler boş döner. Uzun geçmiş için kullanılamaz; ileriye dönük toplama mümkün.

## 5. İş Yatırım endeks geçmişi vs Yahoo (`veri/xu100_kaynak_karsilastirma.csv`)
- İş Yatırım günlük seri **yalnız kapanış** veriyor (açılış/yüksek/düşük yok; HisseTekil uç noktası endeks için boş). m5 seriden açılış vekili denendi, sunucu pencerelerin çoğunda boş döndüğü için 25 dk sonra durduruldu (2020 ve 2025 örnek haftaları boş): **İş Yatırım ile açılış çapraz kontrolü yapılamadı**; CSV'deki m5 sütunları boştur.
- Kapanış uyumu: XU100 6.730 ortak gün, medyan |fark| 0,01 bp; >10 bp fark 5 gün (2000, 2002, 2007). XU030'da 2 gün (biri 2024-05-02, −58 bp).
- **2020-07 bölünmesi:** iki kaynakta da geçmiş /100 ile geriye dönük düzeltilmiş; kırık yok (24.07.2020: 1192,02 her ikisinde).
- Yahoo bayat açılış (açılış = önceki kapanış): 2000–2006 %95–100, 2007 %70, 2015 %9,5, 2016 %2, diğer yıllar ≈0. **Yahoo açılışı 2008 öncesi kullanılamaz; 2015–2016 dikkat.**
