"""Çürütme: 'ABD hisseleri arasında işlenebilir öncü -> takipçi yok' sonucu bir yanlış negatif mi? (30.11.2026)

python3 kod/curutme_genis.py <adım>
  kod     : sentetik sınama (bilinen gecikmeli ilişki matrisler()+tara_pencere()'den geçiyor mu) + gerçek Z'ye
            ekleme (F'ye değil, Z'ye: hizalama da sınanır).
  temel   : SPY artığıyla taban tarama; havuzlu top-N portföy; aynı endüstri alt kümesi; yarıiletken/bellek/depolama.
  sektor  : Z'den endüstri (bir-dışarıda) ortalaması da çıkarılır; aynı tarama + havuz.
  kosul   : koşullu biçimler (|z|>=2, |z|>=3, hedef sakin, yalnız yukarı/aşağı olay -> AL).
  adr     : SPY/QQQ/bölge ETF'nin HAM getirisi -> Asya ADR'lerinin ertesi gün (gece / gün içi) getirisi.
  ikiz    : ikizler (aynı gün rho > 0,9) arasında fark kapanması (yalnız alım: geride kalanı al).
  guc     : 0,03-0,10 sd'lik etkilerin yalnız-alım için brüt/net bps karşılığı (gerçek hedef oynaklıklarıyla).
Ana ajanın dosyalarına dokunmaz; tarama_genis'in yukle/matrisler/alt_kume/tara_pencere/ayni_gun_korelasyon'unu kullanır.
Çıktı: ek/dogrulama/curutme_genis/*.csv
"""
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tarama_genis as tg  # noqa: E402

o = tg.o
VG = tg.VG
CIK = os.path.join(tg.KOK, "ek", "dogrulama", "curutme_genis")
os.makedirs(CIK, exist_ok=True)
TAS = {"A": ("2008-01-01", "2019-01-01", "2019-01-01", "2027-01-01"),
       "B": ("2019-01-01", "2023-01-01", "2023-01-01", "2027-01-01")}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def kaydet(df, ad):
    df.to_csv(os.path.join(CIK, ad), index=False)
    print(df.to_string(index=False), flush=True)


# ------------------------------------------------------------------------------------------------ veri
def veri(Za_degis=None):
    Za, Zd, hok, ook, ac, dc, gun = tg.yukle()
    if Za_degis is not None:
        Za = Za_degis(Za, ac)
    X, F1, F3, Zt, oncu, hedef, hi = tg.alt_kume(Za, Zd, hok, ook, ac, dc)
    dv = np.load(os.path.join(VG, "dv.npy"))[:, hi]
    tk = pd.DatetimeIndex(gun)
    adj = pd.read_parquet(os.path.join(VG, "panel_adjclose.parquet")).reindex(index=tk, columns=hedef)
    ao = pd.read_parquet(os.path.join(VG, "panel_ao.parquet")).reindex(index=tk, columns=hedef)
    temiz = lambda a: np.where(np.abs(a) <= 0.5, a, np.nan).astype(np.float32)  # noqa: E731
    R = {"k1": temiz((adj.shift(-1) / adj - 1).values),          # kapanış t -> kapanış t+1
         "a1": temiz((adj.shift(-1) / ao.shift(-1) - 1).values),  # açılış t+1 -> kapanış t+1
         "k3": temiz((adj.shift(-3) / adj - 1).values)}           # kapanış t -> kapanış t+3
    hk = hok[:, hi]
    B = {k: np.nanmean(np.where(hk, v, np.nan), axis=1) for k, v in R.items()}  # eşit ağırlıklı işlenebilir evren
    mal = (np.where(dv >= 100e6, 5, np.where(dv >= 20e6, 10, 20)) / 1e4).astype(np.float32)
    ab = oncu[:, None] == hedef[None, :]
    return dict(X=X, F1=F1, F3=F3, Zt=Zt, oncu=oncu, hedef=hedef, hi=hi, gun=gun, hok=hk, dv=dv, R=R, B=B, mal=mal,
                ayni=ab, ac=ac, nabd=int(np.sum(np.isin(oncu, ac))))


def ix(gun, d):
    return int(np.searchsorted(gun.values, np.datetime64(d)))


def pencereler(D, tas):
    a, b, c, d = TAS[tas]
    return ix(D["gun"], a), ix(D["gun"], b), ix(D["gun"], c), ix(D["gun"], d)


