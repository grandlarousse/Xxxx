"""Sürekli ön vade serileri: F_XU030 (standart; mini hariç) ve F_USDTRY (standart).
Kural: d günü için vadesi >= d olan sözleşmeler içinde en yakın vade; vadeye kalan BIST iş günü (d hariç, vade günü dahil) < 3 ise sonraki vade.
İş günü takvimi = bülten günleri (+ son bültenden sonrası için hafta içi günler).
Getiriler AYNI SÖZLEŞME içinde: settle_ret = ln(settle/prev_settle) (bültendeki önceki uzlaşma); gap_open = ln(os_price/prev_settle)
(açılış seansı fiyatı yoksa ACILIS FIYATI; open_src bayrağı); id = ln(settle/açılış). 0 fiyat = işlem yok -> NaN.
Çıktı: veri/f_xu030_on_vade.parquet, veri/f_usdtry_on_vade.parquet"""
import numpy as np, pandas as pd
V = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri"
F = pd.read_parquet(f"{V}/viop_endeks_ve_usdtry.parquet")
for c in ["code", "root", "und", "cclass", "name"]: F[c] = F[c].astype(str)
cal = pd.DatetimeIndex(sorted(F["date"].unique()))
ext = pd.bdate_range(cal[-1] + pd.Timedelta(days=1), cal[-1] + pd.Timedelta(days=400))
bd = cal.append(ext)
def rem_bdays(d, e):  # d hariç, e dahil iş günü sayısı
    return bd.searchsorted(e, side="right") - bd.searchsorted(d, side="right")
def build(root, label):
    G = F[(F["root"] == root)].copy()
    G = G[G["expiry"] >= G["date"]]
    G["rem"] = [rem_bdays(d, e) for d, e in zip(G["date"], G["expiry"])]
    G = G[G["rem"] >= 3].sort_values(["date", "expiry"])
    G = G.groupby("date").head(1).set_index("date").sort_index()
    px = ["settle", "prev_settle", "open", "low", "high", "close", "vwap", "os_price"]
    for c in px: G[c] = G[c].where(G[c] > 0)
    G["open_src"] = np.where(G["os_price"].notna(), "acilis_seansi", np.where(G["open"].notna(), "acilis_fiyati", "yok"))
    op = G["os_price"].fillna(G["open"])
    G["settle_ret"] = np.log(G["settle"] / G["prev_settle"])
    G["gap_open"] = np.log(op / G["prev_settle"])
    G["id"] = np.log(G["settle"] / op)
    G["close_settle"] = np.log(G["close"] / G["settle"])
    G["roll"] = (G["code"] != G["code"].shift(1)) & G["code"].shift(1).notna()
    G["traded"] = G["trades"] > 0
    # ölçek kırığı / hatalı satır bayrağı (ör. 27.07.2020 XU030 1/100 ölçek değişimi)
    G["bad"] = G["settle_ret"].abs() > 0.25
    for c in ["settle_ret", "gap_open", "id"]: G.loc[G["bad"] | (G[c].abs() > 0.25), c] = np.nan
    G["level_scale"] = G["scale"]
    G["settle_lvl"] = G["settle"] * G["scale"]  # yeni ölçekte seviye (yalnız seviye kıyası için)
    keep = ["code", "expiry", "rem", "roll", "settle", "prev_settle", "open", "os_price", "open_src", "high", "low", "close", "vwap",
            "settle_ret", "gap_open", "id", "close_settle", "value_tl", "qty", "trades", "oi", "oi_chg", "os_value", "os_qty", "os_trades",
            "traded", "bad", "level_scale", "settle_lvl", "mult"]
    G = G[keep]; G.index.name = "date"
    G.reset_index().to_parquet(f"{V}/{label}.parquet", index=False)
    print(label, G.shape, G.index.min().date(), G.index.max().date(), "roll:", int(G["roll"].sum()), "bad:", int(G["bad"].sum()),
          "open_src:", G["open_src"].value_counts().to_dict(), "işlemsiz gün:", int((~G["traded"]).sum()))
    print(G[["settle_ret", "gap_open", "id"]].describe().round(4).to_string())
    return G
print("XU030 kökleri:", F[F["und"].str.startswith("XU030")].groupby(["root", "cclass"], observed=True).size().to_dict())
print("USDTRY kökleri:", F[F["und"].str.startswith("USDTRY")].groupby(["root", "cclass"], observed=True).size().to_dict())
X = build("XU030", "f_xu030_on_vade")
U = build("USDTRY", "f_usdtry_on_vade")
