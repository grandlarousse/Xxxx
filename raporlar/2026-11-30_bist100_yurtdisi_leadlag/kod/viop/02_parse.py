"""VİOP bültenlerinden endeks vadelileri (SOZLESME TIPI=D_IX_FUT veya dayanak D_X*/D_XU*) ve USDTRY döviz vadelilerini (dayanak D_USDTRY*)
tüm vadeleriyle ayrıştırır. Fiyatlar bültendeki ölçekte bırakılır (XU030 27.07.2020 öncesi endeks/1000 ölçeği; 'scale' sütunu yeni ölçeğe çarpan).
Çıktı: veri/viop_endeks_ve_usdtry.parquet.  Kullanım: python3 -I 02_parse.py"""
import os, glob, csv, numpy as np, pandas as pd
from multiprocessing import Pool
D = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/viop"
OUT = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri/viop_endeks_ve_usdtry.parquet"
COLS = {"TARIH": "date", "SOZLESME KODU": "code", "SOZLESME ADI": "name", "PAZAR": "market", "PAZAR SEGMENTI": "segment",
        "SOZLESME TIPI": "ctype", "SOZLESME SINIFI": "cclass", "DAYANAK VARLIK": "und_raw", "VADE TARIHI": "expiry",
        "UZLASMA FIYATI": "settle", "ONCEKI UZLASMA FIYATI": "prev_settle", "ACILIS FIYATI": "open", "EN DUSUK FIYAT": "low",
        "EN YUKSEK FIYAT": "high", "KAPANIS FIYATI": "close", "AGIRLIKLI ORTALAMA FIYAT": "vwap", "ISLEM HACMI": "value_tl",
        "ISLEM MIKTARI": "qty", "ISLEM SAYISI": "trades", "ACIK POZISYON": "oi", "ACIK POZISYON DEGISIMI": "oi_chg",
        "ACILIS SEANSI FIYATI": "os_price", "ACILIS SEANSI ISLEM HACMI": "os_value", "ACILIS SEANSI ISLEM MIKTARI": "os_qty",
        "ACILIS SEANSI ISLEM SAYISI": "os_trades"}
NUM = ["settle", "prev_settle", "open", "low", "high", "close", "vwap", "value_tl", "qty", "trades", "oi", "oi_chg",
       "os_price", "os_value", "os_qty", "os_trades"]
def fnum(x):
    x = (x or "").strip()
    if x == "": return np.nan
    try: return float(x)
    except ValueError: return float(x.replace(",", "."))
def keep(rec):
    c = rec.get("code", "").strip(); u = rec.get("und_raw", "").strip(); t = rec.get("ctype", "").strip()
    if not c.startswith("F_"): return False
    metal = any(u.startswith("D_" + m) for m in ("XAU", "XAG", "XPT", "XPD", "XCU"))
    return t == "D_IX_FUT" or u.startswith("D_USDTRY") or (u.startswith("D_X") and "FUT" in t and not metal)
def parse(fn):
    out = []
    with open(fn, encoding="windows-1254", errors="replace") as f:
        rd = csv.reader(f, delimiter=";")
        hdr = [h.strip() for h in next(rd)]
        idx = {COLS[h]: i for i, h in enumerate(hdr) if h in COLS}
        for r in rd:
            if len(r) < 15: continue
            rec = {k: r[i].strip() for k, i in idx.items() if i < len(r)}
            if keep(rec): rec["file"] = os.path.basename(fn); out.append(rec)
    F = pd.DataFrame(out)
    for c in NUM: F[c] = F[c].map(fnum) if c in F else np.nan
    return F
def main():
    files = sorted(glob.glob(f"{D}/viop_????????.csv")); print("files", len(files), flush=True)
    with Pool(4) as p: res = p.map(parse, files, chunksize=20)
    F = pd.concat([r for r in res if len(r)], ignore_index=True)
    F["date"] = pd.to_datetime(F["date"]); F["expiry"] = pd.to_datetime(F["expiry"], errors="coerce")
    bad = (F["date"].dt.strftime("%Y%m%d") != F["file"].str[5:13]).sum(); print("tarih/dosya uyumsuz satır:", bad)
    F["und"] = F["und_raw"].str.replace(r"^D_", "", regex=True).str.replace(r"D$", "", regex=True)
    F["root"] = F["code"].str.extract(r"^F_(.*?)\d{4}$")[0]
    F["scale"] = np.where((F["ctype"] == "D_IX_FUT") & (F["settle"] < 1000) & (F["date"] < "2020-08-01"), 10.0, 1.0)  # 27.07.2020 öncesi endeks/1000 fiyat; yeni ölçek = endeks/100 -> x10
    F["mult"] = F["value_tl"] / (F["qty"] * F["vwap"])
    for c in ["code", "name", "market", "segment", "ctype", "cclass", "und_raw", "und", "root", "file"]:
        if c in F: F[c] = F[c].astype("category")
    F = F.sort_values(["und", "date", "expiry", "code"]).reset_index(drop=True)
    F.to_parquet(OUT, index=False)
    print(F.shape, F["date"].min(), F["date"].max(), F["date"].nunique())
    print(F.groupby(["und", "root"], observed=True).agg(n=("date", "size"), d0=("date", "min"), d1=("date", "max"),
          mult_med=("mult", "median")).to_string())
if __name__ == "__main__": main()
