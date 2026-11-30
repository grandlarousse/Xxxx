# V5 bagimsiz yeniden uretim: altin kolu gunluk (madde 1-3). Proje kutuphanesi kullanilmaz.
# Iki surum: (A) ham - tum islem gunleri; (B) 'haric' - yarim gunler ve tatil donusleri sinyal/giris gunu olamaz
import numpy as np, pandas as pd
D='/tmp/claude-0/-home-user-Xxxx/d17c5d0f-de2a-52c3-834e-9789eafc51b0/scratchpad/data/altin/daily/'
def ld(s):
    x=pd.read_parquet(D+s+'.parquet'); x.index=pd.to_datetime(x['ldate']); return x[~x.index.duplicated(keep='last')]
g=ld('GLD'); s=ld('^GSPC'); END='2026-11-27'
df=pd.DataFrame({'gc':g['adj'],'go':g['o'],'gcl':g['c'],'sc':s['c']})[:END].dropna()
df['rg']=np.log(df.gc).diff(); df['rs']=np.log(df.sc).diff()
# tatil donusu: onceki islem gunuyle arasinda hafta ici bir gun bos
idx=df.index; prev=pd.Series(idx,index=idx).shift(1)
bd=np.array([np.busday_count(p.date(),c.date()) if pd.notna(p) else 1 for p,c in zip(prev,idx)])
tatil=pd.Series(bd>1,index=idx)
# yarim gun (yaklasik NYSE kurali): Sukran sonrasi Cuma, 24 Aralik, 3 Temmuz (4 Temmuz hafta ici ise)
def yarim(t):
    if t.month==11 and t.weekday()==4 and 23<=t.day<=29: return True
    if t.month==12 and t.day==24: return True
    if t.month==7 and t.day==3 and pd.Timestamp(t.year,7,4).weekday()<5: return True
    return False
yg=pd.Series([yarim(t) for t in idx],index=idx)
df['harc']=tatil|yg
d0=df.loc['2005-01-01':].dropna(subset=['rg','rs'])
print('N',len(d0),'tatil donusu',int(tatil.loc['2005':].sum()),'yarim',int(yg.loc['2005':].sum()))
def hac_t(x,L=1):
    x=np.asarray(x,float); x=x[~np.isnan(x)]; n=len(x); u=x-x.mean()
    v=u@u/n
    for l in range(1,L+1): v+=2*(1-l/(L+1))*(u[l:]@u[:-l])/n
    return x.mean()/np.sqrt(v/n)
for lab,d in [('A ham',d0),('B haric',d0[~d0.harc])]:
    print(f'== {lab}')
    c=lambda x: round(x.rg.corr(x.rs),3)
    print(' 1) corr tum',c(d),' 2022-26',c(d.loc['2022':]),' 2026',c(d.loc['2026']),' 2008',c(d.loc['2008']),' 2020',c(d.loc['2020']))
    f15=np.log(d0.gc.shift(-15)/d0.gc)  # t kapanis -> t+15 islem gunu kapanis
    f1=d0.rg.shift(-1)
    for q in (0.05,0.01):
        thr=d.rs.quantile(q); t=d.index[d.rs<=thr]
        pos=[d0.index.get_loc(i) for i in t]; ep=[];last=-99
        for p in pos:
            if p-last>3: ep.append(p)
            last=p
        E=d0.index[ep]
        same=d0.rg.loc[E]*1e4; fw=f15.loc[E]*1e4
        se=same.std()/np.sqrt(len(same))
        print(f' 2) q={q} esik={thr*1e4:.1f}bps ep={len(E)} ayni_gun={same.mean():.1f} (se {se:.1f}, pay>0 {(same>0).mean():.2f}) | gun-bazli(tum kuyruk gunleri, n={len(t)}) ayni_gun={d0.rg.loc[t].mean()*1e4:.1f} | +1g={f1.loc[E].mean()*1e4:.1f} +15g={fw.mean():.1f} kosulsuz15={f15.loc[d.index].mean()*1e4:.1f}')
        for a,b in [('2008-01-01','2009-06-30'),('2020-02-01','2020-06-30')]:
            Ei=E[(E>=a)&(E<=b)]
            print(f'      alt donem {a}..{b}: ep={len(Ei)} ayni_gun={d0.rg.loc[Ei].mean()*1e4:.1f} +15g={f15.loc[Ei].mean()*1e4:.1f} | tum kuyruk gunleri n={((t>=a)&(t<=b)).sum()} ayni_gun={d0.rg.loc[t[(t>=a)&(t<=b)]].mean()*1e4:.1f}')
    # 3) D1
    v=d0.rs.pow(2).ewm(alpha=0.06,adjust=False).mean()
    z=d0.rs/np.sqrt(v.shift(1))
    sg=pd.Series(np.where(z>0.5,1,np.where(z<-0.5,-1,0)),index=d0.index)
    if lab.startswith('B'): sg[d0.harc]=0
    pos_=sg.shift(1).fillna(0)
    if lab.startswith('B'): pos_[d0.harc]=0   # giris gunu da haric
    oc=np.log(d0.gcl/d0.go)
    net=(pos_*oc-(pos_!=0)*2e-4)*1e4
    net=net.iloc[30:]
    for a,b in [('2005','2016'),('2017','2026')]:
        x=net.loc[a:b]; p=pos_.loc[a:b].iloc[0:]; tr=x[pos_.reindex(x.index)!=0]
        print(f' 3) D1 {a}-{b}: islem={len(tr)} ort/islem={tr.mean():.2f}bps t(islem)={tr.mean()/tr.std()*np.sqrt(len(tr)):.2f} | gunluk net ort={x.mean():.3f} HAC t={hac_t(x):.2f} | brut/islem={tr.mean()+2:.2f}')
