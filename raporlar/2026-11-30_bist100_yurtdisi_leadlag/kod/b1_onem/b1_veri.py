"""B1 · Analiz A (önem sıralaması) için sinyal ve hedef üretimi. Betimsel; işlem kuralı yok.
Çalıştırma: python3 -I b1_veri.py  (birim testini çalıştırır, özet basar)
Şartname: notlar/YONTEM_v2.md §0-§2. β̂ yalnız d-1'e kadarki 250 BIST günüyle (birim testi: test_gecmis_only).
"""
import os, sys
sys.path.insert(0, '/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/veri')
import numpy as np, pandas as pd
import ortak

R = '/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag'
OUT = os.path.join(R, 'ek', 'b1_res'); os.makedirs(OUT, exist_ok=True)
WIN, MINP = 250, 120

# Küme -> adaylar (şartname §2). TUR ayrıca TUR_res olarak kurulur.
KUME = {
    'ABD': ['ES=F', '^GSPC', 'NQ=F', 'YM=F', 'RTY=F'],
    'TUR-artık': ['TUR'],
    'GP (EEM)': ['EEM'],
    'Avrupa': ['^STOXX50E', '^GDAXI'],
    'Asya-gece': ['^N225', '^KS11'],
    'Asya-gün': ['^HSI', '000001.SS'],
    'VIX': ['^VIX'],
    'Emtia-dolar': ['BZ=F', 'GC=F', 'DX-Y.NYB', '^TNX'],
    'GP-emsal': ['EWZ', 'EZA', 'EPOL', 'GREK'],
}
ASYA_GUN = {'^HSI', '000001.SS'}
# saatlik panelde olanlar (GP-emsal için ^BVSP)
HKUME = {
    'ABD': ['ES=F', '^GSPC', 'NQ=F', 'YM=F', 'RTY=F'],
    'TUR-artık': ['TUR', 'TUR_TL'],
    'GP (EEM)': ['EEM'],
    'Avrupa': ['^STOXX50E', '^GDAXI'],
    'Asya-gece': ['^N225', '^KS11'],
    'Asya-gün': ['^HSI', '000001.SS'],
    'VIX': ['^VIX'],
    'Emtia-dolar': ['BZ=F', 'GC=F', 'DX-Y.NYB', '^TNX', 'TRY=X'],
    'GP-emsal': ['^BVSP'],
}
P = {  # örneklemler
    'P0_2010_16': ('2010-01-01', '2016-11-11'),
    'P1_2016_11+': ('2016-11-14', '2026-12-31'),
    'IS_2016_21': ('2016-11-14', '2021-12-31'),
    'P2_2022+': ('2022-01-01', '2026-12-31'),
}


def roll_coef(y, X, win=WIN, minp=MINP):
    """y_s ~ 1 + X_s; d satırı için katsayı YALNIZ s ∈ [d-win, d-1] satırlarıyla. Dönüş (n, k+1): [sabit, b1..bk]."""
    Y = np.asarray(y, float); Xm = np.asarray(X, float).reshape(len(Y), -1)
    n, k = Xm.shape
    Z = np.column_stack([np.ones(n), Xm])
    ok = np.isfinite(Y) & np.isfinite(Z).all(1)
    Z = np.where(ok[:, None], Z, 0.0); Yv = np.where(ok, Y, 0.0)
    cZZ = np.cumsum(Z[:, :, None] * Z[:, None, :], 0); cZY = np.cumsum(Z * Yv[:, None], 0); cN = np.cumsum(ok.astype(float))

    def wsum(c):
        o = c.copy(); o[win:] = c[win:] - c[:-win]; return o
    sZZ, sZY, sN = wsum(cZZ), wsum(cZY), wsum(cN)
    # d-1'de biten pencere -> d'ye kaydır
    sZZ = np.concatenate([np.full((1, k + 1, k + 1), np.nan), sZZ[:-1]])
    sZY = np.concatenate([np.full((1, k + 1), np.nan), sZY[:-1]])
    sN = np.concatenate([[0.0], sN[:-1]])
    out = np.full((n, k + 1), np.nan)
    m = sN >= minp
    A = sZZ[m] + 1e-12 * np.eye(k + 1)
    out[m] = np.linalg.solve(A, sZY[m][..., None])[..., 0]
    return out


def test_gecmis_only():
    """(v) birim testi: d ve sonrası verisi değişince d'nin β̂'sı değişmemeli."""
    rng = np.random.default_rng(0)
    n = 800; x = rng.normal(size=n); y = 0.5 * x + rng.normal(size=n)
    b = roll_coef(y, x)
    for d0 in (300, 555, 799):
        y2, x2 = y.copy(), x.copy(); y2[d0:] = rng.normal(size=n - d0) * 9; x2[d0:] = rng.normal(size=n - d0) * 9
        b2 = roll_coef(y2, x2)
        assert np.allclose(b[:d0 + 1], b2[:d0 + 1], equal_nan=True), 'sızıntı'
        if d0 + 1 < n: assert not np.allclose(b[d0 + 1:d0 + 3], b2[d0 + 1:d0 + 3]), 'test gücü yok'
    # brute force karşılaştırma
    d = 400; xs, ys = x[d - WIN:d], y[d - WIN:d]
    bb = np.polyfit(xs, ys, 1)[0]
    assert abs(bb - b[d, 1]) < 1e-8
    return True


