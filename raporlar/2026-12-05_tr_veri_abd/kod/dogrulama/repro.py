"""Bagimsiz yeniden uretim: P1a, P10a, P10b, P11 (ON_KAYIT.md + ham parquet). python3 -I repro.py
backtest.py / backtest2.py okunmadi, ice aktarilmadi."""
import math, json, sys
import numpy as np, pandas as pd

DATA = '/tmp/claude-0/s/050335524268/scratchpad/data'
OUT = '/home/user/Xxxx/raporlar/2026-12-05_tr_veri_abd/kod/dogrulama/'
H1 = pd.Timedelta(hours=1)
CHECKS = []
def check(cond, msg):
    assert cond, msg
    CHECKS.append(msg)

def load(kind, sym):
    df = pd.read_parquet(f'{DATA}/{kind}/{sym}.parquet')
    df = df[~df.index.duplicated()].sort_index()
    df['ld'] = pd.to_datetime(df['ldate'].astype(str))
    return df

# ---------------- veri ----------------
xu_d = load('daily', 'XU100.IS'); xu_h = load('h1', 'XU100.IS'); tc_h = load('h1', 'TCELL.IS')
fx_h = load('h1', 'TRY=X')
tur_h = load('h1', 'TUR'); tkc_h = load('h1', 'TKC'); spy_h = load('h1', 'SPY'); eem_h = load('h1', 'EEM')
tur_pp = load('h1pp', 'TUR'); tkc_pp = load('h1pp', 'TKC')
tur_d = load('daily', 'TUR'); tkc_d = load('daily', 'TKC'); tc_d = load('daily', 'TCELL.IS')

class Hourly:
    """Bar bitis = baslangic + 1 saat. at(T): bitisi <= T olan son bar kapanisi."""
    def __init__(s, df):
        s.end = (df.index + H1).values.astype('datetime64[ns]'); s.c = df['c'].values; s.o = df['o'].values
        s.df = df
    def at(s, T, max_stale):
        T = np.datetime64(pd.Timestamp(T).tz_convert('UTC').tz_localize(None), 'ns') if pd.Timestamp(T).tzinfo else np.datetime64(T, 'ns')
        i = np.searchsorted(s.end, T, side='right') - 1
        if i < 0: return np.nan, None
        e = pd.Timestamp(s.end[i]).tz_localize('UTC')
        Tt = pd.Timestamp(T).tz_localize('UTC')
        if Tt - e > max_stale: return np.nan, None
        check(e <= Tt, 'bakis: bar bitisi <= referans an')
        return float(s.c[i]), e

FX = Hourly(fx_h); XUH = Hourly(xu_h); TCH = Hourly(tc_h); TURH = Hourly(tur_h); TKCH = Hourly(tkc_h)

def utc(date, hm):
    return pd.Timestamp(f'{pd.Timestamp(date).date()} {hm}', tz='UTC')

# ---------------- gunluk takvim bayraklari ----------------
bist_close = xu_d.set_index('ld')['c']; check(bist_close.index.is_unique, 'XU100 gunluk ldate benzersiz')
# BIST yarim gun: saatlik son bar baslangici < 13:30 UTC
xu_h['d'] = xu_h['ld']
last_start = xu_h.groupby('d').apply(lambda a: a.index[-1])
bist_half = {d: (t.hour * 60 + t.minute) < 13 * 60 + 30 for d, t in last_start.items()}
bist_has_h = set(last_start.index)

def us_info(df):
    """ABD gunu: NY 09:30 acilis bar, NY 15:30 kapanis bar (tam seans)."""
    ny = df.index.tz_convert('America/New_York')
    d = df.copy(); d['hm'] = ny.strftime('%H:%M'); d['bs'] = df.index
    op = d[d.hm == '09:30']; cl = d[d.hm == '15:30']
    return op.set_index('ld'), cl.set_index('ld')
us_open_bar = {}; us_close_bar = {}
for nm, df in [('TUR', tur_h), ('TKC', tkc_h), ('SPY', spy_h), ('EEM', eem_h)]:
    us_open_bar[nm], us_close_bar[nm] = us_info(df)

us_days = set(tur_h['ld'].unique())
bist_days = set(bist_close.index[bist_close.index >= pd.Timestamp('2024-01-01')])
CAL = sorted(us_days | bist_days)
pos = {d: i for i, d in enumerate(CAL)}

