"""Doğrudan test: İş Yatırım ChartData (IndexHistoricalAll, period=60) yaşayan VİOP sözleşmeleri için akşam seansı saatlik
son fiyatlarını veriyor (bar başlangıcı UTC 16-19 = 19:00-23:00 TSİ). Vadesi geçmiş sözleşmelerde boş döner.
Test: bülten T'nin EN YUKSEK/EN DUSUK değerleri (i) T-1 akşamı, (ii) T akşamı saatlik baskılarını kapsıyor mu?
Kural: bir fiyat bültenin [low, high] aralığı dışındaysa o seans o bültene GİRMEMİŞTİR. Kapsama oranı ~%100 değilse dahil değil."""
import sys, os, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import isy_fetch as I
V = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri"
P = pd.read_parquet(f"{V}/viop_endeks_ve_usdtry.parquet"); P["code"] = P["code"].astype(str)
res = []
for code in ["F_XU0301226", "F_XU0300227", "F_XLBNK1226", "F_USDTRY1226"]:
    s = I._get(code, 60, "20250101000000", "20261127235959", tries=2); time.sleep(0.6)
    if not len(s): print(code, "boş"); continue
    s = s.to_frame("px"); s["d"] = s.index.normalize(); s["h"] = s.index.hour
    B = P[P["code"] == code].set_index("date")[["low", "high", "open", "os_price", "close", "settle", "qty"]]
    B = B[B["qty"] > 0]
    cal = B.index
    day = s[s["h"] <= 15]; eve = s[s["h"] >= 16]
    print(code, "ISY saatlik:", s.index.min(), "->", s.index.max(), "akşam bar sayısı:", len(eve), "saatler:", sorted(s["h"].unique()))
    for lab, src, shift in [("gunduz_T", day, 0), ("aksam_T-1", eve, 1), ("aksam_T", eve, 0)]:
        n = ok = 0
        for d, g in src.groupby("d"):
            # hedef bülten: shift=1 -> d'den sonraki ilk bülten günü
            pos = cal.searchsorted(d, side="right" if shift else "left")
            if pos >= len(cal): continue
            T = cal[pos]
            if shift == 0 and T != d: continue
            lo, hi = B.loc[T, "low"], B.loc[T, "high"]
            n += len(g); ok += ((g["px"] >= lo - 1e-9) & (g["px"] <= hi + 1e-9)).sum()
        res.append(dict(code=code, pencere=lab, n_baski=n, aralik_ici_pct=round(100 * ok / max(n, 1), 1)))
    # T bülteni KAPANIS = son gündüz baskısı mı (15:00 UTC barı)?
    last_day = day.groupby("d")["px"].last(); last_all = s.groupby("d")["px"].last()
    j = B.join(last_day.rename("isy_gunduz_son")).join(last_all.rename("isy_aksam_son")).dropna()
    res.append(dict(code=code, pencere="KAPANIS=gunduz son baskı %", n_baski=len(j), aralik_ici_pct=round(100 * (j["close"] == j["isy_gunduz_son"]).mean(), 1)))
    res.append(dict(code=code, pencere="KAPANIS=akşam son baskı %", n_baski=len(j), aralik_ici_pct=round(100 * (j["close"] == j["isy_aksam_son"]).mean(), 1)))
R = pd.DataFrame(res); print(R.to_string(index=False))
