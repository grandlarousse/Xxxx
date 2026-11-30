#!/usr/bin/env python
"""Bagimsiz yeniden uretim: genis lead-lag taramasi (Tasarim A, ufuk 1) + yuruyen secim.

ortak.py ve tarama_genis.py KULLANILMAZ; veri_genis/ham/*.csv ve veri_genis/meta.csv'den sifirdan.
Kullanim: python kod/yeniden_uretim_genis.py <onbellek_dizini>
"""
import ast
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.stats import norm

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, "veri_genis", "ham")
CIKTI = os.path.join(KOK, "ek", "dogrulama")
ONB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "ek", "dogrulama", "_onbellek_genis")
os.makedirs(ONB, exist_ok=True)
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- evren
def kaldiracli_liste():
    agac = ast.parse(open(os.path.join(KOK, "kod", "evren.py")).read())
    out = set()
    for dugum in ast.walk(agac):
        if isinstance(dugum, ast.Dict):
            for k, v in zip(dugum.keys, dugum.values):
                if isinstance(k, ast.Constant) and k.value in ("kaldiracli", "ek_kaldiracli"):
                    out |= set(ast.literal_eval(v).split())
    return out


meta = pd.read_csv(os.path.join(KOK, "veri_genis", "meta.csv"), keep_default_na=False)
KALD = kaldiracli_liste()
ny = meta.saat_dilimi == "America/New_York"
abd_m = meta[ny & meta.tur.isin(["EQUITY", "ETF"]) & ~meta.sembol.isin(KALD)].reset_index(drop=True)
dis_m = meta[~ny & meta.tur.isin(["EQUITY", "INDEX"])].reset_index(drop=True)

spy = pd.read_csv(os.path.join(HAM, "SPY.csv"), usecols=["date"])
SPY_TUM = pd.to_datetime(spy.date).values  # SPY'in butun gunleri (yabanci esleme icin)
TAKVIM = SPY_TUM[(SPY_TUM >= np.datetime64("2007-01-03")) & (SPY_TUM <= np.datetime64("2026-11-27"))]
T = len(TAKVIM)


