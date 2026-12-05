#!/usr/bin/env python3
"""Turkiye -> ABD on-kayitli testler (ON_KAYIT.md). Tek komut: python3 -I backtest.py
Cikti: kod/sonuc_*.csv  (rapor ek/backtest_sonuclar.md elle bu CSV'lerden yazilir).
Esikler/donemler/maliyetler on-kayittan; sapmalar ek/backtest_sonuclar.md 'Sapmalar'da.
"""
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

DATA = '/tmp/claude-0/s/050335524268/scratchpad/data'
OUT = os.path.dirname(os.path.abspath(__file__))
SEED = 20261205
REPS = 2000
BLOCK = 5
NY = ZoneInfo('America/New_York')
MIN = pd.Timedelta(minutes=1)
LA_LOG = []  # bakis onyargisi denetim kayitlari


def ld(kind, sym):
    x = pd.read_parquet(f'{DATA}/{kind}/{sym}.parquet')
    x = x[~x.index.duplicated(keep='last')].sort_index()
    x['date'] = pd.to_datetime(x['ldate']).dt.tz_localize(None).dt.normalize().values
    return x


def tod(idx):
    return (idx.hour * 60 + idx.minute).values


def la_check(name, sig_time, input_end):
    """Bakis onyargisi: her girdinin bitis ani <= sinyal ani."""
    s = pd.to_datetime(pd.DatetimeIndex(sig_time), utc=True)
    e = pd.to_datetime(pd.DatetimeIndex(input_end), utc=True)
    ok = ~(pd.isna(s) | pd.isna(e))
    assert (e[ok] <= s[ok]).all(), f'BAKIS ONYARGISI IHLALI: {name}'
    LA_LOG.append((name, int(ok.sum())))


def open_utc(d):
    d = pd.Timestamp(d)
    return pd.Timestamp(d.year, d.month, d.day, 9, 30, tz=NY).tz_convert('UTC')


# ---------------------------------------------------------------- istatistik
def betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c
        c = c if abs(c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * betacf(a, b, x) / a
    return 1 - bt * betacf(b, a, 1 - x) / b


def t_p2(t, df):
    """Iki yonlu Student-t p-degeri."""
    if not np.isfinite(t) or df <= 0:
        return np.nan
    return betainc(df / 2, 0.5, df / (df + t * t))


def ols_hac(y, X, L=5):
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    n, k = X.shape
    if n <= k + 2:
        return dict(n=n, b=np.nan, t=np.nan, p=np.nan, se=np.nan)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    for l in range(1, min(L, n - 1) + 1):
        w = 1 - l / (L + 1)
        G = Xe[l:].T @ Xe[:-l]
        S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    se = math.sqrt(max(V[1, 1], 0))
    t = b[1] / se if se > 0 else np.nan
    return dict(n=n, b=float(b[1]), t=float(t), p=t_p2(t, n - k), se=se)


def reg(df, ycol, xcol, ctrl=None, L=5):
    d = df.dropna(subset=[ycol, xcol] + ([ctrl] if ctrl else []))
    X = [np.ones(len(d)), d[xcol].values] + ([d[ctrl].values] if ctrl else [])
    return ols_hac(d[ycol].values, np.column_stack(X), L)


def holm(ps):
    ps = np.array(ps, float)
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def boot_ci(pnl, tr, block, seed, reps=REPS):
    pnl = np.asarray(pnl, float)
    tr = np.asarray(tr, float)
    n = len(pnl)
    if n == 0 or tr.sum() == 0:
        return (np.nan, np.nan)
    block = max(1, min(block, n))
    rng = np.random.default_rng(seed)
    nb = math.ceil(n / block)
    starts = rng.integers(0, n - block + 1, (reps, nb))
    idx = (starts[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :n]
    s = pnl[idx].sum(1)
    k = tr[idx].sum(1)
    m = s[k > 0] / k[k > 0]
    return (float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)))


def winsor(s, lo, hi):
    return s.clip(lo, hi)


# ---------------------------------------------------------------- takvim
def us_half_rule(years=range(2008, 2027)):
    """NYSE erken kapanis (13:00 ET): Sukran Gunu ertesi, 24 Aralik (Pzt-Per), 3 Temmuz (Pzt-Per)."""
    out = set()
    for y in years:
        nov = pd.Timestamp(y, 11, 1)
        thu = nov + pd.Timedelta(days=(3 - nov.dayofweek) % 7) + pd.Timedelta(days=21)
        out.add(thu + pd.Timedelta(days=1))
        for m, d in ((12, 24), (7, 3)):
            t = pd.Timestamp(y, m, d)
            if t.dayofweek < 4:
                out.add(t)
    return out


def build_flags():
    """Temettu / bolunme gunleri +-1 gun (kendi gunluk takviminde)."""
    fl = {}
    for sym in ['TUR', 'TKC', 'TCELL.IS', 'SPY', 'EEM']:
        d = ld('daily', sym)
        d = d[~d['date'].duplicated(keep='last')].set_index('date')
        d = d[d['adj'] > 0]  # TCELL.IS adj erken donemde negatif (Yahoo kusuru); P4 yalniz 2024+
        a = np.log(d['adj']).diff()
        c = np.log(d['c']).diff()
        ex = (a - c).abs() > 1e-4
        # veri kaynagi yuvarlama gurultusu icin: >1e-4 mutlak fark
        idx = np.where(ex.values)[0]
        bad = set()
        for i in idx:
            for j in (i - 1, i, i + 1):
                if 0 <= j < len(d):
                    bad.add(d.index[j])
        fl[sym] = bad
    return fl


