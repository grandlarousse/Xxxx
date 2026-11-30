"""Bütün ABD hisseleri için öncü -> takipçi taraması (22-30.11.2026).

Soru: ABD'de işlem gören ~5.900 adi hisse/ADR + ~290 ETF + yabancı/vadeli seriler arasında, bir kâğıdın bugünkü
(piyasadan arındırılmış) hareketi, başka bir kâğıdın yarınki (piyasadan arındırılmış) hareketini öngörüyor mu?

Adımlar (python3 kod/tarama_genis.py <adım>):
  hazirla : paneller, getiri, piyasadan arındırılmış ve ölçeklenmiş getiri (Z), işlenebilirlik maskeleri -> veri_genis/*.npy
  tara    : bütün çiftler (öncü x hedef), iki tasarım: A (seçim 2008-2018 / sınama 2019-2026), B (seçim 2019-2022 / sınama 2023-2026)
            ufuk 1 gün (h1) ve 3 gün (h3). Çıktı: ek/backtest/genis/tarama_*.parquet ve OZET.txt
  yuruyen : her yıl başında önceki 4 yılla öncü seç, o yıl işlem yap (2012-2026). Maliyetli, likidite dilimlerine göre.
  endustri: sektör/endüstri içinde büyükten küçüğe yayılım (Hou 2007) bütün evrende.
  guc     : gerçek verinin içine bilinen büyüklükte sahte öncülük ekleyip taramanın onu bulup bulmadığını ölçer.

Tanımlar:
  r      : günlük basit getiri (temettü/bölünme düzeltilmiş); |r| > %50 olan günler veri hatası sayılıp atılır.
  artık  : r - beta * r_SPY (beta: 250 gün, en az 120, 1 gün gecikmeli)
  Z      : artık / (artığın 60 günlük standart sapması, 1 gün gecikmeli)
  öncü   : X_t = Z_t (±5'te kırpılır). ABD dışı seriler kapanışta bilinen haliyle (ortak.hizali_getiri) aynı işlemden geçer.
  hedef  : F_t = Z_{t+1} (h1) ya da (Z_{t+1}+Z_{t+2}+Z_{t+3})/sqrt(3) (h3); ±10'da kırpılır.
  işlenebilir hedef (t günü): ham kapanış >= 5 $ ve 60 günlük medyan dolar hacmi (1 gün gecikmeli) >= 10 mn $.
  öncü uygunluğu (t günü): ABD kâğıdıysa kapanış >= 1 $ ve dolar hacmi >= 1 mn $; ABD dışı seriler her zaman.
  t      : White t = sum(x f) / sqrt(sum(x^2 f^2)); h3'te Newey-West HAC (2 gecikme). İkizler (aynı gün artık korelasyonu > 0,9) dışarıda.
"""
import gc
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as o  # noqa: E402

KOK = o.KOK
VG = os.path.join(KOK, "veri_genis")
CIK = os.path.join(KOK, "ek", "backtest", "genis")
o.VERI = VG  # ortak kütüphane genişletilmiş veriyi okusun
BAS = "2007-01-01"
SON = "2026-11-27"  # 30.11.2026 indirmesinde son çubuk seans içi (yarım gün): dışarıda
TASARIM = {"A": ("2008-01-01", "2018-12-31", "2019-01-01", "2026-12-31"),
           "B": ("2019-01-01", "2022-12-31", "2023-01-01", "2026-12-31")}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------------------------------------ hazırlık
