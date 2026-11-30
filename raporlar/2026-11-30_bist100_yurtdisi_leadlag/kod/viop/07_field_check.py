"""Alan anlamları: ACILIS FIYATI vs ACILIS SEANSI FIYATI yıl yıl; vadeli açılış gap'inin spot XU030 açılış gap'i ve
spot gün-içi ile ilişkisi (akşam seansı açılışa girseydi gap_op T-1 akşamını içerir, spot gap ile ilişki farklılaşırdı). Ölçek kırığı kontrolü."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from yahoo_load import load
V = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri"
S = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data"
X = pd.read_parquet(f"{V}/f_xu030_on_vade.parquet").set_index("date")
P = pd.read_parquet(f"{V}/viop_endeks_ve_usdtry.parquet")
Y = load(f"{S}/yahoo/XU030.IS_1d.json")
Y["sgap"] = np.log(Y["o"] / Y["c"].shift(1)); Y["sid"] = np.log(Y["c"] / Y["o"])
X = X.join(Y[["sgap", "sid", "c"]], how="left")
X["op_raw"] = np.log(X["open"] / X["prev_settle"])
X["os_ne_open"] = X["os_price"].notna() & ((X["os_price"] - X["open"]).abs() > 1e-9)
X["y"] = X.index.year
pd.set_option("display.width", 220)
print(X.groupby("y").apply(lambda g: pd.Series(dict(n=len(g), os_var=g["os_price"].notna().sum(), os_ne_open=g["os_ne_open"].sum(),
      corr_gapop_sgap=g[["op_raw", "sgap"]].corr().iloc[0, 1], corr_settleret_spot=np.corrcoef(g["settle_ret"].fillna(0), np.log(g["c"] / g["c"].shift(1)).fillna(0))[0, 1],
      med_abs_gap_bps=1e4 * g["op_raw"].abs().median(), close_ne_settle_med_bps=1e4 * g["close_settle"].abs().median()))).round(3).to_string())
print("os_price ilk tarih (XU030 tüm satırlar):", P.loc[P["root"].astype(str).eq("XU030") & P["os_price"].gt(0), "date"].min())
print("İşlemsiz/açılışsız ön vade günleri:\n", X.loc[X["open_src"] == "yok", ["code", "rem", "settle", "trades"]].to_string())
print("ölçek bölgesi:\n", X.loc["2020-07-22":"2020-07-30", ["code", "settle", "prev_settle", "settle_ret", "level_scale", "mult"]].to_string())
print("Roll günleri örnek:\n", X.loc[X["roll"], ["code", "expiry", "rem"]].tail(4).to_string())
