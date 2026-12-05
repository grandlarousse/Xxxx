#!/usr/bin/env python3
"""Curutme (dogrulama D): P10a/P10b/P11 premarket sonucu bayat son islem / bid-ask sicramasi yanilsamasi mi?
Tek komut: python3 -I kod/dogrulama/curutme.py
backtest.py ve backtest2.py'yi DEGISTIRMEZ; onlarin veri hazirlama fonksiyonlarini ice aktarir ve P10/P11 panelini
backtest2.py'deki satirlarla ayni sekilde yeniden kurar (once orijinal katsayilari yeniden uretir).
Cikti: kod/dogrulama/curutme_sonuclar.csv (kalem, test, deger, n, not).
"""
import os
import sys

KOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOD)

import numpy as np
import pandas as pd

import backtest as bt
import backtest2 as b2
from backtest import MIN, ld

OUT = os.path.dirname(os.path.abspath(__file__))
ROWS = []
FIX_BPS = 12.5  # cikis: normal seans yari spread 6,5 bps (medyan spread %0,13 / 2) + Midas komisyon ~6 bps gidis-donus


def rec(kalem, test, deger, n=np.nan, not_=''):
    ROWS.append(dict(kalem=kalem, test=test, deger=deger, n=n, not_=not_))
    print(f'{test:6s} | {kalem:70s} | {deger} | n={n} {not_}')


def ols(y, Xs, L=5):
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in Xs])
    ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
    y, X = y[ok], X[ok]
    n, k = X.shape
    if n < k + 3:
        return np.full(k, np.nan), np.full(k, np.nan), n
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        G = Xe[l:].T @ Xe[:-l]
        S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    return b, b / np.sqrt(np.diag(V)), n


def wins(df, cols, split):
    w = df.copy()
    for c in cols:
        lo, hi = df.loc[df.index <= split, c].quantile([.01, .99])
        w[c] = w[c].clip(lo, hi)
    return w


def trades(x, y, q20, q80, sign):
    d = pd.DataFrame({'x': x, 'y': y}).dropna()
    d['dir'] = np.where(d['x'] >= q80, sign, np.where(d['x'] <= q20, -sign, 0))
    d['g'] = d['dir'] * d['y'] * 1e4
    return d[d['dir'] != 0]


def side_stats(t, test, tag):
    for nm, m in (('uzun-kisa', t['dir'] != 0), ('alis (dir=+1)', t['dir'] > 0), ('satis (dir=-1)', t['dir'] < 0)):
        g = t.loc[m, 'g']
        rec(f'{tag} {nm}: brut ort / medyan bps', test,
            f'{g.mean():.1f} / {g.median():.1f}' if len(g) else 'nan', len(g))