def hazirla():
    os.makedirs(CIK, exist_ok=True)
    m = pd.read_csv(os.path.join(VG, "meta.csv"), keep_default_na=False, na_values={"n": [""]})
    eski = pd.read_csv(os.path.join(KOK, "veri", "meta.csv"), keep_default_na=False)[["sembol", "gruplar"]]
    if "gruplar" not in m.columns:
        m = m.merge(eski, on="sembol", how="left")
        m["gruplar"] = m["gruplar"].fillna("")
        m.to_csv(os.path.join(VG, "meta.csv"), index=False)
    m = m[m.n >= 60].set_index("sembol")
    tk = o.takvim()
    tk = tk[(tk >= BAS) & (tk <= SON)]
    abd = m[m.saat_dilimi == "America/New_York"]
    abd = abd[abd.tur.isin(["EQUITY", "ETF"])]
    kaldiracli = {s for s in abd.index if o.kaldiracli(s)}
    abd_s = sorted(set(abd.index) - kaldiracli)
    dis = sorted(set(m.index) - set(abd.index) - {"SPY"})  # yabancı, vadeli, endeks, kur, kripto
    log("ABD hisse/ETF:", len(abd_s), "| kaldıraçlı (hariç):", len(kaldiracli), "| ABD dışı öncü:", len(dis))

    cols = {"adj": {}, "close": {}, "vol": {}}
    for i, s in enumerate(abd_s + ["SPY"]):
        try:
            d = o.oku(s)
        except Exception:  # noqa: BLE001
            continue
        d = d[d.index >= BAS]
        cols["adj"][s], cols["close"][s], cols["vol"][s] = d["adjclose"], d["close"], d["volume"]
        if i % 1000 == 0:
            log("okunan", i)
        o.oku.cache_clear() if i % 500 == 0 else None
    o.oku.cache_clear()
    adj = pd.DataFrame(cols["adj"]).reindex(tk)
    close = pd.DataFrame(cols["close"]).reindex(tk)
    vol = pd.DataFrame(cols["vol"]).reindex(tk)
    del cols
    gc.collect()
    r = adj.pct_change(fill_method=None)
    r = r.where(r.abs() <= 0.5)
    spy = r["SPY"]
    dv = (close * vol).rolling(60, min_periods=20).median().shift(1)
    hedef_ok = (close >= 5) & (dv >= 10e6)
    oncu_ok = (close >= 1) & (dv >= 1e6)
    # ABD dışı öncüler (kapanışta bilinen haliyle)
    dis_r = {}
    for s in dis:
        try:
            x = o.hizali_getiri(s)
            dis_r[s] = x.reindex(tk)
        except Exception:  # noqa: BLE001
            pass
    o.oku.cache_clear()
    dr = pd.DataFrame(dis_r)
    dr = dr.where(dr.abs() <= 0.5)
    log("paneller hazır:", r.shape, dr.shape)

    def artik_z(R):
        cov = R.rolling(250, min_periods=120).cov(spy)
        var = spy.rolling(250, min_periods=120).var()
        beta = cov.div(var, axis=0).shift(1)
        res = R - beta.mul(spy, axis=0)
        sd = res.rolling(60, min_periods=40).std().shift(1)
        return res / sd

    Z = artik_z(r.drop(columns=["SPY"]))
    Zd = artik_z(dr)
    log("Z hazır")
    abd_cols = list(Z.columns)
    np.save(os.path.join(VG, "Z_abd.npy"), Z.values.astype(np.float32))
    np.save(os.path.join(VG, "Z_dis.npy"), Zd.values.astype(np.float32))
    np.save(os.path.join(VG, "hedef_ok.npy"), hedef_ok[abd_cols].values)
    np.save(os.path.join(VG, "oncu_ok.npy"), oncu_ok[abd_cols].values)
    np.save(os.path.join(VG, "dv.npy"), dv[abd_cols].values.astype(np.float32))
    pd.Series(abd_cols).to_csv(os.path.join(VG, "abd_cols.csv"), index=False)
    pd.Series(list(Zd.columns)).to_csv(os.path.join(VG, "dis_cols.csv"), index=False)
    pd.Series(tk.strftime("%Y-%m-%d")).to_csv(os.path.join(VG, "gunler.csv"), index=False)
    t = abd.reindex(abd_cols)
    ozet = pd.DataFrame({"sembol": abd_cols, "tur": t["tur"].values,
                         "hedef_gun_sayisi": hedef_ok[abd_cols].sum().values,
                         "son_dv_mn": (dv[abd_cols].iloc[-1] / 1e6).round(1).values})
    ozet.to_csv(os.path.join(CIK, "evren.csv"), index=False)
    log("kaydedildi. Hedef olabilen (en az 500 işlenebilir gün):", int((ozet.hedef_gun_sayisi >= 500).sum()))


def yukle():
    Za = np.load(os.path.join(VG, "Z_abd.npy"))
    Zd = np.load(os.path.join(VG, "Z_dis.npy"))
    hok = np.load(os.path.join(VG, "hedef_ok.npy"))
    ook = np.load(os.path.join(VG, "oncu_ok.npy"))
    ac = pd.read_csv(os.path.join(VG, "abd_cols.csv")).iloc[:, 0].tolist()
    dc = pd.read_csv(os.path.join(VG, "dis_cols.csv")).iloc[:, 0].tolist()
    gun = pd.to_datetime(pd.read_csv(os.path.join(VG, "gunler.csv")).iloc[:, 0])
    return Za, Zd, hok, ook, ac, dc, gun


