import json, math, numpy as np, pandas as pd
from load import load
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
SPEC=json.load(open(OUT+'spec.json'))
CS=SPEC['costs']; SLIP=CS['slip']; COMM=CS['comm']; STOPX=CS['stop_extra']
MINR=SPEC['min_risk_points']
H=pd.Timedelta(hours=1); M=pd.Timedelta(minutes=1)

d1=load()
wall=d1.index.tz_localize(None)
f1=d1.copy(); f1.index=wall
T1=wall.values.astype('datetime64[ns]').astype('int64')
o1,h1,l1,c1=[f1[x].values.tolist() for x in ('open','high','low','close')]
r5=f1.resample('5min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last'}).dropna()
T5=r5.index.values.astype('datetime64[ns]').astype('int64')
o5,h5,l5,c5=[r5[x].values.tolist() for x in ('open','high','low','close')]
def neg(P): return ([-x for x in P[0]],[-x for x in P[2]],[-x for x in P[1]],[-x for x in P[3]])
P5=(o5,h5,l5,c5); P5n=neg(P5); P1=(o1,h1,l1,c1)
CHK1=((wall.minute.values%5)==4).tolist()

# roll flags
_j=(f1['open']-f1['close'].shift()); _g=f1.index.to_series().diff().dt.total_seconds()/60; _hr=f1.index.hour
_bad=((_g<=5)&(_hr>=18)&(_hr<21)&(_j.abs()>12)&(_j.abs()/f1['close']>0.0004))
BAD=set(f1.index[_bad.values].normalize())

def ts(t): return pd.Timestamp(t).value
def ss(T,t): return int(np.searchsorted(T,ts(t)))
DATES=sorted(set(wall.normalize()))

ASIA=[]; DAYB=[]; DAYC=[]
hist=[]
for D in DATES:
    if D in BAD: continue
    if D.dayofweek in (6,0,1,2,3):
        t0=D+18*H; t1=t0+9*H
        a=ss(T5,t0); b=ss(T5,t1)
        if b-a>=97 and T5[a]-ts(t0)<=10*60*10**9 and T5[b-1]>=ts(t1-15*M):
            op=o5[a]
            exc=max(max(h5[a:b])-op, op-min(l5[a:b]))
            if len(hist)>=14:
                E=sum(hist[-14:])/14
                ASIA.append(dict(a=a,b=b,op=op,E=E,date=(D+pd.Timedelta(days=1)).toordinal(),D=D,exc=exc))
            hist.append(exc)
    if D.dayofweek<5:
        t0=D+9*H+30*M
        a=ss(T5,t0)
        if a<len(T5) and T5[a]==ts(t0):
            b=ss(T5,D+10*H+30*M)
            if b-a>=11: DAYB.append(dict(a=a,b=b,date=D.toordinal(),D=D))
        t0=D+15*H; a=ss(T5,t0); b=ss(T5,D+16*H)
        if b-a>=11 and T5[a]==ts(t0): DAYC.append(dict(a=a,b=b,date=D.toordinal(),D=D))

def wk(date): return (date-1)//7

def sim(P,i,d,stop,target,end,inv,mode,N,cm,chk=None):
    o,h,l,c=P
    e=c[i]; risk=abs(e-stop)
    pe=e+d*SLIP*cm
    half=e+d*0.5*risk; one=e+d*risk
    reached=False; t1=-1; typ='e'; gx=c[end]; k=end
    for kk in range(i+1,end+1):
        ok=o[kk]; hk=h[kk]; lk=l[kk]; ck=c[kk]
        if d>0:
            if lk<=stop: gx=min(stop,ok); typ='s'; k=kk; break
            if t1<0 and hk>=one: t1=kk
            if hk>=half: reached=True
            if target is not None and hk>=target: gx=max(target,ok); typ='g'; k=kk; break
        else:
            if hk>=stop: gx=max(stop,ok); typ='s'; k=kk; break
            if t1<0 and lk<=one: t1=kk
            if lk<=half: reached=True
            if target is not None and lk<=target: gx=min(target,ok); typ='g'; k=kk; break
        if chk is None or chk[kk]:
            if mode==1 and inv is not None and d*(ck-inv)<0: gx=ck; typ='i'; k=kk; break
            if mode==2 and kk==i+N and not reached: gx=ck; typ='t'; k=kk; break
    sx=SLIP*cm+(STOPX*cm if typ=='s' else 0)
    xn=gx-d*sx
    pnl=d*(xn-pe)-2*COMM*cm
    return (pnl,risk,typ,k,t1,xn,pe,e)

def run(trades,mode=0,N=0,cm=1.0,lat=0,minr=1.0):
    res=[]
    for tr in trades:
        P,chk,i,d,stop,target,inv,end,date=tr
        i2=i+lat
        if i2>=end: continue
        e=P[3][i2]
        if d>0 and not (stop<e and (target is None or target>e)): continue
        if d<0 and not (stop>e and (target is None or target<e)): continue
        if abs(e-stop)<0.5: continue
        r=sim(P,i2,d,stop,target,end,inv,mode,N,cm,chk)
        res.append((r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],d,date,i,i2))
    return res

def clt(vals,dates):
    v=np.asarray(vals,float); n=len(v)
    if n<3: return float('nan')
    w=np.array([wk(x) for x in dates])
    m=v.mean()
    s=pd.Series(v-m).groupby(w).sum()
    se=math.sqrt((s**2).sum())/n
    return m/se if se>0 else float('nan')

def pval(t):
    if t!=t: return 1.0
    return math.erfc(abs(t)/math.sqrt(2))

D_END=pd.Timestamp('2021-12-31').toordinal(); L2=pd.Timestamp('2024-12-10').toordinal()
def summ(res):
    n=len(res)
    if n==0: return dict(n=0)
    p=np.array([r[0] for r in res]); R=np.array([r[1] for r in res]); dt=[r[9] for r in res]
    w=p[p>0]; lo=p[p<=0]
    out=dict(n=n,win=len(w)/n,avgwin=w.mean() if len(w) else 0,avgloss=lo.mean() if len(lo) else 0,
      pf=(w.sum()/-lo.sum()) if len(lo) and lo.sum()<0 else float('inf'),mean=p.mean(),meanR=(p/R).mean(),t=clt(p,dt))
    dts=np.array(dt)
    for nm,mk in (('design',dts<=D_END),('hold',dts>D_END),('l2y',dts>=L2)):
        out['n_'+nm]=int(mk.sum()); out['mean_'+nm]=p[mk].mean() if mk.any() else float('nan')
        out['t_'+nm]=clt(p[mk],dts[mk]) if mk.sum()>3 else float('nan')
    return out