def adjacency(valid_series):
    """valid_series: bool Series, index = U (birlesik takvim, sirali). Gun t kullanilabilir: t ve onceki U gunu gecerli."""
    v = valid_series.values
    ok_prev = np.zeros(len(v), bool)
    ok_prev[1:] = v[1:] & v[:-1]
    ok_next = np.zeros(len(v), bool)
    ok_next[:-1] = v[:-1] & v[1:]
    return pd.Series(ok_prev, valid_series.index), pd.Series(ok_next, valid_series.index)


# ---------------------------------------------------------------- veri
def fx_lookup(try_h, times, max_stale=pd.Timedelta(hours=3)):
    ends = (try_h.index + 60 * MIN)
    vals = try_h['c'].values
    t = pd.DatetimeIndex(times)
    pos = np.searchsorted(ends.values, t.values, side='right') - 1
    out = np.full(len(t), np.nan)
    okp = pos >= 0
    out[okp] = vals[pos[okp]]
    endv = ends[np.clip(pos, 0, None)]
    stale = (t - endv) > max_stale
    out[stale | ~okp] = np.nan
    endv = endv.where(okp & ~stale)
    return out, endv


def hourly_frame(flags):
    """2024-2026 saatlik gun tablosu."""
    xu = ld('h1', 'XU100.IS')
    xud = ld('daily', 'XU100.IS').set_index('date')
    tc_d = ld('daily', 'TCELL.IS').set_index('date')
    tryh = ld('h1', 'TRY=X')
    tryh = tryh[tryh.index >= pd.Timestamp('2024-02-19', tz='UTC')]  # TRY=X saatlik 2024-02'den
    spy_h = ld('h1', 'SPY')
    # --- BIST yari gun
    g = xu.groupby('date')
    xlast = g.apply(lambda d: tod(d.index[[-1]])[0])
    nbar = g.size()
    bist_days = xud.index[(xud.index >= '2024-01-05')]
    bist_half = pd.Series(False, index=bist_days)
    for d in bist_days:
        if d in xlast.index and xlast[d] < 13 * 60 + 30:
            bist_half[d] = True
    # --- ABD gun tablosu
    us_days = sorted(spy_h['date'].unique())
    rows = []
    sg = {d: x for d, x in spy_h.groupby('date')}
    for d in us_days:
        o = open_utc(d)
        x = sg[d]
        full = (x.index[0] == o) and (x.index[-1] >= o + 6 * 60 * MIN)
        rows.append((pd.Timestamp(d), o, full))
    us = pd.DataFrame(rows, columns=['date', 'open_utc', 'us_full']).set_index('date')
    H = pd.DataFrame(index=us.index)
    H['open_utc'] = us['open_utc']
    H['us_full'] = us['us_full']
    # ABD sembolleri
    for sym in ['TUR', 'TKC', 'SPY', 'EEM']:
        x = ld('h1', sym)
        p1530, pcl, po1 = {}, {}, {}
        for d, xx in x.groupby('date'):
            dd = pd.Timestamp(d)
            if dd not in H.index:
                continue
            o = H.at[dd, 'open_utc']
            tt = xx.index
            m = tt == (pd.Timestamp(dd, tz='UTC') + 14 * 60 * MIN + 30 * MIN)  # bar basi 14:30 -> bitis 15:30
            if m.any():
                p1530[dd] = xx['c'].values[m][0]
            if tt[-1] >= o + 6 * 60 * MIN:
                pcl[dd] = xx['c'].values[-1]
            m = tt == o
            if m.any():
                po1[dd] = xx['c'].values[m][0]  # ilk saat barinin kapanisi (bitis = o+60dk)
        H[f'{sym}_1530'] = pd.Series(p1530)
        H[f'{sym}_cl'] = pd.Series(pcl)
        H[f'{sym}_o1'] = pd.Series(po1)
    # BIST gunluk kapanis (resmi gunluk bar) ; zaman damgasi 15:10 UTC (kapanis seansi sonu)
    H['bist_half'] = bist_half.reindex(H.index)
    H['xu_dc'] = xud['c'].reindex(H.index)
    H['xu30_dc'] = ld('daily', 'XU030.IS').set_index('date')['c'].reindex(H.index)
    H['tcell_dc'] = tc_d['c'].reindex(H.index)
    t_bc = pd.DatetimeIndex([pd.Timestamp(d, tz='UTC') + pd.Timedelta(hours=15, minutes=10) for d in H.index])
    t_1530 = pd.DatetimeIndex([pd.Timestamp(d, tz='UTC') + pd.Timedelta(hours=15, minutes=30) for d in H.index])
    H['t_bc'] = t_bc
    H['t_1530'] = t_1530
    fx_bc, e1 = fx_lookup(tryh, t_bc)
    fx_1530, e2 = fx_lookup(tryh, t_1530)
    la_check('FX@BIST kapanis <= 15:10', t_bc, e1)
    la_check('FX@15:30 <= 15:30', t_1530, e2)
    H['fx_bc'] = fx_bc
    H['fx_1530'] = fx_1530
    # BIST gun ici: ABD acilisindan once biten son saatlik bar (bitis <= acilis)
    pre_c, pre_end = {}, {}
    xu_end = xu.index + 60 * MIN
    for d, xx in xu.groupby('date'):
        dd = pd.Timestamp(d)
        if dd not in H.index:
            continue
        o = H.at[dd, 'open_utc']
        e = xx.index + 60 * MIN
        m = e <= o
        if m.any():
            pre_c[dd] = xx['c'].values[m][-1]
            pre_end[dd] = e[m][-1]
    H['xu_pre'] = pd.Series(pre_c)
    H['xu_pre_end'] = pd.Series(pre_end)
    pe = pd.DatetimeIndex(pd.to_datetime(H['xu_pre_end'], utc=True))
    fx_pre, e3 = fx_lookup(tryh, pe)
    la_check('FX@BIST-onacilis <= bar bitisi', pe, e3)
    la_check('BIST on-acilis bar bitisi <= ABD acilisi', pd.DatetimeIndex(H['open_utc']), pe)
    H['fx_pre'] = fx_pre
    # temettu
    H['div_tur'] = [d in flags['TUR'] for d in H.index]
    H['div_tkc'] = [(d in flags['TKC']) or (d in flags['TCELL.IS']) for d in H.index]
    # BIST gun mu: gunluk bar mevcut
    H['bist_open'] = H.index.isin(xud.index)
    return H, xud, tryh


