araç: 17/25

**A. Yöntem itirazları**

1. **Vergi TL üzerinden, marj altın (has) üzerinden hesaplanıyor; ikisi karışmış.** | Marjı satışa uygulamak, stok güncel fiyattan yenilendiği sürece doğru. Ama vergi TL ve tarihî maliyetle hesaplanır, 2025–2027'de enflasyon düzeltmesi de yok. Gram TL olarak yükselince stokta kâğıt üstünde kâr oluşur ve vergilenir. Gram %30 artarsa 3 kg stokta 5,4 milyon TL vergilenebilir kazanç çıkar, ek vergi yaklaşık 1,95 milyon TL olur. Zayıf talepte ayda 1 kg satışın vergi sonrası yıllık işletme kârı ise 0,73 milyon TL. Altın düşünce zarar vergiden düşülür. | Altının TL değişimi için parametre ekle; vergi `gelir_vergisi(kâr + stok×Δfiyat)` (satır 70–71). | https://kpmgvergi.com/yayinlar/mali-bultenler/vergi/enflasyon-duzeltmesinin-sartlari-olussa-dahi-2025-2026-ve-2027-yillarinda-uygulanmayacagina-iliskin-yasal-duzenleme-resmi-gazete-de-yayimlandi/3343
2. **KDV özel matrahı, POS komisyonu ve Bağ-Kur primi yok.** | Üçü birlikte küçük dükkânda zayıf talepteki başa başı ayda 641 g'dan yaklaşık 1.037 g'a çıkarır. Ayda 1 kg satışta kâr zayıf talepte 79 binden −5 bin TL'ye, normalde 195 binden 91 bin TL'ye iner. | Satır 22: bilezik, takı ve çeyrek marjı ÷1,2 (KDV marj üzerinden %20, P9; gram istisnası doğrulanmadı). Satır 39: POS ayrı parametre (kart payı × oran). TCMB Aralık 2026 azami komisyon: kredi kartı peşin %3,39, banka kartı %1,04, BSMV hariç. Denemede kart payı %30, oran %2 (VARSAYIM). Bir habere göre Nisan 2026'dan beri kuyumcuda nakit yok (uygulandığı doğrulanmadı); doğruysa kart payı yüksek. Bağ-Kur ayda 11.808 TL (indirimli 10.157). | tcmb.gov.tr Aralık 2026 azami oranlar PDF; https://www.gzt.com/ekonomi/kuyumcudan-nakitle-altin-aliminda-son-tarih-ekonomi-haberleri-4000758 (7.1.2026); https://www.tahanci.av.tr/bagkur-primi-ne-kadar/
3. **"Yatırıma yıllık getiri" yanıltıcı.** | Oran sahibin emeğini içeriyor. Usta maliyeti (67 bin TL) düşülünce 1 kg satışta getiri normalde %8,1'den %5,5'e, zayıfta %3,6'dan %0,6'ya iner. Altın getirisi zaten senin; sütun aslında "altın tutmaya göre ek getiri", ama bunu söylemiyor. | Sütunu böyle yeniden tanımla, sahibin emeğini düş. Kurulum için TL alternatifi ekle (mevduat doğrulanmadı; TCMB referans oranı yıllık %42,27). | TCMB PDF
4. **Müşteriden altın geri alma (bozdurma) ve hurda modelde yok.** | Geliri artırır, büyüklüğü belli değil. Tek blog hurda marjını %2–6 veriyor (düşük güven), payını vermiyor. | Bozdurma hacmi parametresi ekle, duyarlılık olarak göster. | https://adaptedijital.com/kuyumculuk-taki/kuyumcu-kar-marji/
5. **Döviz bürosu hesabı eksik.** | "Hacim × makas ÷ 2" yalnızca alış ve satış dengeliyse doğru; değilse fazla Kapalıçarşı'da kapatılır (yarım makas ve kur riski). BSMV müşteriye yansıtılmazsa B grubunun başa baş hacmi 271 milyon TL'den 667 milyon TL'ye çıkar. İzin ücreti %10 reel faizle anüiteye (eşit taksit) çevrilirse 338 milyon, ikisi birlikte 833 milyon TL. | Satır 82–98: net marj `makas/2 − 0,002/2 × yansıtılmayan pay`; 120'ye bölme yerine anüite; sermayenin fırsat maliyetini ekle. Devirde alıcı ücreti yeniden ödediği için iznin satış değeri sıfıra yakın. | V3 #7; P7 #18
6. **Maaşlar "net" kabul edilmiş.** | Kaynak net/brüt belirtmiyor (V3 #14); brütse usta 67 değil ~57 bin TL. 35 bin TL'lik "diğer"e 18 milyon TL stoğun sigortası sığmayabilir. | Satır 31–33, 39: aralık ver. | V3

**B. Rapor itirazları**

1. **Kısa yanıt 2 tablolarla çelişiyor.** | "Yarım kilonun altında zarar" deniyor, ama zayıf talepte başa baş 641 g ve 500 g'da −31 bin TL. Doğrusu "2026 koşullarında ~640 g altında"; A2 ile ~1 kg. "Ne yapmalıyım 2"deki "günde 25 g" ~40 g olur. | model_sonuc.md
2. **Kısa yanıt 3'teki 270–410 milyon TL BSMV'yi içermiyor** ve tek bir günün mahalle büro makasına dayanıyor. | Belirt ya da A5 aralığını ver. |
3. **Kaynağın söylediğinden fazlası.** | "Bankalarda ortalama %3,4" tek bir örnek (V3 #6). "Büro sayısı azalıyor" için tek veri var (2020'de 851; 2021'de 852 büro protestoya katıldı), azalma kanıtı yok. Maaşlar kaynakta "net" denmiyor. "Gram ve çeyreğe kaydı [13]" ifadesinde [13] yalnızca "yatırım ürünlerinde kayıp sınırlı" diyor; kayma ifadesi [18]'de var. |
4. **"Altın cinsinden sermayen korunur" ifadesi riski küçük gösteriyor.** | Açık yazılmalı: bu iş paranın ~%90'ını altına yatırmak artı bir işletme kârı. A1'deki stok vergisi buraya. |
5. **Yanıtlanmayan yönler.** | A/B için kâr tablosu yok (yalnız başa baş); şahıs–şirket sayısal karşılaştırması, ilk yılların düşük satışı ve devren alma incelenmemiş. |
6. **"Ne yapmalıyım" eksik.** | Ekle: bankadan POS teklifi al ve kart/IBAN payını tahmin et; Bağ-Kur'u hesaba kat; stok vergisini mali müşavirle konuş (madde 6). |

**C. Hedefli kontrol**

Bozdurma/hurdanın gelirdeki payı: bulunamadı. Tek kaynak bir blog (23.10.2026): hurda marjı "%2-6 bandına iner", "ciroyu büyütür ama ortalama marjı aşağı çeker"; pay yok (A4 URL). Mahalle kuyumcusunun aylık satış hacmi: bulunamadı (P9 ile aynı).

**D. Genel hüküm**

Bu hâliyle teslim edilemez; şart olanlar: A1 stok vergisi, A2 (KDV, POS, Bağ-Kur) ile tabloların yeniden çalıştırılması, A3 getiri tanımı, A5 BSMV ve anüite, B1 tutarsızlığı.