def oku(dosya):
    df = pd.read_csv(os.path.join(HAM, dosya), usecols=["date", "close", "adjclose", "volume"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).drop_duplicates("date", keep="last").sort_values("date")
    for c in ("close", "adjclose", "volume"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def basit_getiri(adj):
    a = adj.values.astype(float)
    r = np.full(len(a), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r[1:] = a[1:] / a[:-1] - 1.0
    r[~np.isfinite(r)] = np.nan
    r[np.abs(r) > 0.5] = np.nan
    return r


def isle_abd(dosya):
    df = oku(dosya)
    r = pd.Series(basit_getiri(df.adjclose), index=df.date.values)
    idx = pd.DatetimeIndex(TAKVIM)
    return (r.reindex(idx).values,
            pd.Series(df.close.values, index=df.date.values).reindex(idx).values,
            pd.Series(df.volume.values, index=df.date.values).reindex(idx).values)


def isle_dis(dosya):
    df = oku(dosya)
    r = basit_getiri(df.adjclose)
    lg = np.log1p(r)
    d = df.date.values
    j = np.searchsorted(SPY_TUM, d, side="left")  # tarihe esit ya da sonraki ilk NYSE gunu
    ok = np.isfinite(lg) & (j < len(SPY_TUM))
    hedef_gun = SPY_TUM[np.minimum(j, len(SPY_TUM) - 1)]
    s = pd.Series(lg[ok], index=hedef_gun[ok]).groupby(level=0).sum(min_count=1)
    s = s.reindex(pd.DatetimeIndex(TAKVIM))
    return np.expm1(s.values)


def yukle():
    f = os.path.join(ONB, "ham_matris.npz")
    if os.path.exists(f):
        z = np.load(f)
        return z["R"], z["C"], z["V"], z["RD"]
    with Pool(4) as p:
        abd = p.map(isle_abd, abd_m.dosya.tolist(), chunksize=20)
        dis = p.map(isle_dis, dis_m.dosya.tolist(), chunksize=4)
    R = np.column_stack([a[0] for a in abd]).astype(float)
    C = np.column_stack([a[1] for a in abd]).astype(float)
    V = np.column_stack([a[2] for a in abd]).astype(float)
    RD = np.column_stack(dis).astype(float)
    np.savez(f, R=R, C=C, V=V, RD=RD)
    return R, C, V, RD


# ---------------------------------------------------------------- Z, dv, uygunluk
def kayan_toplam(a, w):
    c = np.cumsum(a, axis=0)
    out = c.copy()
    out[w:] = c[w:] - c[:-w]
    return out


def kayan_beta(R, rs, w=250, minp=120):
    m = np.isfinite(R) & np.isfinite(rs)[:, None]
    x = np.where(m, R, 0.0)
    y = np.where(m, rs[:, None], 0.0)
    n = kayan_toplam(m.astype(float), w)
    sx, sy = kayan_toplam(x, w), kayan_toplam(y, w)
    sxy, syy = kayan_toplam(x * y, w), kayan_toplam(y * y, w)
    with np.errstate(divide="ignore", invalid="ignore"):
        b = (sxy - sx * sy / n) / (syy - sy * sy / n)
    b[n < minp] = np.nan
    b = np.vstack([np.full((1, R.shape[1]), np.nan), b[:-1]])  # 1 gun gecikme
    return b


def z_hesapla(R, rs):
    beta = kayan_beta(R, rs)
    art = R - beta * rs[:, None]
    sd = pd.DataFrame(art).rolling(60, min_periods=40).std().shift(1).to_numpy(copy=True)
    sd[sd < 1e-8] = np.nan  # SPY'in kendisi gibi sayisal olarak sifir artik
    with np.errstate(divide="ignore", invalid="ignore"):
        Z = art / sd
    Z[~np.isfinite(Z)] = np.nan
    return Z


def hazirla():
    f = os.path.join(ONB, "xf.npz")
    if os.path.exists(f):
        z = np.load(f, allow_pickle=True)
        return {k: z[k] for k in z.files}
    R, C, V, RD = yukle()
    log("ham", R.shape, RD.shape)
    spy_i = int(np.where(abd_m.sembol.values == "SPY")[0][0])
    rs = R[:, spy_i].copy()
    Za = z_hesapla(R, rs)
    Zd = z_hesapla(RD, rs)
    dv = pd.DataFrame(C * V).rolling(60, min_periods=20).median().shift(1).to_numpy(copy=True)
    with np.errstate(invalid="ignore"):
        on_uy = (C >= 1) & (dv >= 1e6)
        hd_uy = (C >= 5) & (dv >= 1e7)
    Xa = np.where(on_uy & np.isfinite(Za), np.clip(Za, -5, 5), np.nan)
    Xd = np.clip(Zd, -5, 5)
    X = np.hstack([Xa, Xd])
    on_sem = np.concatenate([abd_m.sembol.values, dis_m.sembol.values])
    on_tur = np.array(["abd"] * Xa.shape[1] + ["dis"] * Xd.shape[1])
    Zs = np.vstack([Za[1:], np.full((1, Za.shape[1]), np.nan)])  # Z_{t+1}
    F = np.where(hd_uy, np.clip(Zs, -10, 10), np.nan)
    ox = np.isfinite(X).sum(0) >= 300
    of = np.isfinite(F).sum(0) >= 300
    log("oncu", ox.sum(), "(abd", ox[:Xa.shape[1]].sum(), "dis", ox[Xa.shape[1]:].sum(), ") hedef", of.sum())
    d = dict(X=X[:, ox], on_sem=on_sem[ox], on_tur=on_tur[ox],
             F=F[:, of], ZH=np.clip(Za[:, of], -5, 5), hd_sem=abd_m.sembol.values[of],
             HUY=hd_uy[:, of], DV=dv[:, of], RN=np.vstack([R[1:], np.full((1, R.shape[1]), np.nan)])[:, of])
    np.savez(f, **d)
    return d


# ---------------------------------------------------------------- tarama
def tara(X, F, w):
    Fw = F[w]
    Fw = Fw - np.nanmean(Fw, axis=0)
    Xw = X[w]
    mx, mf = np.isfinite(Xw), np.isfinite(Fw)
    x0, f0 = np.where(mx, Xw, 0.0), np.where(mf, Fw, 0.0)
    pay = x0.T @ f0
    payda = (x0 * x0).T @ (f0 * f0)
    n = np.rint(mx.astype(np.float32).T @ mf.astype(np.float32))
    with np.errstate(divide="ignore", invalid="ignore"):
        t = pay / np.sqrt(payda)
    return t, n


def ikiz(X, ZH, w):
    a = np.nan_to_num(X[w])
    b = np.nan_to_num(ZH[w])
    a = a - a.mean(0)
    b = b - b.mean(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = a / np.sqrt((a * a).sum(0))
        b = b / np.sqrt((b * b).sum(0))
    rho = np.nan_to_num(a).T @ np.nan_to_num(b)
    return np.abs(rho) > 0.9


def main():
    d = hazirla()
    X, F, ZH = d["X"], d["F"], d["ZH"]
    on_sem, hd_sem = np.asarray(d["on_sem"]).astype(str), np.asarray(d["hd_sem"]).astype(str)
    gun = pd.DatetimeIndex(TAKVIM)
    kendi = on_sem[:, None] == hd_sem[None, :]
    satir = []

    def ekle(olcu, deger, ana, tol, tur):
        satir.append(dict(olcu=olcu, benim=deger, ana_ajan=ana, tolerans=tol, tur=tur))

    # ---------------- Tasarim A
    ws = (gun >= "2008-01-01") & (gun <= "2018-12-31")
    wt = (gun >= "2019-01-01") & (gun <= "2026-11-27")
    ts, ns = tara(X, F, ws)
    tt, nt = tara(X, F, wt)
    tw = ikiz(X, ZH, ws)
    gec = (ns >= 400) & (nt >= 300) & ~tw & ~kendi & np.isfinite(ts) & np.isfinite(tt)
    np.savez(os.path.join(ONB, "tarama_A.npz"), ts=ts.astype(np.float32), tt=tt.astype(np.float32),
             ns=ns.astype(np.int16), nt=nt.astype(np.int16), gec=gec, ikiz=tw, on_sem=on_sem, hd_sem=hd_sem)
    m = int(gec.sum())
    a_s, a_t = np.abs(ts[gec]), np.sign(ts[gec]) * tt[gec]
    log("gecerli", m, "ikiz", int((tw & (ns >= 400) & (nt >= 300)).sum()))
    ekle("oncu sayisi", X.shape[1], 4157, 0.05, "oran")
    ekle("hedef sayisi", F.shape[1], 2539, 0.05, "oran")
    ekle("gecerli cift", m, 3266279, 0.05, "oran")
    ekle("|t_secim|>=4", int((a_s >= 4).sum()), 319, 0.05, "oran")
    ekle("beklenen |t|>=4 (normal)", round(m * 2 * norm.sf(4), 1), 207, 0.05, "oran")
    p = np.sort(2 * norm.sf(a_s))
    k = np.where(p <= 0.10 * np.arange(1, m + 1) / m)[0]
    kbh = int(k[-1] + 1) if len(k) else 0
    esik = float(np.sort(a_s)[::-1][kbh - 1]) if kbh else np.nan
    ekle("BH q=0.10 secilen", kbh, 2, 0, "mutlak")
    ekle("BH esik |t|", round(esik, 3), 5.44, 0.05, "fark")
    ana_kal = {0: (0.010, 2159052), 1: (0.029, 934583), 2: (0.061, 161463), 3: (0.112, 10862),
               4: (0.302, 309), 5: (0.815, 10)}
    for lo in range(0, 7):
        sec = (a_s >= lo) & (a_s < lo + 1) if lo < 6 else (a_s >= 6)
        ad = f"{lo}-{lo + 1}" if lo < 6 else "6+"
        ana = ana_kal.get(lo, (np.nan, np.nan))
        ekle(f"kalibrasyon {ad} ort hizali t", round(float(a_t[sec].mean()), 4) if sec.any() else np.nan,
             ana[0], 0.05, "fark")
        ekle(f"kalibrasyon {ad} cift", int(sec.sum()), ana[1], 0.05, "oran")
    ekle("taban oran |t|<1 -> hizali t>=2.5", round(float((a_t[a_s < 1] >= 2.5).mean()), 5), 0.0070, 0.0005, "fark")
    log("Tasarim A bitti")

    # ---------------- Yuruyen secim
    HUY, DV, RN = d["HUY"], d["DV"], d["RN"]
    x0 = np.nan_to_num(X)
    islem = []
    for Y in range(2012, 2027):
        w = (gun >= f"{Y - 4}-01-01") & (gun <= f"{Y - 1}-12-31")
        t, n = tara(X, F, w)
        tw = ikiz(X, ZH, w)
        ok = (n >= 500) & ~tw & ~kendi & np.isfinite(t) & (np.abs(t) >= 4)
        at = np.where(ok, np.abs(t), -1.0)
        W = np.zeros_like(t)
        sira = np.argsort(-at, axis=0)[:5]  # her hedef icin en iyi 5
        for r_ in range(5):
            i = sira[r_]
            j = np.arange(t.shape[1])
            g = at[i, j] > 0
            W[i[g], j[g]] = np.sign(t[i[g], j[g]])
        kk = (W != 0).sum(0)
        W = W / np.sqrt(np.maximum(kk, 1))
        gi = np.where((gun.year == Y) & (gun <= "2026-11-25"))[0]
        S = x0[gi] @ W
        al = (S >= 1) & HUY[gi] & np.isfinite(RN[gi]) & (kk > 0)[None, :]
        di, hj = np.where(al)
        dvv = DV[gi][di, hj]
        mal = np.where(dvv >= 1e8, 5, np.where(dvv >= 2e7, 10, 20)) / 1e4
        brut = RN[gi][di, hj]
        islem.append(pd.DataFrame(dict(gun=gi[di], hedef=hj, brut=brut, net=brut - mal, dv=dvv)))
        log("yil", Y, "hedef-secili", int((kk > 0).sum()), "islem", len(di))
    tr = pd.concat(islem, ignore_index=True)
    tr.to_parquet(os.path.join(ONB, "yuruyen_islemler.parquet"))
    tum = np.where((gun >= "2012-01-01") & (gun <= "2026-11-25"))[0]

    def ozet(df, ad, ana):
        g = df.groupby("gun").net.mean().reindex(tum, fill_value=0.0)
        tst = g.mean() / g.std() * np.sqrt(len(g))
        ekle(f"yuruyen {ad} islem", len(df), ana[0], 0.05, "oran")
        if ana[1] is not None:
            ekle(f"yuruyen {ad} brut bps/islem", round(df.brut.mean() * 1e4, 2), ana[1], 2, "fark")
        ekle(f"yuruyen {ad} net bps/islem", round(df.net.mean() * 1e4, 2), ana[2], 2, "fark")
        ekle(f"yuruyen {ad} t (gunluk portfoy)", round(float(tst), 2), ana[3], 0.3, "fark")

    ozet(tr, "butun", (44784, 7.8, -1.2, -0.59))
    ozet(tr[tr.dv >= 1e8], "buyuk", (18988, None, 2.3, 0.99))

    out = pd.DataFrame(satir)

    def karar(r):
        if not np.isfinite(r.ana_ajan) or not np.isfinite(r.benim):
            return "-"
        if r.tur == "oran":
            f = abs(r.benim - r.ana_ajan) / max(abs(r.ana_ajan), 1e-12)
        else:
            f = abs(r.benim - r.ana_ajan)
        return "UYUSUYOR" if f <= r.tolerans + 1e-12 else "UYUSMUYOR"

    out["karar"] = out.apply(karar, axis=1)
    out.to_csv(os.path.join(CIKTI, "yeniden_uretim_genis.csv"), index=False)
    pd.set_option("display.width", 200)
    print(out.to_string())
    log("bitti")


if __name__ == "__main__":
    main()
