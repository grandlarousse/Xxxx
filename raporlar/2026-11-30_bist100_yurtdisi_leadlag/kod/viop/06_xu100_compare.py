"""XU100: İş Yatırım (IndexHistoricalAll günlük=kapanış; m5 ilk bar=açılış vekili) vs Yahoo XU100.IS günlük O/C.
Çıktı: veri/xu100_kaynak_karsilastirma.csv (yıl yıl satırlar + TOPLAM), ekrana özet."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from yahoo_load import load
S = "/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data"
OUT = "/home/user/Xxxx/raporlar/2026-11-30_bist100_yurtdisi_leadlag/veri/xu100_kaynak_karsilastirma.csv"
ALL = []
for SYM in ["XU100", "XU030"]:
  Y = load(f"{S}/yahoo/{SYM}.IS_1d.json")
  I = pd.read_parquet(f"{S}/isy/d/{SYM}.parquet").set_index("ldate")["px"].rename("isy_c")
  # 2020-07-27 bölünmesi (endeks /100): ölçek tespiti
  print("Yahoo 2020-07-20..31:\n", Y.loc["2020-07-20":"2020-07-31", ["o", "c"]].round(2).to_string())
  print("ISY 2020-07-20..31:\n", I.loc["2020-07-20":"2020-07-31"].round(2).to_string())
  M = Y.join(I, how="outer")
  M["ratio_c"] = M["c"] / M["isy_c"]
  # ISY m5 ilk bar (gün içi ilk son-fiyat) açılış vekili
  m5p = f"{S}/isy/m5/{SYM}.parquet"
  if os.path.exists(m5p):
      m5 = pd.read_parquet(m5p); m5["d"] = (m5.index + pd.Timedelta(hours=3)).normalize()
      M = M.join(m5.groupby("d")["px"].first().rename("isy_m5_first"))
  else: M["isy_m5_first"] = np.nan
  M["scale"] = np.where(M["ratio_c"].round(-1) == 100, 100.0, np.where(M["ratio_c"].between(0.009, 0.011), 0.01, 1.0))
  M["prev_c"] = M["c"].shift(1)
  M["stale_open"] = (M["o"] - M["prev_c"]).abs() < 1e-6 * M["c"]
  M["open_eq_close"] = (M["o"] - M["c"]).abs() < 1e-6 * M["c"]
  M["c_diff_bps"] = 1e4 * np.log(M["c"] / (M["isy_c"] * M["scale"]))
  M["o_vs_m5_bps"] = 1e4 * np.log(M["o"] / (M["isy_m5_first"] * M["scale"]))
  M["y"] = M.index.year
  def agg(g):
      both = g[["c", "isy_c"]].notna().all(axis=1)
      return pd.Series(dict(n_yahoo=g["c"].notna().sum(), n_isy=g["isy_c"].notna().sum(), n_both=both.sum(),
          only_yahoo=(g["c"].notna() & g["isy_c"].isna()).sum(), only_isy=(g["c"].isna() & g["isy_c"].notna()).sum(),
          scale_mode=g.loc[both, "scale"].mode().iloc[0] if both.any() else np.nan,
          c_abs_med_bps=g["c_diff_bps"].abs().median(), c_abs_p99_bps=g["c_diff_bps"].abs().quantile(.99),
          c_gt10bps=(g["c_diff_bps"].abs() > 10).sum(),
          stale_open_pct=100 * g.loc[g["o"].notna(), "stale_open"].mean(), open_eq_close_pct=100 * g.loc[g["o"].notna(), "open_eq_close"].mean(),
          open_nan=g.loc[g["c"].notna(), "o"].isna().sum(),
          n_m5=g["isy_m5_first"].notna().sum(), o_vs_m5_abs_med_bps=g["o_vs_m5_bps"].abs().median(),
          o_vs_m5_gt50bps_pct=100 * (g["o_vs_m5_bps"].abs() > 50).sum() / max(g["o_vs_m5_bps"].notna().sum(), 1)))
  R = M.groupby("y").apply(agg)
  tot = agg(M); tot.name = "TOPLAM"; R = pd.concat([R, tot.to_frame().T])
  R.index.name = "yil"; R.insert(0, "endeks", SYM); ALL.append(R)
  pd.set_option("display.width", 250); print(R.round(2).to_string())
  bad = M[M["c_diff_bps"].abs() > 10][["c", "isy_c", "scale", "c_diff_bps"]]
  print("kapanış farkı >10bps örnekleri:", len(bad)); print(bad.tail(15).round(2).to_string())

pd.concat(ALL).round(3).to_csv(OUT)
