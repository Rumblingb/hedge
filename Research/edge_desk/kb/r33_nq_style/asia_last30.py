import pandas as pd, numpy as np, sys
sys.path.insert(0,'/Users/brain/data/research/edge_desk_kb/r33_nq_style')
from load import load
COST=2*(0.25+0.305)
d=load()
t=d.index; mins=t.hour*60+t.minute
# session id: bars from 18:00 ET belong to next calendar day's session
sid=(t+pd.Timedelta(hours=6)).date
d=d.assign(sid=sid,m=mins)
d=d[(d.m>=18*60)|(d.m<4*60+30)]  # 18:00 to 04:30 ET
jump=(d.open-d.close.shift()).abs()
bad=set(d.sid[(jump>40)&(d.m!=18*60)])
rows=[]
for s,g in d.groupby('sid'):
    if s in bad: continue
    g=g.sort_values('m',key=lambda x:(x-18*60)%1440)
    k=(g.m-18*60)%1440  # minutes since 18:00
    if k.iloc[0]>5 or k.max()<600: continue
    O=g.open.iloc[0]
    pre=g[k<510]; l30=g[(k>=510)&(k<540)]; lon=g[(k>=540)&(k<600)]
    if len(pre)<400 or len(l30)<25 or len(lon)<50: continue
    P=l30.open.iloc[0]; C=l30.close.iloc[-1]; L=lon.close.iloc[-1]
    rows.append(dict(sid=s,O=O,P=P,C=C,L=L,H=pre.high.max(),Lo=pre.low.min(),
      h30=l30.high.max(),l30=l30.low.min(),hL=lon.high.max(),lL=lon.low.min()))
r=pd.DataFrame(rows); r['sid']=pd.to_datetime(r.sid)
r['a']=r.P-r.O; r['m']=r.C-r.P; r['n']=r.L-r.C; r['rng']=r.H-r.Lo
r['avg']=r.rng.rolling(14).mean().shift(); r=r.dropna()
r['ka']=r.a.abs()/r.avg
print('sessions',len(r),r.sid.min().date(),r.sid.max().date())
print('last30 abs move median %.1f mean %.1f ; whole Asia range median %.1f'%(r.m.abs().median(),r.m.abs().mean(),r.rng.median()))
def pct(x): return '%d%%'%round(100*x.mean())
nz=r[r.a!=0]
print('last30 continues Asia move:',pct(np.sign(nz.m)==np.sign(nz.a)))
for lo,hi in [(0,.25),(.25,.5),(.5,1),(1,9)]:
    s=nz[(nz.ka>=lo)&(nz.ka<hi)]
    print(' ka %.2f-%.2f n %d continue %s  touch open in last30 %s'%(lo,hi,len(s),pct(np.sign(s.m)==np.sign(s.a)),pct((s.l30<=s.O)&(s.h30>=s.O))))
print('last30 breaks Asia high %s, low %s'%(pct(r.h30>r.H),pct(r.l30<r.Lo)))
bh=r[r.h30>r.H]; bl=r[r.l30<r.Lo]
print(' after high break, London hour closes above old high %s; after low break closes below old low %s'%(pct(bh.L>bh.H),pct(bl.L<bl.Lo)))
nm=r[r.m!=0]
print('last30 direction continues into London first hour:',pct(np.sign(nm.n)==np.sign(nm.m)))
def stat(p,name):
    p=p.copy(); wk=r.loc[p.index,'sid'].dt.to_period('W')
    w=p.groupby(wk).sum(); t=w.mean()/w.std()*np.sqrt(len(w))*(p.groupby(wk).size().mean()**0)
    sd=r.loc[p.index,'sid']
    des=p[sd<'2022-01-01'].mean(); hol=p[sd>='2022-01-01'].mean(); l2=p[sd>=sd.max()-pd.Timedelta(days=730)].mean()
    print('%-28s n %4d mean %+6.2f pts  t %+5.2f  win %s  design %+.2f hold %+.2f last2y %+.2f'%(name,len(p),p.mean(),w.mean()/w.std()*np.sqrt(len(w)),pct(p>0),des,hol,l2))
sg=np.sign(r.a)
stat(-sg*r.m-COST,'T1 fade Asia move 02:30-03:00')
stat(sg*r.m-COST,'T2 follow Asia move to 03:00')
stat(sg*(r.L-r.P)-COST,'T3 follow Asia move to 04:00')
big=r.ka>=0.5
stat((-sg*r.m-COST)[big],'T1 fade, only if move>=0.5x')
stat((sg*(r.L-r.P)-COST)[big],'T3 follow to 04:00, move>=0.5x')
sm=np.sign(r.m)
stat((sm*r.n-COST)[r.m!=0],'T4 last30 dir into London hr')
last=r.iloc[-1]
print('LATEST session',last.sid.date(),'Asia open %.2f at 02:30 %.2f close 03:00 %.2f London 04:00 %.2f Asia hi %.2f lo %.2f last30 hi %.2f lo %.2f avg range %.1f'%(last.O,last.P,last.C,last.L,last.H,last.Lo,last.h30,last.l30,last.avg))
