import json, os, sys, io, contextlib
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import trail5 as T
OUT=T.OUT
wall=T.wall; d1=T.d1
NY='America/New_York'
print('data end',wall[-1],file=sys.stderr)
# sessions: weekday RTH dates with data, window [D-1 18:00, D 17:00)
cand=[D for D in T.DATES if D.dayofweek<5]
sess=[]
for D in reversed(cand):
    a=T.ss(T.T1,D-pd.Timedelta(days=1)+18*T.H); b=T.ss(T.T1,D+17*T.H)
    if b-a>=100: sess.append((D,a,b))
    if len(sess)==30: break
sess=sess[::-1]
names=[s[0].strftime('%Y-%m-%d') for s in sess]; first_a=sess[0][1]; last_b=sess[-1][2]
tz=lambda idx: [int(x.timestamp()) for x in pd.DatetimeIndex(idx).tz_localize(NY,ambiguous=True,nonexistent='shift_forward')]
def ux(g):  # unix seconds of 1m bar start index g
    return int(d1.index[g].timestamp())
def ux_end(g): return ux(g)+60
# bars
bars=[]
t5s=tz(T.r5.index); 
ia=int(np.searchsorted(T.T5,T.T1[first_a])); ib=int(np.searchsorted(T.T5,T.T1[min(last_b,len(T.T1)-1)]))
for k in range(ia,ib+1):
    if k>=len(T.T5): break
    bars.append([int(t5s[k]),round(T.o5[k],2),round(T.h5[k],2),round(T.l5[k],2),round(T.c5[k],2)])
# rebuild day list without roll skipping so recent sessions are kept
T.days.clear(); T.AM.clear(); T.DAYC.clear()
for D in T.DATES:
    if D.dayofweek>=5: continue
    g0=T.ss(T.T1,D+9*T.H+30*T.M); g1=T.ss(T.T1,D+16*T.H)
    if g1-g0<300: continue
    T.days.append((D,g0,g1))
T.AM.extend([T.absmove(g0,g1) for D,g0,g1 in T.days])
dix={D:j for j,(D,g0,g1) in enumerate(T.days)}
CHK=T.CHK; FLAT=T.FLAT
def rnd(x): return round(float(x),2)
n2=[]; bands={}; vwap={}
def noise_trades(j):
    sg,U0,L0,o,ix,vw,g0,g1,dk=T.dayc(j)
    S=None; recs=[]; last=None; nre=0
    def mk(p,fg,s_,reent):
        e=p*T.o1[fg]; R=0.5*s_*o
        return dict(s=p,kind='BASE',e=e,R=R,st_o=e-R,st_o_close=True,tgt=None,trail=T.NEG,last=None,armed=False,jmin=0,best=e,sc=fg,re=reent,fg=fg)
    def rec(S,px,why,extra,gi,reason):
        p=S['s']; recs.append(dict(d=p,et=ux(S['fg']),ep=rnd(p*S['e']),xt=ux(gi),xp=rnd(p*px),r=reason,pts=rnd(T.pnl_of(S['e'],px,extra)),sl=rnd(p*S['st_o']),re=int(S['re'])))
    band=[]; vl=[]
    for c in CHK+(FLAT,):
        ip=ix.get(c-1); io=ix.get(c)
        if ip is None or io is None: continue
        if S is not None:
            r=T.manage(S,S['sc'],ip)
            if r is None: S['sc']=max(S['sc'],ip+1)
            else: rec(S,r[1],r[2],r[4],r[5],'stop'); last=(S['s'],); S=None
        px=T.c1[ip]; s_=sg[c-1-570]; U=U0*(1+s_); L_=L0*(1-s_); fill=T.o1[io]
        if c!=FLAT:
            band.append([ux(io),rnd(U),rnd(L_)]); vl.append([ux(io),rnd(vw[ip-g0])])
        if c==FLAT:
            if S is not None: rec(S,S['s']*fill,'time',0.0,io,'flat'); S=None
            break
        if S is not None:
            p=S['s']; v=vw[ip-g0]
            if (p>0 and px<=max(U,v)) or (p<0 and px>=min(L_,v)):
                reason='band' if ((p>0 and px<=U) or (p<0 and px>=L_)) else 'vwap'
                rec(S,p*fill,'thesis',0.0,io,reason); S=None; last=None
        if S is None and (px>U or px<L_):
            p=1 if px>U else -1
            re_=last is not None and last[0]==p
            S=mk(p,io,s_,re_); last=None
    return recs,band,vl
for D,a,b in sess:
    nm=D.strftime('%Y-%m-%d'); j=dix.get(D)
    if j is None or j<14: continue
    r,bd,vl=noise_trades(j); n2+=r
    if bd: bands[nm]=bd; vwap[nm]=vl
# list strategies
T.CALSET.update(D.toordinal() for D,_,_ in sess)
ords={D.toordinal():D for D,_,_ in sess}
def exp_list(tl,cap0=True):
    out=[]
    for Tr in tl:
        if Tr['date'] not in ords: continue
        s=Tr['s']; Oe,He,Le,Ce=T.E[s]; st0=s*Tr['st']; tg=None if Tr['tg'] is None else s*Tr['tg']; end=Tr['end']; g=Tr['g']
        e=Ce[g]; S=dict(s=s,kind='BASE',e=e,R=e-st0,st_o=st0,st_o_close=False,tgt=tg,trail=T.NEG,last=None,armed=False,jmin=0,best=e)
        r=T.manage(S,g+1,end)
        if r is None: px=Ce[end]; reason='flat'; extra=0.0; xt=ux_end(end)
        else: px=r[1]; reason={'stop':'stop','target':'target'}[r[2]]; extra=r[4]; xt=ux(r[0]) 
        out.append(dict(d=s,et=ux_end(g),ep=rnd(s*e),xt=xt,xp=rnd(s*px),r=reason,pts=rnd(T.pnl_of(e,px,extra)),sl=rnd(s*st0),re=0,date=ords[Tr['date']].strftime('%Y-%m-%d')))
    return out
b3=exp_list(T.LL['B3_OR5']); c3=exp_list(T.LL['C3'])
# A2: Asia fade, entries dated by RTH date (D+1 of Asia start)
a2t=T.lst_from_gens(T.gen_A2(0.75),0)
a2=exp_list(a2t)
asia={}
for s in T.ASIA:
    if s['date'] in ords: asia[ords[s['date']].strftime('%Y-%m-%d')]=rnd(s['op'])
def sm(L): return dict(n=len(L),pts=round(sum(x['pts'] for x in L),2),wins=sum(1 for x in L if x['pts']>0))
res=dict(sess=names,bars=bars,n2=n2,bands=bands,vwap=vwap,b3=b3,c3=c3,a2=a2,asia_open=asia,sum=dict(n2=sm(n2),b3=sm(b3),c3=sm(c3),a2=sm(a2)),
  notes=dict(tz='unix seconds UTC',n2='BASE_pub: 0.5 band width stop, re entry at checks; band/vwap=thesis exit; times of exits are bar open times; list trades exit time for stop/target is the bar start',cost='net pts after 0.25 slip, 0.305 comm per side, +0.25 on stop exits',a2date='A2 keyed to the RTH date after the Asia start',roll='roll week sessions kept here (not dropped as in the studies)'))
p=OUT+'chart_export.json'
open(p,'w').write(json.dumps(res,separators=(',',':')))
print(os.path.getsize(p),'bytes'); print(json.dumps(res['sum'])); print(names[0],names[-1],len(n2),len(bars))