def matrisler(Za, Zd, hok, ook):
    """Öncü matrisi X (T x N) ve hedef matrisleri F1, F3 (T x M) (NaN = gözlem yok). Sonsuz değerler (işlem görmeyen
    günlerde standart sapma 0) NaN yapılır; yoksa kırpma onları +-5'lik sahte sinyale çevirirdi."""
    Za = np.where(np.isfinite(Za), Za, np.nan)
    Zd = np.where(np.isfinite(Zd), Zd, np.nan)
    Xa = np.where(ook, Za, np.nan)
    X = np.concatenate([Xa, Zd], axis=1)
    X = np.clip(X, -5, 5)
    Zs = np.clip(Za, -10, 10)
    F1 = np.full_like(Zs, np.nan)
    F1[:-1] = Zs[1:]
    F3 = np.full_like(Zs, np.nan)
    F3[:-3] = (Zs[1:-2] + Zs[2:-1] + Zs[3:]) / np.sqrt(3)
    F1 = np.where(hok, F1, np.nan)
    F3 = np.where(hok, F3, np.nan)
    return X.astype(np.float32), F1.astype(np.float32), F3.astype(np.float32)


def alt_kume(Za, Zd, hok, ook, ac, dc, min_gun=300):
    """X, F1, F3'ü üretir ve en az `min_gun` gözlemi olan öncü ve hedef sütunlarıyla sınırlar.
    Dönen: X, F1, F3, Zt (hedeflerin aynı gün Z'si), oncu adları, hedef adları, hedef sütun indisleri (ac içinde)."""
    X, F1, F3 = matrisler(Za, Zd, hok, ook)
    oi = np.where((~np.isnan(X)).sum(0) >= min_gun)[0]
    hi = np.where((~np.isnan(F1)).sum(0) >= min_gun)[0]
    oncu = np.array(ac + dc)[oi]
    hedef = np.array(ac)[hi]
    Zt = np.where(np.isfinite(Za[:, hi]), Za[:, hi], np.nan)
    return X[:, oi], F1[:, hi], F3[:, hi], Zt, oncu, hedef, hi


def tara_pencere(X, F, i0, i1, lag=0, min_n=400):
    """Satır aralığı [i0, i1) için bütün çiftlerin White (lag>0 ise düz HAC) t'si. Dönen: n, b, t, rho0 (N x M)."""
    x = X[i0:i1].astype(np.float64)
    f = F[i0:i1].astype(np.float64)
    mx, mf = ~np.isnan(x), ~np.isnan(f)
    f = f - np.nanmean(f, axis=0)
    x0, f0 = np.nan_to_num(x), np.nan_to_num(f)
    n = mx.T.astype(np.float32) @ mf.astype(np.float32)
    pay = x0.T @ f0
    v = (x0 ** 2).T @ (f0 ** 2)
    for k in range(1, lag + 1):
        # Newey-West (Bartlett) ağırlığı: çift düzeyinde varyansın pozitif kalmasını garanti eder. Düz ağırlık (1)
        # bazı çiftlerde varyansı sıfıra yaklaştırıp t'yi 15-25'e şişiriyordu (B tasarımı, h3; 30.11.2026).
        v += 2 * (1 - k / (lag + 1)) * ((x0[k:] * x0[:-k]).T @ (f0[k:] * f0[:-k]))
    sxx = (x0 ** 2).T @ mf.astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = pay / np.sqrt(np.where(v > 0, v, np.nan))
        b = pay / sxx
    t[n < min_n] = np.nan
    return n, b, t


def ayni_gun_korelasyon(X, Za, i0, i1):
    x = np.nan_to_num(X[i0:i1].astype(np.float64))
    z = np.nan_to_num(np.clip(Za[i0:i1], -10, 10).astype(np.float64))
    num = x.T @ z
    den = np.sqrt((x ** 2).sum(0))[:, None] * np.sqrt((z ** 2).sum(0))[None, :]
    with np.errstate(invalid="ignore", divide="ignore"):
        return num / den


