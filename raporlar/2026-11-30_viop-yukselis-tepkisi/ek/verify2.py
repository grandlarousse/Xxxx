import json,sys,os,datetime as dt
D=sys.argv[1]
def load(s):
    j=json.load(open(os.path.join(D,s+'.json')))['chart']['result'][0]
    q=j['indicators'];c=(q.get('adjclose') or [{}])[0].get('adjclose') or q['quote'][0]['close']
    return {dt.datetime.fromtimestamp(t+10800,dt.UTC).date():v for t,v in zip(j['timestamp'],c) if v is not None}
ix=load('XU030');days=sorted(d for d in ix if dt.date(2026,10,30)<=d<=dt.date(2026,11,27))
R=lambda p:{days[i]:p[days[i]]/p[days[i-1]]-1 for i in range(1,len(days))}
ir=R(ix);up=[d for d in ir if ir[d]>0];dn=[d for d in ir if ir[d]<=0]
m=lambda r,ds:sum(r[d] for d in ds)/len(ds)
best=max(up,key=lambda d:ir[d]);up2=[d for d in up if d!=best]
conf="AKBNK ARCLK ASELS BIMAS DOHOL ENJSA EKGYO ENKAI EREGL FROTO GARAN GUBRF HALKB ISCTR KCHOL TRALT KRDMD MGROS OYAKC PETKM PGSUS SAHOL SASA SISE SOKM TAVHL TCELL THYAO TOASO TKFEN TSKB TTKOM TUPRS VAKBN VESTL YKBNK KARSN ODAS SKBNK ASTOR AKSEN ALARK KONTR DOAS CIMSA AEFES ECILC HEKTS ISGYO".split()
rows=[]
for s in conf:
    try:p=load(s);r=R(p)
    except Exception as e:print('YOK',s);continue
    xs=[ir[d] for d in up];ys=[r[d] for d in up];mx=sum(xs)/len(xs);my=sum(ys)/len(ys)
    sxy=sum((a-mx)*(b-my) for a,b in zip(xs,ys));sxx=sum((a-mx)**2 for a in xs);syy=sum((b-my)**2 for b in ys)
    rows.append((m(r,up)/m(ir,up),s,sxy/sxx,sxy*sxy/sxx/syy,sum(r[d]>ir[d] for d in up)/len(up),m(r,dn)/m(ir,dn),100*(p[days[-1]]/p[days[0]]-1),m(r,up2)/m(ir,up2)))
rows.sort(reverse=True)
print('n',len(rows),'best day',best)
r2=sorted(rows,key=lambda x:-x[7]);rk={x[1]:i+1 for i,x in enumerate(r2)}
for i,x in enumerate(rows,1):print(i,x[1],*[round(v,2) for v in x[2:]][:0],f"cap={x[0]:.2f} ub={x[2]:.2f} R2={x[3]:.2f} hit={x[4]:.1f} dcap={x[5]:.2f} ret={x[6]:.1f} cap_exbest={x[7]:.2f}(#{rk[x[1]]})")