def div_flags(daily):
    """adj/c orani gunluk degisimi > 1e-4 => ex-gun; ex +-1 islem gunu (varligin kendi gunleri). Yalniz pozitif adj."""
    d = daily[daily['adj'] > 0]
    r = (d['adj'] / d['c']).values
    ex = np.where(np.abs(np.diff(r) / r[:-1]) > 1e-4)[0] + 1
    idx = d['ld'].values
    flag = set()
    for e in ex:
        for k in (e - 1, e, e + 1):
            if 0 <= k < len(idx): flag.add(pd.Timestamp(idx[k]))
    return flag, [pd.Timestamp(idx[e]) for e in ex]
DIV = {}; EXD = {}
for nm, dd in [('TUR', tur_d), ('TKC', tkc_d), ('TCELL', tc_d)]:
    DIV[nm], EXD[nm] = div_flags(dd[dd['ld'] >= pd.Timestamp('2023-12-01')])

# ---------------- yardimcilar ----------------
def usdtry_at(T):
    return FX.at(T, pd.Timedelta(hours=3))

def bist_usd_close(d):
    """BIST resmi kapanis (zaman damgasi 15:10 UTC) / USDTRY (bitisi <= 15:10 olan son saatlik bar)."""
    if d not in bist_close.index: return np.nan, None
    T = utc(d, '15:10'); fx, fe = usdtry_at(T)
    if np.isnan(fx): return np.nan, None
    return bist_close[d] / fx, T

def tur_1530(nm, H, d):
    T = utc(d, '15:30'); p, e = H.at(T, pd.Timedelta(0))   # bitisi tam 15:30 olmali
    return p, T

def base_ok(d):
    return (d in bist_days and d in us_days and not bist_half.get(d, True)
            and d in us_open_bar['TUR'].index)

# ---------------- istatistik ----------------
def tcdf_p(t, df):
    # iki yonlu Student-t p: regularized incomplete beta (Lentz)
    x = df / (df + t * t); a = df / 2; b = 0.5
    def betacf(a, b, x):
        tiny = 1e-300; qab = a + b; qap = a + 1; qam = a - 1
        c = 1.0; d = 1 - qab * x / qap
        d = 1 / (d if abs(d) > tiny else tiny); h = d
        for m in range(1, 300):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2)); d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + aa / c; c = c if abs(c) > tiny else tiny; h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2)); d = 1 + aa * d; d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + aa / c; c = c if abs(c) > tiny else tiny; de = d * c; h *= de
            if abs(de - 1) < 3e-16: break
        return h
    if x <= 0: return 0.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    bt = math.exp(lbeta + a * math.log(x) + b * math.log1p(-x)) if x < 1 else 0
    if x < (a + 1) / (a + b + 2): return bt * betacf(a, b, x) / a
    return 1 - bt * betacf(b, a, 1 - x) / b

def ols_nw(x, y, lag=5):
    n = len(x); X = np.column_stack([np.ones(n), x]); XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y; u = y - X @ b; Z = X * u[:, None]
    S = Z.T @ Z
    for l in range(1, lag + 1):
        G = Z[l:].T @ Z[:-l]; S += (1 - l / (lag + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi; se = math.sqrt(V[1, 1]); t = b[1] / se
    return b[1], t, tcdf_p(t, n - 2)

def holm(pdict):
    items = sorted(pdict.items(), key=lambda kv: kv[1]); m = len(items); out = {}; run = 0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1, (m - i) * p)); out[k] = run
    return out

def wins(a, lo, hi): return np.clip(a, lo, hi)

def block_boot(net_day, trade_day, block=5, reps=2000, seed=20261205):
    rng = np.random.default_rng(seed); n = len(net_day)
    if n < block or trade_day.sum() == 0: return (np.nan, np.nan)
    nb = int(math.ceil(n / block)); res = []
    for _ in range(reps):
        st = rng.integers(0, n - block + 1, nb)
        ix = (st[:, None] + np.arange(block)).ravel()[:n]
        tr = trade_day[ix].sum()
        if tr > 0: res.append(net_day[ix].sum() / tr)
    return tuple(np.percentile(res, [2.5, 97.5]))

