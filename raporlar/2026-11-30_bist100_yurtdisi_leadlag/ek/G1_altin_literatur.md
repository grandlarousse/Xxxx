# G1 - ABD hisse endeksleri ve XAUUSD: literatür notu

araç: 29/35

## Özet

1. **Eşzamanlı korelasyon rejime bağlı ve uzun vadede sıfıra yakın.** Erb & Harvey (2013) 1975-2012 aylık veride altın-S&P 500 korelasyonunu "düşük" bulur; Fisher Investments'a göre 52 haftalık kayan korelasyon son 25 yılda kabaca -0.40 ile +0.40 arasında gidip gelmiştir. WGC: hisseler sert düştüğünde negatif korelasyon güçlenir, hisseler güçlü yükselirken korelasyon pozitifleşebilir (asimetrik). 2024-2026'da pozitif korelasyon raporları var (0.5-0.9 arası rakamlar dolaşıyor, ama pencere ve fiyat/getiri ayrımı belirsiz; doğrulanmadı).

2. **Güvenli liman: kısa ömürlü ve koşullu.** Baur & Lucey (2010): altın, hisseler için ortalamada hedge, aşırı düşüşlerde güvenli liman; ama yalnızca ~15 işlem günü. Şokun ertesi günü altın alan yatırımcı ~15 günde para kaybediyor (hisseler sıçradığı için). Baur & McDermott (2010): ABD ve Avrupa'da güçlü güvenli liman, ama aynı para biriminde (USD) ölçünce özellik zayıflıyor. Erb & Harvey: aylık gözlemlerin %17'si "hisse düştü, altın da düştü" çeyreğinde - güvenilir liman değil. İstisna rejim: likidite/teminat çağrısı şokları (Mart 2020: altın 24 Şub-16 Mar ~%10 düştü; Mart 2026: altın ayda %12 düştü, WGC "kaldıraç azaltma" diyor). Yani en sert, likidite kaynaklı çöküşlerde altın da satılıyor.

3. **Öncülük / fiyat keşfi.** Altının kendi içinde fiyat keşfi NY COMEX vadelisinde (Hauptfleisch, Putniņš & Lucey 2016). Hisse→altın yönünde: Baur & Kuck (2020) 5 dakikalık veride aşırı negatif S&P 500 hareketlerine altının hızlı (aynı 5 dk aralığında) tepki verdiğini, sert günlerde ABD seansı kapandıktan sonra da altının yükselmeye devam ettiğini bulur. Bu, dakikalar içinde fiyatlanan bir tepkidir; saatlik/günlük ölçekte maliyet sonrası kârlı bir öncülük stratejisi raporlayan hakemli çalışma bulunamadı. Gün-içi mevsimsellik (Asya saatlerinde yükseliş, Batı saatlerinde düşüş) yalnızca öğrenci tezi ve piyasa yorumlarında (StoneX 2026) var; hakemli, maliyet sonrası test yok.

4. **2022-2026: reel faiz bağı koptu.** Erb & Harvey 1997-2012'de 10 yıllık TIPS reel getirisi ile reel altın fiyatı korelasyonunu -0.82 bulmuştu (ama uzun İngiltere verisinde -0.31 ve zaman trendi daha iyi açıklıyor). RBC: korelasyon 2022-23'te %3, 2024 sonrası %7. Merkez bankaları 2022-2024'te yılda >1.000 t aldı (2010-21 ortalaması 473 t); 2025'te 863 t (WGC). Altın reel faiz yükselirken de yükseldi.

**Aykırı kanıt:** Yang (2024, PHBS/SSRN WP) altın fiyatının, ihmal edilmiş değişken düzeltmesinden sonra hisse getirilerini anlamlı ve pozitif öngördüğünü (1 gün-1 ay, örneklem dışı dahil) iddia ediyor - ama maliyetli işlem testi yok, hakemsiz. Topluluk backtest'leri (QuantConnect HMM SPY→GLD) 6 yılda iyi, 20 yılda zayıf.

**Hipotez değerlendirmesi:** Büyük ölçüde destekleniyor. İlişki çoğunlukla eşzamanlı, işaret rejime göre değişiyor; yarar hedge ve risk ayarında. Tek nüans: aşırı hisse düşüşüne dakikalar içinde verilen altın tepkisi (Baur & Kuck) gerçek ama çok hızlı ve kalabalık; perakende saatlik/günlük ölçekte istismar edilebilir olduğuna dair kanıt yok.

## İddia defteri