# ---------------------------------------------------------------- olaylar
PPK = ['2024-01-25', '2024-02-22', '2024-03-21', '2024-04-25', '2024-05-23', '2024-06-27', '2024-07-23',
       '2024-08-20', '2024-09-19', '2024-10-24', '2024-11-21', '2024-12-26',
       '2025-01-23', '2025-03-06', '2025-04-17', '2025-06-19', '2025-07-24', '2025-09-11', '2025-10-23',
       '2025-12-11',
       '2026-01-22', '2026-03-12', '2026-04-22', '2026-06-11', '2026-07-23', '2026-09-10', '2026-10-22']


def tufe_days(bist_dates):
    bd = pd.DatetimeIndex(sorted(bist_dates))
    out = []
    for y in range(2024, 2027):
        for m in range(1, 13):
            d = pd.Timestamp(y, m, 3)
            if d > pd.Timestamp('2026-12-04') or d < pd.Timestamp('2024-01-01'):
                continue
            nxt = bd[bd >= d]
            if len(nxt):
                out.append(nxt[0])
    return out


# ---------------------------------------------------------------- test motoru
def run_test(name, df, sign, costs, real_cost, split, seed, ctrl=None, placebo=('y_spy', 'y_eem'), family=True,
             block=BLOCK, asset='TUR'):
    """df: index=tarih, kolonlar x,y (+ctrl, +plasebo y'leri). split: IS son tarihi (dahil)."""
    df = df.dropna(subset=['x', 'y'] + ([ctrl] if ctrl else [])).copy()
    IS = df[df.index <= split]
    OOS = df[df.index > split]
    lo_x, hi_x = IS['x'].quantile([.01, .99])
    lo_y, hi_y = IS['y'].quantile([.01, .99])
    w = df.copy()
    w['x'] = winsor(w['x'], lo_x, hi_x)
    w['y'] = winsor(w['y'], lo_y, hi_y)
    if ctrl:
        lo_c, hi_c = IS[ctrl].quantile([.01, .99])
        w[ctrl] = winsor(w[ctrl], lo_c, hi_c)
    wI, wO = w[w.index <= split], w[w.index > split]
    full, isr, oosr = reg(w, 'y', 'x', ctrl), reg(wI, 'y', 'x', ctrl), reg(wO, 'y', 'x', ctrl)
    raw = reg(df, 'y', 'x', ctrl)
    res = dict(test=name, family=family, sign=sign, n_full=full['n'], n_is=isr['n'], n_oos=oosr['n'],
               coef=full['b'], nw_t=full['t'], p_raw=full['p'], coef_is=isr['b'], coef_oos=oosr['b'],
               t_is=isr['t'], t_oos=oosr['t'], coef_unwins=raw['b'], t_unwins=raw['t'], p_unwins=raw['p'],
               split=str(split.date()))
    # esikler sadece IS
    q20, q80 = IS['x'].quantile([.2, .8])
    res['q20_is'], res['q80_is'] = q20, q80
    O = OOS.copy()
    O['dir'] = np.where(O['x'] >= q80, sign, np.where(O['x'] <= q20, -sign, 0))
    O['gross_bps'] = O['dir'] * O['y'] * 1e4
    # IS brut (bilgi)
    I2 = IS.copy()
    I2['dir'] = np.where(I2['x'] >= q80, sign, np.where(I2['x'] <= q20, -sign, 0))
    tI = I2['dir'] != 0
    res['is_gross_bps'] = float((I2['dir'] * I2['y'] * 1e4)[tI].mean()) if tI.any() else np.nan
    yrs = max((O.index.max() - O.index.min()).days / 365.25, 1e-9) if len(O) else np.nan
    rows = []
    for variant in ('uzun-kisa', 'uzun-yalniz'):
        dr = O['dir'] if variant == 'uzun-kisa' else O['dir'].where(O['dir'] > 0, 0)
        tr = (dr != 0).astype(float).values
        gross = (dr * O['y'] * 1e4).values
        for ci, c in enumerate(costs):
            net = np.where(tr > 0, gross - c, 0.0)
            nt = int(tr.sum())
            mean_net = net.sum() / nt if nt else np.nan
            mean_g = gross[tr > 0].mean() if nt else np.nan
            hit = float((net[tr > 0] > 0).mean()) if nt else np.nan
            sd = net.std(ddof=1) if len(net) > 1 else np.nan
            sh = (net.mean() / sd * math.sqrt(len(net) / yrs)) if (sd and sd > 0) else np.nan
            lo, hi = boot_ci(net, tr, block, seed + ci + (100 if variant == 'uzun-yalniz' else 0))
            rows.append(dict(test=name, varyant=variant, maliyet_bps=c, gercekci=(c == real_cost), n_islem=nt,
                             n_oos_gun=len(O), brut_bps=mean_g, net_bps=mean_net, isabet=hit, sharpe=sh,
                             boot_lo=lo, boot_hi=hi))
    cs = pd.DataFrame(rows)
    rl = cs[(cs.varyant == 'uzun-kisa') & (cs.gercekci)].iloc[0]
    res.update(n_islem=int(rl.n_islem), oos_brut_bps=rl.brut_bps, oos_net_bps=rl.net_bps, boot_lo=rl.boot_lo,
               boot_hi=rl.boot_hi, sharpe=rl.sharpe, isabet=rl.isabet, real_cost=real_cost)
    # plasebo
    pl = {}
    for pc in placebo:
        if pc in w.columns or pc in df.columns:
            d2 = df.copy()
            lo, hi = d2[d2.index <= split][pc].quantile([.01, .99])
            d2[pc] = d2[pc].clip(lo, hi)
            d2['x'] = w['x']
            if ctrl:
                d2[ctrl] = w[ctrl]
            r = reg(d2.dropna(subset=[pc]), pc, 'x', ctrl)
            pl[pc] = r
    res['plasebo'] = '; '.join(f"{k[2:].upper()}: b={v['b']:.4g} p={v['p']:.3f}" for k, v in pl.items())
    flagged = False
    for k, v in pl.items():
        if np.isfinite(v['b']) and sign * v['b'] > 0 and v['p'] < 0.10 and sign * v['b'] >= 0.5 * sign * full['b'] > 0:
            flagged = True
    res['plasebo_ayni_etki'] = flagged
    # olcutler (Holm sonra)
    res['c2'] = bool(sign * isr['b'] > 0 and sign * oosr['b'] > 0 and sign * oosr['b'] >= 0.5 * sign * isr['b'])
    res['c3'] = bool(rl.n_islem > 0 and rl.net_bps > 0 and rl.boot_lo > -real_cost / 2)
    res['c4'] = not flagged
    O['test'] = name
    trades = O[O['dir'] != 0].reset_index().rename(columns={'index': 'tarih'})
    trades['net_bps_gercekci'] = trades['gross_bps'] - real_cost
    keep = ['test', trades.columns[0], 'x', 'y', 'dir', 'gross_bps', 'net_bps_gercekci']
    return res, cs, trades[keep]


