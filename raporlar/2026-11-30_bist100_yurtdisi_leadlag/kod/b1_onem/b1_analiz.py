"""B1 · Analiz A: izlenim ayrıştırma, önem tablosu, beşli dilim, kararlılık, BH. Betimsel (keşif ailesi).
Çalıştırma: python3 -I b1_analiz.py   -> ek/b1_res/*.csv, *.png
"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import b1_veri as V
warnings.filterwarnings('ignore')
OUT = V.OUT
TESTS = []  # keşif ailesi: (tablo, kimlik, p)


def reg(tab, key, p):
    if p is not None and np.isfinite(p):
        TESTS.append(dict(tablo=tab, kimlik=key, p=float(p)))


def hac(y, X, lag=5):
    return sm.OLS(y, sm.add_constant(X)).fit(cov_type='HAC', cov_kwds={'maxlags': lag})


def olc(y, s, c=None, minn=60):
    cols = {'y': y, 's': s}
    if c is not None:
        cols['c'] = c
    d = pd.concat(cols, axis=1).dropna()
    if len(d) < minn or d['s'].std() == 0:
        return None
    m = hac(d['y'], d[['s']])
    nz = (d['s'] != 0) & (d['y'] != 0)
    ps, py = (d['s'][nz] > 0).mean(), (d['y'][nz] > 0).mean()
    o = dict(n=len(d), corr=d['y'].corr(d['s']), p=m.pvalues['s'], beta=m.params['s'],
             isabet=(np.sign(d['s'][nz]) == np.sign(d['y'][nz])).mean(), taban=ps * py + (1 - ps) * (1 - py), p_yukari=py)
    if c is not None:
        m0 = sm.OLS(d['y'], sm.add_constant(d[['c']])).fit()
        m1 = hac(d['y'], d[['c', 's']])
        rs = sm.OLS(d['s'], sm.add_constant(d[['c']])).fit().resid
        o.update(kismi=(d['y'] - m0.fittedvalues).corr(rs), p_kismi=m1.pvalues['s'], dR2=m1.rsquared - m0.rsquared)
    return o


def sl(x, per):
    a, b = V.P[per]; return x.loc[a:b]


g, T, S, Hm, U, info = V.gunluk()
h, Sg, Sf, Sc, Ht, E = V.saatlik(T)
nA = '%'

# ---------------- 1. izlenim ayrıştırması ----------------
rows = []
def add1(blok, ad, y, s, per=None, tab='izlenim', test=True):
    yy, ss = (sl(y, per), sl(s, per)) if per else (y, s)
    o = olc(yy, ss)
    if o:
        rows.append(dict(blok=blok, olcu=ad, orneklem=per or 'saatlik', n=o['n'], corr=o['corr'], p=o['p'], beta=o['beta']))
        if test: reg(tab, f'{blok}|{ad}|{per}', o['p'])

for per in ('P0_2010_16', 'P1_2016_11+', 'P2_2022+'):
    add1('aynı gün', 'corr(S&P_t, XU100_cc_t) TL', U['cc_tl'], U['sp_ayni'], per)
    add1('aynı gün', 'corr(S&P_t, XU100_cc_t) USD, kur TRY=X 00:00 UTC (hizasız)', U['cc_usd_Y'], U['sp_ayni'], per)
    if per != 'P0_2010_16':
        add1('aynı gün', 'corr(S&P_t, XU100_cc_t) USD, kur F_USDTRY uzlaşma 15:10 (hizalı)', U['cc_usd_F'], U['sp_ayni'], per)
    for tg in ('cc', 'gap', 'id'):
        add1('önceki gün', f'corr(S&P_t-1, XU100_{tg}_t) TL', T[tg], U['sp_once'], per)
    add1('önceki gün', 'corr(S&P_t-1, XU100_cc_t) USD (F kur)', U['cc_usd_F'], U['sp_once'], per) if per != 'P0_2010_16' else None
    add1('ayrıştırma', 'corr(ES_on görülen kısım β̂·cc_t-1, XU100_cc_t)', T['cc'], U['es_gorulen'], per)
    add1('ayrıştırma', 'corr(ES_res kapanış sonrası kısım, XU100_cc_t)', T['cc'], S['ES=F'], per)
    add1('ayrıştırma', 'corr(ES_res, XU100_gap_t)', T['gap'], S['ES=F'], per)
    add1('ayrıştırma', 'corr(ES_res, XU100_id_t)', T['id'], S['ES=F'], per)
# saatlik ayrıştırma (2024-07+)
for c in E.columns:
    for tg in ('gap', 'id', 'cc'):
        add1('saatlik ES penceresi', f'corr(ES {c}, XU100_{tg}_t)', Ht[tg], E[c])
add1('saatlik eşzamanlı', 'corr(ES 15:10→15:10, XU100_cc) TL', Ht['cc'], E['ES_15_15'])
add1('saatlik eşzamanlı', 'corr(ES 15:10→15:10, XU100_cc) USD (TRY=X saatlik)', Ht['cc_usd_h'], E['ES_15_15'])
hs_ay = U['sp_ayni'].reindex(Ht.index); hs_on = U['sp_once'].reindex(Ht.index)
mask_h = E['ES_15_15'].notna()
add1('saatlik örneklem kıyas', 'corr(S&P_t, XU100_cc_t) TL (aynı günler)', Ht['cc'].where(mask_h), hs_ay)
add1('saatlik örneklem kıyas', 'corr(S&P_t-1, XU100_cc_t) TL (aynı günler)', Ht['cc'].where(mask_h), hs_on)
# kovaryans payları (saatlik): ES_t (B+C+D) ve ES_t-1 (önceki ... + A)
d = pd.concat([Ht['cc'], E], axis=1).dropna()
cv = {c: d['cc'].cov(d[c]) for c in ['A_15_20_onceki', 'B_20_0630', 'C_0630_15', 'D_15_20_ayni']}
pay_ayni = {k: cv[k] / (cv['B_20_0630'] + cv['C_0630_15'] + cv['D_15_20_ayni']) for k in ['B_20_0630', 'C_0630_15', 'D_15_20_ayni']}
izl = pd.DataFrame(rows)
izl.to_csv(f'{OUT}/b1_1_izlenim.csv', index=False, float_format='%.4f')
json.dump(dict(kov_paylari_ES_t_ile_XU100_cc=pay_ayni, kov=cv, n=len(d), info=info), open(f'{OUT}/b1_1_kovaryans_paylari.json', 'w'), indent=1, default=float)

# ---------------- 2. önem tablosu ----------------
# 2a temsilci seçimi: IS (2016-11→2021), XU100 gap, en büyük |corr| (artık sinyal)
rep = {}
for k, syms in V.KUME.items():
    if k == 'TUR-artık':
        rep[k] = 'TUR'; continue
    best = max(syms, key=lambda s: abs(sl(T['gap'], 'IS_2016_21').corr(sl(S[s], 'IS_2016_21'))) if sl(S[s], 'IS_2016_21').notna().sum() > 200 else -1)
    rep[k] = best
Fmask = pd.Series(True, index=T.index)
def fsig(s):  # F_XU030 açılış seansı 06:20 UTC: Seul (06:30) 2022-09-23+, Tokyo (06:30) 2024-11-05+ bilinmez
    x = S[s].copy()
    if s == '^KS11': x.loc['2022-09-23':] = np.nan
    if s == '^N225': x.loc['2024-11-05':] = np.nan
    return x

drows = []
for k, syms in V.KUME.items():
    allsyms = syms + (['TUR_Fkur'] if k == 'TUR-artık' else [])
    for s in allsyms:
        for per in ('P0_2010_16', 'P1_2016_11+', 'IS_2016_21', 'P2_2022+'):
            for tg in ('gap', 'id', 'cc', 'Fgap'):
                if tg == 'Fgap' and per == 'P0_2010_16':
                    continue
                sig = fsig(s) if tg == 'Fgap' else S[s]
                ctrl = None if k == 'ABD' else S['ES=F']
                o = olc(sl(T[tg], per), sl(sig, per), None if ctrl is None else sl(ctrl, per))
                if not o:
                    continue
                o.update(kume=k, sembol=s, temsilci=(rep[k] == s), orneklem=per, hedef=tg,
                         corr_ham=sl(T[tg], per).corr(sl(Hm[s], per)))
                drows.append(o)
                if per != 'IS_2016_21':  # IS yalnız seçim içindir; testler tam ve alt dönemde sayılır
                    reg('gunluk', f'{s}|{tg}|{per}|corr', o['p'])
                    if 'p_kismi' in o: reg('gunluk', f'{s}|{tg}|{per}|kismi', o['p_kismi'])
DT = pd.DataFrame(drows)

hrows = []
for k, syms in V.HKUME.items():
    for s in syms:
        for tg in ('gap', 'Fgap', 'id', 'cc'):
            sig = Sf[s] if tg == 'Fgap' else Sg[s]
            o = olc(Ht[tg], sig, None if k == 'ABD' else Sg['ES=F'] if tg != 'Fgap' else Sf['ES=F'])
            if not o:
                continue
            oc = olc(Ht['cc'], Sc[s]); ou = olc(Ht['cc_usd_h'], Sc[s])
            o.update(kume=k, sembol=s, hedef=tg, eszaman_corr_TL=oc['corr'] if oc else np.nan, eszaman_corr_USD=ou['corr'] if ou else np.nan)
            hrows.append(o)
            reg('saatlik', f'{s}|{tg}|corr', o['p'])
            if 'p_kismi' in o: reg('saatlik', f'{s}|{tg}|kismi', o['p_kismi'])
HT = pd.DataFrame(hrows)

# 2b ortak regresyon: tüm küme temsilcileri birlikte (standartlaştırılmış), HAC
jrows = []
def ortak(y, X, ad, tab):
    d = pd.concat([y.rename('y'), X], axis=1).dropna()
    if len(d) < 100: return
    Z = (d.drop(columns='y') - d.drop(columns='y').mean()) / d.drop(columns='y').std()
    m = hac(d['y'] / d['y'].std(), Z)
    for c in Z.columns:
        jrows.append(dict(model=ad, degisken=c, std_katsayi=m.params[c], t=m.tvalues[c], p=m.pvalues[c], n=len(d), R2=m.rsquared))
        reg(tab, f'{ad}|{c}', m.pvalues[c])
reps_d = [rep[k] for k in V.KUME]
for per in ('P1_2016_11+', 'P2_2022+', 'P0_2010_16'):
    ortak(sl(T['gap'], per), sl(S[reps_d], per), f'gunluk gap {per}', 'ortak')
reps_h = ['ES=F', 'TUR', 'EEM', '^STOXX50E', '^N225', '^HSI', '^VIX', 'BZ=F', 'GC=F', 'DX-Y.NYB', '^TNX', 'TRY=X']
ortak(Ht['gap'], Sg[reps_h], 'saatlik gap 2024-07+', 'ortak')
ortak(Ht['Fgap'], Sf[reps_h], 'saatlik Fgap 2024-07+', 'ortak')
JT = pd.DataFrame(jrows)

# BH (q=0,05) sonradan; önem etiketi BH'den sonra
# ---------------- 3. beşli dilim ----------------
qrows = []
def besli(sig, ad, per, src):
    Dd = pd.concat([sig.rename('s'), T['gap'], T['id'], T['cc'], T['Fgap']], axis=1) if src == 'g' else \
        pd.concat([sig.rename('s'), Ht['gap'], Ht['id'], Ht['cc'], Ht['Fgap']], axis=1)
    Dd = (sl(Dd, per) if per in V.P else Dd).dropna(subset=['s', 'gap'])
    Dd['q'] = pd.qcut(Dd['s'], 5, labels=False) + 1
    for q, x in Dd.groupby('q'):
        nz = x['gap'] != 0
        qrows.append(dict(sinyal=ad, orneklem=per, dilim=int(q), n=len(x), sinyal_min_yuzde=100 * x['s'].min(), sinyal_max_yuzde=100 * x['s'].max(),
                          sinyal_ort_yuzde=100 * x['s'].mean(), gap_ort_bps=1e4 * x['gap'].mean(), id_ort_bps=1e4 * x['id'].mean(),
                          cc_ort_bps=1e4 * x['cc'].mean(), Fgap_ort_bps=1e4 * x['Fgap'].mean(), P_gap_poz=(x['gap'][nz] > 0).mean(),
                          yon_isabet_gap=(np.sign(x['s'][nz]) == np.sign(x['gap'][nz])).mean(), P_id_poz=(x['id'].dropna() > 0).mean()))
for per in ('P1_2016_11+', 'P2_2022+'):
    besli(S['ES=F'], 'ES_res (günlük vekil)', per, 'g')
    besli(S['TUR'], 'TUR_res (günlük)', per, 'g')
besli(Sg['ES=F'], 'ES 15:00→06:30 UTC (saatlik, gerçek)', 'saatlik_2024-07+', 'h')
besli(Sg['TUR'], 'TUR 15:00→06:30 UTC (saatlik, USD)', 'saatlik_2024-01+', 'h')
QT = pd.DataFrame(qrows)
QT.to_csv(f'{OUT}/b1_3_besli_dilim.csv', index=False, float_format='%.4f')

# ---------------- 4. kararlılık ----------------
yrows = []
for y in range(2010, 2027):
    yy = str(y)
    r = dict(yil=y)
    for ad, tg, s in (('gap~ES_res', 'gap', S['ES=F']), ('id~ES_res', 'id', S['ES=F']), ('gap~TUR_res', 'gap', S['TUR']),
                      ('cc~S&P_t TL', 'cc', U['sp_ayni']), ('Fgap~ES_res', 'Fgap', S['ES=F'])):
        o = olc(T[tg].loc[yy], s.loc[yy], minn=40)
        if o:
            r[f'{ad}_corr'] = o['corr']; r[f'{ad}_beta'] = o['beta']; r[f'{ad}_n'] = o['n']
            if ad != 'cc~S&P_t TL': reg('yillik', f'{ad}|{y}', o['p'])
    o = olc(U['cc_usd_F'].loc[yy], U['sp_ayni'].loc[yy], minn=40)
    if o: r['ccUSD~S&P_t_corr'] = o['corr']
    yrows.append(r)
YT = pd.DataFrame(yrows); YT.to_csv(f'{OUT}/b1_4_yillik.csv', index=False, float_format='%.4f')

def roll(y, s, w=756, mp=500):
    d = pd.concat([y.rename('y'), s.rename('s')], axis=1).dropna()
    c = d['y'].rolling(w, min_periods=mp).corr(d['s'])
    b = d['y'].rolling(w, min_periods=mp).cov(d['s']) / d['s'].rolling(w, min_periods=mp).var()
    return c, b
rc1, rb1 = roll(T['gap'].loc['2008':], S['ES=F'].loc['2008':])
rc2, rb2 = roll(T['gap'].loc['2008':], S['TUR'].loc['2008':])
rc3, _ = roll(T['cc'].loc['2008':], U['sp_ayni'].loc['2008':])
rc4, _ = roll(U['cc_usd_F'], U['sp_ayni'])
rc5, rb5 = roll(T['id'].loc['2008':], S['ES=F'].loc['2008':])
pd.concat({'corr_gap_ESres': rc1, 'beta_gap_ESres': rb1, 'corr_gap_TURres': rc2, 'beta_gap_TURres': rb2, 'corr_cc_SP_ayni_TL': rc3,
           'corr_ccUSD_SP_ayni': rc4, 'corr_id_ESres': rc5}, axis=1).to_csv(f'{OUT}/b1_4_kayan_3y.csv', float_format='%.4f')
fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
ax[0].plot(rc3, label='aynı gün: XU100 cc ~ S&P_t (TL)', color='#9aa5b1')
ax[0].plot(rc4, label='aynı gün: XU100 cc (USD) ~ S&P_t', color='#5b6b7b')
ax[0].plot(rc1, label='ertesi açılış: XU100 gap ~ ES_res', color='#1f6fb2', lw=2)
ax[0].plot(rc2, label='ertesi açılış: XU100 gap ~ TUR_res', color='#d1495b', lw=1.5)
ax[0].plot(rc5, label='gün içi: XU100 id ~ ES_res', color='#e8a33d', lw=1.2)
ax[0].axhline(0, color='k', lw=0.5); ax[0].set_ylabel('korelasyon (kayan 3 yıl)'); ax[0].legend(fontsize=8, loc='lower left')
ax[1].plot(rb1, label='β: gap ~ ES_res', color='#1f6fb2', lw=2); ax[1].plot(rb2, label='β: gap ~ TUR_res', color='#d1495b')
ax[1].axhline(0, color='k', lw=0.5); ax[1].set_ylabel('β (kayan 3 yıl)'); ax[1].legend(fontsize=8)
for dte, lab in (('2016-11-14', 'seans 18:10'), ('2018-08-10', 'kur krizi'), ('2020-03-01', 'Covid'), ('2021-12-01', 'KKM'), ('2023-06-01', 'normalleşme')):
    for a in ax: a.axvline(pd.Timestamp(dte), color='#888', ls=':', lw=0.8)
    ax[0].text(pd.Timestamp(dte), ax[0].get_ylim()[1] * 0.95, lab, fontsize=7, rotation=90, va='top')
ax[0].set_title('BIST 100 ile ABD/TUR bağı: kayan 756 gün (bitiş tarihi)')
fig.tight_layout(); fig.savefig(f'{OUT}/b1_4_kayan_3y.png', dpi=130); plt.close(fig)

# rejim kırılımı: bilinen tarihlerde Chow (etkileşim, HAC) + sup-Wald taraması (gap ~ ES_res, 2010+)
d = pd.concat([T['gap'].rename('y'), S['ES=F'].rename('s')], axis=1).loc['2010':].dropna()
brows = []
for dte in ('2016-11-14', '2018-08-10', '2020-03-01', '2021-12-01', '2023-06-01'):
    D = (d.index >= dte).astype(float)
    X = pd.DataFrame({'s': d['s'], 'D': D, 'sD': d['s'] * D}, index=d.index)
    m = hac(d['y'], X)
    brows.append(dict(tarih=dte, tur='Chow', beta_once=m.params['s'], beta_sonra=m.params['s'] + m.params['sD'], t=m.tvalues['sD'], p=m.pvalues['sD']))
    reg('kirilim', f'Chow|{dte}', m.pvalues['sD'])
grid = pd.date_range(d.index[int(0.15 * len(d))], d.index[int(0.85 * len(d))], freq='MS')
w = []
for dte in grid:
    D = (d.index >= dte).astype(float)
    m = hac(d['y'], pd.DataFrame({'s': d['s'], 'D': D, 'sD': d['s'] * D}, index=d.index))
    w.append((dte, m.tvalues['sD'] ** 2, m.params['s'], m.params['s'] + m.params['sD']))
wb = max(w, key=lambda z: z[1])
brows.append(dict(tarih=str(wb[0].date()), tur='sup-Wald (Andrews %5 kritik ≈ 8,85; %15 kırpma)', beta_once=wb[2], beta_sonra=wb[3], t=np.sqrt(wb[1]), p=np.nan))
BT = pd.DataFrame(brows); BT.to_csv(f'{OUT}/b1_4_kirilim.csv', index=False, float_format='%.4f')

# ---------------- 5. BH ----------------
TS = pd.DataFrame(TESTS)
TS['p_BH'] = multipletests(TS['p'], method='fdr_bh')[1]
TS.to_csv(f'{OUT}/b1_5_kesif_testleri_BH.csv', index=False, float_format='%.5g')
pbh = dict(zip(TS['tablo'] + '|' + TS['kimlik'], TS['p_BH']))
def addbh(D, tab, keyf, pcol, out):
    D[out] = [pbh.get(f'{tab}|{keyf(r)}', np.nan) for _, r in D.iterrows()]
addbh(DT, 'gunluk', lambda r: f"{r.sembol}|{r.hedef}|{r.orneklem}|corr", 'p', 'p_BH')
addbh(DT, 'gunluk', lambda r: f"{r.sembol}|{r.hedef}|{r.orneklem}|kismi", 'p_kismi', 'p_kismi_BH')
addbh(HT, 'saatlik', lambda r: f"{r.sembol}|{r.hedef}|corr", 'p', 'p_BH')
addbh(HT, 'saatlik', lambda r: f"{r.sembol}|{r.hedef}|kismi", 'p_kismi', 'p_kismi_BH')
DT.to_csv(f'{OUT}/b1_2_gunluk_tum.csv', index=False, float_format='%.4f')
HT.to_csv(f'{OUT}/b1_2_saatlik_tum.csv', index=False, float_format='%.4f')
JT['p_BH'] = [pbh.get(f"ortak|{r.model}|{r.degisken}", np.nan) for _, r in JT.iterrows()]
JT.to_csv(f'{OUT}/b1_2_ortak_regresyon.csv', index=False, float_format='%.4f')

# önem etiketi (önceden yazılı kural): ABD için |corr(gap)| ; diğerleri için ES kontrollü kısmi korelasyon ve ΔR²
# önemli: (ABD) |corr|≥0,30 ya da (diğer) BH<0,05 ve ΔR²≥%1 (günlük P1 veya saatlik gap/Fgap) ;
# orta: BH<0,05 ve ΔR²≥%0,3 ; zayıf: geri kalan
imp = []
for k in V.KUME:
    s = rep[k]
    dP1 = DT[(DT.sembol == s) & (DT.orneklem == 'P1_2016_11+') & (DT.hedef == 'gap')].iloc[0]
    dP2 = DT[(DT.sembol == s) & (DT.orneklem == 'P2_2022+') & (DT.hedef == 'gap')].iloc[0]
    dP0 = DT[(DT.sembol == s) & (DT.orneklem == 'P0_2010_16') & (DT.hedef == 'gap')]
    dF = DT[(DT.sembol == s) & (DT.orneklem == 'P1_2016_11+') & (DT.hedef == 'Fgap')]
    did = DT[(DT.sembol == s) & (DT.orneklem == 'P1_2016_11+') & (DT.hedef == 'id')].iloc[0]
    hs = {'ABD': 'ES=F', 'TUR-artık': 'TUR', 'GP (EEM)': 'EEM', 'Avrupa': '^STOXX50E' if rep[k] == '^STOXX50E' else '^GDAXI', 'Asya-gece': rep[k],
          'Asya-gün': rep[k], 'VIX': '^VIX', 'Emtia-dolar': rep[k] if rep[k] in Sg else 'GC=F', 'GP-emsal': '^BVSP'}[k]
    hg = HT[(HT.sembol == hs) & (HT.hedef == 'gap')]
    hF = HT[(HT.sembol == hs) & (HT.hedef == 'Fgap')]
    hg = hg.iloc[0] if len(hg) else None; hF = hF.iloc[0] if len(hF) else None
    if k == 'ABD':
        lab = 'önemli' if abs(dP1['corr']) >= 0.3 or (hg is not None and abs(hg['corr']) >= 0.3) else 'orta' if dP1['p_BH'] < 0.05 else 'zayıf'
    else:
        cands = [(dP1['p_kismi_BH'], dP1['dR2'])] + ([(hg['p_kismi_BH'], hg['dR2'])] if hg is not None else []) + ([(hF['p_kismi_BH'], hF['dR2'])] if hF is not None else [])
        lab = 'önemli' if any(p < 0.05 and r2 >= 0.01 for p, r2 in cands) else 'orta' if any(p < 0.05 and r2 >= 0.003 for p, r2 in cands) else 'zayıf'
    # kararlılık koşulu (sonuçlar görüldükten sonra eklendi, açıkça raporlanır): ölçülerin işareti aynı değilse bir kademe düşür.
    # ABD: corr (günlük P1, P2, saatlik); Asya-gün: yalnız saatlik sabah hareketi (günlük sinyal farklı, bayat bir büyüklük); diğerleri: kısmi korelasyonlar.
    gx = lambda r, c: (r.get(c, np.nan) if r is not None else np.nan)
    if k == 'ABD':
        sg = [dP1['corr'], dP2['corr'], gx(hg, 'corr'), gx(hF, 'corr')]
    elif k == 'Asya-gün':
        sg = [gx(hg, 'kismi'), gx(hF, 'kismi')]
    else:
        sg = [dP1.get('kismi', np.nan), dP2.get('kismi', np.nan), gx(hg, 'kismi'), gx(hF, 'kismi')]
    sg = [x for x in sg if pd.notna(x)]
    kararli = bool(all(np.sign(x) == np.sign(sg[0]) for x in sg))
    lab_kural = lab
    lab = lab if kararli else {'önemli': 'orta', 'orta': 'zayıf', 'zayıf': 'zayıf'}[lab]
    imp.append(dict(kume=k, temsilci=s, saatlik_temsilci=hs, etiket=lab, etiket_kural=lab_kural, isaret_kararli=kararli,
                    g_P1_corr_gap=dP1['corr'], g_P1_ham_corr_gap=dP1['corr_ham'], g_P1_kismi=dP1.get('kismi', np.nan), g_P1_dR2=dP1.get('dR2', np.nan),
                    g_P1_pBH=dP1['p_BH'], g_P1_kismi_pBH=dP1.get('p_kismi_BH', np.nan), g_P1_isabet=dP1['isabet'], g_P1_taban=dP1['taban'], g_P1_n=dP1['n'],
                    g_P2_corr_gap=dP2['corr'], g_P2_kismi=dP2.get('kismi', np.nan), g_P0_corr_gap=dP0.iloc[0]['corr'] if len(dP0) else np.nan,
                    g_P1_corr_id=did['corr'], g_P1_corr_Fgap=dF.iloc[0]['corr'] if len(dF) else np.nan, g_P1_kismi_Fgap=dF.iloc[0].get('kismi', np.nan) if len(dF) else np.nan,
                    h_corr_gap=hg['corr'] if hg is not None else np.nan, h_kismi_gap=hg.get('kismi', np.nan) if hg is not None else np.nan,
                    h_dR2_gap=hg.get('dR2', np.nan) if hg is not None else np.nan, h_kismi_pBH=hg.get('p_kismi_BH', np.nan) if hg is not None else np.nan,
                    h_isabet=hg['isabet'] if hg is not None else np.nan, h_taban=hg['taban'] if hg is not None else np.nan, h_n=hg['n'] if hg is not None else np.nan,
                    h_corr_Fgap=hF['corr'] if hF is not None else np.nan, h_kismi_Fgap=hF.get('kismi', np.nan) if hF is not None else np.nan,
                    h_dR2_Fgap=hF.get('dR2', np.nan) if hF is not None else np.nan, h_eszaman_TL=hg['eszaman_corr_TL'] if hg is not None else np.nan))
IMP = pd.DataFrame(imp); IMP.to_csv(f'{OUT}/b1_2_onem_tablosu.csv', index=False, float_format='%.4f')

# ---------------- konsol özeti ----------------
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 200)
print('temsilciler', rep); print('info', info)
print(izl[['blok', 'olcu', 'orneklem', 'n', 'corr', 'p']].round(3).to_string())
print('kov payları ES_t~XU100cc (saatlik):', {k: round(v, 3) for k, v in pay_ayni.items()}, 'A cov', cv)
print(IMP.round(3).T.to_string())
print(JT.round(3).to_string())
print(QT[['sinyal', 'orneklem', 'dilim', 'n', 'sinyal_min_yuzde', 'sinyal_max_yuzde', 'gap_ort_bps', 'id_ort_bps', 'cc_ort_bps', 'Fgap_ort_bps', 'P_gap_poz', 'yon_isabet_gap']].round(2).to_string())
print(YT.round(3).to_string()); print(BT.round(3).to_string())
print('test sayısı', len(TS), 'BH<0,05:', int((TS.p_BH < 0.05).sum()), 'BH<0,10:', int((TS.p_BH < 0.10).sum()), TS.groupby('tablo').size().to_dict())
