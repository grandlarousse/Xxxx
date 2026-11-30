"""Yahoo v8 chart JSON -> DataFrame (o,h,l,c,adj,v). Günlük: ldate = Istanbul yerel tarih. Saatlik: index UTC (bar başlangıcı)."""
import json, numpy as np, pandas as pd
def load(fn, daily=True):
    j = json.load(open(fn))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    df = pd.DataFrame({k[0] if k != "volume" else "v": q[k] for k in ["open", "high", "low", "close", "volume"]},
                      index=pd.to_datetime(j["timestamp"], unit="s"))
    df.columns = ["o", "h", "l", "c", "v"]
    if "adjclose" in j["indicators"]: df["adj"] = j["indicators"]["adjclose"][0]["adjclose"]
    gmt = j["meta"].get("gmtoffset", 0)
    if daily:
        df["ldate"] = (df.index + pd.Timedelta(seconds=gmt)).normalize()
        df = df.dropna(subset=["c"]).drop_duplicates("ldate", keep="last").set_index("ldate")
    return df
