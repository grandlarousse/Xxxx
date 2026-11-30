"""G4 · 0. bölüm veri düzeltmeleri -> veri/altin/saatlik_utc_v2.parquet
Roll bayrağı = (i) takvim ∪ (ii) boşluk tespiti (18:00 ET açılışı dahil, ex-ante ölçek) ∪ (iii) 16:00 ET baz sıçraması (5×MAD).
CME arası maske değil. Sıçrama maskesi ex-ante (geriye dönük ölçek, bfill yok). Yarım gün / tatil / tatil dönüşü işaretli.
Çalıştır: python3 -I veri_v2.py
"""
import sys, os, json
sys.path.insert(0, "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/kod/altin_veri")
import numpy as np, pandas as pd
from ortak_altin import load_raw, bar_end, ET, OUT, panel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FUT = ["GC=F", "SI=F", "ES=F", "NQ=F", "YM=F", "RTY=F"]
EQ = ["ES=F", "NQ=F", "YM=F", "RTY=F"]
RES = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/ek/altin_res"
h = panel("saatlik").copy()
g = panel("gunluk")
grid = h.index
gi = grid.as_unit("ns").asi8
log = {}


def third_fridays(years, months):
    out = []
    for y in years:
        for mo in months:
            d = pd.Timestamp(y, mo, 15)
            out.append(d + pd.Timedelta(days=(4 - d.dayofweek) % 7))
    return out


def et_ts(day, hh, mm=0):
    return pd.Timestamp(day.year, day.month, day.day, hh, mm).tz_localize(ET).tz_convert("UTC")


def interval_flag(pairs):
    """pairs: [(a,b)] UTC -> grid T in (a, b]"""
    f = np.zeros(len(grid), bool)
    for a, b in pairs:
        f |= (gi > a.value) & (gi <= b.value)
    return f


def last_bday(y, mo):
    d = pd.Timestamp(y, mo, 1) + pd.offsets.MonthEnd(0)
    while d.dayofweek >= 5:
        d -= pd.Timedelta(days=1)
    return d


YRS = range(2024, 2027)
B = pd.offsets.BDay


# ---- (i) takvim (dar) ----
def cal_pairs(sym):
    P = []
    if sym in EQ:
        for tf in third_fridays(YRS, [3, 6, 9, 12]):
            P.append((et_ts(tf, 16), et_ts(tf + B(1), 17)))                    # vade Cuması 16:00 -> ertesi iş günü 17:00
            sun = tf - pd.Timedelta(days=5)                                      # vade haftasının Pazar açılışı (2026 deseni)
            P.append((et_ts(sun, 18), et_ts(sun + pd.Timedelta(days=1), 17)))
    else:
        months = [1, 3, 5, 7, 11] if sym == "GC=F" else [2, 4, 6, 8, 11]
        for y in YRS:
            for mo in months:
                lb = last_bday(y, mo)
                a = lb - B(3)
                P.append((et_ts(a - pd.Timedelta(days=1), 18), et_ts(lb, 17)))   # ay sonundan önceki 4 iş günü seansları
    return P


def wide_window(sym):
    out = set()
    if sym in EQ:
        for tf in third_fridays(YRS, [3, 6, 9, 12]):
            out |= set(pd.bdate_range(tf - B(8), tf + B(1)))
    else:
        months = [1, 3, 5, 7, 11] if sym == "GC=F" else [2, 4, 6, 8, 11]
        for y in YRS:
            for mo in months:
                f = pd.Timestamp(y, mo, 1) + pd.offsets.MonthBegin(1)
                f = f if f.dayofweek < 5 else f + B(1)
                out |= set(pd.bdate_range(f - B(4), f + B(10)))
    return out