def main():
    flags = bt.build_flags()
    H, xud, tryh = bt.hourly_frame(flags)
    for s in ('SPY', 'EEM'):
        for k, v in b2.asset_cols(s, H).items():
            H[k] = v
    for s_ in ('TUR', 'TKC'):
        H[f'{s_}_op'] = b2.asset_cols(s_, H)[f'{s_}_op']
    tur_pre, tur_mv, tur_ps = b2.pre_cols('TUR', H)
    tkc_pre, tkc_mv, tkc_ps = b2.pre_cols('TKC', H)
    H['TUR_pre'], H['TUR_pre_mv'] = tur_pre, tur_mv
    H['TKC_pre'], H['TKC_pre_mv'] = tkc_pre, tkc_mv
    # ek premarket barlari: 12:00 bar h/l/tek-fiyat, 13:00 ve 14:00 barlari (yalniz acilistan once baslayanlar)
    for sym in ('TUR', 'TKC'):
        x = ld('h1pp', sym)
        rows = {}
        for d, xx in x.groupby('date'):
            dd = pd.Timestamp(d)
            if dd not in H.index:
                continue
            o = H.at[dd, 'open_utc']
            r = {}
            for hh in (12, 13, 14):
                t = pd.Timestamp(dd, tz='UTC') + hh * 60 * MIN
                m = xx.index == t
                if m.any() and t < o:
                    b = xx[m].iloc[0]
                    r.update({f'o{hh}': b['o'], f'h{hh}': b['h'], f'l{hh}': b['l'], f'c{hh}': b['c']})
            rows[dd] = r
        P = pd.DataFrame.from_dict(rows, orient='index')
        for c in P.columns:
            H[f'{sym}_{c}'] = P[c]
    t13 = pd.DatetimeIndex([pd.Timestamp(d, tz='UTC') + pd.Timedelta(hours=13) for d in H.index])
    H['t13'] = t13
    xu_h = ld('h1', 'XU100.IS')
    tc_h = ld('h1', 'TCELL.IS')
    xu13, xu13e = bt.fx_lookup(xu_h, t13, max_stale=90 * MIN)
    fxx, fxxe = bt.fx_lookup(tryh, pd.DatetimeIndex(xu13e).fillna(pd.Timestamp('2000-01-01', tz='UTC')))
    fxx = np.where(pd.isna(xu13e), np.nan, fxx)
    tc13, tc13e = bt.fx_lookup(tc_h, t13, max_stale=90 * MIN)
    fx13, fx13e = bt.fx_lookup(tryh, t13)
    H['xu13'], H['fx_xu13'] = xu13, fxx
    H['tc13'], H['fx13'] = tc13, fx13
    # 12:00 UTC ara noktasi (ayristirma icin)
    t12 = t13 - pd.Timedelta(hours=1)
    xu12, xu12e = bt.fx_lookup(xu_h, t12, max_stale=90 * MIN)
    fx12, _ = bt.fx_lookup(tryh, pd.DatetimeIndex(xu12e).fillna(pd.Timestamp('2000-01-01', tz='UTC')))
    H['xu12'], H['fx_xu12'] = xu12, np.where(pd.isna(xu12e), np.nan, fx12)
    hb = H['bist_half'].fillna(False).astype(bool)
    base = (H['bist_open'] & ~hb & H['us_full'] & H[['xu_dc', 'fx_bc']].notna().all(axis=1))
    U_h = H.index.union(pd.DatetimeIndex(xud.index[xud.index >= '2024-01-05']))
    D = H.reindex(U_h)
    D['bist_usd'] = np.log(D['xu_dc'] / D['fx_bc'])
    f = lambda a, b: np.log(a / b)

    # ---------------- P10 paneli (backtest2.py ile ayni)
    vprev10 = (base & H['TUR_1530'].notna() & ~H['div_tur']).reindex(U_h).fillna(False).astype(bool)
    cur10 = (base & H[['TUR_pre', 'TUR_1530', 'TUR_o1', 'xu13', 'fx_xu13', 'SPY_op', 'SPY_o1', 'SPY_1530',
                       'EEM_op', 'EEM_o1', 'EEM_1530']].notna().all(axis=1) & ~H['div_tur'])
    cur10 = cur10.reindex(U_h).fillna(False).astype(bool)
    okp10 = cur10 & vprev10.shift(1, fill_value=False)
    D['bist13_usd'] = np.log(D['xu13'] / D['fx_xu13'])
    D['bist12_usd'] = np.log(D['xu12'] / D['fx_xu12'])
    A = D['bist13_usd'] - D['bist_usd'].shift(1)
    B = f(D['TUR_pre'], D['TUR_1530'].shift(1))
    M10 = A - B
    P10 = pd.DataFrame({'x': M10, 'A': A, 'B': B, 'A1': D['bist12_usd'] - D['bist_usd'].shift(1),
                        'A2': D['bist13_usd'] - D['bist12_usd'],
                        'ya': f(D['TUR_o1'], D['TUR_pre']), 'yb': f(D['TUR_1530'], D['TUR_pre']),
                        'mv': D['TUR_pre_mv'], 'pre': D['TUR_pre'], 'o1': D['TUR_o1'], 'c1530': D['TUR_1530'],
                        'op': D['TUR_op'], 'open_utc': D['open_utc']})
    for c in ('o12', 'h12', 'l12', 'c12', 'o13', 'h13', 'l13', 'c13', 'o14', 'h14', 'l14', 'c14'):
        P10[c] = D.get(f'TUR_{c}')
    P10 = P10[okp10]
    sp10 = P10.dropna(subset=['x', 'ya']).index
    split10 = sp10[len(sp10) // 2 - 1]

    # ---------------- P11 paneli (backtest2.py ile ayni)
    cur11 = (base & H[['TKC_pre', 'TKC_1530', 'tc13', 'fx13', 'SPY_op', 'SPY_1530', 'EEM_op', 'EEM_1530']].notna().all(axis=1) & ~H['div_tkc'])
    cur11 = cur11.reindex(U_h).fillna(False).astype(bool)
    s11 = np.log(D['TKC_pre'] * D['fx13'] / (2.5 * D['tc13'])).where(cur11)
    roll = s11.dropna().shift(1).rolling(20, min_periods=20).mean()
    x11 = s11 - roll.reindex(s11.index)
    P11 = pd.DataFrame({'x': x11, 'yb': f(D['TKC_1530'], D['TKC_pre']), 'mv': D['TKC_pre_mv'], 'pre': D['TKC_pre'],
                        'c1530': D['TKC_1530'], 'op': D['TKC_op'], 'open_utc': D['open_utc'],
                        'tc13': D['tc13'], 'fx13': D['fx13']})
    for c in ('o12', 'h12', 'l12', 'c12', 'o13', 'h13', 'l13', 'c13', 'o14', 'h14', 'l14', 'c14'):
        P11[c] = D.get(f'TKC_{c}')
    P11 = P11[cur11].dropna(subset=['x', 'yb'])
    split11 = P11.index[len(P11) // 2 - 1]

    par = np.exp(s11.dropna())
    for yr, g in par.groupby(par.index.to_period('Q')):
        rec('P11 parite TKC*FX/(2,5*TCELL) ceyrek medyan / TKC medyan USD', 'P11', f'{g.median():.3f} / {P11.loc[g.index.intersection(P11.index), "pre"].median():.2f}', len(g), str(yr))
    specs = [('P10a', P10, 'ya', 'o1', +1, split10), ('P10b', P10, 'yb', 'c1530', +1, split10),
             ('P11', P11, 'yb', 'c1530', -1, split11)]
    for test, P, yc, exitc, sign, split in specs:
        P = P.dropna(subset=['x', yc])
        IS, OOS = P[P.index <= split], P[P.index > split]
        q20, q80 = IS['x'].quantile([.2, .8])
        w = wins(P, ['x', yc], split)
        b, t, n = ols(w[yc], [w['x']])
        rec('0 yeniden uretim: katsayi / NW t (winsorlu, tam)', test, f'{b[1]:.3f} / {t[1]:.1f}', n)
        tO = trades(OOS['x'], OOS[yc], q20, q80, sign)
        rec('0 yeniden uretim: OOS uzun-kisa brut / net@50 bps', test, f'{tO.g.mean():.1f} / {tO.g.mean() - 50:.1f}', len(tO))

        # ---- 3. isaret simetrisi, tek fiyat bari, yogunlasma
        side_stats(tO, test, '3 OOS')
        tF = trades(P['x'], P[yc], q20, q80, sign)
        side_stats(tF, test, '3 TAM')
        lo = tO[tO['dir'] > 0]['g']
        rec('3 OOS yalniz alis (aciga satis yok): net@50 bps ort', test, f'{(lo - 50).mean():.1f}', len(lo))
        mv = P['mv'].fillna(False).astype(bool)
        flat = (P['h12'] == P['l12']) & (P['o12'] == P['c12'])
        for nm, m in (('tek fiyat (h=l, o=c)', flat), ('hareketli', mv)):
            tt = trades(P.loc[m, 'x'], P.loc[m, yc], q20, q80, sign)
            rec(f'3 TAM {nm} bar: uzun-kisa brut ort bps', test, f'{tt.g.mean():.1f}', len(tt))
        rec('3 TAM tek fiyat bar orani (tum gunler)', test, f'{flat.mean():.2f}', len(P))
        gs = tO['g'].sort_values(ascending=False)
        rec('3 OOS en iyi 5 islemin brut toplamdaki payi', test, f'{gs.head(5).sum() / gs.sum():.2f}', len(gs))
        rec('3 OOS en iyi 5 islem haric brut ort bps', test, f'{gs.iloc[5:].mean():.1f}', len(gs) - 5)

        # ---- 2. gecikmeli giris (h1pp, tam ornek): sinyal ayni, giris 13:00 sonrasi ilk premarket islem
        P['o13d'] = P['o13'].where(~np.isclose(P['o13'], P['c12'].fillna(-1)))
        fix = FIX_BPS if test.startswith('P10') else 16.0  # TKC ~5 USD: 1 cent tik = 20 bps, cikis yari spread ~10 bps
        for nm, ec in (('13:00 barinin ACILISI (13:00 sonrasi ilk islem)', 'o13'),
                       ('13:00 bar acilisi, yalniz o13 != 12:00 kapanisi (Yahoo dolgusu haric)', 'o13d'),
                       ('13:00 barinin kapanisi', 'c13'), ('14:00 barinin kapanisi (kis, 14:00-14:30)', 'c14')):
            yd = np.log(P[exitc] / P[ec])
            m = yd.notna()
            ww = wins(pd.DataFrame({'x': P['x'], 'y': yd})[m], ['x', 'y'], split)
            b, t, n = ols(ww['y'], [ww['x']])
            ww0 = wins(pd.DataFrame({'x': P['x'], 'y': P[yc]})[m], ['x', 'y'], split)
            b0, t0, _ = ols(ww0['y'], [ww0['x']])
            rec(f'2 gecikmeli giris {nm}: katsayi / t (ayni gunlerde orijinal)', test,
                f'{b[1]:.3f} / {t[1]:.1f} ({b0[1]:.3f} / {t0[1]:.1f})', n)
            tt = trades(P.loc[m, 'x'], yd[m], q20, q80, sign)
            t0_ = trades(P.loc[m, 'x'], P.loc[m, yc], q20, q80, sign)
            rec(f'2 gecikmeli giris {nm}: TAM uzun-kisa brut bps (orijinal ayni gun)', test,
                f'{tt.g.mean():.1f} ({t0_.g.mean():.1f})', len(tt))
            mo = m & (P.index > split)
            tt = trades(P.loc[mo, 'x'], yd[mo], q20, q80, sign)
            t0_ = trades(P.loc[mo, 'x'], P.loc[mo, yc], q20, q80, sign)
            rec(f'2 gecikmeli giris {nm}: OOS uzun-kisa brut / alis brut bps (orijinal)', test,
                f'{tt.g.mean():.1f} / {tt[tt.dir > 0].g.mean():.1f} ({t0_.g.mean():.1f} / {t0_[t0_.dir > 0].g.mean():.1f})', len(tt))
            if ec == 'o13':
                P['y_o13'] = yd
        # premarket sinyal fiyatindan 13:00 sonrasi ilk isleme ne kadar duzeldi?
        corr = np.log(P['o13'] / P['pre'])
        ww = wins(pd.DataFrame({'x': P['x'], 'y': corr}).dropna(), ['x', 'y'], split)
        b, t, n = ols(ww['y'], [ww['x']])
        rec('2 ln(13:00 sonrasi ilk islem / 12:00 bar kapanisi) ~ x: katsayi / t', test, f'{b[1]:.3f} / {t[1]:.1f}', n,
            'sicramanin bir sonraki islemde ne kadar kapandigi')

        # ---- limit emir dolum testi: 13:00'te sinyal fiyatina (12:00 bar kapanisi) limit, acilisa kadar
        lmin = P[['l13', 'l14']].min(axis=1)
        hmax = P[['h13', 'h14']].max(axis=1)
        anyb = P[['c13', 'c14']].notna().any(axis=1)
        tA = trades(P.loc[anyb, 'x'], P.loc[anyb, yc], q20, q80, sign)
        fill = np.where(tA['dir'] > 0, lmin[tA.index] <= P.loc[tA.index, 'pre'], hmax[tA.index] >= P.loc[tA.index, 'pre'])
        tA = tA.assign(fill=fill)
        rec('2L limit emir (sinyal fiyatindan, 13:00-acilis) dolum orani [dokunma=dolum]', test,
            f'{tA.fill.mean():.2f}', len(tA), 'yalniz 13:00 sonrasi premarket islemi olan gunler')
        fs = np.where(tA['dir'] > 0, lmin[tA.index] < P.loc[tA.index, 'pre'], hmax[tA.index] > P.loc[tA.index, 'pre'])
        tA = tA.assign(fs=fs)
        rec('2L SIKI dolum (fiyat limitin otesinde islem gormeli) orani / dolan brut ort bps', test,
            f'{tA.fs.mean():.2f} / {tA[tA.fs].g.mean():.1f}', len(tA))
        tAs = tA[(tA.index > split)]
        rec('2L SIKI dolum OOS: oran / dolan brut ort bps / dolan alis brut', test,
            f'{tAs.fs.mean():.2f} / {tAs[tAs.fs].g.mean():.1f} / {tAs[tAs.fs & (tAs.dir > 0)].g.mean():.1f}', len(tAs))
        rec('2L dolan / dolmayan islemlerin brut ort bps', test,
            f'{tA[tA.fill].g.mean():.1f} / {tA[~tA.fill].g.mean():.1f}', f'{int(tA.fill.sum())}/{int((~tA.fill).sum())}')
        tAo = tA[tA.index > split]
        rec('2L OOS dolan islemler brut ort bps (dolum orani)', test,
            f'{tAo[tAo.fill].g.mean():.1f} ({tAo.fill.mean():.2f})', len(tAo))

        # ---- 5. es gurultu spread'i ve basabas spread
        sdx = w['x'].std()
        bb, _, _ = ols(w[yc], [w['x']])
        sde = np.sqrt(abs(bb[1]) * sdx ** 2)
        rec('5 sd(x) bps / gurultu sd(e)=sqrt(b*var x) bps / es spread 2*sd(e) bps', test,
            f'{sdx * 1e4:.0f} / {sde * 1e4:.0f} / {2 * sde * 1e4:.0f}', len(w))
        mvb = (P['h12'] > P['l12'])
        rec('5 12:00 bar (h-l)/c medyan bps (hareketli barlar)', test,
            f'{((P["h12"] - P["l12"]) / P["c12"])[mvb].median() * 1e4:.0f}', int(mvb.sum()))
        for nm, tt in (('OOS uzun-kisa', tO), ('OOS yalniz alis', tO[tO.dir > 0])):
            g = tt['g'].mean()
            rec(f'5 basabas premarket spread bps ({nm}; print ortada k=0,5 / karsi kotasyonda k=1)', test,
                f'{(g - fix) / 0.5:.0f} / {(g - fix) / 1:.0f}', len(tt), f'brut {g:.0f}, sabit maliyet {fix}')
            for mult in (1, 3, 5, 10):
                s = 13 * mult
                rec(f'5 net bps, premarket spread {s} bps ({mult}x) {nm}: k=0,5 / k=1', test,
                    f'{g - fix - 0.5 * s:.0f} / {g - fix - s:.0f}', len(tt))
        if 'y_o13' in P:
            yd = P['y_o13']
            m = yd.notna() & (P.index > split)
            tt = trades(P.loc[m, 'x'], yd[m], q20, q80, sign)
            g = tt.g.mean()
            rec('5 basabas spread, gecikmeli giris (13:00 sonrasi ilk islem) OOS uzun-kisa k=0,5 / k=1', test,
                f'{(g - fix) / 0.5:.0f} / {(g - fix):.0f}', len(tt), f'brut {g:.0f}')

        # ---- 1b. P10: ayristirma tam ornekte (12:00'ye kadar sapma vs 12-13 BIST hareketi)
        if test.startswith('P10'):
            d = P.dropna(subset=['A1', 'A2', 'B', yc])
            d = wins(d, ['A1', 'A2', 'B', yc], split)
            b, t, n = ols(d[yc], [d['A1'] - d['B'], d['A2']])
            rec('1b y ~ (A1-B: 12:00 UTC ye kadarki sapma) + A2 (12-13 BIST): katsayilar / t', test,
                f'{b[1]:.3f} / {b[2]:.3f} ; t {t[1]:.1f} / {t[2]:.1f}', n)
            b, t, n = ols(d[yc], [d['A'], -d['B']])
            rec('1b y ~ A + (-B) birlikte: katsayilar / t', test, f'{b[1]:.3f} / {b[2]:.3f} ; t {t[1]:.1f} / {t[2]:.1f}', n)

    # ---------------- 1. m5pp ile bayatlik (son ~60 gun)
    m5 = {s: ld('m5', s) for s in ('XU100.IS', 'TCELL.IS', 'TRY=X')}
    m5pp = {s: ld('m5pp', s) for s in ('TUR', 'TKC')}

    def last_close(df, t):
        e = df.index + 5 * MIN
        p = np.searchsorted(e.values, t.tz_convert('UTC').tz_localize(None).to_datetime64(), side='right') - 1
        if p < 0 or (t - e[p]) > 30 * MIN:
            return np.nan
        return df['c'].values[p]

    for test, P, yc, exitc, sign, split in specs:
        P = P.dropna(subset=['x', yc])
        IS = P[P.index <= split]
        q20, q80 = IS['x'].quantile([.2, .8])
        pp = m5pp['TUR' if test.startswith('P10') else 'TKC']
        und = m5['XU100.IS' if test.startswith('P10') else 'TCELL.IS']
        fx = m5['TRY=X']
        rows = []
        for dd in P.index[P.index >= pp.index.min().normalize().tz_localize(None)]:
            t12 = pd.Timestamp(dd, tz='UTC') + 12 * 60 * MIN
            t13 = t12 + 60 * MIN
            o = P.at[dd, 'open_utc']
            seg = pp[(pp.index >= t12) & (pp.index < t13)]
            if not len(seg):
                continue
            tau = seg.index[-1] + 5 * MIN
            after = pp[(pp.index >= t13) & (pp.index < o)]
            u_tau, u_13 = last_close(und, tau), last_close(und, t13)
            f_tau, f_13 = last_close(fx, tau), last_close(fx, t13)
            post = np.log(u_13 / u_tau) - np.log(f_13 / f_tau)  # tau -> 13:00 dolar bazli dayanak hareketi
            if test == 'P11':
                post = -post  # x11 = ln(TKC*FX/TCELL): TCELL$ yukselirse x duser
            rows.append(dict(date=dd, tau_min=(tau - t12) / MIN, c5=seg['c'].iloc[-1], pre=P.at[dd, 'pre'],
                             post=post, x=P.at[dd, 'x'], y=P.at[dd, yc],
                             y_next=np.log(P.at[dd, exitc] / after['o'].iloc[0]) if len(after) else np.nan,
                             n_after=len(after)))
        R = pd.DataFrame(rows).set_index('date')
        if R.empty:
            rec('1 m5pp gun yok', test, '')
            continue
        rec('1 m5pp: gun sayisi / 5dk kapanis = h1pp 12:00 kapanisi orani', test,
            f'{len(R)} / {np.isclose(R.c5, R.pre, rtol=1e-4).mean():.2f}', len(R))
        rec('1 m5pp: son islem zamani (12:00 dan dk) medyan / ceyrekler', test,
            f'{R.tau_min.median():.0f} / {R.tau_min.quantile(.25):.0f}-{R.tau_min.quantile(.75):.0f}', len(R))
        if test != 'P11':
            pass
        sgn_post = R['post']  # x icindeki "son islemden sonra dayanak hareketi" bileseni (P10: +A_post; P11: -dTCELL$)
        ok = R[['post', 'x', 'y']].notna().all(axis=1)
        Rk = R[ok]
        rec('1 m5pp: sd(son islem sonrasi dayanak hareketi) / sd(x) bps ; var payi', test,
            f'{Rk.post.std() * 1e4:.0f} / {Rk.x.std() * 1e4:.0f} ; {Rk.post.var() / Rk.x.var():.2f}', len(Rk))
        b, t, n = ols(Rk['y'], [Rk['x']])
        rec('1 m5pp: y ~ x (pencere, winsorsuz)', test, f'{b[1]:.3f} / t {t[1]:.1f}', n)
        b, t, n = ols(Rk['y'], [Rk['x'] - Rk['post'], Rk['post']])
        rec('1 m5pp: y ~ (x - son islem sonrasi hareket) + son islem sonrasi hareket', test,
            f'{b[1]:.3f} / {b[2]:.3f} ; t {t[1]:.1f} / {t[2]:.1f}', n)
        late = Rk[Rk.tau_min >= 45]
        b, t, n = ols(late['y'], [late['x']])
        rec('1 m5pp: son islemi 12:45-13:00 olan gunler y ~ x', test, f'{b[1]:.3f} / t {t[1]:.1f}', n)
        tt = trades(late['x'], late['y'], q20, q80, sign)
        rec('1 m5pp: son islemi 12:45+ gunler uzun-kisa brut bps', test, f'{tt.g.mean():.1f}', len(tt))
        tt = trades(Rk['x'], Rk['y'], q20, q80, sign)
        rec('1 m5pp: pencere uzun-kisa brut bps (orijinal giris)', test, f'{tt.g.mean():.1f}', len(tt))
        rn = R.dropna(subset=['y_next', 'x'])
        b, t, n = ols(rn['y_next'], [rn['x']])
        b0, t0, _ = ols(rn['y'], [rn['x']])
        rec('2 m5pp: giris 13:00 sonrasi ilk 5dk islem (acilis): y~x katsayi/t (orijinal ayni gun)', test,
            f'{b[1]:.3f} / {t[1]:.1f} ({b0[1]:.3f} / {t0[1]:.1f})', n)
        tt = trades(rn['x'], rn['y_next'], q20, q80, sign)
        t0_ = trades(rn['x'], rn['y'], q20, q80, sign)
        rec('2 m5pp: gecikmeli uzun-kisa brut bps (orijinal ayni gun)', test, f'{tt.g.mean():.1f} ({t0_.g.mean():.1f})', len(tt))
        # Roll spread tahmini: pencere icindeki premarket ardisik 5dk kapanis degisimleri (gun icinde)
        ppre = pp[pp.index.hour < 14]
        ppre = ppre[[ts < bt.open_utc(pd.Timestamp(ts.date())) for ts in ppre.index]]
        dl = []
        for _, g in ppre.groupby(ppre.index.date):
            r = np.diff(np.log(g['c'].values))
            if len(r) >= 2:
                dl.append(np.column_stack([r[1:], r[:-1]]))
        if dl:
            Z = np.vstack(dl)
            cv = np.cov(Z[:, 0], Z[:, 1])[0, 1]
            rec('5 Roll spread (premarket ardisik islem, 5dk kapanis) bps', test,
                f'{2 * np.sqrt(-cv) * 1e4:.0f}' if cv < 0 else f'tanimsiz (cov>0: {cv:.2e})', len(Z))

    pd.DataFrame(ROWS).to_csv(f'{OUT}/curutme_sonuclar.csv', index=False)


if __name__ == '__main__':
    main()
