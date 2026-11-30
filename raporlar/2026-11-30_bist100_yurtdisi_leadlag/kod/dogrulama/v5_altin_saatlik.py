# V5 bagimsiz: ES=F - GC=F esanli saatlik ve 5 dk korelasyon; roll gunlerini baz sicramasiyla disla
import numpy as np, pandas as pd
P='/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin/'
def rd(f):
    x=pd.read_parquet(P+f+'.parquet'); m=(x.index.second==0)&((x.index.minute==0) if f.startswith('h1') else (x.index.minute%5==0)); x=x[m]
    return x[~x.index.duplicated(keep='last')]
es=rd('h1/ES=F'); gc=rd('h1/GC=F')
dly=lambda f: (lambda x: x.set_index(pd.to_datetime(x.ldate)).c)(pd.read_parquet(P+'daily/'+f+'.parquet'))
spx=dly('^GSPC'); gld=dly('GLD')
def snap1600(x):  # 15:00-16:00 ET barinin kapanisi
    et=x.index.tz_convert('America/New_York'); m=(et.hour==15)&(et.minute==0)
    s=x.c[m]; s.index=pd.to_datetime(et[m].date); return s
def roll_flags(fut,cash,lab):
    b=np.log(snap1600(fut)/cash).dropna(); db=b.diff().dropna()
    mad=(db-db.median()).abs().median()*1.4826; thr=max(6*mad,0.002)
    fl=db[db.abs()>thr]
    print(f'{lab}: baz gun={len(db)} robust sd={mad*1e4:.1f}bps esik={thr*1e4:.1f}bps isaretli gun:',[(str(i.date()),round(v*1e4)) for i,v in fl.items()])
    return set(fl.index)
fE=roll_flags(es,spx,'ES vs ^GSPC'); fG=roll_flags(gc,gld,'GC vs GLD')
bad=set()
for d in fE|fG:
    for k in (-1,0,1): bad.add(d+pd.Timedelta(days=k))
def rets(x,step):
    r=np.log(x.c).diff(); dt=x.index.to_series().diff()
    return r[dt==step]
step=pd.Timedelta(hours=1)
R=pd.concat([rets(es,step),rets(gc,step)],axis=1,keys=['es','gc'],sort=True).dropna()
etd=pd.to_datetime(R.index.tz_convert('America/New_York').date)
Rx=R[~etd.isin(list(bad))]
for lab,X in [('roll dahil',R),('roll haric',Rx)]:
    for a,b,n in [('2024-07-01','2025-09-01','IS 2024-07..2025-08'),('2025-09-01','2026-12-01','OOS 2025-09..2026-11')]:
        y=X[(X.index>=a)&(X.index<b)]
        w=y.clip(y.quantile(.005),y.quantile(.995),axis=1)
        print(f'{lab} {n}: n={len(y)} pearson={y.es.corr(y.gc):.3f} spearman={y.es.corr(y.gc,method="spearman"):.3f} winsor%0.5={w.es.corr(w.gc):.3f}')
# ceyreklik
q=Rx.groupby(Rx.index.tz_convert(None).to_period('Q')).apply(lambda y: round(y.es.corr(y.gc),2)); print('ceyreklik (roll haric):',q.to_dict())
# 5 dk
e5=rd('m5/ES=F'); g5=rd('m5/GC=F')
R5=pd.concat([rets(e5,pd.Timedelta(minutes=5)),rets(g5,pd.Timedelta(minutes=5))],axis=1,keys=['es','gc'],sort=True)
R5=R5.reindex(pd.date_range(R5.index.min(),R5.index.max(),freq='5min'))
et5=pd.to_datetime(R5.index.tz_convert('America/New_York').date); R5x=R5[~et5.isin(list(bad))]
for lab,X in [('roll dahil',R5),('roll haric',R5x)]:
    out={k: round(X.es.corr(X.gc.shift(-k)),3) for k in (-2,-1,0,1,2)}
    print(f'm5 {lab} ({X.index.min().date()}..{X.index.max().date()}), n0={X.dropna().shape[0]} corr(ES_t, GC_t+k):',out)
