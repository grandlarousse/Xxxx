#!/usr/bin/env python3
"""Ek on-kayit testleri (ON_KAYIT.md 'Ek on kayit' ve 'Ek on kayit 2'): P6a/b, P7a/b, P9, P10a/b, P11, betimleyiciler.
Tek komut: python3 -I backtest2.py   (backtest.py'nin fonksiyonlarini ice aktarir, onu DEGISTIRMEZ)
Cikti: kod/sonuc2_*.csv. Uygulama kararlari backtest.py ile ayni (bkz. ek/backtest_sonuclar.md 'Sapmalar').
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I bayragi betik dizinini yoldan cikarir

import numpy as np
import pandas as pd

import backtest as bt
from backtest import MIN, SEED, ld, la_check

OUT = bt.OUT
S2 = SEED + 1000
TUR_C = [10, 25, 50]


def div_flags(sym):
    d = ld('daily', sym)
    d = d[~d['date'].duplicated(keep='last')].set_index('date')
    d = d[d['adj'] > 0]
    a = np.log(d['adj']).diff()
    c = np.log(d['c']).diff()
    idx = np.where(((a - c).abs() > 1e-4).values)[0]
    bad = set()
    for i in idx:
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(d):
                bad.add(d.index[j])
    return bad


def asset_cols(sym, H):
    x = ld('h1', sym)
    p1530, pcl, po1, pop = {}, {}, {}, {}
    for d, xx in x.groupby('date'):
        dd = pd.Timestamp(d)
        if dd not in H.index:
            continue
        o = H.at[dd, 'open_utc']
        tt = xx.index
        m = tt == (pd.Timestamp(dd, tz='UTC') + 14 * 60 * MIN + 30 * MIN)
        if m.any():
            p1530[dd] = xx['c'].values[m][0]
        if tt[-1] >= o + 6 * 60 * MIN:
            pcl[dd] = xx['c'].values[-1]
        m = tt == o
        if m.any():
            po1[dd] = xx['c'].values[m][0]
            pop[dd] = xx['o'].values[m][0]
    return {f'{sym}_1530': pd.Series(p1530), f'{sym}_cl': pd.Series(pcl), f'{sym}_o1': pd.Series(po1),
            f'{sym}_op': pd.Series(pop)}


def pre_cols(sym, H):
    x = ld('h1pp', sym)
    pre, moved, start = {}, {}, {}
    for d, xx in x.groupby('date'):
        dd = pd.Timestamp(d)
        if dd not in H.index:
            continue
        t12 = pd.Timestamp(dd, tz='UTC') + 12 * 60 * MIN
        m = xx.index == t12
        if m.any():
            r = xx[m].iloc[0]
            pre[dd] = r['c']
            moved[dd] = bool(r['h'] > r['l'] or r['o'] != r['c'])
            start[dd] = t12
    return pd.Series(pre), pd.Series(moved, dtype=object), pd.Series(start)


def dollar_vol(sym, last12):
    d = ld('daily', sym).set_index('date')
    d = d[d.index > last12]
    dv = d['c'] * d['v']
    return float(dv.median()), float((d['v'] == 0).mean()), len(d)


def main():
    LA = bt.LA_LOG
    flags = bt.build_flags()
    for s in ('HEPS', 'MRT', 'BBVA'):
        flags[s] = div_flags(s)
    H, xud, tryh = bt.hourly_frame(flags)
    LA.clear()  # backtest.py'nin kendi denetimleri sonuc_bakis_onyargisi_kontrol.csv'de; burada yalniz yeniler
    for s in ('HEPS', 'MRT', 'BBVA'):
        for k, v in asset_cols(s, H).items():
            H[k] = v
    for k, v in asset_cols('SPY', H).items():
        H[k] = v
    for k, v in asset_cols('EEM', H).items():
        H[k] = v
    for s_ in ('TUR', 'TKC'):  # acilis fiyati (tani icin)
        H[f'{s_}_op'] = asset_cols(s_, H)[f'{s_}_op']
    # XBANK gunluk kapanis
    xb_d = ld('daily', 'XBANK.IS').set_index('date')
    H['xb_dc'] = xb_d['c'].reindex(H.index)
    # premarket
    tur_pre, tur_mv, tur_ps = pre_cols('TUR', H)
    tkc_pre, tkc_mv, tkc_ps = pre_cols('TKC', H)
    H['TUR_pre'], H['TUR_pre_mv'], H['TUR_pre_start'] = tur_pre, tur_mv, tur_ps
    H['TKC_pre'], H['TKC_pre_mv'], H['TKC_pre_start'] = tkc_pre, tkc_mv, tkc_ps
    t13 = pd.DatetimeIndex([pd.Timestamp(d, tz='UTC') + pd.Timedelta(hours=13) for d in H.index])
    H['t13'] = t13
    xu_h = ld('h1', 'XU100.IS')
    tc_h = ld('h1', 'TCELL.IS')
    xu13, xu13e = bt.fx_lookup(xu_h, t13, max_stale=90 * MIN)
    fxx, fxxe = bt.fx_lookup(tryh, pd.DatetimeIndex(xu13e).fillna(pd.Timestamp('2000-01-01', tz='UTC')))
    fxx = np.where(pd.isna(xu13e), np.nan, fxx)
    fxxe = pd.DatetimeIndex(fxxe)
    tc13, tc13e = bt.fx_lookup(tc_h, t13, max_stale=90 * MIN)
    fx13, fx13e = bt.fx_lookup(tryh, t13)
    H['xu13'], H['xu13_end'], H['fx_xu13'], H['fx_xu13_end'] = xu13, xu13e, fxx, fxxe
    H['tc13'], H['tc13_end'], H['fx13'], H['fx13_end'] = tc13, tc13e, fx13, fx13e
    H['div_heps'] = [d in flags['HEPS'] for d in H.index]
    H['div_mrt'] = [d in flags['MRT'] for d in H.index]
    H['div_bbva'] = [d in flags['BBVA'] for d in H.index]
    hb = H['bist_half'].fillna(False).astype(bool)
    base = (H['bist_open'] & ~hb & H['us_full'] & H[['xu_dc', 'fx_bc']].notna().all(axis=1))
    U_h = H.index.union(pd.DatetimeIndex(xud.index[xud.index >= '2024-01-05']))
    D = H.reindex(U_h)
    D['bist_usd'] = np.log(D['xu_dc'] / D['fx_bc'])
    D['bank_usd'] = np.log(D['xb_dc'] / D['fx_bc'])
    f = lambda a, b: np.log(a / b)

    def prep(valid):
        vs = valid.reindex(U_h).fillna(False).astype(bool)
        okp, okn = bt.adjacency(vs)
        return vs, okp, okn

    results, costs_all, trades_all, diag = [], [], [], []

    def go(name, dfin, sign, costs, real, seed, split, **kw):
        r, c, t = bt.run_test(name, dfin, sign, costs, real, split, seed, **kw)
        results.append(r)
        costs_all.append(c)
        trades_all.append(t)
        return r

    # ================= P6 / P7 / P9: ADR - BIST orani, beta IS'ten
    def pair_tests(sym, bcol, div, ta, tb, costs, real, seed, placebo_name):
        cols = [f'{sym}_1530', f'{sym}_cl', 'SPY_1530', 'SPY_cl']
        v = base & H[cols].notna().all(axis=1) & ~H[div]
        vs, okp, okn = prep(v)
        rB = D[bcol] - D[bcol].shift(1)
        rA = f(D[f'{sym}_1530'], D[f'{sym}_1530'].shift(1))
        ya = f(D[f'{sym}_cl'], D[f'{sym}_1530'])
        yb = f(D[f'{sym}_cl'].shift(-1), D[f'{sym}_1530']).where(okn)
        sa = f(D['SPY_cl'], D['SPY_1530'])
        sb = f(D['SPY_cl'].shift(-1), D['SPY_1530']).where(okn)
        cand = pd.DataFrame({'rB': rB.where(okp), 'rA': rA.where(okp), 'ya': ya})[vs & okp].dropna()
        split = cand.index[len(cand) // 2 - 1]
        IS = cand[cand.index <= split]
        assert IS.index.max() <= split  # beta yalniz IS'ten
        beta = float(np.cov(IS['rB'], IS['rA'])[0, 1] / IS['rB'].var())
        x = (beta * rB - rA).where(okp)
        # bakis onyargisi: BIST kapanisi (15:10) ve varlik 15:30 bar bitisi <= sinyal 15:30
        la_check(f'{ta[:-1]} sinyal: BIST kapanis 15:10 <= 15:30', D['t_1530'], D['t_bc'])
        la_check(f'{ta[:-1]} sinyal: {sym} 15:30 bar bitisi <= 15:30', D['t_1530'], D['t_1530'])
        la_check(f'{ta[:-1]} sinyal: FX@15:10 <= 15:30', D['t_1530'], D['t_bc'])
        d = pd.DataFrame({'x': x, 'ya': ya, 'yb': yb, 'sa': sa, 'sb': sb})[vs & okp]
        diag.append(dict(kalem=f'{ta[:-1]}: beta (IS) / IS son gun / N gecerli gun', deger=f'{beta:.4f} / {split.date()} / {len(cand)}'))
        go(ta, pd.DataFrame({'x': d['x'], 'y': d['ya'], 'y_spy': d['sa']}), +1, costs, real, seed, split, placebo=('y_spy',))
        go(tb, pd.DataFrame({'x': d['x'], 'y': d['yb'], 'y_spy': d['sb']}), +1, costs, real, seed + 10, split, placebo=('y_spy',))
        return beta, split

    pair_tests('HEPS', 'bist_usd', 'div_heps', 'P6a', 'P6b', [50, 80, 150], 80, S2 + 10, 'HEPS')
    pair_tests('MRT', 'bist_usd', 'div_mrt', 'P7a', 'P7b', [100, 150, 300], 150, S2 + 30, 'MRT')
    # P9: BBVA vs XBANK_USD (tek test, a)
    sym = 'BBVA'
    cols = ['BBVA_1530', 'BBVA_cl', 'SPY_1530', 'SPY_cl', 'xb_dc']
    v = base & H[cols].notna().all(axis=1) & ~H['div_bbva']
    vs, okp, okn = prep(v)
    rB = D['bank_usd'] - D['bank_usd'].shift(1)
    rA = f(D['BBVA_1530'], D['BBVA_1530'].shift(1))
    ya = f(D['BBVA_cl'], D['BBVA_1530'])
    sa = f(D['SPY_cl'], D['SPY_1530'])
    cand = pd.DataFrame({'rB': rB.where(okp), 'rA': rA.where(okp), 'ya': ya})[vs & okp].dropna()
    split9 = cand.index[len(cand) // 2 - 1]
    IS = cand[cand.index <= split9]
    assert IS.index.max() <= split9
    beta9 = float(np.cov(IS['rB'], IS['rA'])[0, 1] / IS['rB'].var())
    x9 = (beta9 * rB - rA).where(okp)
    la_check('P9 sinyal: BIST kapanis 15:10 <= 15:30', D['t_1530'], D['t_bc'])
    la_check('P9 sinyal: BBVA 15:30 bar bitisi <= 15:30', D['t_1530'], D['t_1530'])
    d9 = pd.DataFrame({'x': x9, 'y': ya, 'y_spy': sa})[vs & okp]
    diag.append(dict(kalem='P9: beta (IS) / IS son gun / N gecerli gun', deger=f'{beta9:.4f} / {split9.date()} / {len(cand)}'))
    go('P9', d9, +1, [5, 10, 25], 10, S2 + 50, split9, placebo=('y_spy',))

    # ================= P10 / P11 premarket
    def prem_base(sym, divcol):
        prev = base & H[[f'{sym}_1530']].notna().all(axis=1) & ~H[divcol]
        return prev

    # P10
    vprev10 = prem_base('TUR', 'div_tur').reindex(U_h).fillna(False).astype(bool)
    cur10 = (base & H[['TUR_pre', 'TUR_1530', 'TUR_o1', 'xu13', 'fx_xu13', 'SPY_op', 'SPY_o1', 'SPY_1530',
                       'EEM_op', 'EEM_o1', 'EEM_1530']].notna().all(axis=1) & ~H['div_tur'])
    n_base = int((base & H['TUR_1530'].notna() & ~H['div_tur']).sum())
    n_pre = int((base & H['TUR_1530'].notna() & ~H['div_tur'] & H['TUR_pre'].notna()).sum())
    cur10 = cur10.reindex(U_h).fillna(False).astype(bool)
    okp10 = cur10 & vprev10.shift(1, fill_value=False)
    D['bist13_usd'] = np.log(D['xu13'] / D['fx_xu13'])
    M10 = (D['bist13_usd'] - D['bist_usd'].shift(1)) - f(D['TUR_pre'], D['TUR_1530'].shift(1))
    la_check('P10 BIST bar bitisi <= 13:00', D['t13'], D['xu13_end'])
    la_check('P10 FX (BIST bar anina) <= 13:00', D['t13'], D['fx_xu13_end'])
    la_check('P10 TUR premarket bar bitisi (12:00+60dk) <= 13:00', D['t13'], pd.DatetimeIndex(D['TUR_pre_start']) + 60 * MIN)
    la_check('P10 TUR dun 15:30 <= bugun 13:00', D['t13'], D['t_1530'].shift(1))
    la_check('P10 cikis (normal seans ilk saat kapanisi) > 13:00 giris', D['open_utc'] + 60 * MIN,
             pd.Series(D['t13']).where(D['TUR_o1'].notna()))
    yA = f(D['TUR_o1'], D['TUR_pre'])
    yB = f(D['TUR_1530'], D['TUR_pre'])
    spA = f(D['SPY_o1'], D['SPY_op'])
    spB = f(D['SPY_1530'], D['SPY_op'])
    eeA = f(D['EEM_o1'], D['EEM_op'])
    eeB = f(D['EEM_1530'], D['EEM_op'])
    d10 = pd.DataFrame({'x': M10, 'ya': yA, 'yb': yB, 'sa': spA, 'sb': spB, 'ea': eeA, 'eb': eeB,
                        'mv': D['TUR_pre_mv']})[okp10]
    split10 = d10.dropna(subset=['x', 'ya']).index
    split10 = split10[len(split10) // 2 - 1]
    diag.append(dict(kalem='P10: TUR gecerli gun adayi / premarket bari VAR / dusen', deger=f'{n_base} / {n_pre} / {n_base - n_pre}'))
    diag.append(dict(kalem='P10: IS son gun / N islenebilir gun / bar hareketli gun', deger=f'{split10.date()} / {len(d10)} / {int(d10["mv"].fillna(False).astype(bool).sum())}'))
    C10 = [25, 50, 100]
    go('P10a', pd.DataFrame({'x': d10['x'], 'y': d10['ya'], 'y_spy': d10['sa'], 'y_eem': d10['ea']}), +1, C10, 50, S2 + 60, split10)
    go('P10b', pd.DataFrame({'x': d10['x'], 'y': d10['yb'], 'y_spy': d10['sb'], 'y_eem': d10['eb']}), +1, C10, 50, S2 + 70, split10)
    mvm = d10['mv'].fillna(False).astype(bool)
    dm = d10[mvm]
    go('P10a_hareketli', pd.DataFrame({'x': dm['x'], 'y': dm['ya'], 'y_spy': dm['sa'], 'y_eem': dm['ea']}), +1, C10, 50, S2 + 61, split10, family=False)
    go('P10b_hareketli', pd.DataFrame({'x': dm['x'], 'y': dm['yb'], 'y_spy': dm['sb'], 'y_eem': dm['eb']}), +1, C10, 50, S2 + 71, split10, family=False)

    # tani (on kayit disi): giris fiyatini sinyalden bagimsiz yap -> normal seans acilisi (premarket kapanisi yerine)
    tani = []
    dd10 = d10.copy()
    dd10['A'] = (D['bist13_usd'] - D['bist_usd'].shift(1))[dd10.index]
    dd10['B'] = f(D['TUR_pre'], D['TUR_1530'].shift(1))[dd10.index]
    dd10['negB'] = -dd10['B']
    dd10['ya'] = dd10['ya']
    for nm, xc in (('y~A (BIST hareketi)', 'A'), ('y~-B (TUR premarket hareketi)', 'negB'), ('y~x (A-B)', 'x')):
        r_ = bt.reg(dd10, 'ya', xc)
        tani.append(dict(test='P10a', model=nm, n=r_['n'], katsayi=r_['b'], nw_t=r_['t'], p=r_['p']))
    dd10['y_acilis'] = f(D['TUR_o1'], D['TUR_op'])[dd10.index]
    r_ = bt.reg(dd10, 'y_acilis', 'x')
    tani.append(dict(test='P10a', model='y=ln(o1/acilis acilisi)~x (premarket fiyatina baglanmayan getiri)', n=r_['n'], katsayi=r_['b'], nw_t=r_['t'], p=r_['p']))
    tani.append(dict(test='P10a', model='sd(x) / sd(A) / sd(B)', n=len(dd10), katsayi=float(dd10['x'].std()), nw_t=float(dd10['A'].std()), p=float(dd10['B'].std())))
    tani.append(dict(test='P10a', model='mediyan |ln(TUR_pre/TUR_1530 dun)| / ort |ln(TUR_o1/TUR_pre)| bps', n=len(dd10), katsayi=float(dd10['B'].abs().median() * 1e4), nw_t=float(dd10['ya'].abs().mean() * 1e4), p=np.nan))
    ya_ac = pd.DataFrame({'x': d10['x'], 'y': f(D['TUR_o1'], D['TUR_op'])[d10.index], 'y_spy': d10['sa'], 'y_eem': d10['ea']})
    yb_ac = pd.DataFrame({'x': d10['x'], 'y': f(D['TUR_1530'], D['TUR_op'])[d10.index], 'y_spy': d10['sb'], 'y_eem': d10['eb']})
    go('P10a_acilistan', ya_ac, +1, C10, 50, S2 + 62, split10, family=False)
    go('P10b_acilistan', yb_ac, +1, C10, 50, S2 + 72, split10, family=False)

    # P11
    vprev11 = prem_base('TKC', 'div_tkc').reindex(U_h).fillna(False).astype(bool)
    cur11 = (base & H[['TKC_pre', 'TKC_1530', 'tc13', 'fx13', 'SPY_op', 'SPY_1530', 'EEM_op', 'EEM_1530']].notna().all(axis=1) & ~H['div_tkc'])
    n_base11 = int((base & H['TKC_1530'].notna() & ~H['div_tkc']).sum())
    n_pre11 = int((base & H['TKC_1530'].notna() & ~H['div_tkc'] & H['TKC_pre'].notna()).sum())
    cur11 = cur11.reindex(U_h).fillna(False).astype(bool)
    s11 = np.log(D['TKC_pre'] * D['fx13'] / (2.5 * D['tc13'])).where(cur11)
    la_check('P11 TCELL bar bitisi <= 13:00', D['t13'], D['tc13_end'])
    la_check('P11 FX <= 13:00', D['t13'], D['fx13_end'])
    la_check('P11 TKC premarket bar bitisi <= 13:00', D['t13'], pd.DatetimeIndex(D['TKC_pre_start']) + 60 * MIN)
    roll = s11.dropna().shift(1).rolling(20, min_periods=20).mean()  # yalnizca onceki gunler
    x11 = (s11 - roll.reindex(s11.index))
    diag.append(dict(kalem='P11: parite medyan TKC_pre*FX/(2.5*TCELL)', deger=round(float(np.exp(s11.dropna()).median()), 4)))
    diag.append(dict(kalem='P11: TKC gecerli gun adayi / premarket bari VAR / dusen', deger=f'{n_base11} / {n_pre11} / {n_base11 - n_pre11}'))
    d11 = pd.DataFrame({'x': x11, 'y': f(D['TKC_1530'], D['TKC_pre']), 'y_spy': f(D['SPY_1530'], D['SPY_op']),
                        'y_eem': f(D['EEM_1530'], D['EEM_op']), 'mv': D['TKC_pre_mv']})[cur11]
    d11 = d11.dropna(subset=['x', 'y'])
    split11 = d11.index[len(d11) // 2 - 1]
    diag.append(dict(kalem='P11: IS son gun / N islenebilir gun', deger=f'{split11.date()} / {len(d11)}'))
    go('P11', d11[['x', 'y', 'y_spy', 'y_eem']], -1, C10, 50, S2 + 80, split11)
    d11a = pd.DataFrame({'x': d11['x'], 'y': f(D['TKC_1530'], D['TKC_op'])[d11.index], 'y_spy': d11['y_spy'], 'y_eem': d11['y_eem']})
    go('P11_acilistan', d11a, -1, C10, 50, S2 + 82, split11, family=False)
    dm11 = d11[d11['mv'].fillna(False).astype(bool)]
    go('P11_hareketli', dm11[['x', 'y', 'y_spy', 'y_eem']], -1, C10, 50, S2 + 81, split11, family=False)

    # ================= HOLM: 7 / 12 / 15
    old = pd.read_csv(f'{OUT}/sonuc_testler.csv')
    old = old[old['family'].astype(str) == 'True'][['test', 'p_raw', 'holm_p']].reset_index(drop=True)
    assert list(old['test']) == ['P1a', 'P1b', 'P4a', 'P4b', 'P5a', 'P5b', 'P3'] or len(old) == 7
    new_fam = [r for r in results if r['family']]
    order12 = ['P6a', 'P6b', 'P7a', 'P7b', 'P9']
    order15 = ['P10a', 'P10b', 'P11']
    pr = {r['test']: r['p_raw'] for r in new_fam}
    names7 = list(old['test'])
    p7 = list(old['p_raw'])
    names12 = names7 + order12
    p12 = p7 + [pr[k] for k in order12]
    names15 = names12 + order15
    p15 = p12 + [pr[k] for k in order15]
    h7 = dict(zip(names7, bt.holm(p7)))
    h12 = dict(zip(names12, bt.holm(p12)))
    h15 = dict(zip(names15, bt.holm(p15)))
    hs = pd.DataFrame({'test': names15, 'p_raw': p15,
                       'holm_7': [h7.get(k, np.nan) for k in names15],
                       'holm_12': [h12.get(k, np.nan) for k in names15],
                       'holm_15': [h15[k] for k in names15]})
    assert np.allclose(old['holm_p'].values, [h7[k] for k in names7])  # ilk calismayla ayni
    for r in results:
        if r['family']:
            r['holm_p'] = h15[r['test']]
            r['holm_7'], r['holm_12'] = h7.get(r['test'], np.nan), h12.get(r['test'], np.nan)
            r['c1'] = bool(r['holm_p'] < 0.05 and r['sign'] * r['coef'] > 0)
            r['olcut_gecen'] = sum([r['c1'], r['c2'], r['c3'], r['c4']])
            r['karar'] = 'aday (bagimsiz yeniden uretim sart)' if r['olcut_gecen'] == 4 else 'kullanilamaz'
        else:
            r['holm_p'] = np.nan
            r['c1'] = np.nan
            r['karar'] = 'betimleyici (aile disi)'

    # kapasite: medyan gunluk dolar hacminin %1'i (son 12 ay)
    last12 = pd.Timestamp('2026-12-04') - pd.DateOffset(months=12)
    cap = {}
    for s in ('TUR', 'TKC', 'HEPS', 'MRT', 'BBVA'):
        cap[s] = dollar_vol(s, last12)
    amap = {'P6a': 'HEPS', 'P6b': 'HEPS', 'P7a': 'MRT', 'P7b': 'MRT', 'P9': 'BBVA', 'P10a': 'TUR', 'P10b': 'TUR',
            'P11': 'TKC', 'P10a_hareketli': 'TUR', 'P10b_hareketli': 'TUR', 'P11_hareketli': 'TKC',
            'P10a_acilistan': 'TUR', 'P10b_acilistan': 'TUR', 'P11_acilistan': 'TKC'}
    for r in results:
        s = amap[r['test']]
        r['varlik'] = s
        r['medyan_dolar_hacim'] = cap[s][0]
        r['kapasite_usd'] = cap[s][0] * 0.01
    R = pd.DataFrame(results)
    C = pd.concat(costs_all, ignore_index=True)
    T = pd.concat(trades_all, ignore_index=True)

    # ================= P5b gercek TUFE tarihleri
    v5 = (base & H[['TUR_cl', 'TUR_1530', 'TUR_o1', 'SPY_o1', 'SPY_cl', 'EEM_o1', 'EEM_cl', 'xu_pre', 'fx_pre']].notna().all(axis=1) & ~H['div_tur'])
    vs5, okp5, okn5 = prep(v5)
    pD = D.shift(1)
    D['bist_pre_usd'] = np.log(D['xu_pre'] / D['fx_pre'])
    rB5 = D['bist_pre_usd'] - pD['bist_usd']
    rT5 = np.log(pD['TUR_cl'] / pD['TUR_1530'])
    E5 = (rB5 - rT5).where(okp5)
    d5 = pd.DataFrame({'x': E5, 'y': f(D['TUR_cl'], D['TUR_o1']), 'y_spy': f(D['SPY_cl'], D['SPY_o1']),
                       'y_eem': f(D['EEM_cl'], D['EEM_o1'])})[vs5 & okp5]
    split_h = pd.Timestamp(pd.read_csv(f'{OUT}/sonuc_takvim_tani.csv').query("kalem.str.contains('IS/OOS')", engine='python')['deger'].iloc[0])
    tufe_kural = pd.DatetimeIndex(bt.tufe_days(xud.index))
    # TUIK gercek yayin tarihleri (web, 2026 Oca-Haz + Kas 3 dogrulandi); Haziran 2026 yayini bayram nedeniyle 3 Haz yerine 5 Haz
    tufe_gercek = pd.DatetimeIndex([pd.Timestamp('2026-06-05') if d == pd.Timestamp('2026-06-03') else d for d in tufe_kural])
    rows5, ev5 = [], []
    for nm, dates in (('P5b_kural', tufe_kural), ('P5b_gercek', tufe_gercek)):
        r, c, t = bt.run_test(nm, d5[d5.index.isin(dates)], +1, TUR_C, 25, split_h, SEED + 60, block=1, family=False)
        r['karar'] = 'betimleyici (iki tanim yan yana)'
        rows5.append(r)
        ev5 += [dict(tanim=nm, tarih=d.date(), kullanildi=bool(d in d5.index)) for d in dates if d >= pd.Timestamp('2024-02-19')]
    P5 = pd.DataFrame(rows5)
    chk = pd.read_csv(f'{OUT}/sonuc_testler.csv').set_index('test').loc['P5b', 'p_raw']
    diag.append(dict(kalem='P5b kural (yeniden hesap) ham p / ilk calisma ham p', deger=f'{P5.loc[0, "p_raw"]:.4f} / {chk:.4f}'))
    # Holm 15 (P5b gercek ile)
    p15g = [P5.loc[1, 'p_raw'] if k == 'P5b' else p for k, p in zip(names15, p15)]
    hs['holm_15_P5b_gercek'] = bt.holm(p15g)
    hs.loc[hs.test == 'P5b', 'p_raw_P5b_gercek'] = P5.loc[1, 'p_raw']

    # ================= OTC ADR'ler
    try_d = ld('daily', 'TRY=X').set_index('date')
    try_d = try_d[~try_d.index.duplicated(keep='last')]
    pairs = [('AKBTY', 'AKBNK.IS'), ('TKGBY', 'GARAN.IS'), ('KHOLY', 'KCHOL.IS'), ('TKHVY', 'THYAO.IS'),
             ('TRKNY', 'TTKOM.IS'), ('AEBZY', 'AEFES.IS'), ('ACKAY', 'ARCLK.IS'), ('ERELY', 'EREGL.IS'),
             ('FOVSY', 'FROTO.IS'), ('TAVHY', 'TAVHL.IS'), ('TKKYY', 'SISE.IS'), ('EKIVY', 'ENKAI.IS'),
             ('KOZAY', 'KOZAL.IS'), ('TKYVY', 'VAKBN.IS'), ('TKFHY', 'TKFEN.IS'), ('UELKY', 'ULKER.IS'),
             ('AELIY', 'ANHYT.IS'), ('TKC', 'TCELL.IS')]
    import json
    orows = []
    t3y = pd.Timestamp('2023-12-05')
    for adr, loc in pairs:
        a = ld('daily', adr)
        a = a[~a['date'].duplicated(keep='last')].set_index('date')
        meta = json.load(open(f'{bt.DATA}/meta/{adr}.json'))
        med, zero, n12 = dollar_vol(adr, last12)
        row = dict(sembol=adr, borsa=meta.get('fullExchangeName'), yerel=loc, medyan_dolar_hacim=med, hacim0_gun_orani=zero,
                   n_gun_12ay=n12)
        lp = f'{bt.DATA}/daily/{loc}.parquet'
        if not os.path.exists(lp):
            row['not'] = 'yerel veri yok (Yahoo 404)'
            orows.append(row)
            continue
        lo = ld('daily', loc)
        lo = lo[~lo['date'].duplicated(keep='last')].set_index('date')
        m = pd.DataFrame({'adr': a['c'], 'v': a['v'], 'loc': lo['c'], 'fx': try_d['c']}).dropna(subset=['adr', 'loc', 'fx'])
        m = m[m.index >= '2023-01-01']
        dev = np.log(m['adr'] * m['fx'] / m['loc'])
        med60 = dev.shift(1).rolling(60, min_periods=40).median()
        m['sp'] = dev - med60
        w12 = m[(m.index > last12) & (m['v'] > 0)].dropna(subset=['sp'])
        row.update(sapma_mutlak_medyan_bps=float(w12['sp'].abs().median() * 1e4) if len(w12) else np.nan,
                   sapma_p90_bps=float(w12['sp'].abs().quantile(.9) * 1e4) if len(w12) else np.nan, n_sapma=len(w12))
        m['ret_next'] = np.log(m['adr'].shift(-1) / m['adr'])
        gap = (pd.Series(m.index, m.index).shift(-1) - pd.Series(m.index, m.index)).dt.days
        okr = (m['v'] > 0) & (m['v'].shift(-1) > 0) & (gap <= 5)
        r3 = m[(m.index >= t3y) & okr].dropna(subset=['sp', 'ret_next'])
        if len(r3) > 30:
            lo_, hi_ = r3['sp'].quantile([.01, .99])
            lo2, hi2 = r3['ret_next'].quantile([.01, .99])
            rr = pd.DataFrame({'x': r3['sp'].clip(lo_, hi_), 'y': r3['ret_next'].clip(lo2, hi2)})
            g = bt.reg(rr, 'y', 'x')
            row.update(tahmin_katsayi=g['b'], tahmin_nw_t=g['t'], tahmin_p=g['p'], tahmin_n=g['n'])
        orows.append(row)
    OT = pd.DataFrame(orows)
    OT['islem_yapilabilir'] = np.where((OT['medyan_dolar_hacim'] >= 50000) & (OT['hacim0_gun_orani'] < 0.5), 'evet (dusuk likidite)', 'hayir (<50 bin $ ya da hacmi 0 gunler cok)')
    # TKC ve TUR orneklerine ek satirlar (OTC disi, bilgi)
    extra = []
    for s in ('TUR', 'HEPS', 'MRT', 'KSPI'):
        med, zero, n12 = dollar_vol(s, last12)
        meta = json.load(open(f'{bt.DATA}/meta/{s}.json'))
        extra.append(dict(sembol=s, borsa=meta.get('fullExchangeName'), yerel={'TUR': 'XU100 (ETF)', 'HEPS': 'yok (BIST kaydi dogrulanmadi)', 'MRT': 'yok', 'KSPI': 'Kaspi.kz (Kazakistan)'}[s],
                          medyan_dolar_hacim=med, hacim0_gun_orani=zero, n_gun_12ay=n12,
                          islem_yapilabilir='evet' if med >= 50000 else 'hayir'))
    OT = pd.concat([OT, pd.DataFrame(extra)], ignore_index=True)

    # ================= Betimleyici: HEPS/MRT P3 turu, KSPI-HEPS korelasyonu
    desc = []
    xu_d = ld('daily', 'XU100.IS').set_index('date')
    spy_d = ld('daily', 'SPY').set_index('date')
    tryd = try_d
    ur = bt.us_half_rule()

    def rel_half(v, win=20, thr=0.5):
        return v < thr * v.shift(1).rolling(win, min_periods=10).median()

    cap_rows = []
    for sym, start, costs, real, seed in (('HEPS', '2021-07-01', [50, 80, 150], 80, S2 + 100), ('MRT', '2023-01-01', [100, 150, 300], 150, S2 + 110)):
        a = ld('daily', sym).set_index('date')
        a = a[~a.index.duplicated(keep='last')]
        U = a.index.union(xu_d.index).sort_values()
        U = U[U >= a.index.min()]
        half_b = rel_half(xu_d['v']).reindex(U).fillna(False)
        half_u = pd.Series([d in ur for d in U], U)
        ins = U >= pd.Timestamp('2024-01-09')
        hh = H.reindex(U)
        half_b = pd.Series(np.where(ins, hh['bist_half'].fillna(False).astype(bool), half_b), U)
        half_u = pd.Series(np.where(ins, ~hh['us_full'].fillna(True).astype(bool), half_u), U)
        ac = a['c'].reindex(U)
        sc = spy_d['c'].reindex(U)
        xc = xu_d['c'].reindex(U)
        fo = tryd['o'].reindex(U).ffill()
        divs = pd.Series([d in flags[sym] for d in U], U)
        vs3 = (ac.notna() & xc.notna() & fo.notna() & sc.notna() & ~half_b & ~half_u & ~divs).astype(bool)
        okp3, okn3 = bt.adjacency(vs3)
        bu = np.log(xc / fo)
        x3 = (np.log(ac / ac.shift(1)) - (bu - bu.shift(1))).where(okp3)
        d3 = pd.DataFrame({'x': x3, 'ctrl': np.log(sc / sc.shift(1)).where(okp3), 'y': np.log(ac.shift(-1) / ac).where(okn3),
                           'y_spy': np.log(sc.shift(-1) / sc).where(okn3)}, index=U)
        d3 = d3[vs3 & okp3 & okn3].dropna()
        sp3 = d3.index[len(d3) // 2 - 1]
        name = f'{sym}_P3turu'
        r, c, t = bt.run_test(name, d3, -1, costs, real, sp3, seed, ctrl='ctrl', placebo=('y_spy',), family=False)
        r['karar'] = 'betimleyici (aile disi)'
        r['varlik'] = sym
        r['medyan_dolar_hacim'] = cap[sym][0]
        r['kapasite_usd'] = cap[sym][0] * 0.01
        results.append(r)
        costs_all.append(c)
        trades_all.append(t)
        diag.append(dict(kalem=f'{name}: ilk gun / son gun / N gecerli gun / IS son gun', deger=f'{d3.index.min().date()} / {d3.index.max().date()} / {len(d3)} / {sp3.date()}'))
    R = pd.DataFrame(results)
    C = pd.concat(costs_all, ignore_index=True)
    T = pd.concat(trades_all, ignore_index=True)
    # KSPI - HEPS
    kd = ld('daily', 'KSPI').set_index('date')['c']
    hd = ld('daily', 'HEPS').set_index('date')['c']
    jj = pd.DataFrame({'k': kd, 'h': hd}).dropna()
    jj = jj[jj.index >= '2024-01-19']
    rk, rh = np.log(jj['k']).diff().dropna(), np.log(jj['h']).diff().dropna()
    desc.append(dict(kalem='KSPI-HEPS gunluk getiri korelasyonu (2024-01-19+)', deger=float(np.corrcoef(rk, rh)[0, 1]), birim='r', n=len(rk)))
    desc.append(dict(kalem='KSPI-HEPS gunluk getiri korelasyonu, son 12 ay', deger=float(np.corrcoef(rk[rk.index > last12], rh[rh.index > last12])[0, 1]), birim='r', n=int((rk.index > last12).sum())))
    for s in ('TUR', 'TKC', 'HEPS', 'MRT', 'BBVA'):
        desc.append(dict(kalem=f'{s} medyan gunluk dolar hacmi (son 12 ay)', deger=cap[s][0], birim='USD', n=cap[s][2]))
        desc.append(dict(kalem=f'{s} kapasite = %1 medyan dolar hacmi', deger=cap[s][0] * 0.01, birim='USD', n=cap[s][2]))
    desc.append(dict(kalem='P10 TUR premarket bari VAR gun orani', deger=n_pre / max(n_base, 1), birim='oran', n=n_base))
    desc.append(dict(kalem='P11 TKC premarket bari VAR gun orani', deger=n_pre11 / max(n_base11, 1), birim='oran', n=n_base11))
    DS = pd.DataFrame(desc)
    LAd = pd.DataFrame(LA, columns=['kontrol', 'n_gozlem']).groupby('kontrol', as_index=False).sum()

    R.to_csv(f'{OUT}/sonuc2_testler.csv', index=False)
    C.to_csv(f'{OUT}/sonuc2_maliyet.csv', index=False)
    T.to_csv(f'{OUT}/sonuc2_islemler_oos.csv', index=False)
    hs.to_csv(f'{OUT}/sonuc2_holm.csv', index=False)
    P5.to_csv(f'{OUT}/sonuc2_p5b_tufe.csv', index=False)
    pd.DataFrame(ev5).to_csv(f'{OUT}/sonuc2_p5b_tufe_tarihler.csv', index=False)
    OT.to_csv(f'{OUT}/sonuc2_otc.csv', index=False)
    DS.to_csv(f'{OUT}/sonuc2_betimleyici.csv', index=False)
    LAd.to_csv(f'{OUT}/sonuc2_bakis_onyargisi_kontrol.csv', index=False)
    pd.DataFrame(diag).to_csv(f'{OUT}/sonuc2_takvim_tani.csv', index=False)
    pd.DataFrame(tani).to_csv(f'{OUT}/sonuc2_premarket_tani.csv', index=False)
    print(pd.DataFrame(tani).to_string())
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 40)
    cols = ['test', 'n_full', 'n_is', 'n_oos', 'coef', 'nw_t', 'p_raw', 'holm_7', 'holm_12', 'holm_p', 'coef_is', 'coef_oos',
            'n_islem', 'oos_brut_bps', 'oos_net_bps', 'boot_lo', 'boot_hi', 'c1', 'c2', 'c3', 'c4', 'karar']
    print(R[[c for c in cols if c in R.columns]].to_string())
    print(R[['test', 'coef_unwins', 't_unwins', 'p_unwins', 'plasebo', 'sharpe', 'isabet', 'kapasite_usd']].to_string())
    print(hs.to_string())
    print(P5[['test', 'n_full', 'n_islem', 'coef', 'nw_t', 'p_raw', 'oos_net_bps']].to_string())
    print(OT.to_string())
    print(DS.to_string())
    print(pd.DataFrame(diag).to_string())
    print(LAd.to_string())


if __name__ == '__main__':
    main()
