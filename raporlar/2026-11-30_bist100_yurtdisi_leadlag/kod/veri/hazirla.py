"""Panelleri üretir: veri/panel_gunluk.parquet, veri/panel_saatlik.parquet, veri/zaman_tablosu.csv; kalite özetini BASE/kalite.json'a yazar.
Çalıştırma: python3 -I hazirla.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import zaman, ortak

FOR = ["^GSPC", "^NDX", "^DJI", "^RUT", "^VIX", "ES=F", "NQ=F", "YM=F", "RTY=F", "EEM", "TUR", "EWZ", "EZA", "EPOL", "GREK", "EWW",
       "FXI", "VGK", "^GDAXI", "^STOXX50E", "^STOXX", "^FTSE", "^FCHI", "FTSEMIB.MI", "^IBEX", "^N225", "^KS11", "^TWII", "^AXJO",
       "^HSI", "000001.SS", "^NSEI", "^BVSP", "^MXX", "BZ=F", "GC=F", "DX-Y.NYB", "^TNX", "TRY=X"]
H1 = ["ES=F", "NQ=F", "YM=F", "RTY=F", "^GSPC", "^NDX", "EEM", "TUR", "^VIX", "^GDAXI", "^STOXX50E", "^FTSE", "^FCHI", "^N225", "^KS11",
      "^HSI", "000001.SS", "^NSEI", "^TWII", "^AXJO", "BZ=F", "GC=F", "DX-Y.NYB", "^TNX", "^BVSP", "^MXX", "TRY=X", "XU100.IS", "XU030.IS"]
Q = {}

# ---------- BIST ----------
b = {}
for s, k in [("XU100.IS", "XU100"), ("XU030.IS", "XU030"), ("XBANK.IS", "XBANK")]:
    d = ortak.load_daily(s); b[k] = d
    Q[f"{k}_tatil_kopya_atilan"] = d.attrs["n_tatil_kopya"]
x = b["XU100"]
# C1: 2023-02-08 işlemleri iptal edildi -> takvimden at; 02-07 -> 02-15 tek pencere
cal = x.index[x.index != pd.Timestamp("2023-02-08")]
bt = zaman.bist_times(cal)
G = pd.DataFrame(index=cal); G.index.name = "d"
for k in ["XU100", "XU030"]:
    d = b[k].reindex(cal)
    for c in "ohlc": G[f"{k}_{c.upper()}"] = d[c]
    pc = d["c"].shift(1)
    G[f"{k}_gap"] = np.log(d["o"] / pc); G[f"{k}_id"] = np.log(d["c"] / d["o"]); G[f"{k}_cc"] = np.log(d["c"] / pc)
    stale = (d["o"] == pc) | (d["o"] == d["c"])
    G[f"{k}_bayat_acilis"] = stale
    G[f"{k}_islem_yok"] = (d["c"] == pc)  # C1: C == önceki C
    # aşırı değer: rejime bağlı simetrik eşik (2020-03-13 öncesi ±%20, sonrası ±%10; endeks için yalnız bayrak)
    pre = cal < pd.Timestamp("2020-03-13")
    up = np.where(pre, np.log(1.20), np.log(1.10)); dn = np.where(pre, np.log(0.80), np.log(0.90))
    G[f"{k}_asiri"] = (G[f"{k}_cc"] > up) | (G[f"{k}_cc"] < dn) | (G[f"{k}_gap"] > up) | (G[f"{k}_gap"] < dn)
    yr = G.groupby(cal.year)
    Q[f"{k}_bayat_acilis_oran_yil"] = yr[f"{k}_bayat_acilis"].mean().round(3).to_dict()
    Q[f"{k}_O_eq_prevC_oran_yil"] = (d["o"] == pc).groupby(cal.year).mean().round(3).to_dict()
    Q[f"{k}_asiri_gunler"] = [str(t.date()) for t in G.index[G[f"{k}_asiri"]]]
Q["XU100_XU030_cc_fark_gt3pct"] = [str(t.date()) for t in G.index[(G["XU100_cc"] - G["XU030_cc"]).abs() > 0.03]]
sp = b["XU100"].loc["2020-07-20":"2020-07-31", "c"]
Q["XU100_2020_07_27_cevresi"] = {str(k.date()): round(v, 2) for k, v in sp.items()}
# eksik günler: hafta içi olup veri olmayan günler (resmi tatiller dahil) yıl yıl + 4 günden uzun boşluklar
wd = pd.bdate_range(cal[0], cal[-1]); miss = wd.difference(cal)
Q["XU100_haftaici_eksik_yil"] = pd.Series(1, index=miss).groupby(miss.year).sum().to_dict()
gaps = pd.Series(cal[1:] - cal[:-1], index=cal[1:]); Q["XU100_5gun_ustu_bosluk"] = {str(k.date()): v.days for k, v in gaps[gaps > pd.Timedelta(days=5)].items()}
Q["XU030_XU100_takvim_farki"] = [str(t.date()) for t in b["XU030"].index.symmetric_difference(cal) if t >= cal[0]][:30]
G["kesim_utc"] = bt["kesim_utc"]; G["kapanis_utc"] = bt["kapanis_utc"]; G["seans_dogrulandi"] = bt["seans_dogrulandi"]

# ---------- yurt dışı pencereler ----------
kes = bt["kesim_utc"].values.astype("datetime64[ns]"); kap = bt["kapanis_utc"].values.astype("datetime64[ns]")
unver = cal < zaman.UNVERIFIED_BEFORE
zt = []
for s in FOR:
    d = ortak.load_daily(s)
    r = d["r"].iloc[1:]; t = d["close_utc"].iloc[1:].values.astype("datetime64[ns]")
    i = np.searchsorted(kes, t, side="right") - 1          # kesimi <= t olan son BIST günü
    in_day = (i >= 0) & (t <= kap[np.clip(i, 0, None)])
    j_on = i + 1                                          # aksi halde sonraki günün gece penceresi
    # doğrulanmamış dönemde kesime 45 dk yakın 'gece' kapanışı -> bilinmiyor -> gün-içi sayılır
    jj = np.clip(j_on, 0, len(cal) - 1)
    near = (s not in zaman.EXEMPT_NEAR) & (~in_day) & (j_on < len(cal)) & unver[jj] & ((kes[jj] - t) < np.timedelta64(int(zaman.MARGIN_UNVERIFIED.total_seconds() // 60), "m"))
    tgt_day = np.where(in_day, i, np.where(near, jj, -1)); tgt_on = np.where(~in_day & ~near & (j_on < len(cal)), j_on, -1)
    nm = s
    on = pd.Series(r.values).groupby(tgt_on).agg(["sum", "count", "size"]); dy = pd.Series(r.values).groupby(tgt_day).agg(["sum", "count", "size"])
    on = on[on.index >= 0]; dy = dy[dy.index >= 0]
    def put(agg, suf):
        v = pd.Series(np.nan, index=cal); n = pd.Series(0, index=cal)
        ok = agg["count"] == agg["size"]                    # pencerede NaN getiri varsa NaN
        v.iloc[agg.index[ok]] = agg["sum"][ok].values; n.iloc[agg.index] = agg["size"].values
        v[(n == 0)] = 0.0
        first = cal[cal >= d.index[1]][0] if (cal >= d.index[1]).any() else cal[-1]
        v[cal <= first] = np.nan
        G[f"{nm}_{suf}"] = v; G[f"{nm}_n_{suf}"] = n.astype("int16")
    put(on, "on"); put(dy, "day")
    G[f"{nm}_n_unk"] = pd.Series(0, index=cal).add(pd.Series(near.astype(int)).groupby(jj).sum().reindex(range(len(cal)), fill_value=0).values, fill_value=0).astype("int16")
    # sınıf (son 2 yıl çoğunluğu)
    rec = cal >= pd.Timestamp("2024-11-05")
    tr = t[-500:]; ii = np.searchsorted(kes, tr, side="right") - 1
    inday = (ii >= 0) & (tr <= kap[np.clip(ii, 0, None)])
    kd = kap[np.clip(ii, 0, None)].astype("datetime64[D]")
    after = (~inday) & (tr.astype("datetime64[D]") == kd)   # BIST kapanışıyla aynı UTC gününde -> kapanıştan sonra; ertesi gün -> açılıştan önce
    cls = "seans içinde" if inday.mean() > 0.5 else ("kapanıştan sonra" if after.mean() > 0.5 else "açılıştan önce")
    cu = d["close_utc"]
    yz = cu[(cu.index.month == 7) & (cu.index.year == 2026)]; ks = cu[(cu.index.month == 1) & (cu.index.year == 2026)]
    bors, tz, rules = zaman.TAB[s][:3]
    zt.append({"sembol": s, "borsa": bors, "tz": tz, "yerel_kapanis": "; ".join(f"{a}+ {h}" for a, h in rules),
               "utc_kapanis_yaz": yz.iloc[0].strftime("%H:%M") if len(yz) else "", "utc_kapanis_kis": ks.iloc[0].strftime("%H:%M") if len(ks) else "",
               "bist_sinif": cls, "ilk_tarih": str(d.index[0].date()), "son_tarih": str(d.index[-1].date()), "n": len(d),
               "sigma_atilan": int((d["bayrak"] == "sigma").sum()), "roll_duzeltilen": int((d["bayrak"] == "roll").sum()),
               "tatil_kopya": d.attrs["n_tatil_kopya"], "n_bilinmiyor_gun": int(near.sum())})
G.to_parquet(os.path.join(ortak.VERI, "panel_gunluk.parquet"))

# ---------- zaman tablosu + doğrulama korelasyonları ----------
Z = pd.DataFrame(zt)
for s in ["XU100.IS", "XU030.IS", "XBANK.IS"]:
    d = b[s[:5]]; cu = d["close_utc"]
    Z = pd.concat([Z, pd.DataFrame([{"sembol": s, "borsa": "Borsa İstanbul", "tz": "Europe/Istanbul", "yerel_kapanis": "2000+ 17:40 (dogrulanmadi); 2015-11-30+ 18:10",
                                     "utc_kapanis_yaz": "15:10", "utc_kapanis_kis": "15:10", "bist_sinif": "BIST", "ilk_tarih": str(d.index[0].date()),
                                     "son_tarih": str(d.index[-1].date()), "n": len(d)}])])
v = pd.read_csv(os.path.join(ortak.BASE, "dogrulama_h1.csv"))
v = v.set_index("sym")[["corr0_yaz", "corr0_kis", "medbp0_yaz", "medbp0_kis"]].add_prefix("h1_")
Z = Z.merge(v, left_on="sembol", right_index=True, how="left")
vm = pd.read_csv(os.path.join(ortak.BASE, "dogrulama_m5.csv")).set_index("sym")[["corr0_yaz", "corr0_kis"]].add_prefix("m5_")
Z = Z.merge(vm, left_on="sembol", right_index=True, how="left")
Z.to_csv(os.path.join(ortak.VERI, "zaman_tablosu.csv"), index=False)

# ---------- saatlik panel ----------
days = cal[cal >= pd.Timestamp("2023-12-01")]
prev = pd.Series(cal, index=cal).shift(1).reindex(days)
U = lambda dts, hh, mm: pd.DatetimeIndex(dts).tz_localize("UTC") + pd.Timedelta(hours=hh, minutes=mm)
grid = [(f"p{h:02d}00", prev.values, h, 0) for h in range(15, 24)] + [(f"{h:02d}00", days, h, 0) for h in range(0, 16)] + [("0630", days, 6, 30), ("0650", days, 6, 50)]
S = {}; STALE = {}
for s in H1:
    ser = ortak.bar_series(s, "h1")
    for lab, dts, hh, mm in grid:
        tg = U(dts, hh, mm); sn = ortak.snap(s, tg, series=ser)
        px = sn["px"].values.copy()
        if s in zaman.H24:  # 24 saat piyasa: hafta sonu dışında 6 saatten eski fiyat = Yahoo veri boşluğu ya da tatil -> NaN (muhafazakâr)
            wk = ((tg.dayofweek == 4) & (tg.hour >= 21)) | (tg.dayofweek == 5) | ((tg.dayofweek == 6) & (tg.hour < 23)) | ((tg.dayofweek == 0) & (sn["age_min"].values < 60 * 54))
            bad = (sn["age_min"].values > 360) & ~np.asarray(wk)
            px[bad] = np.nan; STALE[s] = STALE.get(s, 0) + int(bad.sum())
        S[f"{s}@{lab}"] = np.log(px)
        if s in ("XU100.IS", "XU030.IS") and lab in ("p1500", "0700", "1500"):
            S[f"{s}@{lab}_yas_dk"] = sn["age_min"].values
H = pd.DataFrame(S, index=days); H.index.name = "d"
H.to_parquet(os.path.join(ortak.VERI, "panel_saatlik.parquet"))
# XU100 saatlik: kış aylarında 14:30 barı eksik mi
xs = ortak.raw("XU100.IS", "h1"); lab = xs.index.strftime("%H:%M"); dd = xs.index.tz_localize(None).normalize()
has = pd.Series(lab == "14:30", index=dd).groupby(level=0).any()
Q["XU100_h1_1430_bar_eksik_gun_ay"] = (~has).groupby(has.index.strftime("%Y-%m")).sum().loc[lambda z: z > 0].to_dict()
Q["XU100@1500_yas_ge30dk_oran"] = float((H["XU100.IS@1500_yas_dk"] >= 30).mean())
Q["H24_bayat_NaN_hucre"] = STALE
json.dump(Q, open(os.path.join(ortak.BASE, "kalite.json"), "w"), ensure_ascii=False, indent=1, default=str)
print("gunluk", G.shape, "saatlik", H.shape)
print(Z[["sembol", "utc_kapanis_yaz", "utc_kapanis_kis", "bist_sinif", "ilk_tarih", "n", "sigma_atilan", "roll_duzeltilen", "tatil_kopya", "n_bilinmiyor_gun", "h1_corr0_yaz", "h1_corr0_kis"]].to_string())
