# (a) taze Yahoo indirmesi (5-29 Kasim 2026) ile kontrol: gunluk ve saatlik
import json, sys, pandas as pd, numpy as np
Dd='/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/v5dl/'
def load(f):
    r=json.load(open(Dd+f))['chart']['result'][0]
    ix=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert('America/New_York')
    return pd.Series(r['indicators']['quote'][0]['close'],index=ix).dropna()
out={}
for s,n in [('%5EGSPC','^GSPC'),('SPY','SPY'),('ES%3DF','ES=F'),('%5EDJI','^DJI'),('%5ENDX','^NDX'),('QQQ','QQQ')]:
    d=load('d_'+s+'.json'); d.index=d.index.date; r=np.log(d).diff()*100
    out[n]=r
    h=load('h_'+s+'.json')
    for day in ['2026-11-05','2026-11-20']:
        hh=h[h.index.date==pd.Timestamp(day).date()]
        pc=d[d.index<pd.Timestamp(day).date()].iloc[-1]
        print(n,day,'onceki kapanis',round(pc,2),'saatlik yol %:',[ (t.strftime('%H:%M'),round((v/pc-1)*100,2)) for t,v in hh.items()])
print(pd.DataFrame(out).loc[[pd.Timestamp('2026-11-05').date(),pd.Timestamp('2026-11-20').date()]].round(2))