def tara(Xv, F, i0, i1, olay=False, min_n=300, min_olay=15):
    n, b, t = tg.tara_pencere(Xv, F, i0, i1, 0, min_n=min_n)
    if olay:
        ne = (Xv[i0:i1] != 0).astype(np.float32).T @ (~np.isnan(F[i0:i1])).astype(np.float32)
        t[ne < min_olay] = np.nan
    return t


def kalib(ti, to, gec, tek_yon=False):
    ti, to = ti[gec], to[gec]
    hiz = to if tek_yon else np.sign(ti) * to
    a_ = ti if tek_yon else np.abs(ti)
    rows = []
    for a, z in ((-99, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        m = (a_ >= a) & (a_ < z)
        if m.sum():
            rows.append(dict(is_t=f"{max(a, 0)}-{z if z < 99 else '+'}", cift=int(m.sum()),
                             ort_hizali_oos_t=round(float(hiz[m].mean()), 3)))
    return rows


def islem(D, al, j0, j1, girisler=("k1", "a1", "k3")):
    """al: (j1-j0) x M bool. Yalnız alım. Ham ve evrene göre (eşit ağırlık işlenebilir evren) fazla getiri, kademeli maliyet."""
    out = {}
    c = D["mal"][j0:j1]
    for g in girisler:
        r = D["R"][g][j0:j1]
        ab = r - D["B"][g][j0:j1][:, None]
        m = al & ~np.isnan(r)
        n = int(m.sum())
        out[f"{g}_islem"] = n
        if n < 20:
            continue
        k = m.sum(1)
        gunluk = np.where(m, ab - c, 0).sum(1) / np.maximum(k, 1)
        gunluk_ham = np.where(m, r - c, 0).sum(1) / np.maximum(k, 1)
        lag = 2 if g == "k3" else 0
        out[f"{g}_brut_bps"] = round(float(r[m].mean()) * 1e4, 1)
        out[f"{g}_fazla_brut_bps"] = round(float(ab[m].mean()) * 1e4, 1)
        out[f"{g}_net_bps"] = round(float((r - c)[m].mean()) * 1e4, 1)
        out[f"{g}_fazla_net_bps"] = round(float((ab - c)[m].mean()) * 1e4, 1)
        out[f"{g}_t_fazla_net"] = round(float(o.nw_t(gunluk[k > 0], lag)), 2)
        out[f"{g}_t_ham_net"] = round(float(o.nw_t(gunluk_ham[k > 0], lag)), 2)
    return out


def havuz(D, Xv, F, ti, gec, j0, j1, Ns=(50, 200, 1000, 5000), tek_yon=False, esik=1.0, olay=False, etiket=""):
    """Seçimde |t|'si en yüksek N çift -> sınamada (a) Z düzeyinde hizalı ürün ortalaması, (b) yalnız-alım portföyü."""
    sk = np.where(gec, ti if tek_yon else np.abs(ti), -np.inf)
    flat = np.argsort(-sk, axis=None)
    rows = []
    hok = D["hok"][j0:j1]
    x0 = np.nan_to_num(Xv[j0:j1])
    f = F[j0:j1].astype(np.float64)
    f0 = np.nan_to_num(f - np.nanmean(f, axis=0))
    for N in Ns:
        sec = flat[:N]
        ii, jj = np.unravel_index(sec, ti.shape)
        if not np.isfinite(sk[ii, jj]).all():
            continue
        W = np.zeros(ti.shape, dtype=np.float32)
        W[ii, jj] = 1.0 if tek_yon else np.sign(ti[ii, jj])
        cnt = (W != 0).sum(0)
        S = x0 @ W
        zgun = (S * f0).sum(1) / N
        Sn = S if olay else S / np.sqrt(np.maximum(cnt, 1))
        al = (Sn >= esik) & (cnt > 0)[None, :] & hok
        r = dict(bicim=etiket, N=N, min_is_t=round(float(sk[ii[-1], jj[-1]]), 2),
                 z_hizali_ort=round(float(zgun.mean() * 1e3), 3), z_t=round(float(o.nw_t(zgun, 0)), 2))
        r.update(islem(D, al, j0, j1))
        rows.append(r)
    return rows


def tam_test(D, Xv, F, etiket, olay=False, tek_yon=False, esik=1.0, tasarimlar=("A", "B"), Ns=(50, 200, 1000, 5000)):
    ozet, kal, hv = [], [], []
    for tas in tasarimlar:
        i0, i1, j0, j1 = pencereler(D, tas)
        ti = tara(Xv, F, i0, i1, olay, 400 if tas == "A" else 300)
        to = tara(Xv, F, j0, j1, olay, 300, 10)
        rho = tg.ayni_gun_korelasyon(D["X"], D["Zt"], i0, i1)
        gec = ~np.isnan(ti) & ~np.isnan(to) & ~(np.abs(rho) > 0.9) & ~D["ayni"]
        del rho
        nc = int(gec.sum())
        a = ti[gec] if tek_yon else np.abs(ti[gec])
        p = (1 - norm.cdf(ti[gec])) if tek_yon else 2 * (1 - norm.cdf(np.abs(ti[gec])))
        bh = o.bh_fdr(p, 0.10)
        hiz = to[gec] if tek_yon else np.sign(ti[gec]) * to[gec]
        ozet.append(dict(bicim=etiket, tasarim=tas, cift=nc, is_t_ge4=int((a >= 4).sum()),
                         normal_beklenen=round(nc * (1 if tek_yon else 2) * (1 - norm.cdf(4)), 1), bh=int(bh.sum()),
                         bh_oos_ort_hizali_t=round(float(hiz[bh].mean()), 2) if bh.any() else np.nan,
                         bh_oos_t_ge2=int((hiz[bh] >= 2).sum()) if bh.any() else 0))
        for r in kalib(ti, to, gec, tek_yon):
            kal.append(dict(bicim=etiket, tasarim=tas, **r))
        for r in havuz(D, Xv, F, ti, gec, j0, j1, Ns, tek_yon, esik, olay, etiket):
            hv.append(dict(tasarim=tas, donem="sinama", **r))
        # aynı havuzun seçim dönemindeki (iyimser, seçim yanlı) performansı: kıyas için yalnız N=1000
        for r in havuz(D, Xv, F, ti, gec, i0, i1, (1000,), tek_yon, esik, olay, etiket):
            hv.append(dict(tasarim=tas, donem="secim(yanli)", **r))
        log(ozet[-1])
        yield tas, ti, to, gec
    return_ = (ozet, kal, hv)
    tam_test.son = return_


def yaz(etiket):
    ozet, kal, hv = tam_test.son
    kaydet(pd.DataFrame(ozet), f"{etiket}_ozet.csv")
    kaydet(pd.DataFrame(kal), f"{etiket}_kalibrasyon.csv")
    kaydet(pd.DataFrame(hv), f"{etiket}_havuz.csv")


# ------------------------------------------------------------------------------------------------ 1) kod denetimi
def kod():
    rng = np.random.default_rng(1)
    T, N = 3000, 40
    Za = (rng.standard_t(5, (T, N)) * 0.75).astype(np.float32)
    Za[1:, 1] += 0.10 * Za[:-1, 0]   # 0 -> 1 (1 gün)
    Za[2:, 3] += 0.10 * Za[:-2, 2]   # 2 -> 3 (2 gün: h1'de görünmemeli, h3'te görünmeli)
    Za[:, 5] = Za[:, 4] * 0.95 + rng.standard_normal(T).astype(np.float32) * 0.3  # aynı gün ikiz (öncülük yok)
    ok = np.ones((T, N), bool)
    X, F1, F3 = tg.matrisler(Za, np.zeros((T, 0), np.float32), ok, ok)
    _, _, t1 = tg.tara_pencere(X, F1, 0, T, 0, 100)
    _, _, t3 = tg.tara_pencere(X, F3, 0, T, 2, 100)
    beklenen = 0.10 * np.sqrt(T)  # x ve f aynı oynaklıkta
    rows = [dict(sinama="sentetik", cift="0->1 (1 gun)", t_h1=round(float(t1[0, 1]), 2), t_h3=round(float(t3[0, 1]), 2), beklenen_t_h1=round(float(beklenen), 1)),
            dict(sinama="sentetik", cift="1->0 (ters)", t_h1=round(float(t1[1, 0]), 2), t_h3=round(float(t3[1, 0]), 2)),
            dict(sinama="sentetik", cift="2->3 (2 gun)", t_h1=round(float(t1[2, 3]), 2), t_h3=round(float(t3[2, 3]), 2)),
            dict(sinama="sentetik", cift="4->5 (ayni gun ikiz)", t_h1=round(float(t1[4, 5]), 2), t_h3=round(float(t3[4, 5]), 2)),
            dict(sinama="sentetik", cift="diger |t|>=3 sayisi", t_h1=int((np.abs(t1) >= 3).sum() - (abs(t1[0, 1]) >= 3)))]
    # gerçek veride Z'ye ekleme: hizalama, maskeler ve kırpma dahil bütün hat
    rng = np.random.default_rng(11)
    ekle = {}

    def degis(Za, ac):
        sut = np.where((np.isfinite(Za[ix_g(0):ix_g(1)])).sum(0) >= 2000)[0]
        jj = rng.choice(sut, 300, replace=False)
        ii = rng.choice(np.setdiff1d(sut, jj), 300, replace=False)
        for a, b in zip(ii, jj):
            x = np.nan_to_num(np.clip(np.where(np.isfinite(Za[:, a]), Za[:, a], 0), -5, 5))
            Za[1:, b] = Za[1:, b] + 0.10 * x[:-1]
        ekle["ii"], ekle["jj"] = [ac[a] for a in ii], [ac[b] for b in jj]
        return Za

    g = pd.to_datetime(pd.read_csv(os.path.join(VG, "gunler.csv")).iloc[:, 0])
    ix_g = lambda k: [ix(g, "2008-01-01"), ix(g, "2019-01-01")][k]  # noqa: E731
    D = veri(degis)
    i0, i1 = ix_g(0), ix_g(1)
    _, _, t = tg.tara_pencere(D["X"], D["F1"], i0, i1, 0, 400)
    oi = {s: k for k, s in enumerate(D["oncu"])}
    hj = {s: k for k, s in enumerate(D["hedef"])}
    pr = [(oi[a], hj[b]) for a, b in zip(ekle["ii"], ekle["jj"]) if a in oi and b in hj]
    ters = [(oi[b], hj[a]) for a, b in zip(ekle["ii"], ekle["jj"]) if b in oi and a in hj]
    gec = ~np.isnan(t) & ~D["ayni"]
    p = 2 * (1 - norm.cdf(np.abs(t[gec])))
    s = np.zeros(t.shape, bool)
    s[gec] = o.bh_fdr(p, 0.10)
    tp = np.array([t[a, b] for a, b in pr])
    tt = np.array([t[a, b] for a, b in ters])
    rows.append(dict(sinama="gercek Z + 0,10 (Z duzeyinde, 2008-2018)", cift=f"{len(pr)} cift", t_h1=round(float(np.nanmean(tp)), 2),
                     bh_bulunan=round(float(np.mean([s[a, b] for a, b in pr])), 3), ters_yon_ort_t=round(float(np.nanmean(tt)), 2),
                     ters_yon_bh=int(np.sum([s[a, b] for a, b in ters]))))
    kaydet(pd.DataFrame(rows), "kod_denetimi.csv")


# ------------------------------------------------------------------------------------------------ 2) taban + endüstri + yarıiletken
def liste():
    L = pd.read_csv(os.path.join(VG, "liste.csv"), keep_default_na=False).set_index("sembol")
    return L


def temel():
    D = veri()
    L = liste()
    end_o = np.asarray(L["endustri"].reindex(D["oncu"]).fillna(""), dtype=object)
    end_h = np.asarray(L["endustri"].reindex(D["hedef"]).fillna(""), dtype=object)
    ayni_end = (end_o[:, None] == end_h[None, :]) & (end_o[:, None] != "")
    yari = ["MU", "WDC", "STX", "SNDK", "NTAP", "PSTG", "LRCX", "AMAT", "KLAC", "ASML", "TER", "NVDA", "AMD", "INTC",
            "TSM", "AVGO", "QCOM", "TXN", "MRVL", "ON", "MCHP", "ADI", "NXPI", "KLIC", "ENTG", "MKSI", "ONTO", "AMKR",
            "UCTT", "ICHR", "COHU", "FORM", "ACLS", "NVMI", "CAMT", "SIMO", "SMH", "SOXX", "SWKS", "QRVO", "MPWR"]
    yo = np.isin(D["oncu"], yari)
    yh = np.isin(D["hedef"], yari)
    ek_kal, ek_hv, yari_rows = [], [], []
    for tas, ti, to, gec in tam_test(D, D["X"], D["F1"], "taban_h1"):
        i0, i1, j0, j1 = pencereler(D, tas)
        g2 = gec & ayni_end
        for r in kalib(ti, to, g2):
            ek_kal.append(dict(bicim="ayni_endustri", tasarim=tas, **r))
        for r in havuz(D, D["X"], D["F1"], ti, g2, j0, j1, (50, 200, 1000), etiket="ayni_endustri"):
            ek_hv.append(dict(tasarim=tas, donem="sinama", **r))
        g3 = gec & yo[:, None] & yh[None, :]
        for r in kalib(ti, to, g3):
            ek_kal.append(dict(bicim="yariiletken_bellek", tasarim=tas, **r))
        for r in havuz(D, D["X"], D["F1"], ti, g3, j0, j1, (10, 30, 100), etiket="yariiletken_bellek"):
            ek_hv.append(dict(tasarim=tas, donem="sinama", **r))
        ii, jj = np.where(g3 & (np.abs(np.nan_to_num(ti)) >= 2.5))
        for a, b in zip(ii, jj):
            yari_rows.append(dict(tasarim=tas, oncu=D["oncu"][a], hedef=D["hedef"][b], t_secim=round(float(ti[a, b]), 2), t_sinama=round(float(to[a, b]), 2)))
        for a, b in (("MU", "WDC"), ("MU", "STX"), ("WDC", "STX"), ("STX", "WDC")):
            if a in D["oncu"] and b in D["hedef"]:
                p, q = list(D["oncu"]).index(a), list(D["hedef"]).index(b)
                yari_rows.append(dict(tasarim=tas, oncu=a, hedef=b, t_secim=round(float(ti[p, q]), 2), t_sinama=round(float(to[p, q]), 2), not_="sabit"))
    yaz("taban_h1")
    kaydet(pd.DataFrame(ek_kal), "taban_altkume_kalibrasyon.csv")
    kaydet(pd.DataFrame(ek_hv), "taban_altkume_havuz.csv")
    kaydet(pd.DataFrame(yari_rows), "yariiletken_ciftler.csv")


# ------------------------------------------------------------------------------------------------ 2b) endüstri arındırma
def sektor():
    L = liste()

    def degis(Za, ac):
        Za = np.where(np.isfinite(Za), np.clip(Za, -10, 10), np.nan).astype(np.float32)
        end = np.asarray(L["endustri"].reindex(ac).fillna(""), dtype=object)
        sek = np.asarray(L["sektor"].reindex(ac).fillna(""), dtype=object)
        say = pd.Series(end).value_counts()
        grup = np.array([e if (e and say.get(e, 0) >= 8) else ("S:" + s if s else "") for e, s in zip(end, sek)])
        out = Za.copy()
        for gname in np.unique(grup):
            if not gname:
                continue
            c = np.where(grup == gname)[0]
            z = Za[:, c]
            m = ~np.isnan(z)
            top = np.nansum(z, 1, keepdims=True)
            k = m.sum(1, keepdims=True)
            loo = (top - np.nan_to_num(z)) / np.maximum(k - 1, 1)
            out[:, c] = np.where((k - 1) >= 3, z - loo, z)
        log("endüstri arındırma bitti; grup:", len(np.unique(grup)))
        return out

    D = veri(degis)
    for _ in tam_test(D, D["X"], D["F1"], "endustri_artigi_h1"):
        pass
    yaz("endustri_artigi_h1")


# ------------------------------------------------------------------------------------------------ 3) koşullu biçimler
def kosul(hangi):
    D = veri()
    X = D["X"]
    if hangi == "z2":
        Xv = np.where(np.abs(X) >= 2, np.sign(X), np.where(np.isnan(X), np.nan, 0)).astype(np.float32)
        gen = tam_test(D, Xv, D["F1"], "olay_absz2", olay=True)
    elif hangi == "z3":
        Xv = np.where(np.abs(X) >= 3, np.sign(X), np.where(np.isnan(X), np.nan, 0)).astype(np.float32)
        gen = tam_test(D, Xv, D["F1"], "olay_absz3", olay=True)
    elif hangi == "sakin":
        F = np.where(np.abs(D["Zt"]) < 0.5, D["F1"], np.nan).astype(np.float32)
        gen = tam_test(D, X, F, "hedef_sakin")
    elif hangi == "yukari":
        Xv = np.where(X >= 2, 1, np.where(np.isnan(X), np.nan, 0)).astype(np.float32)
        gen = tam_test(D, Xv, D["F1"], "oncu_z_ge2_AL", olay=True, tek_yon=True)
    elif hangi == "asagi":
        Xv = np.where(X <= -2, 1, np.where(np.isnan(X), np.nan, 0)).astype(np.float32)
        gen = tam_test(D, Xv, D["F1"], "oncu_z_le-2_AL", olay=True, tek_yon=True)
    for _ in gen:
        pass
    yaz({"z2": "olay_absz2", "z3": "olay_absz3", "sakin": "hedef_sakin", "yukari": "oncu_z_ge2_AL", "asagi": "oncu_z_le-2_AL"}[hangi])


# ------------------------------------------------------------------------------------------------ 5a) Asya ADR'leri
ADR = {"Japonya": ["TM", "HMC", "SONY", "MUFG", "SMFG", "MFG", "NMR", "IX"],
       "Kore": ["PKX", "KB", "SHG", "KEP", "LPL", "SKM", "KT"],
       "Tayvan": ["TSM", "UMC", "ASX", "CHT"],
       "Hindistan": ["INFY", "IBN", "HDB", "WIT"],
       "Cin_HK_ikincil": ["BABA", "JD", "BIDU", "NTES", "TCOM", "BILI", "ZTO", "HTHT", "EDU", "TAL"],
       "Cin_yalniz_ABD(kontrol)": ["PDD", "VIPS", "IQ", "WB", "BEKE", "TME", "YUMC", "LI", "NIO", "XPEV"]}
BOLGE = {"Japonya": "EWJ", "Kore": "EWY", "Tayvan": "EWT", "Hindistan": None, "Cin_HK_ikincil": "FXI", "Cin_yalniz_ABD(kontrol)": "FXI"}


def adr():
    gun = pd.to_datetime(pd.read_csv(os.path.join(VG, "gunler.csv")).iloc[:, 0])
    tk = pd.DatetimeIndex(gun)
    hepsi = sorted({s for v in ADR.values() for s in v} | {"SPY", "QQQ", "SOXX", "EWJ", "EWY", "EWT", "FXI"})
    adj = pd.read_parquet(os.path.join(VG, "panel_adjclose.parquet")).reindex(index=tk, columns=hepsi)
    ao = pd.read_parquet(os.path.join(VG, "panel_ao.parquet")).reindex(index=tk, columns=hepsi)
    cl = pd.read_parquet(os.path.join(VG, "panel_close.parquet")).reindex(index=tk, columns=hepsi)
    vo = pd.read_parquet(os.path.join(VG, "panel_volume.parquet")).reindex(index=tk, columns=hepsi)
    dv = (cl * vo).rolling(60, min_periods=20).median().shift(1)
    r = adj.pct_change(fill_method=None)
    gece = (ao.shift(-1) / adj - 1)          # kapanış t -> açılış t+1
    gici = (adj.shift(-1) / ao.shift(-1) - 1)  # açılış t+1 -> kapanış t+1
    kk = (adj.shift(-1) / adj - 1)
    mal = pd.DataFrame(np.where(dv >= 100e6, 5, np.where(dv >= 20e6, 10, 20)) / 1e4, index=tk, columns=hepsi)
    ok = (cl >= 5) & (dv >= 10e6)
    rows = []
    for bolge, uyeler in ADR.items():
        uyeler = [u for u in uyeler if u in adj.columns]
        for oncu in ("SPY", "QQQ", BOLGE[bolge]):
            if oncu is None:
                continue
            x = r[oncu]
            sd = x.rolling(60, min_periods=40).std()
            z = x / sd
            for esik in (1.0, 2.0):
                al = (z >= esik)
                for donem, (b, e) in {"2008-2018": ("2008", "2018"), "2019-2022": ("2019", "2022"), "2023-2026": ("2023", "2026")}.items():
                    sl = slice(b, e)
                    rec = dict(bolge=bolge, oncu=oncu, kural=f"z>={esik:g} ise kapanista AL", donem=donem)
                    for ad, RR in (("gece", gece), ("gun_ici", gici), ("kk1", kk)):
                        m = ok[uyeler].loc[sl] & al.loc[sl].values[:, None] & RR[uyeler].loc[sl].notna()
                        net = (RR[uyeler] - (mal[uyeler] if ad != "gun_ici" else mal[uyeler])).loc[sl].where(m)
                        brut = RR[uyeler].loc[sl].where(m)
                        # koşulsuz ortalama (aynı dönem, aynı hisse) -> sürüklenme düzeltmesi
                        kos = RR[uyeler].loc[sl].where(ok[uyeler].loc[sl]).mean()
                        g = net.mean(axis=1).dropna()
                        rec[f"{ad}_islem"] = int(m.values.sum())
                        rec[f"{ad}_brut_bps"] = round(float(np.nanmean(brut.values)) * 1e4, 1)
                        rec[f"{ad}_kosulsuz_bps"] = round(float(np.nanmean(kos.values)) * 1e4, 1)
                        rec[f"{ad}_net_bps"] = round(float(np.nanmean(net.values)) * 1e4, 1)
                        rec[f"{ad}_t_net"] = round(float(o.nw_t(g.values, 0)), 2)
                    rows.append(rec)
        # regresyon: ADR gece getirisi ~ öncü (SPY) ham getirisi, dönem bazında (eğim ve t, havuzlu)
    kaydet(pd.DataFrame(rows), "adr_asya.csv")
    # tek tek ADR'ler, SPY z>=1 kuralı, gece getirisi, dönemlere göre
    tek = []
    z = r["SPY"] / r["SPY"].rolling(60, min_periods=40).std()
    for bolge, uyeler in ADR.items():
        for u in uyeler:
            if u not in adj.columns:
                continue
            for donem, (b, e) in {"2008-2018": ("2008", "2018"), "2019-2026": ("2019", "2026")}.items():
                sl = slice(b, e)
                m = (ok[u] & (z >= 1)).loc[sl]
                for ad, RR in (("gece", gece), ("kk1", kk)):
                    v = (RR[u] - mal[u]).loc[sl][m].dropna()
                    tek.append(dict(adr=u, bolge=bolge, donem=donem, getiri=ad, islem=len(v), net_bps=round(v.mean() * 1e4, 1),
                                    t=round(float(o.nw_t(v.values, 0)), 2), kosulsuz_brut_bps=round(RR[u].loc[sl][ok[u].loc[sl]].mean() * 1e4, 1)))
    kaydet(pd.DataFrame(tek), "adr_tek_tek.csv")


# ------------------------------------------------------------------------------------------------ 5b) ikizler
def ikiz():
    D = veri()
    rows = []
    tur = pd.read_csv(os.path.join(tg.CIK, "evren.csv")).set_index("sembol")["tur"]
    for tas in ("A", "B"):
        i0, i1, j0, j1 = pencereler(D, tas)
        rho = tg.ayni_gun_korelasyon(D["X"], D["Zt"], i0, i1)
        tw = (rho > 0.9) & ~D["ayni"]
        tw[D["nabd"]:] = False  # yalnız ABD öncüler
        ii, jj = np.where(tw)
        hisse = np.array([tur.get(D["oncu"][a], "") == "EQUITY" and tur.get(D["hedef"][b], "") == "EQUITY" for a, b in zip(ii, jj)])
        log(tas, "ikiz çift:", len(ii), "hisse-hisse:", int(hisse.sum()))
        for grup, sec in (("hepsi", np.ones(len(ii), bool)), ("hisse-hisse", hisse)):
            a_, b_ = ii[sec], jj[sec]
            if len(a_) == 0:
                continue
            for esik in (1.0, 2.0):
                for donem, (p0, p1) in (("secim", (i0, i1)), ("sinama", (j0, j1))):
                    al = np.zeros((p1 - p0, D["F1"].shape[1]), bool)
                    gap = D["X"][p0:p1][:, a_] - np.clip(D["Zt"][p0:p1][:, b_], -10, 10)
                    sinyal = np.nan_to_num(gap) >= esik
                    for k in range(len(a_)):
                        al[:, b_[k]] |= sinyal[:, k]
                    al &= D["hok"][p0:p1]
                    rows.append(dict(tasarim=tas, grup=grup, cift=len(a_), kural=f"ikiz - hedef z farki >= {esik:g}: geride kalani AL",
                                     donem=donem, **islem(D, al, p0, p1, ("k1", "a1"))))
                    log(rows[-1])
    kaydet(pd.DataFrame(rows), "ikiz.csv")


# ------------------------------------------------------------------------------------------------ 6) güç -> para
def guc():
    D = veri()
    j0 = ix(D["gun"], "2019-01-01")
    # hedefin 60 günlük artık oynaklığı ~ ham getirinin oynaklığı (işlenebilir günlerde), sınama dönemi
    r = D["R"]["k1"][j0:]
    hk = D["hok"][j0:]
    sd = pd.DataFrame(np.where(hk, r, np.nan)).std().dropna()
    dvm = pd.DataFrame(np.where(hk, D["dv"][j0:], np.nan)).median()
    rows = []
    x = D["X"][j0:].ravel()
    x = x[~np.isnan(x)]
    for esik in (1.0, 2.0, 3.0):
        ex = float(x[x >= esik].mean())
        frek = float((x >= esik).mean())
        for k in (0.03, 0.05, 0.10):
            for dilim, (alt, ust, mal) in {"buyuk >=100mn$ (5 bps)": (100e6, np.inf, 5), "orta 20-100 (10 bps)": (20e6, 100e6, 10),
                                           "kucuk 10-20 (20 bps)": (10e6, 20e6, 20)}.items():
                s = sd[(dvm.reindex(sd.index) >= alt) & (dvm.reindex(sd.index) < ust)]
                brut = k * ex * s * 1e4
                rows.append(dict(oncu_esik=f"z>={esik:g}", olay_sikligi=round(frek, 4), E_x=round(ex, 2), k_sd=k, dilim=dilim,
                                 medyan_hedef_sd_pct=round(float(s.median()) * 100, 2), brut_bps_medyan=round(float(brut.median()), 1),
                                 net_bps_medyan=round(float(brut.median() - mal), 1), net_pozitif_hedef_orani=round(float((brut > mal).mean()), 2),
                                 cift_basi_yillik_islem=round(frek * 252, 1),
                                 tek_cift_t_8yil=round(float(k * ex * np.sqrt(frek * 252 * 8)), 2)))
    kaydet(pd.DataFrame(rows), "guc_para.csv")


# ------------------------------------------------------------------------------------------------ 5a-ters) SPY düşüşünde ADR al
def adr_ters():
    """adr() sonucu: SPY yükselişinden sonra Asya ADR'leri gece GERİ veriyor (aşırı tepki). Yalnız-alım karşılığı:
    SPY/QQQ z <= -1 / -2 olan gün kapanışta ADR sepetini AL, ertesi açılışta (gece) ya da kapanışta sat."""
    gun = pd.to_datetime(pd.read_csv(os.path.join(VG, "gunler.csv")).iloc[:, 0])
    tk = pd.DatetimeIndex(gun)
    hepsi = sorted({s for v in ADR.values() for s in v} | {"SPY", "QQQ"})
    adj = pd.read_parquet(os.path.join(VG, "panel_adjclose.parquet")).reindex(index=tk, columns=hepsi)
    ao = pd.read_parquet(os.path.join(VG, "panel_ao.parquet")).reindex(index=tk, columns=hepsi)
    cl = pd.read_parquet(os.path.join(VG, "panel_close.parquet")).reindex(index=tk, columns=hepsi)
    vo = pd.read_parquet(os.path.join(VG, "panel_volume.parquet")).reindex(index=tk, columns=hepsi)
    dv = (cl * vo).rolling(60, min_periods=20).median().shift(1)
    r = adj.pct_change(fill_method=None)
    gece = (ao.shift(-1) / adj - 1).where(lambda x: x.abs() <= 0.5)
    kk = (adj.shift(-1) / adj - 1).where(lambda x: x.abs() <= 0.5)
    mal = pd.DataFrame(np.where(dv >= 100e6, 5, np.where(dv >= 20e6, 10, 20)) / 1e4, index=tk, columns=hepsi)
    ok = (cl >= 5) & (dv >= 10e6)
    rows = []
    for oncu in ("SPY", "QQQ"):
        z = r[oncu] / r[oncu].rolling(60, min_periods=40).std()
        for esik in (-1.0, -2.0):
            for bolge, uy in list(ADR.items()) + [("Asya_ev_piyasali_hepsi", sum([ADR[k] for k in ("Japonya", "Kore", "Tayvan", "Hindistan", "Cin_HK_ikincil")], []))]:
                uy = [u for u in uy if u in adj.columns]
                for donem, (b, e) in {"2008-2018": ("2008", "2018"), "2019-2022": ("2019", "2022"), "2023-2026": ("2023", "2026")}.items():
                    sl = slice(b, e)
                    rec = dict(oncu=oncu, kural=f"z<={esik:g}: kapanista AL", bolge=bolge, donem=donem)
                    for ad, RR in (("gece", gece), ("kk1", kk)):
                        m = ok[uy].loc[sl] & (z.loc[sl] <= esik).values[:, None] & RR[uy].loc[sl].notna()
                        net = (RR[uy] - mal[uy]).loc[sl].where(m)
                        kos = RR[uy].loc[sl].where(ok[uy].loc[sl])
                        g = net.mean(axis=1).dropna()
                        rec[f"{ad}_islem"] = int(m.values.sum())
                        rec[f"{ad}_brut_bps"] = round(float(np.nanmean(RR[uy].loc[sl].where(m).values)) * 1e4, 1)
                        rec[f"{ad}_kosulsuz_bps"] = round(float(np.nanmean(kos.values)) * 1e4, 1)
                        rec[f"{ad}_net_bps"] = round(float(np.nanmean(net.values)) * 1e4, 1)
                        rec[f"{ad}_t_net"] = round(float(o.nw_t(g.values, 0)), 2)
                        rec[f"{ad}_gun"] = len(g)
                    rows.append(rec)
    kaydet(pd.DataFrame(rows), "adr_ters.csv")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "kosul":
        kosul(sys.argv[2])
    else:
        {"kod": kod, "temel": temel, "sektor": sektor, "adr": adr, "adr_ters": adr_ters, "ikiz": ikiz, "guc": guc}[a]()