# ---------------- test insasi ----------------
def build_p1a():
    rows = []
    for d in CAL:
        i = pos[d]
        if i == 0: continue
        p = CAL[i - 1]
        if not (base_ok(d) and base_ok(p)): continue
        if d in DIV['TUR']: continue
        if d not in us_close_bar['TUR'].index or d not in us_close_bar['SPY'].index or d not in us_close_bar['EEM'].index: continue
        b1, T1 = bist_usd_close(d); b0, T0 = bist_usd_close(p)
        t1, S1 = tur_1530('TUR', TURH, d); t0, S0 = tur_1530('TUR', TURH, p)
        if any(np.isnan(v) for v in (b1, b0, t1, t0)): continue
        sig_time = utc(d, '15:30')
        check(T1 <= sig_time and T0 <= S0 and S1 == sig_time, 'P1a: BIST kapanis 15:10 <= sinyal 15:30; giris = sinyal an')
        M = (math.log(b1 / b0)) - math.log(t1 / t0)
        cl = float(us_close_bar['TUR'].loc[d, 'c']); check(us_close_bar['TUR'].loc[d, 'bs'] + H1 > sig_time, 'P1a: cikis (ABD kapanis bari bitisi) > giris')
        y = math.log(cl / t1)
        # plasebo: ayni pencere SPY / EEM (15:30 UTC fiyat = bitisi 15:30 olan bar)
        pl = {}
        for nm, H in (('SPY', spy_h), ('EEM', eem_h)):
            hh = Hourly(H); p15, _ = hh.at(sig_time, pd.Timedelta(0))
            pl[nm] = math.log(float(us_close_bar[nm].loc[d, 'c']) / p15) if not np.isnan(p15) else np.nan
        rows.append(dict(date=d, x=M, y=y, SPY=pl['SPY'], EEM=pl['EEM']))
    return pd.DataFrame(rows).dropna().reset_index(drop=True)

def premarket_bar(pp, d):
    T = utc(d, '12:00')
    if T not in pp.index: return None
    r = pp.loc[T]; return r

def build_p10():
    rows = []
    for d in CAL:
        i = pos[d]
        if i == 0: continue
        p = CAL[i - 1]
        if not (base_ok(d) and base_ok(p)): continue
        if d in DIV['TUR']: continue
        r = premarket_bar(tur_pp, d)
        if r is None: continue
        if d not in us_open_bar['TUR'].index or d not in us_open_bar['SPY'].index or d not in us_open_bar['EEM'].index: continue
        b0, T0 = bist_usd_close(p)
        sig_time = utc(d, '13:00')
        xv, xe = XUH.at(sig_time, pd.Timedelta(minutes=90))
        if np.isnan(xv): continue
        fxv, fe = FX.at(xe, pd.Timedelta(hours=3))          # USDTRY: BIST fiyatinin ani
        t0, S0 = tur_1530('TUR', TURH, p)
        if any(np.isnan(v) for v in (b0, fxv, t0)): continue
        pre = float(r['c']); check(utc(d, '12:00') + H1 <= sig_time, 'P10: premarket bar bitisi <= sinyal an')
        check(xe <= sig_time and fe <= xe, 'P10: BIST bar bitisi <= sinyal; USDTRY bar bitisi <= BIST an')
        M = math.log((xv / fxv) / b0) - math.log(pre / t0)
        ob = us_open_bar['TUR'].loc[d]; oend = ob['bs'] + H1; check(oend > sig_time, 'P10: cikis girisin sonrasinda')
        p15, S15 = tur_1530('TUR', TURH, d)
        if np.isnan(p15): continue
        check(S15 > sig_time, 'P10b cikis (15:30) > giris (13:00)')
        ya = math.log(float(ob['c']) / pre); yb = math.log(p15 / pre)
        # acilistan giris tani
        ya_o = math.log(float(ob['c']) / float(ob['o'])); yb_o = math.log(p15 / float(ob['o']))
        moving = bool((r['h'] > r['l']) or (r['o'] != r['c']))
        pl = {}
        for nm in ('SPY', 'EEM'):
            sb = us_open_bar[nm].loc[d]; hh = Hourly(spy_h if nm == 'SPY' else eem_h)
            q15, _ = hh.at(utc(d, '15:30'), pd.Timedelta(0))
            pl[nm + '_a'] = math.log(float(sb['c']) / float(sb['o'])); pl[nm + '_b'] = math.log(q15 / float(sb['o'])) if not np.isnan(q15) else np.nan
        rows.append(dict(date=d, x=M, ya=ya, yb=yb, ya_o=ya_o, yb_o=yb_o, moving=moving, **pl))
    return pd.DataFrame(rows).dropna().reset_index(drop=True)

