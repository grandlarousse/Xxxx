"""Zaman tablosu: her sembolün günlük kapanışına UTC damgası (close_utc) ve BIST seans saatleri.
Yerel saat + zoneinfo ile DST otomatik. Kural değişiklikleri (tarih, saat) listesiyle parametrik.
"""
import datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

US = ["^GSPC", "^NDX", "^DJI", "^RUT", "EEM", "TUR", "EWZ", "EZA", "EPOL", "GREK", "EWW", "FXI", "VGK"]
FUT = ["ES=F", "NQ=F", "YM=F", "RTY=F"]
# sembol -> (borsa, tz, [(başlangıç tarihi, 'HH:MM' yerel kapanış)], doğrulama notu)
TAB = {}
for s in US: TAB[s] = ("NYSE/Nasdaq (ABD nakit)", "America/New_York", [("2000-01-01", "16:00")])
for s in FUT: TAB[s] = ("CME Globex vadeli (Yahoo sürekli; günlük kapanış ~uzlaşma 16:00 ET)", "America/New_York", [("2000-01-01", "16:00")])
TAB.update({
    "^VIX": ("Cboe", "America/New_York", [("2000-01-01", "16:15")]),
    "BZ=F": ("NYMEX Brent (Yahoo; ~uzlaşma 14:30 ET, muhafazakâr 15:00)", "America/New_York", [("2000-01-01", "15:00")]),
    "GC=F": ("COMEX altın (~uzlaşma 13:30 ET)", "America/New_York", [("2000-01-01", "13:30")]),
    "DX-Y.NYB": ("ICE ABD dolar endeksi", "America/New_York", [("2000-01-01", "17:00")]),
    "^TNX": ("Cboe 10y getiri", "America/New_York", [("2000-01-01", "15:00")]),
    "^BVSP": ("B3 (17:00-18:00 yerel, muhafazakâr 18:00)", "America/Sao_Paulo", [("2000-01-01", "18:00")]),
    "^MXX": ("BMV", "America/Mexico_City", [("2000-01-01", "15:00")]),
    "^GDAXI": ("Xetra", "Europe/Berlin", [("2000-01-01", "17:35")]),
    "^STOXX50E": ("STOXX", "Europe/Berlin", [("2000-01-01", "17:35")]),
    "^STOXX": ("STOXX", "Europe/Berlin", [("2000-01-01", "17:35")]),
    "^FCHI": ("Euronext Paris", "Europe/Paris", [("2000-01-01", "17:35")]),
    "FTSEMIB.MI": ("Borsa Italiana", "Europe/Rome", [("2000-01-01", "17:35")]),
    "^IBEX": ("BME", "Europe/Madrid", [("2000-01-01", "17:35")]),
    "^FTSE": ("LSE", "Europe/London", [("2000-01-01", "16:35")]),
    "^N225": ("TSE", "Asia/Tokyo", [("2000-01-01", "15:00"), ("2024-11-05", "15:30")]),
    "^KS11": ("KRX", "Asia/Seoul", [("2000-01-01", "15:00"), ("2016-08-01", "15:30")]),
    "^TWII": ("TWSE", "Asia/Taipei", [("2000-01-01", "13:30")]),
    "^AXJO": ("ASX", "Australia/Sydney", [("2000-01-01", "16:10")]),
    "^HSI": ("HKEX", "Asia/Hong_Kong", [("2000-01-01", "16:10")]),
    "000001.SS": ("SSE", "Asia/Shanghai", [("2000-01-01", "15:00")]),
    "^NSEI": ("NSE", "Asia/Kolkata", [("2000-01-01", "15:30")]),
    "TRY=X": ("Yahoo FX (00:00 UTC anlık)", "UTC", [("2000-01-01", "00:00")]),  # ldate t 'kapanışı' = t 00:00 UTC
})
for s in ["XU100.IS", "XU030.IS", "XBANK.IS"]: TAB[s] = ("Borsa İstanbul", "Europe/Istanbul", [("2000-01-01", "17:40"), ("2016-11-14", "18:10")])