# ------------------------------------------------------------------------------------------------ tarama
def tara():
    from scipy.stats import norm

    Za, Zd, hok, ook, ac, dc, gun = yukle()
    X, F1, F3, Zt, oncu, hedef, _ = alt_kume(Za, Zd, hok, ook, ac, dc)
    del Za, Zd
    gc.collect()
    N, M = len(oncu), len(hedef)
    log("öncü:", N, "hedef:", M, "gün:", len(gun))
    idx = lambda d: int(np.searchsorted(gun.values, np.datetime64(d)))  # noqa: E731
    satirlar, kalib = [], []
    for tas, (ib, ie, ob, oe) in TASARIM.items():
        i0, i1, j0, j1 = idx(ib), idx(pd.Timestamp(ie) + pd.Timedelta(days=1)), idx(ob), idx(pd.Timestamp(oe) + pd.Timedelta(days=1))
        rho = ayni_gun_korelasyon(X, Zt, i0, i1)
        for ad, F, lag in (("h1", F1, 0), ("h3", F3, 2)):
            n_is, b_is, t_is = tara_pencere(X, F, i0, i1, lag, min_n=400 if tas == "A" else 300)
            n_os, b_os, t_os = tara_pencere(X, F, j0, j1, lag, min_n=300)
            ikiz = np.abs(rho) > 0.9
            ayni = oncu[:, None] == hedef[None, :]
            gec = ~np.isnan(t_is) & ~np.isnan(t_os) & ~ikiz & ~ayni
            ti, to = t_is[gec], t_os[gec]
            ncift = int(gec.sum())
            p = 2 * (1 - norm.cdf(np.abs(ti)))
            sec = o.bh_fdr(p, 0.10)
            esik = float(np.abs(ti[sec]).min()) if sec.any() else np.nan
            hiz = np.sign(ti) * to  # seçim yönüyle hizalı OOS t
            # kalibrasyon: IS |t| dilimine göre ortalama hizalı OOS t
            for a, z in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
                mm = (np.abs(ti) >= a) & (np.abs(ti) < z)
                if mm.sum():
                    kalib.append(dict(tasarim=tas, ufuk=ad, is_abs_t=f"{a}-{z if z < 99 else '+'}", cift=int(mm.sum()),
                                      ort_hizali_oos_t=round(float(hiz[mm].mean()), 3), oos_ayni_yon_t25_orani=round(float((hiz[mm] >= 2.5).mean()), 4)))
            taban = float((hiz[np.abs(ti) < 1] >= 2.5).mean())
            ozet = dict(tasarim=tas, ufuk=ad, secim=f"{ib}..{ie}", sinama=f"{ob}..{oe}", cift=ncift,
                        is_abs_t_ge4=int((np.abs(ti) >= 4).sum()), beklenen_ge4_normal=round(ncift * 2 * (1 - norm.cdf(4)), 1),
                        bh_secilen=int(sec.sum()), bh_esik_abs_t=round(esik, 2),
                        secilen_oos_tuttu=int((hiz[sec] >= 2.5).sum()),
                        secilen_oos_tuttu_oran=round(float((hiz[sec] >= 2.5).mean()), 4) if sec.any() else np.nan,
                        sansla_beklenen_oran_teorik=0.0062, sansla_beklenen_oran_ampirik=round(taban, 4),
                        secilen_ort_hizali_oos_t=round(float(hiz[sec].mean()), 3) if sec.any() else np.nan)
            satirlar.append(ozet)
            log(ozet)
            # en güçlü çiftleri ve seçilenleri kaydet
            ii, jj = np.where(gec)
            keep = (np.abs(ti) >= 3.5) | (np.abs(to) >= 4) | sec
            df = pd.DataFrame({"oncu": oncu[ii[keep]], "hedef": hedef[jj[keep]], "t_secim": ti[keep].round(2), "t_sinama": to[keep].round(2),
                               "b_secim": b_is[gec][keep].round(4), "b_sinama": b_os[gec][keep].round(4),
                               "n_secim": n_is[gec][keep].astype(int), "n_sinama": n_os[gec][keep].astype(int),
                               "ayni_gun_rho": rho[gec][keep].round(3), "bh_secildi": sec[keep]})
            df.to_parquet(os.path.join(CIK, f"tarama_{tas}_{ad}.parquet"))
            del n_is, b_is, t_is, n_os, b_os, t_os
            gc.collect()
        del rho
        gc.collect()
    pd.DataFrame(satirlar).to_csv(os.path.join(CIK, "tarama_ozet.csv"), index=False)
    pd.DataFrame(kalib).to_csv(os.path.join(CIK, "kalibrasyon.csv"), index=False)
    log("tarama bitti")