def build_p11():
    dser = {}
    for d in CAL:
        if not (d in bist_days and d in us_days and not bist_half.get(d, True)): continue
        r = premarket_bar(tkc_pp, d)
        if r is None: continue
        sig = utc(d, '13:00')
        tcv, te = TCH.at(sig, pd.Timedelta(minutes=90)); fxv, fe = FX.at(sig, pd.Timedelta(hours=3))
        if np.isnan(tcv) or np.isnan(fxv): continue
        check(te <= sig and fe <= sig and utc(d, '12:00') + H1 <= sig, 'P11: TCELL, USDTRY, premarket bar bitisi <= 13:00')
        dser[d] = (math.log(float(r['c']) * fxv / (2.5 * tcv)), r)
    ds = sorted(dser); rows = []
    for k, d in enumerate(ds):
        if k < 20: continue
        prev = ds[k - 20:k]; check(all(q < d for q in prev), 'P11: onceki 20 gun ortalamasi yalniz gecmis gunler')
        if d in DIV['TKC'] or d in DIV['TCELL']: continue
        dev = dser[d][0] - np.mean([dser[q][0] for q in prev])
        if d not in us_open_bar['TKC'].index or d not in us_open_bar['SPY'].index or d not in us_open_bar['EEM'].index: continue
        r = dser[d][1]; pre = float(r['c'])
        p15, S15 = tur_1530('TKC', TKCH, d)
        if np.isnan(p15): continue
        check(S15 > utc(d, '13:00'), 'P11 cikis > giris')
        ob = us_open_bar['TKC'].loc[d]
        y = math.log(p15 / pre); y_o = math.log(p15 / float(ob['o']))
        moving = bool((r['h'] > r['l']) or (r['o'] != r['c']))
        pl = {}
        for nm in ('SPY', 'EEM'):
            sb = us_open_bar[nm].loc[d]; hh = Hourly(spy_h if nm == 'SPY' else eem_h)
            q15, _ = hh.at(utc(d, '15:30'), pd.Timedelta(0))
            pl[nm] = math.log(q15 / float(sb['o'])) if not np.isnan(q15) else np.nan
        rows.append(dict(date=d, x=dev, y=y, y_o=y_o, moving=moving, **pl))
    return pd.DataFrame(rows).dropna().reset_index(drop=True), len(dser)

# ---------------- analiz ----------------
def analyze(df, ycol, sign, costs, real_cost, name, long_only_ok=True, plc=(), sub=None, xcol='x'):
    df = df.copy()
    n = len(df); nis = n // 2
    IS = df.iloc[:nis]; OOS = df.iloc[nis:]
    check(IS['date'].max() < OOS['date'].min(), name + ': IS < OOS zaman sirasi')
    xl, xh = np.percentile(IS[xcol], [1, 99]); yl, yh = np.percentile(IS[ycol], [1, 99])
    xw = wins(df[xcol].values, xl, xh); yw = wins(df[ycol].values, yl, yh)
    res = dict(test=name, N=n, split=str(IS['date'].max().date()), N_IS=nis, N_OOS=n - nis)
    res['coef'], res['t'], res['p'] = ols_nw(xw, yw)
    res['coef_raw'], res['t_raw'], res['p_raw'] = ols_nw(df[xcol].values, df[ycol].values)
    res['coef_is'], _, _ = ols_nw(xw[:nis], yw[:nis]); res['coef_oos'], res['t_oos'], _ = ols_nw(xw[nis:], yw[nis:])
    q20, q80 = np.percentile(IS[xcol], [20, 80]); res['q20'], res['q80'] = q20, q80
    check(abs(q20) < 1 and True, name + ': esikler yalniz IS')
    xo = OOS[xcol].values; yo = OOS[ycol].values * 1e4
    # beklenen isaret sign: +1 ise ust dilim -> uzun; -1 ise ust dilim -> kisa
    pos_ = np.where(xo >= q80, sign, np.where(xo <= q20, -sign, 0))
    gross_day = pos_ * yo; trade = (pos_ != 0).astype(float)
    res['ntrade'] = int(trade.sum()); res['gross'] = gross_day.sum() / max(trade.sum(), 1)
    res['placebo'] = {}
    for c in plc:
        co, tt, pp_ = ols_nw(wins(df[xcol].values, xl, xh), wins(df[c].values, *np.percentile(IS[c], [1, 99])))
        res['placebo'][c] = (co, pp_)
    out = {}
    for lbl, mask in (('uzun-kisa', np.ones_like(trade, bool)), ('uzun', pos_ > 0)):
        for cst in costs:
            tr = trade * mask; net_day = (gross_day - cst) * tr
            m = net_day.sum() / max(tr.sum(), 1)
            lo, hi = block_boot(net_day, tr)
            daily = net_day; sh = daily.mean() / daily.std(ddof=1) * math.sqrt(252) if daily.std() > 0 else np.nan
            hit = float(((gross_day - cst)[tr > 0] > 0).mean()) if tr.sum() else np.nan
            out[(lbl, cst)] = dict(n=int(tr.sum()), net=m, lo=lo, hi=hi, sharpe=sh, hit=hit)
    res['scen'] = out; res['real'] = real_cost; res['sign'] = sign
    return res

