import numpy as np, pandas as pd
P='/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin/'
# (a) gunluk kiyas
cols={}
for s in ['^GSPC','SPY','ES=F','^DJI','DIA','^NDX','QQQ','NQ=F','YM=F','^VIX','GLD']:
    x=pd.read_parquet(P+'daily/'+s+'.parquet'); x.index=pd.to_datetime(x.ldate); x=x[~x.index.duplicated(keep='last')]
    cols[s]=np.log(x.adj if s in('SPY','QQQ','DIA') else x.c).diff()*100
D=pd.DataFrame(cols).loc['2026-11-03':'2026-11-24']
print('(a) gunluk log getiri %'); print(D.round(2).to_string())
# saatlik: ES ve ^GSPC, ^NDX
for s in ['^GSPC','ES=F','^NDX','NQ=F']:
    x=pd.read_parquet(P+'h1/'+s+'.parquet'); x=x[x.index.second==0]
    et=x.index.tz_convert('America/New_York')
    for d in ['2026-11-05','2026-11-20']:
        m=(et.date==pd.Timestamp(d).date())&(et.hour>=9)&(et.hour<=16)
        y=x[m]; print(s,d,'saatlik kapanislar ET:',[(t.strftime('%H:%M'),round(v,1)) for t,v in zip(et[m],y.c)])
# (b) GC=F gunluk kapanis vs 5dk barlar
g=pd.read_parquet(P+'daily/GC=F.parquet'); g.index=pd.to_datetime(g.ldate); g=g[~g.index.duplicated(keep='last')]
m5=pd.read_parquet(P+'m5/GC=F.parquet'); m5=m5[m5.index.second==0]; et=m5.index.tz_convert('America/New_York')
rows=[]
for d in sorted(set(et.date)):
    dd=pd.Timestamp(d)
    if dd not in g.index or dd>=pd.Timestamp('2026-11-30'): continue
    sel=lambda h,mi: m5.c[(et.date==d)&(et.hour==h)&(et.minute==mi)]
    a=sel(13,25); b=sel(16,55); c=sel(13,30)
    if len(a) and len(b): rows.append((d,g.c[dd],a.iloc[0],c.iloc[0] if len(c) else np.nan,b.iloc[0]))
R=pd.DataFrame(rows,columns=['tarih','gunluk_c','m5_1325_1330','m5_1330_1335','m5_1655_1700'])
R['fark_1330_bps']=(R.gunluk_c/R.m5_1325_1330-1)*1e4; R['fark_1700_bps']=(R.gunluk_c/R.m5_1655_1700-1)*1e4
print('(b) GC=F gunluk c vs 5dk:'); print(R.tail(8).round(2).to_string())
print('ort |fark| 13:30',R.fark_1330_bps.abs().median().round(2),'| 17:00',R.fark_1700_bps.abs().median().round(2),'n',len(R))
# saatlik ile tek kontrol: gunluk c, 13:00-14:00 ET barinin acilisi/kapanisi arasinda mi
h=pd.read_parquet(P+'h1/GC=F.parquet'); h=h[h.index.second==0]; eh=h.index.tz_convert('America/New_York')
d=pd.Timestamp('2026-11-24'); m=(eh.date==d.date())
print('(b) saatlik 2026-11-24 ET:',[(t.strftime('%H:%M'),round(o,1),round(c,1)) for t,o,c in zip(eh[m],h.o[m],h.c[m]) if 12<=t.hour<=17],'gunluk c',g.c.get(d))