# ---- (ii) boşluk tespiti, ex-ante ölçek ----
def gaps(sym):
    d = load_raw(sym, "h1")
    e = bar_end(d, sym, "h1")
    contig = np.r_[False, e[:-1].asi8 == d.index.as_unit("ns").asi8[1:]]
    gg = pd.Series(np.log(d.o / d.c.shift(1)).values * 1e4, index=d.index)
    sc = 1.4826 * gg.where(contig).abs().rolling(500, min_periods=50).median().shift(1)   # yalnız geçmiş; bfill yok
    sc = sc.ffill()  # ileri doldurma = geçmişi taşır (ex-ante)
    et = d.index.tz_convert(ET)
    so = (et.hour == 18) & (et.minute == 0)
    thr = np.fmax(15, 10 * sc.values)  # NaN ölçek -> taban eşik
    f_c = contig & (gg.abs().values > thr)
    f_o = so & (gg.abs().values > np.fmax(30, 10 * sc.values))
    f_x = ~contig & ~so & (gg.abs().values > 30)
    f = pd.Series(f_c | f_o | f_x, index=d.index).fillna(False)
    return d, e, f, gg, pd.Series(so, index=d.index)


def on_grid(e, mask):
    ei = np.sort(e[np.asarray(mask)].as_unit("ns").asi8)
    return np.searchsorted(ei, gi, side="right") > np.searchsorted(ei, gi - 3_600_000_000_000, side="right")


# ---- (iii) 16:00 ET baz sıçraması ----
REF = {"GC=F": ("snap1600_GC", "GLD_1600"), "ES=F": ("snap1600_ES", "GSPC_1600"), "NQ=F": ("snap1600_NQ", "NDX_1600"),
       "YM=F": ("snap1600_YM", "DJI_1600"), "RTY=F": ("snap1600_RTY", "RUT_1600")}
gg_ = g[g.anlik_utc.notna()].copy()
gg_ = gg_[gg_.gsp_islem_gunu.astype(bool) & ~gg_.yarim_gun.astype(bool)]


def basis_pairs(sym):
    if sym not in REF:
        return [], []
    a, b = REF[sym]
    x = gg_[[a, b, "anlik_utc"]].dropna()
    db = (x[a] - x[b]).diff() * 1e4
    med = db.rolling(60, min_periods=20).median().shift(1)
    mad = 1.4826 * (db - med).abs().rolling(60, min_periods=20).median().shift(1)
    jump = (db - med).abs() > np.fmax(25, 5 * mad.fillna(np.inf).where(mad.notna(), 5))
    jump &= db.abs() > 25
    t = pd.DatetimeIndex(x.anlik_utc)
    P, info = [], []
    for k in np.where(jump.values)[0]:
        if k == 0:
            continue
        P.append((t[k - 1], t[k]))
        info.append((str(x.index[k].date()), round(float(db.iloc[k]))))
    return P, info


# ---- özel günler: tatil, yarım gün, tatil dönüşü (ABD hisse takvimi) ----
gs = load_raw("^GSPC", "daily")
tdays = pd.DatetimeIndex(pd.to_datetime(gs.ldate)).normalize()
alld = pd.bdate_range("2024-01-01", "2026-11-30")
hol = alld[~alld.isin(tdays) & (alld <= tdays.max())]
half = pd.DatetimeIndex(g.index[g.yarim_gun.fillna(False).astype(bool)])
ret = pd.DatetimeIndex([tdays[tdays > d][0] for d in hol if (tdays > d).any()])
# işlem günü (CME seansı 18:00 ET önceki gün başlar): (T-1s, T] barı için ET(T-1dk)+6s tarihi
tg = (grid - pd.Timedelta(minutes=1)).tz_convert(ET).tz_localize(None) + pd.Timedelta(hours=6)
tg = pd.DatetimeIndex(tg).normalize()
h["islem_gunu"] = tg
h["tatil"] = tg.isin(hol)
h["yarim_gun"] = tg.isin(half)
h["tatil_donus"] = tg.isin(ret)
h["ozel_gun"] = h.tatil | h.yarim_gun | h.tatil_donus
et_end = grid.tz_convert(ET)
h["saat_ET"] = et_end.hour  # bar bitiş saati (ET)