# ------------------------------------------------------------------------------------------------ yürüyen seçim
def yuruyen(K=5, t_min=4.0, pencere_yil=4):
    """Her yıl başında önceki `pencere_yil` yılla her hedef için en güçlü K öncüyü seç (|t| >= t_min, ikizler hariç);
    o yıl boyunca sinyal = seçilen öncülerin işaretli z ortalaması (normalize). Sinyal >= 1 -> AL, <= -1 -> SAT (ayrı raporlanır).
    Getiri: hedefin ertesi gün ham getirisi; maliyet işlem günündeki likidite dilimine göre (ortak.maliyet_serisi mantığı)."""
    Za, Zd, hok, ook, ac, dc, gun = yukle()
    X, F1, _, Zt, oncu, hedef, hi = alt_kume(Za, Zd, hok, ook, ac, dc)
    hok = hok[:, hi]
    ac = list(hedef)
    del Za, Zd
    gc.collect()
    N, M = X.shape[1], F1.shape[1]
    ayni = oncu[:, None] == hedef[None, :]
    dv = np.load(os.path.join(VG, "dv.npy"))[:, hi]
    # ham ertesi gün getirisi (hedef)
    m = o.meta()
    tk = pd.DatetimeIndex(gun)
    adjp = o.panel("adjclose", ac).reindex(tk)
    R1 = adjp.pct_change(fill_method=None).shift(-1).values.astype(np.float32)
    R1 = np.where(np.abs(R1) <= 0.5, R1, np.nan)
    mal = np.where(dv >= 100e6, 5, np.where(dv >= 20e6, 10, 20)).astype(np.float32) / 1e4
    sig_all = np.zeros((len(gun), M), dtype=np.float32)
    yillar = range(2012, 2027)
    secim_kayit = []
    for y in yillar:
        i0 = int(np.searchsorted(gun.values, np.datetime64(f"{y - pencere_yil}-01-01")))
        i1 = int(np.searchsorted(gun.values, np.datetime64(f"{y}-01-01")))
        j1 = int(np.searchsorted(gun.values, np.datetime64(f"{y + 1}-01-01")))
        n, b, t = tara_pencere(X, F1, i0, i1, 0, min_n=500)
        rho = ayni_gun_korelasyon(X, Zt, i0, i1)
        t[np.abs(rho) > 0.9] = np.nan
        t[ayni] = np.nan
        at = np.nan_to_num(np.abs(t), nan=0.0)
        # her hedef için en iyi K öncü
        top = np.argpartition(-at, K, axis=0)[:K]  # K x M
        W = np.zeros((N, M), dtype=np.float32)
        for k in range(K):
            ii = top[k]
            ok = at[ii, np.arange(M)] >= t_min
            W[ii[ok], np.arange(M)[ok]] = np.sign(t[ii[ok], np.arange(M)[ok]])
        nsec = (W != 0).sum(0)
        secim_kayit.append(dict(yil=y, hedef_secimli=int((nsec > 0).sum()), ort_oncu=float(nsec[nsec > 0].mean()) if (nsec > 0).any() else 0))
        xs = np.nan_to_num(X[i1:j1])
        s = xs @ W
        s = np.where(nsec > 0, s / np.sqrt(np.maximum(nsec, 1)), 0)
        sig_all[i1:j1] = np.where(s >= 1, 1, np.where(s <= -1, -1, 0)) * hok[i1:j1]
        log(y, secim_kayit[-1])
        del n, b, t, rho, at, W
        gc.collect()
    S = pd.DataFrame(sig_all, index=tk, columns=ac)
    sonuc = []
    for dilim, (alt, ust) in {"tum": (10e6, np.inf), "buyuk (>=100 mn$)": (100e6, np.inf), "orta (20-100 mn$)": (20e6, 100e6), "kucuk (10-20 mn$)": (10e6, 20e6)}.items():
        mask = (dv >= alt) & (dv < ust)
        for yon, kosul in (("AL", 1), ("SAT", -1)):
            sg = np.where((sig_all == kosul) & mask, 1.0, 0.0)
            ret = kosul * R1 - mal
            for bas, bit, ad in ((2012, 2018, "2012-2018"), (2019, 2026, "2019-2026"), (2024, 2026, "2024-2026"), (2012, 2026, "tum")):
                ii = (tk.year >= bas) & (tk.year <= bit)
                g = sg[ii]
                rr = np.where(g > 0, ret[ii], np.nan)
                kac = (g > 0).sum(1)
                gunluk = np.where(kac > 0, np.nansum(rr, 1) / np.maximum(kac, 1), np.nan)
                brut = np.where(g > 0, (kosul * R1)[ii], np.nan)
                gb = np.where(kac > 0, np.nansum(brut, 1) / np.maximum(kac, 1), np.nan)
                gs = pd.Series(gunluk).dropna()
                sonuc.append(dict(dilim=dilim, yon=yon, donem=ad, islem=int(kac.sum()), islem_gunu=int((kac > 0).sum()),
                                  brut_bps=round(float(np.nanmean(gb)) * 1e4, 1), net_bps=round(float(gs.mean()) * 1e4, 1),
                                  t_net=round(float(o.nw_t(np.where(kac > 0, np.nan_to_num(gunluk), 0.0), 0)), 2),
                                  isabet=round(float((gs > 0).mean()), 3)))
    df = pd.DataFrame(sonuc)
    ek = f"_t{t_min:g}_K{K}"
    df.to_csv(os.path.join(CIK, f"yuruyen{ek}.csv"), index=False)
    pd.DataFrame(secim_kayit).to_csv(os.path.join(CIK, f"yuruyen_secim{ek}.csv"), index=False)
    S.iloc[-5:].T[S.iloc[-5:].T.abs().sum(1) > 0].to_csv(os.path.join(CIK, f"yuruyen_son_sinyaller{ek}.csv"))
    print(df.to_string(index=False))


