import json,glob,os,sys,datetime as dt
import numpy as np, pandas as pd
D='/tmp/claude-0/-home-user-Xxxx/015b26f2-e4a7-5635-a825-1df5097816c1/scratchpad/viop/data/'
O='/tmp/claude-0/-home-user-Xxxx/015b26f2-e4a7-5635-a825-1df5097816c1/scratchpad/viop/'
def load(t):
    try: j=json.load(open(D+t+'.json'))['chart']['result'][0]
    except Exception: return None
    ts=j['timestamp']; q=j['indicators']
    c=q['adjclose'][0]['adjclose'] if 'adjclose' in q else q['quote'][0]['close']
    idx=[dt.datetime.fromtimestamp(x,dt.timezone(dt.timedelta(hours=3))).date() for x in ts]
    s=pd.Series(c,index=pd.to_datetime(idx),dtype=float)
    return s[~s.index.duplicated(keep='last')].dropna()
px={}
for f in sorted(glob.glob(D+'*.json')):
    t=os.path.basename(f)[:-5]; s=load(t)
    if s is not None and len(s)>50: px[t]=s
    else: print('YOK/eksik:',t)
P=pd.DataFrame(px); idxs={'XU030':P['XU030'],'XU100':P['XU100']}
P=P.sort_index(); P=P[P.index<'2026-11-30']
# son gun: endeks verisi olan son gun
R=P.pct_change(fill_method=None)
flag=[(t,d.date(),round(R[t][d]*100,1)) for t in R if t not in('XU030','XU100') for d in R.index[R[t].abs()>0.25]]
print('uc sicrama >%25:',flag)
def metrics(R,bm,n,drop_best=False):
    r=R.iloc[-n:]; b=r[bm]
    if drop_best:
        up=b[b>0]; r=r.drop(up.idxmax()); b=r[bm]
    U=b>0; Dn=b<0
    rows=[]
    for t in R.columns:
        if t in('XU030','XU100'): continue
        x=r[t]; m=x.notna()&b.notna()
        xu=x[U&m]; bu=b[U&m]; xd=x[Dn&m]; bd=b[Dn&m]
        if len(xu)<3: continue
        sl=np.polyfit(bu,xu,1)[0]; r2=np.corrcoef(bu,xu)[0,1]**2
        full=np.polyfit(b[m],x[m],1)[0]
        rows.append(dict(hisse=t,upcap=xu.mean()/bu.mean(),upbeta=sl,r2=r2,hit=(xu>bu).mean(),up_ort=xu.mean()*100,
          downcap=xd.mean()/bd.mean() if len(xd) else np.nan,down_ort=xd.mean()*100,beta=full,toplam=((1+x[m]).prod()-1)*100,n_up=len(xu),n_dn=len(xd)))
    d=pd.DataFrame(rows).sort_values('upcap',ascending=False).reset_index(drop=True); d['sira']=d.index+1
    return d,r,b
for bm in('XU030','XU100'):
    d1,r,b=metrics(R,bm,20); d3,r3,b3=metrics(R,bm,60)
    d1['sira3ay']=d1.hisse.map(d3.set_index('hisse')['sira'])
    sfx='' if bm=='XU030' else '_xu100'
    d1.round(3).to_csv(O+'sonuc%s.csv'%sfx,index=False); d3.round(3).to_csv(O+'sonuc_3ay%s.csv'%sfx,index=False)
    if bm=='XU030':
        print(bm,'donem',r.index[0].date(),r.index[-1].date(),'gun',len(r),'yukselis',int((b>0).sum()),'dusus',int((b<0).sum()),'endeks getiri %.2f'%(((1+b).prod()-1)*100))
        print('3ay',r3.index[0].date(),r3.index[-1].date(),'yuk',int((b3>0).sum()),'dus',int((b3<0).sum()),'getiri %.2f'%(((1+b3).prod()-1)*100))
        print('XU100 1ay getiri %.2f'%(((1+r['XU100']).prod()-1)*100))
        print('baz fiyat tarihi',P.index[-21].date(),P['XU030'].iloc[-21],'son',P['XU030'].iloc[-1])
        print('XU030 gunluk 20g:',(b*100).round(2).to_dict().__len__(),'; en iyi yukselis gunu',b.idxmax().date(),round(b.max()*100,2))
        # eksik veri
        print('eksik (son 60g NaN):',[t for t in R.columns if R[t].iloc[-60:].isna().sum()>3])
        dd,_,_=metrics(R,bm,20,drop_best=True)
        print('ilk10 normal:',list(d1.hisse[:10])); print('ilk10 en iyi gun cikarilinca:',list(dd.hisse[:10]))
        print('ilk10 3ay sirasi:',[(h,int(d3.set_index('hisse').sira[h])) for h in d1.hisse[:10]])
        print('son5:',list(d1.hisse[-5:]))
        pd.set_option('display.width',250)
        print(d1.head(15)[['hisse','upcap','upbeta','r2','hit','up_ort','downcap','toplam','sira3ay']].round(2).to_string())
        print(d1.tail(5)[['hisse','upcap','upbeta','r2','hit','up_ort','downcap','toplam','sira3ay']].round(2).to_string())
    else:
        print('XU100 ilk10:',list(d1.hisse[:10]),'son5',list(d1.hisse[-5:]))