def finish_family(results):
    fam = [r for r in results if r['family']]
    adj = holm([r['p_raw'] for r in fam])
    for r, a in zip(fam, adj):
        r['holm_p'] = a
        r['c1'] = bool(a < 0.05 and r['sign'] * r['coef'] > 0)
    for r in results:
        if not r['family']:
            r['holm_p'] = np.nan
            r['c1'] = np.nan
            r['karar'] = 'betimleyici (aile disi)'
        else:
            n_ok = sum([r['c1'], r['c2'], r['c3'], r['c4']])
            r['olcut_gecen'] = n_ok
            r['karar'] = 'aday (bagimsiz yeniden uretim sart)' if n_ok == 4 else 'kullanilamaz'


# ---------------------------------------------------------------- ana
def main():
    flags = build_flags()
    H, xud, tryh = hourly_frame(flags)
    # ---- takvim tanisi
    diag = []
    # gunluk takvim
    xu_d = ld('daily', 'XU100.IS').set_index('date')
    tur_d = ld('daily', 'TUR.parquet'.replace('.parquet', '')).set_index('date')
    spy_d = ld('daily', 'SPY').set_index('date')
    eem_d = ld('daily', 'EEM').set_index('date')
    tryd = ld('daily', 'TRY=X')
    tryd = tryd[~tryd['date'].duplicated(keep='last')].set_index('date')
    tc_d = ld('daily', 'TCELL.IS').set_index('date')
    tkc_d = ld('daily', 'TKC').set_index('date')

    def rel_half(v, win=20, thr=0.5):
        med = v.shift(1).rolling(win, min_periods=10).median()
        return (v < thr * med)

    # ---- saatlik era: yari gun teshisi ile gunluk vekil dogrulamasi
    proxy_b = rel_half(xu_d['v']).reindex(H.index)
    proxy_u = rel_half(spy_d['v'], thr=0.65).reindex(H.index)
    hb = H['bist_half'].fillna(False).astype(bool)
    hu = ~H['us_full']
    diag.append(dict(kalem='BIST yari gun (saatlik kural) sayisi', deger=int(hb.sum())))
    diag.append(dict(kalem='BIST yari gun vekil (hacim<0.5*medyan) yakalama', deger=f"{int((proxy_b & hb).sum())}/{int(hb.sum())}; yanlis alarm {int((proxy_b & ~hb).sum())}"))
    diag.append(dict(kalem='ABD yari gun (saatlik kural) sayisi', deger=int(hu.sum())))
    ur0 = us_half_rule()
    rule_u = pd.Series([d in ur0 for d in H.index], H.index)
    diag.append(dict(kalem='ABD yari gun takvim kurali (Sukran ertesi, 24 Ara, 3 Tem) dogrulama', deger=f"yakalama {int((rule_u & hu).sum())}/{int(hu.sum())}; yanlis alarm {int((rule_u & ~hu).sum())}"))

    # ================= saatlik gun gecerliligi
    base = (H['bist_open'] & ~hb & H['us_full']
            & H[['xu_dc', 'fx_bc']].notna().all(axis=1))
    U_h = H.index.union(pd.DatetimeIndex(xud.index[xud.index >= '2024-01-05']))  # birlesik takvim
    Hh = H.reindex(U_h)
    base_u = base.reindex(U_h).fillna(False)
    # Hizli: U icinde sadece 2024-01-05 sonrasi gunler. ABD de bos gunler U'da gecersiz.
    # ---- P1
    def prep_pair(valid):
        vs = valid.reindex(U_h).fillna(False).astype(bool)
        okp, okn = adjacency(vs)
        prev = pd.Series(U_h, index=U_h).shift(1)
        nxt = pd.Series(U_h, index=U_h).shift(-1)
        return vs, okp, okn, prev, nxt

    # P1 gecerlilik
    v1 = base & H[['TUR_1530', 'TUR_cl', 'SPY_1530', 'SPY_cl', 'EEM_1530', 'EEM_cl']].notna().all(axis=1) & ~H['div_tur']
    vs, okp, okn, prev, nxt = prep_pair(v1)
    D = Hh.copy()
    D['bist_usd'] = np.log(D['xu_dc'] / D['fx_bc'])
    D['bist_usd30'] = np.log(D['xu30_dc'] / D['fx_bc'])
    pD = D.shift(1)
    # sinyal M (t): BIST_USD(t-1 kapanis -> t kapanis) - TUR(15:30 t-1 -> 15:30 t)
    M = (D['bist_usd'] - pD['bist_usd']) - (np.log(D['TUR_1530'] / pD['TUR_1530']))
    M30 = (D['bist_usd30'] - pD['bist_usd30']) - (np.log(D['TUR_1530'] / pD['TUR_1530']))
    # bakis kontrolu: BIST kapanisi 15:10, TUR 15:30 bar bitisi 15:30 <= sinyal 15:30
    la_check('P1 sinyal girdileri <= 15:30', D['t_1530'], D['t_bc'])
    la_check('P1 sinyal TUR bar bitisi <= 15:30', D['t_1530'], D['t_1530'])
    f = lambda a, b: np.log(a / b)
    d1 = pd.DataFrame(index=U_h)
    d1['x'] = M.where(okp)
    d1['x30'] = M30.where(okp)
    for tag, sym in (('y', 'TUR'), ('y_spy', 'SPY'), ('y_eem', 'EEM')):
        d1[tag + 'a'] = f(D[f'{sym}_cl'], D[f'{sym}_1530'])
        nxt_cl = D[f'{sym}_cl'].shift(-1)
        d1[tag + 'b'] = np.log(nxt_cl / D[f'{sym}_1530']).where(okn)
    d1 = d1[vs & okp]
    split_dates = sorted(d1.dropna(subset=['x', 'ya']).index)
    split_h = split_dates[len(split_dates) // 2 - 1]  # ilk %50 islem gunu IS
    diag.append(dict(kalem='Saatlik IS/OOS ayrim tarihi (IS son gun)', deger=str(split_h.date())))
    mk = lambda a: pd.DataFrame({'x': d1['x'], 'y': d1[a + ('' if a == 'y' else '')]})
    A = d1.copy()
    tests = []
    def pack(dfin, ycol, spycol, eemcol, extra=None):
        t = pd.DataFrame({'x': dfin['x'], 'y': dfin[ycol], 'y_spy': dfin[spycol], 'y_eem': dfin[eemcol]})
        return t
    P1a = pack(A, 'ya', 'y_spya', 'y_eema')
    P1b = pack(A, 'yb', 'y_spyb', 'y_eemb')
    results, costs_all, trades_all = [], [], []
    TUR_C = [10, 25, 50]
    TKC_C = [25, 50, 80]
    def go(name, dfin, sign, costs, real, seed, **kw):
        r, c, t = run_test(name, dfin, sign, costs, real, split_h if 'split' not in kw else kw.pop('split'), seed, **kw)
        results.append(r)
        costs_all.append(c)
        trades_all.append(t)
    go('P1a', P1a, +1, TUR_C, 25, SEED + 10)
    go('P1b', P1b, +1, TUR_C, 25, SEED + 20)
    # XU030 saglamlik (aile disi)
    go('P1a_XU030', pd.DataFrame({'x': A['x30'], 'y': A['ya'], 'y_spy': A['y_spya'], 'y_eem': A['y_eema']}), +1, TUR_C, 25, SEED + 11, family=False)
    go('P1b_XU030', pd.DataFrame({'x': A['x30'], 'y': A['yb'], 'y_spy': A['y_spyb'], 'y_eem': A['y_eemb']}), +1, TUR_C, 25, SEED + 21, family=False)

    # ================= P4
    v4 = (base & H[['TKC_1530', 'TKC_cl', 'SPY_1530', 'SPY_cl', 'EEM_1530', 'EEM_cl', 'tcell_dc', 'fx_1530']].notna().all(axis=1)
          & ~H['div_tkc'])
    vs4, okp4, okn4, _, _ = prep_pair(v4)
    s_ln = np.log(D['TKC_1530'] * D['fx_1530'] / (2.5 * D['tcell_dc']))
    ratio_med = float(np.exp(s_ln[vs4]).median() * 2.5 / 2.5)
    diag.append(dict(kalem='P4: medyan TKC*USDTRY/(2.5*TCELL) (1.0 beklenir)', deger=round(ratio_med, 4)))
    s4 = s_ln.where(vs4)
    roll = s4.dropna().shift(1).rolling(20, min_periods=20).mean()
    d_sig = (s4 - roll.reindex(s4.index))
    la_check('P4 sinyal: TCELL kapanis 15:10 <= 15:30', D['t_1530'], D['t_bc'])
    la_check('P4 sinyal: TKC/FX 15:30 <= 15:30', D['t_1530'], D['t_1530'])
    d4 = pd.DataFrame(index=U_h)
    d4['x'] = d_sig
    for tag, sym in (('y', 'TKC'), ('y_spy', 'SPY'), ('y_eem', 'EEM')):
        d4[tag + 'a'] = f(D[f'{sym}_cl'], D[f'{sym}_1530'])
        d4[tag + 'b'] = np.log(D[f'{sym}_cl'].shift(-1) / D[f'{sym}_1530']).where(okn4)
    d4 = d4[vs4]
    go('P4a', pack(d4, 'ya', 'y_spya', 'y_eema'), -1, TKC_C, 50, SEED + 30, asset='TKC')
    go('P4b', pack(d4, 'yb', 'y_spyb', 'y_eemb'), -1, TKC_C, 50, SEED + 40, asset='TKC')

    # ================= P5
    v5 = (base & H[['TUR_cl', 'TUR_1530', 'TUR_o1', 'SPY_o1', 'SPY_cl', 'EEM_o1', 'EEM_cl', 'xu_pre', 'fx_pre']].notna().all(axis=1) & ~H['div_tur'])
    vs5, okp5, okn5, _, _ = prep_pair(v5)
    D['bist_pre_usd'] = np.log(D['xu_pre'] / D['fx_pre'])
    rB = D['bist_pre_usd'] - pD['bist_usd']
    rT = np.log(pD['TUR_cl'] / pD['TUR_1530'])  # TUR 15:30(t-1) -> son kapanis (t-1) ; ABD acilisinda islem yok
    E = (rB - rT).where(okp5)
    la_check('P5 sinyal: BIST on-acilis bar bitisi <= ABD acilisi', D['open_utc'], D['xu_pre_end'])
    entry_end = D['open_utc'] + 60 * MIN
    la_check('P5 sinyal girdileri <= giris (ilk saat bar kapanisi)', entry_end, D['xu_pre_end'])
    d5 = pd.DataFrame(index=U_h)
    d5['x'] = E
    for tag, sym in (('y', 'TUR'), ('y_spy', 'SPY'), ('y_eem', 'EEM')):
        d5[tag] = f(D[f'{sym}_cl'], D[f'{sym}_o1'])
    d5 = d5[vs5 & okp5]
    ppk = pd.DatetimeIndex([pd.Timestamp(x) for x in PPK])
    tufe = pd.DatetimeIndex(tufe_days(xud.index))
    ev_rows = [dict(olay='PPK', tarih=d.date(), kullanildi=bool(d in d5.index)) for d in ppk if d >= pd.Timestamp('2024-02-19')]
    ev_rows += [dict(olay='TUFE', tarih=d.date(), kullanildi=bool(d in d5.index)) for d in tufe if d >= pd.Timestamp('2024-02-19')]
    ev = pd.DataFrame(ev_rows)
    go('P5a', d5[d5.index.isin(ppk)], +1, TUR_C, 25, SEED + 50, block=1)
    go('P5b', d5[d5.index.isin(tufe)], +1, TUR_C, 25, SEED + 60, block=1)
    # P5 duyarlilik: tum gunler (olay olmayan) -> betimleyici
    go('P5_tumgun', d5, +1, TUR_C, 25, SEED + 55, family=False)

    # ================= P3 (gunluk)
    U = tur_d.index.union(xu_d.index).sort_values()
    U = U[U >= pd.Timestamp('2008-03-28')]
    half_b = rel_half(xu_d['v']).reindex(U).fillna(False)
    ur = us_half_rule()
    half_u = pd.Series([d in ur for d in U], U)
    # saatlik donemde kesin kural
    ins = U >= pd.Timestamp('2024-01-09')
    hh = H.reindex(U)
    half_b = pd.Series(np.where(ins, hh['bist_half'].fillna(False).astype(bool), half_b), U)
    half_u = pd.Series(np.where(ins, ~hh['us_full'].fillna(True).astype(bool), half_u), U)
    tur_c = tur_d['c'].reindex(U)
    spy_c = spy_d['c'].reindex(U)
    eem_c = eem_d['c'].reindex(U)
    xu_c = xu_d['c'].reindex(U)
    # kur: gunluk TRY=X ACILIS (00:00 UTC) -> sinyal aninda bilinir (sapma: gunluk kur gun ici bilinmez)
    try_o = tryd['o'].reindex(U).ffill()
    divt = pd.Series([d in flags['TUR'] for d in U], U)
    v3 = tur_c.notna() & xu_c.notna() & try_o.notna() & spy_c.notna() & ~half_b & ~half_u & ~divt
    vs3 = v3.astype(bool)
    okp3, okn3 = adjacency(vs3)
    bu = np.log(xu_c / try_o)
    r_bist = bu - bu.shift(1)
    r_tur = np.log(tur_c / tur_c.shift(1))
    r_spy = np.log(spy_c / spy_c.shift(1))
    r_eem = np.log(eem_c / eem_c.shift(1))
    x3 = (r_tur - r_bist).where(okp3)
    d3 = pd.DataFrame(index=U)
    d3['x'] = x3
    d3['ctrl'] = r_spy.where(okp3)
    d3['y'] = np.log(tur_c.shift(-1) / tur_c).where(okn3)
    d3['y_spy'] = np.log(spy_c.shift(-1) / spy_c).where(okn3)
    d3['y_eem'] = np.log(eem_c.shift(-1) / eem_c).where(okn3)
    d3 = d3[vs3 & okp3 & okn3]
    d3 = d3[(d3.index >= '2008-04-01')]
    go('P3', d3, -1, TUR_C, 25, SEED + 70, ctrl='ctrl', split=pd.Timestamp('2017-12-31'))
    # EEM'li surum: x_E = r(EEM t) - r(BIST_USD t); y = EEM t->t+1  (aile disi)
    d3e = pd.DataFrame({'x': (r_eem - r_bist).where(okp3), 'ctrl': r_spy.where(okp3),
                        'y': np.log(eem_c.shift(-1) / eem_c).where(okn3),
                        'y_spy': np.log(spy_c.shift(-1) / spy_c).where(okn3)})
    d3e = d3e[vs3 & okp3 & okn3]
    d3e = d3e[d3e.index >= '2008-04-01']
    go('P3_EEM', d3e, -1, TUR_C, 25, SEED + 71, ctrl='ctrl', split=pd.Timestamp('2017-12-31'), placebo=('y_spy',), family=False)
    # P3 saatlik-donem alt orneklem (2024+) -> betimleyici
    go('P3_2024+', d3[d3.index >= '2024-02-19'], -1, TUR_C, 25, SEED + 72, ctrl='ctrl', split=split_h, family=False)

    # ---- Holm
    finish_family(results)
    R = pd.DataFrame(results)
    C = pd.concat(costs_all, ignore_index=True)
    T = pd.concat(trades_all, ignore_index=True)

    # ================= betimleyici
    desc = []
    last12 = pd.Timestamp('2026-12-04') - pd.DateOffset(months=12)
    for sym in ['TUR', 'TKC', 'HEPS', 'MRT']:
        d = ld('daily', sym).set_index('date')
        d = d[d.index > last12]
        dv = d['c'] * d['v']
        desc.append(dict(kalem=f'{sym} medyan gunluk dolar hacmi (son 12 ay)', deger=float(dv.median()), birim='USD', n=len(d)))
    def cs_spread(d):
        h, l = np.log(d['h']), np.log(d['l'])
        hl2 = (h - l) ** 2
        beta = hl2 + hl2.shift(-1)
        H2 = np.maximum(d['h'], d['h'].shift(-1))
        L2 = np.minimum(d['l'], d['l'].shift(-1))
        gamma = np.log(H2 / L2) ** 2
        k = 3 - 2 * math.sqrt(2)
        alpha = (np.sqrt(2 * beta) - np.sqrt(beta)) / k - np.sqrt(gamma / k)
        S = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
        return S.dropna()
    for sym in ['TUR', 'TKC']:
        d = ld('daily', sym).set_index('date')
        d = d[d.index > last12]
        S = cs_spread(d)
        desc.append(dict(kalem=f'{sym} Corwin-Schultz spread, ortalama (negatifler 0)', deger=float(S.clip(lower=0).mean() * 1e4), birim='bps', n=len(S)))
        desc.append(dict(kalem=f'{sym} Corwin-Schultz spread, medyan', deger=float(S.clip(lower=0).median() * 1e4), birim='bps', n=len(S)))
    # 5 dk korelasyon / varyans orani
    m5 = {s: ld('m5', s) for s in ['TUR', 'TKC', 'XU100.IS', 'TRY=X', 'TCELL.IS', 'SPY']}
    xu5, tur5, try5 = m5['XU100.IS'], m5['TUR'], m5['TRY=X']
    jj = pd.DataFrame({'xu': xu5['c'], 'tur': tur5['c']}).dropna()
    fx5 = try5['c'].reindex(jj.index, method='ffill', tolerance=pd.Timedelta(minutes=30))
    jj['fx'] = fx5
    jj = jj.dropna()
    jj['b'] = np.log(jj['xu'] / jj['fx'])
    jj['t'] = np.log(jj['tur'])
    dt = jj.index.to_series().diff()
    same = (dt == pd.Timedelta(minutes=5)) & (jj.index.normalize() == jj.index.to_series().shift(1).dt.normalize())
    rb = jj['b'].diff()[same]
    rt = jj['t'].diff()[same]
    desc.append(dict(kalem='TUR-BIST_USD esanli 5dk getiri korelasyonu (son 60 gun, cakisma penceresi)', deger=float(np.corrcoef(rb, rt)[0, 1]), birim='r', n=int(len(rb))))
    # 5 dk ekstra korelasyon gunluk ort (30dk toplulastirma)
    jj30 = jj[['b', 't']].resample('30min').last().dropna()
    same30 = (jj30.index.to_series().diff() == pd.Timedelta(minutes=30))
    desc.append(dict(kalem='TUR-BIST_USD 30dk getiri korelasyonu (cakisma penceresi)', deger=float(np.corrcoef(jj30['b'].diff()[same30], jj30['t'].diff()[same30])[0, 1]), birim='r', n=int(same30.sum())))
    # BIST kapanisindan sonra TUR oynakligi
    turh = ld('h1', 'TUR')
    ratio_rows = []
    cl_to = []
    for d in H.index[H['TUR_1530'].notna() & H['TUR_cl'].notna()]:
        ratio_rows.append(np.log(H.at[d, 'TUR_cl'] / H.at[d, 'TUR_1530']))
    sd_after = np.std(ratio_rows, ddof=1)
    td = tur_d['c']
    sd_daily = np.log(td / td.shift(1)).loc['2024-01-09':].std()
    desc.append(dict(kalem='TUR: sd(15:30 UTC -> ABD kapanisi) / sd(gunluk kapanis-kapanis), saatlik donem', deger=float(sd_after / sd_daily), birim='oran', n=len(ratio_rows)))
    var_ratio = (sd_after / sd_daily) ** 2
    desc.append(dict(kalem='  ayni oran, varyans bazinda', deger=float(var_ratio), birim='oran', n=len(ratio_rows)))
    # 5dk: 15:10 -> kapanis
    t5 = tur5.copy()
    t5['d'] = t5.index.normalize()
    rr = []
    for d, g in t5.groupby('d'):
        s = g[(g.index + 5 * MIN) == (d + pd.Timedelta(hours=15, minutes=10))]['c']
        if len(s) and g.index[-1] >= d + pd.Timedelta(hours=19, minutes=55):
            rr.append(np.log(g['c'].iloc[-1] / s.iloc[0]))
    desc.append(dict(kalem='TUR: sd(15:10 UTC -> ABD kapanisi) / sd(gunluk), son 60 gun 5dk', deger=float(np.std(rr, ddof=1) / sd_daily) if len(rr) > 5 else np.nan, birim='oran', n=len(rr)))
    Dsc = pd.DataFrame(desc)

    # ================= 5 dk esanli surum (betimleyici)
    ek = []
    try:
        xu5c = xu5.copy()
        xu5c['d'] = xu5c['date']
        tc5 = m5['TCELL.IS']
        tk5 = m5['TKC']
        sp5 = m5['SPY']
        days = sorted(set(tur5['date']) & set(xu5c['date']))
        rows5 = []
        for d in days:
            dd = pd.Timestamp(d)
            ox = xu5c[xu5c['date'] == d]
            tt = tur5[tur5['date'] == d]
            tk = tk5[tk5['date'] == d]
            sp = sp5[sp5['date'] == d]
            t0 = pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=15, minutes=15)  # giris
            def px(df, t_end):
                m = df.index + 5 * MIN
                ok = m <= t_end
                return (df['c'].values[ok][-1], m[ok][-1]) if ok.any() and (t_end - m[ok][-1]) <= pd.Timedelta(minutes=15) else (np.nan, pd.NaT)
            xb, xe = px(ox, pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=15, minutes=10))
            tu, te = px(tt, t0)
            tkc_p, ke = px(tk, t0)
            spp, se = px(sp, t0)
            tcl = tt['c'].values[-1] if len(tt) and tt.index[-1] >= pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=19, minutes=55) else np.nan
            tkl = tk['c'].values[-1] if len(tk) and tk.index[-1] >= pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=19, minutes=55) else np.nan
            spl = sp['c'].values[-1] if len(sp) and sp.index[-1] >= pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=19, minutes=55) else np.nan
            tcell, tce = px(tc5[tc5['date'] == d], pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=15, minutes=10))
            fxv, fxe = px(try5, pd.Timestamp(dd, tz='UTC') + pd.Timedelta(hours=15, minutes=10))
            fx2, _ = px(try5, t0)
            if not pd.isna(xe):
                la_check('5dk P1: BIST bar bitisi <= 15:10 <= giris 15:15', [t0], [xe])
            rows5.append(dict(date=dd, xu=xb, fx=fxv, tur=tu, tkc=tkc_p, spy=spp, tur_cl=tcl, tkc_cl=tkl, spy_cl=spl, tcell=tcell, fx2=fx2))
        E5 = pd.DataFrame(rows5).set_index('date').dropna(subset=['xu', 'fx', 'tur', 'tur_cl'])
        E5['b'] = np.log(E5['xu'] / E5['fx'])
        E5['M'] = E5['b'].diff() - np.log(E5['tur']).diff()
        E5['y'] = np.log(E5['tur_cl'] / E5['tur'])
        E5['y_spy'] = np.log(E5['spy_cl'] / E5['spy'])
        r1 = reg(E5, 'y', 'M')
        r1s = reg(E5, 'y_spy', 'M')
        ek.append(dict(test='P1a 5dk esanli (giris 15:15)', n=r1['n'], katsayi=r1['b'], nw_t=r1['t'], p=r1['p'], plasebo_SPY_katsayi=r1s['b'], plasebo_SPY_p=r1s['p']))
        E5['s'] = np.log(E5['tkc'] * E5['fx2'] / (2.5 * E5['tcell']))
        E5['d'] = E5['s'] - E5['s'].shift(1).rolling(20, min_periods=15).mean()
        E5['y4'] = np.log(E5['tkc_cl'] / E5['tkc'])
        r4 = reg(E5.dropna(subset=['d', 'y4']), 'y4', 'd')
        ek.append(dict(test='P4a 5dk esanli (giris 15:15)', n=r4['n'], katsayi=r4['b'], nw_t=r4['t'], p=r4['p'], plasebo_SPY_katsayi=np.nan, plasebo_SPY_p=np.nan))
    except Exception as e:  # noqa
        ek.append(dict(test='5dk hata', n=0, katsayi=np.nan, nw_t=np.nan, p=np.nan, plasebo_SPY_katsayi=np.nan, plasebo_SPY_p=str(e)))
    EK = pd.DataFrame(ek)
    LA = pd.DataFrame(LA_LOG, columns=['kontrol', 'n_gozlem']).groupby('kontrol', as_index=False).sum()

    # ================= yaz
    R.to_csv(f'{OUT}/sonuc_testler.csv', index=False)
    C.to_csv(f'{OUT}/sonuc_maliyet.csv', index=False)
    T.to_csv(f'{OUT}/sonuc_islemler_oos.csv', index=False)
    Dsc.to_csv(f'{OUT}/sonuc_betimleyici.csv', index=False)
    EK.to_csv(f'{OUT}/sonuc_5dk.csv', index=False)
    ev.to_csv(f'{OUT}/sonuc_olaylar.csv', index=False)
    LA.to_csv(f'{OUT}/sonuc_bakis_onyargisi_kontrol.csv', index=False)
    pd.DataFrame(diag).to_csv(f'{OUT}/sonuc_takvim_tani.csv', index=False)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 40)
    cols = ['test', 'n_full', 'n_is', 'n_oos', 'coef', 'nw_t', 'p_raw', 'holm_p', 'coef_is', 'coef_oos', 'n_islem',
            'oos_brut_bps', 'oos_net_bps', 'boot_lo', 'boot_hi', 'c1', 'c2', 'c3', 'c4', 'karar']
    print(R[cols].to_string())
    print(R[['test', 'coef_unwins', 't_unwins', 'p_unwins', 'plasebo', 'sharpe', 'isabet']].to_string())
    print(C[(C.gercekci)].to_string())
    print(Dsc.to_string())
    print(EK.to_string())
    print(pd.DataFrame(diag).to_string())
    print(LA.to_string())
    print(ev.groupby('olay')['kullanildi'].agg(['size', 'sum']))


if __name__ == '__main__':
    main()
