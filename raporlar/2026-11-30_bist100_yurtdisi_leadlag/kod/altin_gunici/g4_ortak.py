"""G4 ortak: v2 paneli üzerinde rastgele (giriş, çıkış) indeksli getiri, EWMA z, NW-HAC, olay takvimi."""
import sys
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/altin_veri")
import numpy as np, pandas as pd
from ortak_altin import panel_v2, getiri_v2, ET

RES = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/ek/altin_res"
IS0, IS1, OOS1 = pd.Timestamp("2024-07-01"), pd.Timestamp("2025-09-01"), pd.Timestamp("2026-12-01")
HL = 20  # EWMA yarı ömrü (gözlem); önceden sabit, ayarlanmadı


class Panel:
    def __init__(self, sicrama_haric=False, ozel_haric=True):
        H = panel_v2()
        H = H[H.index >= "2024-07-10"]
        self.H = H
        self.T = H.index
        self.et = H.index.tz_convert(ET)
        self.hET = np.asarray(self.et.hour)
        self.day = pd.DatetimeIndex(H.islem_gunu).values
        self.n = len(H)
        self.cache = {}
        self.sic, self.ozel = sicrama_haric, ozel_haric

    def _prep(self, sym):
        if sym in self.cache:
            return self.cache[sym]
        H = self.H
        bad = H["hafta_sonu"].astype(bool) | H["veri_hata"].astype(bool)
        if f"roll_v2_{sym}" in H:
            bad |= H[f"roll_v2_{sym}"].astype(bool)
        if self.sic and f"sicrama_v2_{sym}" in H:
            bad |= H[f"sicrama_v2_{sym}"].astype(bool)
        if self.ozel:
            bad |= H["ozel_gun"].astype(bool)
        fr = (H[f"barvar_v2_{sym}"] if f"barvar_v2_{sym}" in H else H[f"barvar_{sym}"]).astype(bool).values
        fr0 = fr | (H["cme_ara"].astype(bool).values & np.r_[False, fr[:-1]])
        cb = np.cumsum(bad.values.astype(int))
        self.cache[sym] = (H[sym].values, fr, fr0, cb)
        return self.cache[sym]

    def ret(self, sym, i0, i1):
        lp, fr, fr0, cb = self._prep(sym)
        i0 = np.asarray(i0); i1 = np.asarray(i1)
        ok = (i0 >= 0) & (i1 < self.n) & (i1 > i0)
        a, b = np.clip(i0, 0, self.n - 1), np.clip(i1, 0, self.n - 1)
        v = ok & (cb[b] - cb[a] == 0) & fr[b] & fr0[a]
        r = lp[b] - lp[a]
        return np.where(v, r, np.nan)

    def ret_ext(self, sym, i0, i1):
        """Dış seri (ör. orto. altın) için aynı maskeyle — sym panel sütunu olmalı."""
        return self.ret(sym, i0, i1)


def ewma_z(x, slot, hl=HL, minp=10):
    """x: sinyal; slot: dilim etiketi. Her dilimde t-1'e kadarki EWMA oynaklık (yalnız geçerli gözlemler)."""
    x = pd.Series(x); out = pd.Series(np.nan, index=x.index)
    for s, grp in x.groupby(np.asarray(slot)):
        v = grp.dropna()
        if len(v) == 0:
            continue
        sig = np.sqrt((v ** 2).ewm(halflife=hl, min_periods=minp).mean().shift(1))
        out.loc[v.index] = (v / sig).values
    return out.values


def nw_t(x, lag=5):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n < 10:
        return np.nan, np.nan
    m = x.mean(); e = x - m
    v = e @ e / n
    for l in range(1, lag + 1):
        v += 2 * (1 - l / (lag + 1)) * (e[l:] @ e[:-l]) / n
    se = np.sqrt(v / n)
    return m / se if se > 0 else np.nan, se


def nw_ols(y, X, lag=5):
    """OLS + NW kovaryans. Döner: beta, t"""
    y = np.asarray(y, float); X = np.asarray(X, float)
    ok = ~np.isnan(y) & ~np.isnan(X).any(1)
    y, X = y[ok], X[ok]; n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; u = y - X @ b
    S = (X * u[:, None]).T @ (X * u[:, None]) / n
    for l in range(1, lag + 1):
        G = (X[l:] * u[l:, None]).T @ (X[:-l] * u[:-l, None]) / n
        S += (1 - l / (lag + 1)) * (G + G.T)
    V = n * XtXi @ S @ XtXi
    return b, b / np.sqrt(np.diag(V)), V


# ---------------- olay takvimi (bilinen tarihler; 2026 BLS tarihleri resmî takvimle doğrulanmadı) ----------------
FOMC = ["2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18", "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
        "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
        "2026-07-29", "2026-09-16", "2026-10-28"]
CPI = ["2024-07-11", "2024-08-14", "2024-09-11", "2024-10-10", "2024-11-13", "2024-12-11", "2025-01-15", "2025-02-12",
       "2025-03-12", "2025-04-10", "2025-05-13", "2025-06-11", "2025-07-15", "2025-08-12", "2025-09-11", "2025-10-24",
       "2025-12-18", "2026-01-13", "2026-02-13", "2026-03-11", "2026-04-10", "2026-05-12", "2026-06-10", "2026-07-14",
       "2026-08-12", "2026-09-11", "2026-10-14", "2026-11-10"]
NFP = ["2024-07-05", "2024-08-02", "2024-09-06", "2024-10-04", "2024-11-01", "2024-12-06", "2025-01-10", "2025-02-07",
       "2025-03-07", "2025-04-04", "2025-05-02", "2025-06-06", "2025-07-03", "2025-08-01", "2025-09-05", "2025-11-20",
       "2025-12-16", "2026-01-09", "2026-02-11", "2026-03-06", "2026-04-03", "2026-05-08", "2026-06-05", "2026-07-02",
       "2026-08-07", "2026-09-04", "2026-10-02", "2026-11-06"]


def olay_pencereleri():
    P = []
    for d in CPI + NFP:
        dd = pd.Timestamp(d)
        P.append((pd.Timestamp(dd.year, dd.month, dd.day, 8).tz_localize(ET).tz_convert("UTC"),
                  pd.Timestamp(dd.year, dd.month, dd.day, 11).tz_localize(ET).tz_convert("UTC"), "CPI/NFP"))
    for d in FOMC:
        dd = pd.Timestamp(d)
        P.append((pd.Timestamp(dd.year, dd.month, dd.day, 14).tz_localize(ET).tz_convert("UTC"),
                  pd.Timestamp(dd.year, dd.month, dd.day, 16).tz_localize(ET).tz_convert("UTC"), "FOMC"))
    return P


def olay_bar_maskesi(T):
    """T (UTC ızgara): (T-1s, T] olay penceresine değiyorsa True"""
    ti = T.as_unit("ns").asi8; f = np.zeros(len(T), bool); hr = 3_600_000_000_000
    for a, b, _ in olay_pencereleri():
        f |= (ti > a.value) & (ti - hr < b.value)
    return f