# ------------------------------------------------------------------------------------------------ endüstri içi yayılım
def endustri():
    """Her endüstride (Nasdaq sınıflaması, en az 6 üye) t günü en yüksek dolar hacimli 3 üyenin ortalama Z'si = lider sinyali.
    Lider sinyali >= 1 -> diğer üyeleri AL, <= -1 -> SAT (ertesi gün). İkinci biçim: 'geride kalan' (lider Z - üye Z >= 1,5 -> AL)."""
    Za, Zd, hok, ook, ac, dc, gun = yukle()
    tk = pd.DatetimeIndex(gun)
    dv = pd.DataFrame(np.load(os.path.join(VG, "dv.npy")), index=tk, columns=ac)
    Z = pd.DataFrame(np.where(np.isfinite(Za), Za, np.nan), index=tk, columns=ac).clip(-5, 5)
    liste = pd.read_csv(os.path.join(VG, "liste.csv"), keep_default_na=False).set_index("sembol")
    end = liste["endustri"].reindex(ac)
    gruplar = {e: [s for s in g.index] for e, g in end.groupby(end) if e and len(g) >= 6}
    log("endüstri sayısı:", len(gruplar), "üye:", sum(len(v) for v in gruplar.values()))
    S1 = pd.DataFrame(0.0, index=tk, columns=ac)
    S2 = pd.DataFrame(0.0, index=tk, columns=ac)
    for e, uyeler in gruplar.items():
        d = dv[uyeler]
        z = Z[uyeler]
        rank = d.rank(axis=1, ascending=False)
        lider = z.where(rank <= 3).mean(axis=1)
        diger = rank > 3
        s1 = pd.DataFrame(np.sign(lider).where(lider.abs() >= 1, 0).values[:, None] * np.ones(len(uyeler)), index=tk, columns=uyeler).where(diger, 0)
        gap = z.rsub(lider, axis=0)
        s2 = np.sign(gap).where(gap.abs() >= 1.5, 0).where(diger, 0)
        S1[uyeler] = s1.fillna(0).values
        S2[uyeler] = s2.fillna(0).values
    hok = pd.DataFrame(np.load(os.path.join(VG, "hedef_ok.npy")), index=tk, columns=ac)
    S1, S2 = S1.where(hok, 0), S2.where(hok, 0)
    rows = []
    for ad, S in (("lider_hareketi", S1), ("geride_kalan", S2)):
        for dilim, (alt, ust) in {"buyuk (>=100 mn$)": (100e6, np.inf), "orta (20-100 mn$)": (20e6, 100e6), "kucuk (10-20 mn$)": (10e6, 20e6)}.items():
            mask = (dv >= alt) & (dv < ust)
            for yon in (1, -1):
                sg = S.where(mask & (S == yon), 0)
                sg = sg.loc[:, (sg != 0).any()]
                if sg.shape[1] == 0:
                    continue
                for h in (1, 3):
                    r = o.havuz_donemli(sg, h=h)
                    rows.append({"bicim": ad, "dilim": dilim, "yon": "AL" if yon > 0 else "SAT", "h": h,
                                 **{k: r.get(k) for k in ("tum_n_islem", "tum_net_bps", "tum_anormal_net_bps", "is_t_anormal", "oos_t_anormal",
                                                          "is_anormal_net_bps", "oos_anormal_net_bps", "son_net_bps")}})
                    log(rows[-1])
    pd.DataFrame(rows).to_csv(os.path.join(CIK, "endustri.csv"), index=False)