def fx_kaynaklari(idx):
    """İki USDTRY kaynağı. A: Yahoo TRY=X (ldate 00:00 UTC). B: F_USDTRY ön vade uzlaşması (18:00-18:10 TSİ ≈ 15:00-15:10 UTC),
    taşıma düzeltmeli: ΔlnS = settle_ret + c·Δgün, c = ln(F/S)/vadeye gün (S = uzlaşmadan sonraki ilk TRY=X 00:00), 20 gün geçmiş medyan."""
    t = ortak.load_daily('TRY=X')
    lnS = np.log(t['px'])
    fu = pd.read_parquet(os.path.join(R, 'veri', 'f_usdtry_on_vade.parquet')).set_index('date').sort_index()
    fu = fu[fu['traded'] & ~fu['bad']].copy()
    pos = lnS.index.searchsorted(fu.index, side='right')
    okp = pos < len(lnS)
    s_next = np.where(okp, lnS.values[np.clip(pos, 0, len(lnS) - 1)], np.nan)
    days = (fu['expiry'] - fu.index.to_series()).dt.days.values.astype(float)
    basis = np.log(fu['settle'].values) - s_next
    carry = pd.Series(np.where(days >= 5, basis / days, np.nan), index=fu.index)
    carry_s = carry.rolling(20, min_periods=5).median().shift(1)
    dd = fu.index.to_series().diff().dt.days
    spot_F = fu['settle_ret'] + carry_s * dd
    # TRY=X: BIST kapanışı d'den sonraki ilk 00:00 UTC anlık görüntüsü (≈ 9 saat sonra; hizasız kaynak)
    pos2 = lnS.index.searchsorted(idx, side='right')
    after = pd.Series(np.where(pos2 < len(lnS), lnS.values[np.clip(pos2, 0, len(lnS) - 1)], np.nan), index=idx)
    spot_Y = after.diff()
    info = dict(carry_yillik_medyan=float(carry.median() * 365), carry_yillik_2023=float(carry.loc['2023'].median() * 365),
                carry_yillik_2026=float(carry.loc['2026'].median() * 365), n_F=int(spot_F.notna().sum()))
    return spot_F.reindex(idx), spot_Y, info


def gunluk():
    """Dönüş: g (panel), T (hedefler), S (artık sinyaller), Hm (ham _on), U (USD/S&P yardımcıları), info."""
    g = ortak.load_panel('gunluk')
    idx = g.index
    yr = idx.year
    td = pd.Series(idx, index=idx)
    # yaklaşık arife: ertesi hafta içi gün BIST günü değil (tatil öncesi) -> yarım gün olabilir (muhafazakâr)
    nxt_wd = td + pd.offsets.BDay(1)
    arife = ~nxt_wd.isin(set(idx)) & (td < idx[-1])
    # saatlik dönemde kesin tespit
    h = ortak.load_panel('saatlik')
    half_exact = h['XU100.IS@1500_yas_dk'] >= 60
    hp = idx >= h.index[0]
    arife = pd.Series(np.where(hp, half_exact.reindex(idx).fillna(False).values, arife.values), index=idx).astype(bool)
    arife_prev = arife.shift(1, fill_value=False)
    bad = g['XU100_bayat_acilis'].astype(bool) | g['XU100_islem_yok'].astype(bool) | g['XU100_asiri'].astype(bool) \
        | (g['XU100_O'] == g['XU100_C']) | (yr < 2008)
    T = pd.DataFrame(index=idx)
    T['gap'] = g['XU100_gap'].where(~bad & ~arife_prev)
    T['id'] = g['XU100_id'].where(~bad & ~arife)
    T['cc'] = g['XU100_cc'].where(~g['XU100_islem_yok'].astype(bool) & ~arife & ~arife_prev & (yr >= 2008))
    f = pd.read_parquet(os.path.join(R, 'veri', 'f_xu030_on_vade.parquet')).set_index('date').sort_index()
    fok = f['traded'] & ~f['bad'] & ~f['roll']
    T['Fgap'] = f['gap_open'].where(fok).reindex(idx).where(~arife_prev)
    cc1 = g['XU100_cc'].shift(1)
    S, Hm = pd.DataFrame(index=idx), pd.DataFrame(index=idx)
    info = {'n_arife': int(arife.sum())}
    for kume, syms in KUME.items():
        for s in syms:
            if s == 'TUR':
                continue
            y = g[f'{s}_day'].shift(1) if s in ASYA_GUN else g[f'{s}_on'].copy()
            if s in ('BZ=F', 'GC=F'):  # (iv) roll/sıçrama şüphesi: |r| > 4σ (geçmiş 250 gün) -> dışla
                sd = y.rolling(250, min_periods=60).std().shift(1)
                rb = (y.abs() > 4 * sd) & sd.notna()
                info[f'{s}_roll_disla'] = int(rb.sum()); y = y.where(~rb)
            c = roll_coef(y.values, cc1.values)
            S[s] = y - c[:, 1] * cc1
            Hm[s] = y
    spot_F, spot_Y, fxinfo = fx_kaynaklari(idx)
    info.update(fxinfo)
    fxA = g['TRY=X_on']
    fxB = spot_F.shift(1)
    for nm, fx in (('TUR', fxA), ('TUR_Fkur', fxB)):
        X = np.column_stack([cc1.values, fx.values])
        c = roll_coef(g['TUR_on'].values, X)
        S[nm] = g['TUR_on'] - c[:, 1] * cc1 - c[:, 2] * fx
    Hm['TUR'] = g['TUR_on']; Hm['TUR_Fkur'] = g['TUR_on']
    # USD ve S&P yardımcıları
    sp = ortak.load_daily('^GSPC')['r']
    U = pd.DataFrame(index=idx)
    U['sp_ayni'] = sp.reindex(idx)                # S&P_t (aynı takvim günü, ABD kapanışı BIST kapanışından ~5 saat sonra)
    U['sp_once'] = g['^GSPC_on']                  # S&P_{t-1} (BIST kapanışı t-1 ile açılış t arasında kapanan)
    U['es_ayni'] = ortak.load_daily('ES=F')['r'].reindex(idx)
    U['cc_tl'] = T['cc']
    U['cc_usd_F'] = T['cc'] - spot_F              # kur 15:00-15:10 UTC'ye hizalı
    U['cc_usd_Y'] = T['cc'] - spot_Y              # kur 00:00 UTC (kapanıştan ~9 saat sonra) -> hizasız
    U['fx_F'] = spot_F; U['fx_Y'] = spot_Y
    U['es_gorulen'] = Hm['ES=F'] - S['ES=F']      # β̂·cc_{t-1}: ES_on'un BIST'in t-1'de zaten gördüğü kısmı
    return g, T, S, Hm, U, info


