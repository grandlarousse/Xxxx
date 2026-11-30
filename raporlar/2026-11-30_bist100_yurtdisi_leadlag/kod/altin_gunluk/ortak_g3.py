"""G3 altın kolu, günlük: ortak veri hazırlığı ve kural motoru (şartname YONTEM_altin_v2, DONDURULDU).
Kullanım: python3 -I kurallar_g3.py ; python3 -I betimsel_g3.py
Zaman kuralı: sinyal t kapanışı (16:00 ET), giriş t+1 açılışı. Aynı 16:00 fiyatıyla giriş yok.
"""
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm

RAW = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin"
BASE = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag"
RES = os.path.join(BASE, "ek", "altin_res")
os.makedirs(RES, exist_ok=True)
LAM = 0.94            # EWMA (RiskMetrics) — oynaklık t-1'e kadar
START, END = "2005-01-01", "2026-11-27"
PER = {"IS": ("2005-01-01", "2016-12-31"), "OOS": ("2017-01-01", END),
       "OOS1": ("2017-01-01", "2021-12-31"), "OOS2": ("2022-01-01", END)}
RT = 2.0              # bps gidiş-dönüş (ETF), stres = 4


def ld(sym):
    d = pd.read_parquet(os.path.join(RAW, "daily", sym + ".parquet"))
    d.index = pd.DatetimeIndex(d["ldate"]).normalize()
    d = d[(d.index >= "2004-11-18") & (d.index <= END)]
    return d[["o", "c", "adj"]].astype(float)


def ewma_sig_prev(r):
    """t anındaki z için oynaklık: t-1'e kadarki getirilerden EWMA (λ=0,94; ileriye bakmaz; ≥20 gözlem)."""
    r2 = pd.Series(r) ** 2
    v = r2.ewm(alpha=1 - LAM, adjust=False, min_periods=20, ignore_na=True).mean().shift(1)
    return np.sqrt(v)


def yarim_ve_tatil(idx):
    idx = pd.DatetimeIndex(idx)
    half = np.zeros(len(idx), bool)
    for i, d in enumerate(idx):
        if (d.month == 7 and d.day == 3) or (d.month == 12 and d.day == 24):
            half[i] = True
        if d.month == 11 and d.weekday() == 4:
            # Şükran Günü ertesi Cuma: Kasım'ın 4. Perşembesi + 1
            thu = [x for x in pd.date_range(f"{d.year}-11-01", f"{d.year}-11-30") if x.weekday() == 3][3]
            if d == thu + pd.Timedelta(days=1):
                half[i] = True
    prev = np.r_[np.datetime64("NaT"), idx.values[:-1].astype("datetime64[D]")]
    hol = np.zeros(len(idx), bool)
    cur = idx.values.astype("datetime64[D]")
    hol[1:] = np.busday_count(prev[1:], cur[1:]) > 1
    return half, hol


def veri():
    g, s, x = ld("GLD"), ld("SPY"), ld("^GSPC")
    D = pd.DataFrame(index=x.index.intersection(g.index).intersection(s.index))
    for nm, d in (("GLD", g), ("SPY", s)):
        d = d.reindex(D.index)
        D[nm + "_c"] = np.log(d.adj)                       # temettü düzeltmeli kapanış
        D[nm + "_o"] = np.log(d.o * d.adj / d.c)            # açılış aynı oranla düzeltildi
        D[nm + "_oc"] = np.log(d.c / d.o) * 1e4             # aynı gün açılış -> kapanış (bps)
    D["SPX_c"] = np.log(x.c.reindex(D.index))
    for nm in ("GLD", "SPY", "SPX"):
        D["r_" + nm] = D[nm + "_c"].diff() * 1e4
    for nm in ("GLD", "SPY"):
        D["gap_" + nm] = (D[nm + "_o"] - D[nm + "_c"].shift()) * 1e4
    D["sig_SPX"] = ewma_sig_prev(D["r_SPX"])
    D["sig_GLD"] = ewma_sig_prev(D["r_GLD"])
    D["sig_SPY"] = ewma_sig_prev(D["r_SPY"])
    D["z_SPX"] = D.r_SPX / D.sig_SPX
    D["z_GLD"] = D.r_GLD / D.sig_GLD
    half, hol = yarim_ve_tatil(D.index)
    D["yarim"], D["tatil_donus"] = half, hol
    D["excl"] = half | hol
    # D9: 60 günlük korelasyon, t-1'e kadar
    D["rho60_prev"] = D.r_SPX.rolling(60).corr(D.r_GLD).shift(1)
    return D


def hac_t(y, lag, X=None):
    y = np.asarray(y, float)
    m = ~np.isnan(y)
    if X is None:
        Xm = np.ones((m.sum(), 1))
    else:
        X = np.asarray(X, float).reshape(len(y), -1)
        m &= ~np.isnan(X).any(1)
        Xm = sm.add_constant(X[m])
    if m.sum() < 10 or np.nanstd(y[m]) == 0:
        return np.nan, np.nan, np.nan
    f = sm.OLS(y[m], Xm).fit(cov_type="HAC", cov_kwds={"maxlags": int(max(lag, 1))})
    return f.params[0], f.tvalues[0], f.pvalues[0]