# ------------------------------------------------------------------------------------------------ güç testi
def guc(cift_sayisi=300, tohum=7):
    """Gerçek verinin içine bilinen büyüklükte öncülük ekler: rastgele seçilen (öncü, hedef) çiftlerinde
    F_hedef,t += k * X_öncü,t. k = 0,05 / 0,1 / 0,15 (hedefin ertesi gün oynaklığının k katı, öncü 1 sd hareket ettiğinde).
    Taramanın bu çiftleri seçim döneminde BH ile bulma oranını ölçer. k=0,1 kabaca: öncü 1 sd oynadığında hedef ertesi gün
    ~0,1 sd (oynaklığı %2 olan hissede ~20 bps) yetişir."""
    from scipy.stats import norm

    Za, Zd, hok, ook, ac, dc, gun = yukle()
    X, F1, _, _, _, _, _ = alt_kume(Za, Zd, hok, ook, ac, dc)
    del Za, Zd
    gc.collect()
    rng = np.random.default_rng(tohum)
    i0 = int(np.searchsorted(gun.values, np.datetime64("2008-01-01")))
    i1 = int(np.searchsorted(gun.values, np.datetime64("2019-01-01")))
    N, M = X.shape[1], F1.shape[1]
    # yeterli veri olan hedef ve öncüler
    okj = np.where((~np.isnan(F1[i0:i1])).sum(0) >= 1500)[0]
    oki = np.where((~np.isnan(X[i0:i1])).sum(0) >= 1500)[0]
    rows = []
    for k in (0.03, 0.05, 0.1, 0.15):
        jj = rng.choice(okj, cift_sayisi, replace=False)
        ii = rng.choice(oki, cift_sayisi, replace=True)
        F = F1.copy()
        for a, b in zip(ii, jj):
            F[:, b] = F[:, b] + k * np.nan_to_num(X[:, a])
        n, bb, t = tara_pencere(X, F, i0, i1, 0, min_n=400)
        gecerli = ~np.isnan(t)
        p = 2 * (1 - norm.cdf(np.abs(t[gecerli])))
        sec = np.zeros(t.shape, dtype=bool)
        sec[gecerli] = o.bh_fdr(p, 0.10)
        tt = t
        bulunan = sec[ii, jj].mean()
        rows.append(dict(k=k, eklenen_cift=cift_sayisi, bh_ile_bulunan_oran=round(float(bulunan), 3),
                         ort_t=round(float(t[ii, jj].mean()), 2), bh_toplam_secilen=int(sec.sum())))
        log(rows[-1])
        del F, n, bb, t, tt, sec, gecerli
        gc.collect()
    pd.DataFrame(rows).to_csv(os.path.join(CIK, "guc_testi.csv"), index=False)


if __name__ == "__main__":
    adim = sys.argv[1]
    if adim == "yuruyen" and len(sys.argv) > 2:
        yuruyen(t_min=float(sys.argv[2]), K=int(sys.argv[3]) if len(sys.argv) > 3 else 5)
    else:
        {"hazirla": hazirla, "tara": tara, "yuruyen": yuruyen, "endustri": endustri, "guc": guc}[adim]()
