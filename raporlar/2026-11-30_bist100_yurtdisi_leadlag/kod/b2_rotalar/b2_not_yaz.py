"""B2 notunu ve şema satırlarını sonuç CSV'lerinden üretir (elle sayı aktarımı yok).
Çalıştır: python3 -I b2_not_yaz.py"""
import os, json
import numpy as np, pandas as pd
KOK = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag"; RES = os.path.join(KOK, "ek", "b2_res")
R = pd.read_csv(os.path.join(RES, "b2_aile30.csv")); SL = pd.read_csv(os.path.join(RES, "b2_kesitler_dolum.csv"))
R5 = pd.read_csv(os.path.join(RES, "b2_r5_gosterim.csv")); SP = pd.read_csv(os.path.join(RES, "b2_spot_bilgi.csv"))
SE = pd.read_csv(os.path.join(RES, "b2_tur_kur_duyarlilik.csv")); KE = pd.read_csv(os.path.join(RES, "b2_kesif_ailesi.csv"))
M = json.load(open(os.path.join(RES, "b2_meta.json"))); BT = pd.read_csv(os.path.join(RES, "b2_birim_testi_sizma.csv"), index_col=0)


def f(x, d=1):
    if x is None or (isinstance(x, float) and not np.isfinite(x)): return "–"
    return f"{x:.{d}f}".replace(".", ",")