class Motor:
    """Tek bacaklı kural: sinyal dizisi s_t ∈ {-1,0,+1} (t kapanışı), giriş t+1 açılış, çıkış t+h kapanış.
    Örtüşmeyen: pozisyondayken gelen sinyal yok sayılır. Maliyet RT/2 girişte + RT/2 çıkışta."""

    def __init__(self, D, tgt):
        self.D = D
        self.n = len(D)
        self.o = D[tgt + "_o"].values
        self.c = D[tgt + "_c"].values
        self.oc = D[tgt + "_oc"].values
        self.rc = D["r_" + tgt].values
        self.gap = D["gap_" + tgt].values
        self.sig = D["sig_" + tgt].values
        self.excl = D["excl"].values
        self.R = {}

    def Rh(self, h):
        if h not in self.R:
            R = np.full(self.n, np.nan)
            e = np.arange(self.n - h + 1)
            R[e] = (self.c[e + h - 1] - self.o[e]) * 1e4
            self.R[h] = R
        return self.R[h]

    def islemler(self, s, h, sicrama_haric=False):
        """Dönen: girişleri (sinyal günü t, giriş e=t+1, yön, brüt bps)."""
        R = self.Rh(h)
        s = np.asarray(s, float)
        cand = np.where((s != 0) & ~np.isnan(s))[0]
        cand = cand[cand + h < self.n]
        ok = ~self.excl[cand] & ~self.excl[cand + 1] & ~np.isnan(R[cand + 1])
        if sicrama_haric:  # ex-ante: giriş anındaki açılış boşluğu > 5σ(t) ise girme
            ok &= ~(np.abs(self.gap[cand + 1]) > 5 * np.nan_to_num(self.sig[cand + 1], nan=1e9))
        cand = cand[ok]
        if h == 1:
            sel = cand
        else:
            sel, busy = [], -1
            for t in cand:
                if t >= busy:
                    sel.append(t)
                    busy = t + h        # t+h kapanışında çıkış; aynı gün yeni sinyal alınabilir
            sel = np.array(sel, int)
        d = s[sel]
        return sel, d, d * R[sel + 1]

    def gunluk(self, s, h, rt=RT, sicrama_haric=False):
        """Takvim günlük P&L (bps; pozisyon yoksa 0) — HAC t ve alfa regresyonu için."""
        sel, d, _ = self.islemler(s, h, sicrama_haric)
        g = np.zeros(self.n)
        pos = np.zeros(self.n)
        for k in range(h):
            dd = sel + 1 + k
            r = self.oc[dd] if k == 0 else self.rc[dd]
            np.add.at(g, dd, d * r)
            np.add.at(pos, dd, d)
        cost = np.zeros(self.n)
        np.add.at(cost, sel + 1, rt / 2)
        np.add.at(cost, sel + h, rt / 2)
        return g, cost, pos, sel, d


class MotorD8:
    """İki bacak, oynaklık eşitlemeli: spread = SPY - k*GLD, k = σ_SPY/σ_GLD (IS'te sabit).
    Sinyal haftanın son işlem günü kapanışında; pozisyon sonraki açılıştan bir sonraki sinyalin ertesi açılışına."""

    def __init__(self, D, k):
        self.D, self.k, self.n = D, k, len(D)
        oo_s = (D.SPY_o.shift(-1) - D.SPY_o).values * 1e4
        oo_g = (D.GLD_o.shift(-1) - D.GLD_o).values * 1e4
        self.oo_s, self.oo_g = np.nan_to_num(oo_s), np.nan_to_num(oo_g)
        self.sp = (D.SPY_c - D.GLD_c).values
        wk = D.index.to_period("W-FRI")
        self.fri = np.r_[wk[1:] != wk[:-1], True]   # haftanın son işlem günü
        self.fri[-1] = False
        self.excl = D["yarim"].values

    def zs(self, w):
        sp = pd.Series(self.sp)
        return ((sp - sp.rolling(w).mean()) / sp.rolling(w).std()).values

    def gunluk(self, z, mod, rt=RT):
        sig = np.where(np.abs(z) > 1, np.sign(z), 0.0)
        if mod == "mr":
            sig = -sig
        sig = np.where(np.isnan(z), 0.0, sig)
        pos = np.zeros(self.n)
        cur = 0.0
        fidx = np.where(self.fri)[0]
        hold_from = {}
        for t in fidx:
            if self.excl[t]:
                continue           # yarım gün kapanışı sinyal olmaz; eski pozisyon sürer
            hold_from[t + 1] = sig[t]
        p = 0.0
        sigday = np.full(self.n, -1)
        last = -1
        for i in range(self.n):
            if i in hold_from:
                p = hold_from[i]
                last = i - 1
            pos[i] = p
            sigday[i] = last
        g = pos * (self.oo_s - self.k * self.oo_g)
        dp = np.abs(np.diff(np.r_[0.0, pos]))
        cost = dp * (rt / 2) * (1 + self.k)
        # işlem = sıfırdan farklı pozisyonlu haftalık tutuş
        starts = np.array(sorted(i for i, v in hold_from.items() if v != 0 and i < self.n), int)
        return g, cost, pos, starts - 1, np.sign(pos[starts]) if len(starts) else np.array([])


def donem_maske(idx, p):
    a, b = PER[p]
    return (idx >= a) & (idx <= b)


def stat_boot_idx(n, reps, blk=5, seed=7):
    rng = np.random.default_rng(seed)
    I = np.empty((reps, n), np.int32)
    I[:, 0] = rng.integers(0, n, reps)
    newb = rng.random((reps, n)) < 1.0 / blk
    rs = rng.integers(0, n, (reps, n))
    for j in range(1, n):
        I[:, j] = np.where(newb[:, j], rs[:, j], (I[:, j - 1] + 1) % n)
    return I