| iddia | kaynak | alıntı/sayı | güven |
|---|---|---|---|
| Altın hisseler için hedge ve aşırı koşullarda güvenli liman | https://econpapers.repec.org/RePEc:bla:finrev:v:45:y:2010:i:2:p:217-229 | "gold is a hedge against stocks on average and a safe haven in extreme stock market conditions" | yüksek |
| Güvenli liman ~15 işlem günü | https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp198.pdf | "Gold is a safe haven for stocks only for 15 trading days after an extreme shock occurred" | yüksek (WP sürümü) |
| Şok sonrası altın alan kaybeder | aynı | "investors who start purchasing gold the day after an extreme negative shock lose money after about 15 trading days" | yüksek |
| USD ölçümü güvenli liman özelliğini zayıflatıyor; 13 ülkenin 7'sinde güçlü liman | https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp310.pdf | "evidence of the strong-form safe haven for seven of the thirteen countries" | orta (arama özeti) |
| Aylık gözlemlerin %17'si hisse ve altın birlikte negatif | https://people.duke.edu/~charvey/Research/Published_Papers/P113_The_golden_dilemma.pdf | "17% of the monthly stock and gold return observations fall in Quadrant 3" | yüksek |
| TIPS reel getirisi-reel altın korelasyonu -0.82 (1997-2012) | aynı | "The correlation between 10-year TIPS real yields and the real price of gold is –0.82." | yüksek |
| Uzun İngiltere örneğinde -0.31 | aynı | "the correlation between real yields and the real price of gold falls to –0.31" | yüksek |
| Fiyat keşfinde NY vadelisi daha büyük rol | https://ideas.repec.org/a/wly/jfutmk/v36y2016i6p564-586.html | NY futures "play a larger role" (1997-2014 gün-içi) | yüksek |
| 5 dk S&P düşüşüne altın hızlı tepki | https://ideas.repec.org/a/eee/finlet/v33y2020ics1544612319301448.html | "extreme negative 5-min S&P500 returns lead to a positive reaction of the gold price" | yüksek |
| Altının negatif korelasyonu satışlarda artar | https://www.gold.org/goldhub/research/gold-strategic-asset-2026-edition/20448 | "gold's negative correlation to equities and other risk assets increases as these assets sell off" | yüksek |
| Yükselen piyasada pozitif korelasyon | aynı | "It can also deliver positive correlation with equities and other risk assets in positive markets" | yüksek |
| 2022 ve 2025 düşüşlerinde altın pozitif | aynı | "gold's performance remained positive" | yüksek (yüzde yok) |
| KFK'da altın +%21 | aynı | "21% in US dollars from December 2007 to February 2009" | yüksek |
| Mart 2020: teminat çağrısı satışı | https://gold.org/goldhub/research/gold-prices-swing-as-markets-sell-off | "forced to sell to meet margin requirements" | yüksek |
| Mart 2020: altın ~%10 düştü (24 Şub-16 Mar) | https://ii.co.uk/analysis-commentary/why-did-safe-haven-gold-fall-value-during-market-sell-ii512586 | ~10% | orta (arama özeti) |
| Mart 2026: altın %12 düştü, 2013'ten beri en kötü ay | https://www.kitco.com/news/article/2026-04-08/dissecting-what-really-happened-and-what-didnt-during-golds-iran-war | "weakest month since June 2013" ; -12%, 4,608 $/oz | yüksek |
| Mart 2026: kaldıraç azaltma, ETF çıkışı 84 t | aynı | "Elevated margin debt relative to market capitalisation probably contributed to widespread equity selling" | yüksek |
| TIPS-altın korelasyonu 1997-2004 %69 | https://www.rbcwealthmanagement.com/en-us/insights/golds-regime-change | "the coefficient of correlation was 69%" (işaret belirtilmemiş, büyüklük) | orta |
| 2022-23 %3, 2024 sonrası %7 | aynı | "with a correlation of just 3%" / "the correlation is 7%" | orta (RBC hesabı) |
| MB alımları 2022-24 >1.000 t; 2010-21 ort. 473 t | aynı | "central banks purchased an average of 473 tons of gold annually" | yüksek |
| 2025 MB alımı 863 t | https://gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025/central-banks | 863t (2024 revize 1,092t) | yüksek (arama özeti) |
| 52 hf kayan korelasyon -0.40/+0.40 bandı | https://www.fisherinvestments.com/en-us/insights/market-commentary/gold-4000-isnt-foretelling-much | "roughly between -0.40 and 0.40 over the past 25 years" | orta |
| 2026'da korelasyon >0.50 (Brooks) | https://www.kucoin.com/news/flash/robin-brooks-gold-and-bitcoin-correlation-surpasses-0-50-safe-haven-status-in-question | >0.50 | düşük (pencere belirsiz) |
| Altın fiyatı hisse getirisini pozitif öngörür (aykırı) | https://english.phbs.pku.edu.cn/uploadfile/2024/0530/20240530100231471.pdf | "gold prices significantly and positively predict stock returns" | orta (hakemsiz WP) |
| Altın tahmin kuralları maliyet sonrası al-tut'u geçmiyor | https://repository.up.ac.za/bitstream/2263/45456/3/Aye_Forecasting_2015.pdf | "does not lead to superior performance relative to ... buy-and-hold" | orta (arama özeti; altının kendi tahmini) |
| Asya saatleri 2026'da +%3.4, ABD saatleri -%28.1 (kümülatif) | https://www.stonex.com/en-gb/news-and-analysis/gold-outlook-asia-buys-the-dip-us-hammers-the-rip-2026-11-16 | 3.4% / 28.1% | düşük (tek yıl, yorum) |
| Gün-içi "şapka" mevsimselliği (doğu saatlerinde yükseliş) | https://research.cbs.dk/en/studentProjects/gold-price-dynamics-around-the-clock/ | "gold appreciating during eastern trading hours" | düşük (öğrenci tezi) |

## Açık kalanlar
- Baur & Kuck (2020) tam metni (gecikme katsayıları) okunmadı.
- 2024-2026 hisse-altın korelasyonu için güvenilir getiri-bazlı sayı yok; G2/hesap ajanı veriden hesaplamalı.
- Hisse→altın öncülüğünün saatlik ölçekte maliyet sonrası testi literatürde bulunamadı; kendi backtest'imizle sınanmalı.