tab = []
gapflags = {}
for s in FUT:
    d, e, f, gg, so = gaps(s)
    day = pd.Series(d.index.tz_convert(ET).tz_localize(None).normalize(), index=d.index)
    win = day.isin(wide_window(s))
    flip = f.groupby(day.values).transform("sum") >= 2
    r2 = (f & win) | (flip & win)
    sic = f & ~r2
    gapflags[s] = pd.Series(on_grid(e, (f & ~so).values), index=grid)  # veri hatası adayları (seans açılışı hariç)
    f_i = interval_flag(cal_pairs(s))
    f_ii = on_grid(e, r2.values)
    bp, binfo = basis_pairs(s)
    f_iii = interval_flag(bp)
    h[f"roll_i_{s}"], h[f"roll_ii_{s}"], h[f"roll_iii_{s}"] = f_i, f_ii, f_iii
    h[f"roll_v2_{s}"] = f_i | f_ii | f_iii
    # 18:00 ET açılış barı Yahoo'da hacimsiz (v=0) geliyor: gerçek fiyat, taze say
    st_et = d.index.tz_convert(ET)
    h[f"barvar_v2_{s}"] = h[f"barvar_{s}"].values | on_grid(e, (st_et.hour == 18) & (st_et.minute == 0))
    h[f"sicrama_v2_{s}"] = on_grid(e, sic.values) & ~h[f"roll_v2_{s}"].values
    log[f"{s}_baz_sicrama"] = binfo
    tab.append(dict(seri=s, eski_roll=int(h[f"roll_{s}"].sum()), eski_sicrama=int(h[f"sicrama_{s}"].sum()),
                    i_takvim=int(f_i.sum()), ii_bosluk=int(f_ii.sum()), iii_baz=int(f_iii.sum()),
                    roll_v2=int(h[f"roll_v2_{s}"].sum()), sicrama_v2=int(h[f"sicrama_v2_{s}"].sum()),
                    baz_olay=len(bp)))
gf = pd.DataFrame(gapflags)
h["veri_hata"] = gf.sum(axis=1) >= 4
# 2026 roll kontrolü
chk = {"ES=F": ["2026-03-16", "2026-06-15", "2026-09-14"], "NQ=F": ["2026-03-16", "2026-06-15", "2026-09-14"],
       "GC=F": ["2026-01-28", "2026-03-27", "2026-05-27", "2026-07-29"]}
rows = []
for s, ds in chk.items():
    for dd in ds:
        sel = h.islem_gunu == pd.Timestamp(dd)
        prev = h.islem_gunu == (pd.Timestamp(dd) - B(1))
        rows.append(dict(seri=s, tarih=dd, yakalandi=bool(h.loc[sel | prev, f"roll_v2_{s}"].any()),
                         kaynak="+".join(k for k in ("i", "ii", "iii") if h.loc[sel | prev, f"roll_{k}_{s}"].any()),
                         eski_bayrak=bool(h.loc[sel | prev, f"roll_{s}"].any())))
ck = pd.DataFrame(rows)
T = pd.DataFrame(tab)
T.loc[len(T)] = dict(seri="ortak", eski_roll=None, eski_sicrama=None, i_takvim=None, ii_bosluk=None, iii_baz=None,
                     roll_v2=None, sicrama_v2=None, baz_olay=None)
ozel = dict(veri_hata_saat=int(h.veri_hata.sum()), tatil_saat=int(h.tatil.sum()), yarim_gun_saat=int(h.yarim_gun.sum()),
            tatil_donus_saat=int(h.tatil_donus.sum()), tatil_gun=len(hol), yarim_gun=len(half), tatil_donus_gun=len(ret),
            veri_hata_anlari=[str(t.tz_convert(ET))[:16] for t in h.index[h.veri_hata]])
T.iloc[:-1].to_csv(f"{RES}/g4_v2_bayrak_tablosu.csv", index=False)
ck.to_csv(f"{RES}/g4_v2_roll2026.csv", index=False)
json.dump({**{k: v for k, v in log.items()}, "ozel": ozel, "tatiller": [str(x.date()) for x in hol],
           "tatil_donus": [str(x.date()) for x in ret]}, open(f"{RES}/g4_v2_log.json", "w"), ensure_ascii=False, indent=1)
h.to_parquet(os.path.join(OUT, "saatlik_utc_v2.parquet"))
print(T.iloc[:-1].to_string()); print(ck.to_string()); print(ozel)
for k, v in log.items():
    print(k, v)