# BIST pay piyasası seans tablosu (yerel saat, Europe/Istanbul; 2016-09 öncesi DST zoneinfo ile).
# kesim = 'gece' penceresinin bittiği an (açılış seansı emir toplama başlangıcı; muhafazakâr), surekli_bas, kapanis (kapanış seansı sonu)
BIST_SEANS = [
    # (başlangıç, kesim, sürekli başlangıç, sürekli bitiş, kapanış, durum)  — C1/A4 düzeltmesi 30.11.2026
    ("2000-01-01", "09:30", "09:30", "17:30", "17:40", "dogrulanmadi"),
    ("2015-11-30", "09:15", "09:35", "17:30", "17:40", "A4: BISTECH tek seans (öğle duraklaması var), açılış 09:15-09:35, kapanış seansı 17:30-17:40"),
    ("2016-11-14", "09:40", "10:00", "18:00", "18:10", "A4 + son 3 ay 5 dk ile doğrulandı (kapanış 15:10 UTC)"),
]
# Tokyo, Seul, Tayvan her dönemde BIST açılış emir toplamasından (en erken 06:15 UTC) önce kapanır -> 'bilinmiyor' kuralından muaf (C1)
EXEMPT_NEAR = {"^N225", "^KS11", "^TWII"}
UNVERIFIED_BEFORE = pd.Timestamp("2015-11-30")
MARGIN_UNVERIFIED = pd.Timedelta(minutes=45)  # doğrulanmamış dönemde kesime ±45 dk yakın kapanış -> 'bilinmiyor' (gün-içi sayılır)


def _rule(rules, dates):
    out = np.empty(len(dates), dtype=object)
    for start, hhmm in rules:
        out[np.asarray(dates >= pd.Timestamp(start))] = hhmm
    return out


def local_to_utc(dates, hhmm_arr, tz):
    z = ZoneInfo(tz)
    res = []
    for d, hm in zip(dates, hhmm_arr):
        h, m = map(int, hm.split(":"))
        res.append(dt.datetime(d.year, d.month, d.day, h, m, tzinfo=z).astimezone(dt.timezone.utc))
    return pd.DatetimeIndex(res).tz_convert("UTC")


def close_utc(sym, ldates):
    """ldate (borsa yerel tarihi) dizisi -> günlük kapanışın UTC zaman damgası."""
    ld = pd.DatetimeIndex(ldates)
    _, tz, rules, *_ = TAB[sym]
    return local_to_utc(ld, _rule(rules, ld), tz)


def bist_times(days):
    """BIST günleri -> DataFrame(kesim_utc, surekli_bas_utc, surekli_bit_utc, kapanis_utc, dogrulandi)."""
    d = pd.DatetimeIndex(days)
    cols = {}
    for j, name in enumerate(["kesim", "surekli_bas", "surekli_bit", "kapanis"]):
        hm = _rule([(r[0], r[1 + j]) for r in BIST_SEANS], d)
        cols[name + "_utc"] = local_to_utc(d, hm, "Europe/Istanbul")
    out = pd.DataFrame(cols, index=d)
    out["seans_dogrulandi"] = d >= pd.Timestamp("2015-11-30")
    return out


H24 = set(FUT) | {"BZ=F", "GC=F", "DX-Y.NYB", "TRY=X"}


def bar_end(sym, idx, step):
    """Gün-içi bar başlangıç damgaları (UTC) -> bar bitiş anı. 24 saat işlem görenlerde start+step;
    nakit borsalarda seansın son barı borsa kapanışında biter (kısmi bar); BIST'te sürekli işlem sonu (18:00) ve kapanış seansı (18:10) ayrı."""
    idx = pd.DatetimeIndex(idx)
    e = idx + step
    if sym in H24 or sym not in TAB:
        return e
    tz = TAB[sym][1]
    ld = idx.tz_convert(tz).tz_localize(None).normalize()
    if sym.endswith(".IS"):
        bt = bist_times(ld.unique())
        sb = bt["surekli_bit_utc"].reindex(ld).values; kp = bt["kapanis_utc"].reindex(ld).values
        sb = pd.DatetimeIndex(sb).tz_localize("UTC") if pd.DatetimeIndex(sb).tz is None else pd.DatetimeIndex(sb)
        kp = pd.DatetimeIndex(kp).tz_localize("UTC") if pd.DatetimeIndex(kp).tz is None else pd.DatetimeIndex(kp)
        cap = np.where(idx < sb, sb, kp)
        cap = pd.DatetimeIndex(cap).tz_localize("UTC") if pd.DatetimeIndex(cap).tz is None else pd.DatetimeIndex(cap)
    else:
        u = ld.unique(); cu = pd.Series(close_utc(sym, u), index=u)
        cap = pd.DatetimeIndex(cu.reindex(ld).values)
        cap = cap.tz_localize("UTC") if cap.tz is None else cap
    return pd.DatetimeIndex(np.minimum(e.values, cap.values)).tz_localize("UTC")