TGT = {"id": "açılış→uzlaşma", "s2o": "uzlaşma→açılış+1", "s2s1": "uzlaşma→uzlaşma+1", "s2s3": "uzlaşma→uzlaşma+3"}
R = R.merge(SL[["id", "net10_acilis_oncesi_2022-09-23", "net10_acilis_seansi_2022-09-23+", "net10_olaysiz", "dolum_kapanis_net10"]], on="id")
R["rand_bps"] = (2 * R.long_share_all - 1) * R.always_long_bps_all
L = ["| # | rota | sinyal | işlem | c | n IS/OOS | t IS | t OOS | net10 IS | net10 OOS | başabaş | RW p | seçildi | Holm p | etiket |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for _, r in R.iterrows():
    sig = r.signal + (" (t−1, bayat)" if r.id in ("T15", "T16", "T17", "T18") else "") + (" karşı" if r.route == "R1K" else "")
    L.append(f"| {r.id} | {r.route} | {sig} | {TGT[r.target]} | {f(r.c)} | {int(r.n_is)}/{int(r.n_oos)} | {f(r.t_is,2)} | {f(r.t_oos,2)} | "
             f"{f(r.net10_is)} | {f(r.net10_oos)} | {f(r.breakeven_bps_all)} | {f(r.rw_p2,2)} | {'evet' if r.selected else '–'} | "
             f"{f(r.holm_p,2) if r.selected else '–'} | {'kullanılamaz' if not str(r.etiket).startswith('aday') else r.etiket} |")
T30 = "\n".join(L)

sel = R[R.selected]
LS = ["| # | IS t | OOS t | OOS tek yönlü p | Holm p | OOS net10 | ön/son açılış net10 | tv OOS yıl + | geçen kriter |", "|---|---|---|---|---|---|---|---|---|"]
for _, r in sel.iterrows():
    LS.append(f"| {r.id} {r.signal} c{f(r.c)} | {f(r.t_is,2)} | {f(r.t_oos,2)} | {f(r.p1_oos,3)} | {f(r.holm_p,2)} | {f(r.net10_oos)} | "
              f"{f(r['net10_acilis_oncesi_2022-09-23'])} / {f(r['net10_acilis_seansi_2022-09-23+'])} | {f(100*r.tv_oos_pos_share,0)}% | {int(r.n_kriter)}/7 |")
TS = "\n".join(LS)

L5 = ["| sürüm | n | brüt bps/işlem | t | isabet | net10 bps | her gün uzun bps | yıllık log % (brüt / net10) |", "|---|---|---|---|---|---|---|---|"]
for _, r in R5.iterrows():
    L5.append(f"| {r.surum.strip()} | {int(r.n)} | {f(r.gross_bps)} | {f(r.t,2)} | {f(100*r.hit,0)}% | {f(r.net10_bps)} | {f(r.always_long_bps)} | {f(r.yillik_log_pct)} / {f(r.yillik_log_net10_pct)} |")
T5 = "\n".join(L5)

sp = SP.pivot_table(index="id", columns="surum", values=["gross_bps", "t", "zamanlama_bps", "tv_yil_pozitif", "t_oos"])
LP = ["| # | spot sinyal / işlem | brüt bps (ham → TL taşıması düşülmüş) | t (ham → düşülmüş) | OOS t | zamanlama bps | yıl + |", "|---|---|---|---|---|---|---|"]
for _, r in R.iterrows():
    q = sp.loc[r.id]
    lab = SP[(SP.id == r.id)].label.iloc[0]
    LP.append(f"| {r.id} | {lab} | {f(q[('gross_bps','ham')])} → {f(q[('gross_bps','faiz_dusulmus')])} | {f(q[('t','ham')],2)} → {f(q[('t','faiz_dusulmus')],2)} | "
              f"{f(q[('t_oos','faiz_dusulmus')],2)} | {f(q[('zamanlama_bps','faiz_dusulmus')])} | {f(100*q[('tv_yil_pozitif','faiz_dusulmus')],0)}% |")
TP = "\n".join(LP)

g = lambda i, c: R.set_index("id").loc[i, c]
r5 = R5.set_index(R5.surum.str.strip())
k = M["kapasite"]; ke_min = KE.sort_values("p2").iloc[0]
cap_tl = k["cap10_tl_med"] / 1e6
txt = f"""# B2 · Günlük rotalar: doğrulayıcı aile (30 test, F_XU030), R5 gösterimi, spot bilgi

_30.11.2026 · şartname YONTEM_v2 (DONDURULDU) · kod `kod/b2_rotalar/` · sonuçlar `ek/b2_res/` · yatırım tavsiyesi değildir_

## Kısa sonuç
- **Kullanılabilir kural yok; aday da yok.** IS'te 4 varyant seçildi ({", ".join(sel.id)}); OOS'ta hiçbiri anlamlı değil (OOS t {f(sel.t_oos.min(),2)}–{f(sel.t_oos.max(),2)}, Holm p ≥ {f(sel.holm_p.min(),2)}). Kural kartı yazılmadı.
- Romano–Wolf (iki yönlü, dairesel kaydırma, {M['B']} tekrar) en küçük p: {R.loc[R.rw_p2.idxmin(),'id']} {f(R.rw_p2.min(),2)}. Tek yönlü sürümde T10 {f(g('T10','rw_p1'),3)}, T09 {f(g('T09','rw_p1'),3)}; ikisi de OOS'ta çöktü.
- **ES gece artığı açılıştan sonra kalıntı taşımıyor** (T01/T02 tam dönem t {f(g('T01','t_all'),2)}/{f(g('T02','t_all'),2)}, OOS {f(g('T01','t_oos'),2)}/{f(g('T02','t_oos'),2)}). Önceki bulguyla uyumlu.
- **Aykırı sonuç (gizlenmedi):** Fung-Lam-Lam karşı kuralı (T27–T30) ters işaret verdi. Gap'e karşı işlem işlem başına {f(g('T29','gross_bps_all'))} bps brüt kaybettirdi (yön t {f(g('T29','t_all'),2)}); yani gap gün içinde dönmedi, hafifçe sürdü. Bu, ön kayıtlı işarete göre "doğru işaret" değil; IS'te seçilemez. Devam yönlü kural sonradan bakıldığı için yalnız gözlemdir. OOS'ta t {f(g('T29','t_oos'),2)}, yani zayıf. dev ile yalnız gap neredeyse aynı: ES'nin ima ettiği gap'ten sapma ek bilgi taşımıyor.
- **ASIA_on'un IS gücü eski açılış mekanizmasına bağlı.** 2022-09-23 öncesi açılış = ilk sürekli işlem (06:30 UTC). O dönemde net10 {f(g('T09',"net10_acilis_oncesi_2022-09-23"))}/{f(g('T10',"net10_acilis_oncesi_2022-09-23"))} bps; açılış seansından sonra {f(g('T09',"net10_acilis_seansi_2022-09-23+"))}/{f(g('T10',"net10_acilis_seansi_2022-09-23+"))} bps. Spot sürümde (müzayede açılışı, spot τ) t yalnız {f(sp.loc['T09',('t','ham')],2)}/{f(sp.loc['T10',('t','ham')],2)}.

## Uygulama ve yorum kararları (belgelenmiş)
1. **Sızma birim testi geçti** ({int((BT.deger.astype(str)=='True').sum())-1}/{len(BT)-1} kontrol, `b2_birim_testi_sizma.csv`). D0 sonrasını bozmak D0 ve öncesindeki sinyali ve z'yi değiştirmiyor. D0 günü açılıştan sonra öğrenilen veriyi bozmak R1 sinyalini değiştirmiyor. β: geçmiş 250 geçerli gözlem (en az 120), s < D. σ: aynı, o gün hariç.
2. **Kur (TUR_res):** F_USDTRY ön vade uzlaşma getirisi + taşıma. Taşıma aynı günün iki vadesinden çıkarıldı: ln(F₂/F₁)/gün farkı, 10 günlük medyan, bir gün gecikmeli. Medyan yıllık %{f(M['usdtry_carry_yillik_medyan_pct'])}. TLREF/politika faizi indirilmedi, çünkü vade yapısı aynı bilgiyi piyasadan veriyor. Duyarlılık için TRY=X panel satırı D kullanıldı (00:00 UTC, TUR penceresiyle örtüşür). Sonuç değişmedi: TUR testlerinin hiçbiri iki kaynakta birden t ≥ 2 değil (`b2_tur_kur_duyarlilik.csv`). T26 tam dönem t {f(g('T26','t_all'),2)} iken TRY=X ile {f(SE.set_index('id').loc['T26','t'],2)}.
3. **Vadeli ASIA_on:** Tayvan ve Sidney her zaman, Tokyo 2024-11-05 öncesi. **Seul hiç alınmadı.** KOSPI 2016-08-01'den beri 15:30 KST (06:30 UTC) kapanıyor; vadeli τ (06:20, öncesinde 06:30) anında bilinmiyor. Şartnamedeki "2024-11-05'ten beri Seul yok" ifadesi Seul için ileriye bakma yaratırdı. Spot τ (06:40) dört piyasayı da içerir.
4. **R4 "t−2..t":** Panel satırları t−2..t, yani uzlaşma t'de bilinen son üç gece. §1'deki ES_res_t (ABD t kapanışı) uzlaşma t'de bilinmiyor.
5. Yurt dışı kapanış olmayan pencerede (ABD tatili) sinyal NaN; −β·XU100_cc kalıntısı sahte sinyal üretmesin diye.
6. **İşlemler:** pos = e·sign(z)·1{{|z|>c}}. e = +1, karşı kuralda −1. Örtüşmeyen işlem; h = 3'te açgözlü seçim. Çok günlü tutuşta D+1..D+3 aynı kontrat olmalı (roll atlanır). 2023-02-08…14 (işlem yok) ve {M['yarim_gun_sayisi']} yarım gün dışlandı. Yarım günlerde F hacmi normalin medyan %{f(100*M['yarim_gun_qty_orani_medyan'],0)}'ü; bu, arife takvimini doğruluyor.
7. **İstatistik:** HAC (Newey–West) gecikmesi = ufuk, işlem düzeyinde. RW ana p iki yönlü (muhafazakâr); tek yönlü de CSV'de. BH ikincil: q < 0,10 olan testler {", ".join(R.loc[R.bh_q2<0.10,'id']) or 'yok'} (q {f(R.bh_q2.min(),3)}); RW ile aynı tablo, OOS'ta çöküyorlar.
8. **Olay dışlama:** 2018-08, 2021-12, 2023-02, 2025-03-19/21. "2026 fon krizi"nin tarihi şartnamede yok; vekil olarak 2026'nın en büyük 5 |getiri| günü alındı ({", ".join(M['olay_2026_vekil'])}).
9. **Dolum:** Uzlaşma yerine kapanış fiyatıyla sonuçlar `b2_kesitler_dolum.csv`'de. R1'de sonuç değişmiyor (T09/T10 t {f(SL.set_index('id').loc['T09','dolum_kapanis_t'],2)}/{f(SL.set_index('id').loc['T10','dolum_kapanis_t'],2)}). R2/R4'te kapanış fiyatıyla net değerler çok oynuyor (ör. T17 net10 {f(g('T17','net10_all'))} → {f(SL.set_index('id').loc['T17','dolum_kapanis_net10'])}). Anlamlı hâle gelen test yok: R2/R4'te en büyük |t| {f(SL[SL.id.isin(R[R.route.isin(['R2','R4'])].id)].dolum_kapanis_t.abs().max(),2)}. 2022-09 sonrası "ilk sürekli işlem" fiyatı bültende yok (açılış alanı = müzayede fiyatı). Bu yüzden 2022-09 öncesi dönem bu varyantın yerine geçiyor.
10. **Kapasite (R1, açılış seansı, 2022-09-23+):** Medyan os_qty {f(k['os_qty_med'])} kontrat. %10'u ≈ {f(k['cap10_kontrat_med'])} kontrat ≈ {f(cap_tl,2)} mn TL; alt çeyrekte {f(k['cap10_kontrat_p25'])} kontrat. Kontrat ≈ {f(k['kontrat_tl_son']/1e3,1)} bin TL. R2/R4 için uzlaşma penceresi hacmi verisi yok.
11. Bağımsız yeniden üretim ve çürütme turu yapılmadı; OOS'u geçen aday olmadığı için gerekmedi.

## 30 testin tablosu (bps; net10 = brüt − 10 bps gidiş-dönüş; başabaş = tam dönem brüt bps/işlem)
{T30}

Kıyaslar `b2_aile30.csv`'de: her gün uzun (aynı pencere) `always_long_bps_all`, yön isabeti ve taban oranı `hit_all`/`base_hit_all`, en büyük düşüş `mdd10_pct_all`, yıllara göre zamanlama değeri `tv_by_year`. Rastgele long/short kıyası (2p−1)·E[r] her testte {f(R.rand_bps.abs().max(),1)} bps'nin altında.

## IS'te seçilenler ve OOS Holm
{TS}

Hiçbir seçilen test OOS Holm ölçütünü geçmedi. Etiket: 30 testin hepsi **kullanılamaz**. Gerekçe: OOS'ta anlamlı değil ve/veya 10 bps sonrası net ≤ 0. En iyi 10 işlem çıkarılınca OOS net10 {'her testte negatif' if (R.net10_ex_top10_oos<0).all() else 'bazı testlerde pozitif: '+', '.join(R.loc[R.net10_ex_top10_oos>=0,'id'])}.

## R5: kullanıcının ham kuralı (gösterim, işlenemez)
"S&P t günü yükseldiyse BIST t kapanışında al, t+1 kapanışında sat." S&P t günü 20:00/21:00 UTC'de kapanır, BIST ise 15:10 UTC'de. Yani kural, alım anında henüz olmamış bir bilgiyi kullanıyor.

{T5}

Neden harika görünüyor:
- (i) **Getirinin tamamı gece gap'inde.** Spot gap payı +{f(r5.loc['ayrıştırma: aynı günlerin gece/gap payı (kapanış t→açılış t+1)','gross_bps'])} bps (t {f(r5.loc['ayrıştırma: aynı günlerin gece/gap payı (kapanış t→açılış t+1)','t'],1)}, isabet %{f(100*r5.loc['ayrıştırma: aynı günlerin gece/gap payı (kapanış t→açılış t+1)','hit'],0)}). Bu fiyat, S&P'yi öğrendiğiniz anda çoktan oluşmuş oluyor.
- (ii) Bilgiyi öğrendikten sonra işlenebilen kısım, yani açılış t+1 → kapanış, **{f(r5.loc["ayrıştırma: gün-içi payı (açılış t+1→kapanış t+1) = S&P'yi bildikten sonra işlenebilir kısım",'gross_bps'])} bps**. F_XU030'da {f(r5.loc['F ayrıştırma: açılış t+1→uzlaşma t+1 (işlenebilir kısım)','gross_bps'],2)} bps.
- (iii) **Spot getiride TL drift'i var.** Her gün uzun {f(r5.loc['R5 ham: S&P t↑ → XU100 kapanış t→t+1 (İLERİYE BAKAR)','always_long_bps'])} bps/gün. Taşıma (r−q) düşülünce ham kural {f(r5.loc['R5 ham, TL taşıması (r−q) düşülmüş (İLERİYE BAKAR)','gross_bps'])} bps'ye iniyor.
- **Bilinen bilgiyle yapılan bayat sürüm** (S&P t−1): taşıma düşülmüş {f(r5.loc['İşlenebilir bayat, TL taşıması düşülmüş','gross_bps'])} bps, t {f(r5.loc['İşlenebilir bayat, TL taşıması düşülmüş','t'],2)}; F_XU030'da net10 {f(r5.loc['F işlenebilir bayat: S&P t−1↑ → uzlaşma t→t+1','net10_bps'])} bps. Artıklaştırılmış hâli T15/T16'dır; t {f(g('T15','t_all'),2)}/{f(g('T16','t_all'),2)}.

## Spot XU100 (bilgi amaçlı; keşif ailesinde sayıldı)
TL taşıması F_XU030 bazından (r−q) çıkarıldı: ln(F/XU030)/vadeye gün, 20 günlük medyan, bir gün gecikmeli. Yıllık medyanlar: {", ".join(f"{y} %{f(v)}" for y, v in M['kspot_yillik_by_year'].items())}. Baz, teorik değerin altında işlediği için bu oran TLREF'in altında kalabilir; düşülen faiz bu yüzden muhafazakâr değil, iyimser. R1 gün-içidir, faiz düşülmez. Zamanlama = ort pos·(r − yıl ortalaması).

{TP}

## Keşif ailesi
{M['n_kesif']} test (diğer sürücüler 18, spot 30, eşik ızgarası 75). BH q < 0,10 olan yok. En küçük p: {ke_min.label} (t {f(ke_min.t,2)}, OOS t {f(ke_min.t_oos,2)}, q {f(ke_min.bh_q,2)}). Tablo `b2_kesif_ailesi.csv`.

## Dosyalar
`b2_aile30.csv`, `b2_kesitler_dolum.csv`, `b2_tur_kur_duyarlilik.csv`, `b2_r5_gosterim.csv`, `b2_spot_bilgi.csv`, `b2_kesif_ailesi.csv`, `b2_rw_null_t.parquet`, `b2_meta.json`, `b2_birim_testi_sizma.csv`. Yeniden üretim: `python3 -I b2_test_sizma.py && python3 -I b2_calistir.py && python3 -I b2_not_yaz.py` (tohum {M['seed']}).
"""
open(os.path.join(KOK, "ek", "B2_gunluk_rotalar.md"), "w").write(txt)
# şema satırları
out = []
for _, r in R.iterrows():
    rule = f"pos={'+' if r.e>0 else '−'}sign(z)·1{{|z|>{r.c}}}, {TGT[r.target]}"
    out.append(dict(id=r.id, label=r.label, route=r.route, signal=r.signal, rule=rule, n_is=int(r.n_is), n_oos=int(r.n_oos),
                    t_is=round(r.t_is, 2), t_oos=round(r.t_oos, 2), net10_is=round(r.net10_is, 1), net10_oos=round(r.net10_oos, 1),
                    breakeven_bps=round(r.breakeven_bps_all, 1), rw_p=round(r.rw_p2, 3),
                    **({"holm_p": round(r.holm_p, 3)} if r.selected else {}),
                    note=("IS seçildi; " if r.selected else "") + "kullanılamaz"))
json.dump(out, open("/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/b2_schema.json", "w"), ensure_ascii=False)
body = txt.split("## 30 testin")[0] + "\n".join(l for l in txt.split("\n") if not l.startswith("|"))
print("kelime (tablosuz, kabaca):", len([w for l in txt.split("\n") if not l.startswith("|") for w in l.split()]))