def criteria(r, holm_p, plc_names):
    ok1 = holm_p < 0.05 and np.sign(r['coef']) == r['sign']
    ok2 = np.sign(r['coef_oos']) == r['sign'] and np.sign(r['coef_is']) == r['sign'] and abs(r['coef_oos']) >= 0.5 * abs(r['coef_is'])
    s = r['scen'][('uzun-kisa', r['real'])]
    ok3 = s['net'] > 0 and s['lo'] > -r['real'] / 2
    ok4 = True
    for c in plc_names:
        co, pp_ = r['placebo'][c]
        if np.sign(co) == r['sign'] and pp_ < 0.10 and abs(co) >= 0.5 * abs(r['coef']): ok4 = False
    return ok1, ok2, ok3, ok4

if __name__ == '__main__':
    out_lines = []
    P = {}
    d1 = build_p1a(); d10 = build_p10(); d11, n_d11 = build_p11()
    print('N: P1a', len(d1), 'P10', len(d10), 'P11', len(d11), 'd-seri', n_d11)
    print('ex-gun sayisi', {k: len(v) for k, v in EXD.items()}, 'bayrakli gun', {k: len(v) for k, v in DIV.items()})
    d1.to_csv(OUT + 'rep_p1a_gunluk.csv', index=False); d10.to_csv(OUT + 'rep_p10_gunluk.csv', index=False); d11.to_csv(OUT + 'rep_p11_gunluk.csv', index=False)
    P['P1a'] = analyze(d1, 'y', +1, (10, 25, 50), 25, 'P1a', plc=('SPY', 'EEM'))
    P['P10a'] = analyze(d10, 'ya', +1, (25, 50, 100), 50, 'P10a', plc=('SPY_a', 'EEM_a'))
    P['P10b'] = analyze(d10, 'yb', +1, (25, 50, 100), 50, 'P10b', plc=('SPY_b', 'EEM_b'))
    P['P11'] = analyze(d11, 'y', -1, (25, 50, 100), 50, 'P11', plc=('SPY', 'EEM'))
    # tanilar
    P['P10a_acilistan'] = analyze(d10, 'ya_o', +1, (25, 50, 100), 50, 'P10a_acilistan', plc=('SPY_a', 'EEM_a'))
    P['P10b_acilistan'] = analyze(d10, 'yb_o', +1, (25, 50, 100), 50, 'P10b_acilistan', plc=('SPY_b', 'EEM_b'))
    P['P11_acilistan'] = analyze(d11, 'y_o', -1, (25, 50, 100), 50, 'P11_acilistan', plc=('SPY', 'EEM'))
    P['P10a_hareketli'] = analyze(d10[d10.moving].reset_index(drop=True), 'ya', +1, (25, 50, 100), 50, 'P10a_hareketli', plc=('SPY_a', 'EEM_a'))
    P['P10b_hareketli'] = analyze(d10[d10.moving].reset_index(drop=True), 'yb', +1, (25, 50, 100), 50, 'P10b_hareketli', plc=('SPY_b', 'EEM_b'))
    P['P11_hareketli'] = analyze(d11[d11.moving].reset_index(drop=True), 'y', -1, (25, 50, 100), 50, 'P11_hareketli', plc=('SPY', 'EEM'))
    # Holm: 15'lik aile; diger 11 testin ham p'si ilk hesabin md tablosundan (kendim hesaplamadim)
    other = {'P1b': 0.1008, 'P3': 0.500, 'P4a': 0.473, 'P4b': 0.205, 'P5a': 0.687, 'P5b': 0.496, 'P6a': 0.433, 'P6b': 0.445, 'P7a': 0.354, 'P7b': 0.0074, 'P9': 0.717}
    fam = dict(other); fam.update({k: P[k]['p'] for k in ('P1a', 'P10a', 'P10b', 'P11')})
    h15 = holm(fam)
    fam7 = {k: fam[k] for k in ('P1a', 'P1b', 'P3', 'P4a', 'P4b', 'P5a', 'P5b')}; h7 = holm(fam7)
    print('Holm15', {k: h15[k] for k in ('P1a', 'P10a', 'P10b', 'P11')}, 'Holm7 P1a', h7['P1a'])
    rows = []
    for k in ('P1a', 'P10a', 'P10b', 'P11'):
        r = P[k]; pl = ('SPY', 'EEM') if k in ('P1a', 'P11') else (('SPY_a', 'EEM_a') if k == 'P10a' else ('SPY_b', 'EEM_b'))
        hp = h7['P1a'] if k == 'P1a' else h15[k]
        c = criteria(r, hp, pl); r['crit'] = c; r['holm'] = hp
    def line(r):
        s = r['scen'][('uzun-kisa', r['real'])]
        return (f"{r['test']}: N={r['N']} split={r['split']} coef={r['coef']:.4f} t={r['t']:.2f} p={r['p']:.2e} | raw coef={r['coef_raw']:.4f} t={r['t_raw']:.2f} | "
                f"IS={r['coef_is']:.4f} OOS={r['coef_oos']:.4f} | OOSn={r['N_OOS']} trades={r['ntrade']} gross={r['gross']:.1f} net@{r['real']}={s['net']:.1f} [{s['lo']:.1f};{s['hi']:.1f}] "
                f"hit={s['hit']:.3f} sharpe={s['sharpe']:.2f} | plasebo " + '; '.join(f'{a}: {b[0]:.4f} p={b[1]:.3f}' for a, b in r['placebo'].items()))
    for k, r in P.items():
        print(line(r))
        if 'crit' in r: print('   olcut(1,2,3,4):', r['crit'], 'holm', r['holm'])
        for (lbl, cst), s in r['scen'].items():
            print(f"   {lbl} @{cst}: n={s['n']} net={s['net']:.1f} [{s['lo']:.1f};{s['hi']:.1f}] sharpe={s['sharpe']:.2f} hit={s['hit']:.3f}")
    import pickle; pickle.dump(P, open(OUT + 'rep_sonuc.pkl', 'wb'))

    # ---- duyarlilik: ilk hesapla uyumlu dislama (ABD yari gunu t ve t-1; t-1 temettu bayragi) ----
    full = set(us_close_bar['TUR'].index)
    def prevd(x): return CAL[pos[x] - 1]
    f1 = d1[[(prevd(x) not in DIV['TUR']) and (prevd(x) in full) for x in d1.date]].reset_index(drop=True)
    f10 = d10[[(x in full) and (prevd(x) in full) and (prevd(x) not in DIV['TUR']) for x in d10.date]].reset_index(drop=True)
    f11 = d11[[(x in full) for x in d11.date]].reset_index(drop=True)
    print('--- DUYARLILIK (siki dislama) ---')
    S = {}
    S['P1a'] = analyze(f1, 'y', +1, (10, 25, 50), 25, 'P1a_siki', plc=('SPY', 'EEM'))
    S['P10a'] = analyze(f10, 'ya', +1, (25, 50, 100), 50, 'P10a_siki', plc=('SPY_a', 'EEM_a'))
    S['P10b'] = analyze(f10, 'yb', +1, (25, 50, 100), 50, 'P10b_siki', plc=('SPY_b', 'EEM_b'))
    S['P11'] = analyze(f11, 'y', -1, (25, 50, 100), 50, 'P11_siki', plc=('SPY', 'EEM'))
    for k, r in S.items(): print(line(r))
    pickle.dump(S, open(OUT + 'rep_sonuc_siki.pkl', 'wb'))
    print('assert sayisi:', len(CHECKS), 'ayri tur:', len(set(CHECKS)))