def saatlik(T):
    """Saatlik anlık görüntüler (2023-12+; vadeliler 2024-07+). Baz = önceki BIST günü 15:00 UTC (saatlik barda 15:10 anlık görüntüsü).
    XU100 hedefi için τ = 06:30 UTC (açılış emir toplaması 06:40); F_XU030 için τ = 06:00 (açılış seansı 06:20)."""
    h = ortak.load_panel('saatlik')
    half_prev = h['XU100.IS@p1500_yas_dk'] >= 60
    half_cur = h['XU100.IS@1500_yas_dk'] >= 60
    syms = sorted({s for v in HKUME.values() for s in v if s != 'TUR_TL'})
    Sg, Sf, Sc = pd.DataFrame(index=h.index), pd.DataFrame(index=h.index), pd.DataFrame(index=h.index)
    for s in syms:
        Sg[s] = h[f'{s}@0630'] - h[f'{s}@p1500']
        Sf[s] = h[f'{s}@0600'] - h[f'{s}@p1500']
        Sc[s] = h[f'{s}@1500'] - h[f'{s}@p1500']
    for D in (Sg, Sf, Sc):  # TUR'un TL karşılığı: TUR(USD) + ΔlnUSDTRY
        D['TUR_TL'] = D['TUR'] + D['TRY=X']
    Ht = T.reindex(h.index).copy()
    Ht.loc[half_prev, ['gap', 'Fgap', 'cc']] = np.nan
    Ht.loc[half_cur, ['id', 'cc']] = np.nan
    Ht['cc_usd_h'] = Ht['cc'] - Sc['TRY=X']
    # ES pencereleri (Analiz A.1 ayrıştırma)
    E = pd.DataFrame(index=h.index)
    E['A_15_20_onceki'] = h['ES=F@p2000'] - h['ES=F@p1500']    # BIST kapanışı t-1 -> ABD kapanışı t-1
    E['B_20_0630'] = h['ES=F@0630'] - h['ES=F@p2000']          # ABD kapanışı -> BIST açılışı
    E['C_0630_15'] = h['ES=F@1500'] - h['ES=F@0630']           # BIST seansı t
    nxt_A = E['A_15_20_onceki'].shift(-1)
    E['D_15_20_ayni'] = nxt_A                                  # BIST kapanışı t -> ABD kapanışı t
    E['ES_15_15'] = Sc['ES=F']
    return h, Sg, Sf, Sc, Ht, E


if __name__ == '__main__':
    print('birim testi (v):', test_gecmis_only())
    g, T, S, Hm, U, info = gunluk()
    print(info)
    print(T.describe().T[['count', 'mean', 'std']])
    print(S.describe().T[['count', 'std']])
    h, Sg, Sf, Sc, Ht, E = saatlik(T)
    print(Ht.notna().sum().to_dict()); print(E.notna().sum().to_dict())
