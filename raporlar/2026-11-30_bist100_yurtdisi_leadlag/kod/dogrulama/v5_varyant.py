import numpy as np, pandas as pd
D='/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin/daily/'
def ld(s):
    x=pd.read_parquet(D+s+'.parquet'); x.index=pd.to_datetime(x['ldate']); return x[~x.index.duplicated(keep='last')]
g=ld('GLD'); s=ld('^GSPC')
for END in ['2026-11-27','2026-11-30']:
  for gcol in ['adj','c']:
    for kind in ['log','simple']:
      df=pd.DataFrame({'g':g[gcol],'s':s['c']})[:END]
      for how in ['inner','outer_ffill']:
        x=df.dropna() if how=='inner' else df.ffill()
        f=(np.log(x).diff() if kind=='log' else x.pct_change())
        f=f.loc['2005-01-01':].dropna()
        print(END,gcol,kind,how, round(f.g.corr(f.s),4), round(f.loc['2022':].g.corr(f.loc['2022':].s),4), round(f.loc['2026'].g.corr(f.loc['2026'].s),4))
# spearman
df=pd.DataFrame({'g':g['adj'],'s':s['c']})[:'2026-11-27'].dropna(); f=np.log(df).diff().loc['2005':].dropna()
print('spearman',f.corr('spearman').iloc[0,1])
# yahoo price ratio check: GLD adj vs c ratio drift (GLD has no dividends)
print((g.adj/g.c).describe())
