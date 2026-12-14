import json, re, time, math, sys
import numpy as np, pandas as pd
from gens import *
import load as LD
t00=time.time()
MIN=60*10**9
SP=json.load(open(OUT+'spec_trail5.json'))
T1a=np.asarray(T1); T5a=np.asarray(T5)
d0=pd.concat([pd.read_parquet(LD.R+f+'.parquet') for f in ['NQ.F_1m_full','NQ.F_1m_ext','NQ.F_1m_ext2']]).drop_duplicates('ts',keep='last').sort_values('ts')
vol=d0['volume'].astype(float).values; assert len(vol)==len(f1)
VOL=np.where(np.isfinite(vol)&(vol>0),vol,1.0); del d0
Oa,Ha,La,Ca=[np.asarray(x) for x in (o1,h1,l1,c1)]
MOD=np.asarray(wall.hour*60+wall.minute); MODl=MOD.tolist()
NEG=-1e18
E={1:(o1,h1,l1,c1),-1:([-x for x in o1],[-x for x in l1],[-x for x in h1],[-x for x in c1])}
L5e={1:l5,-1:[-x for x in h5]}
J5a=np.full(len(T1a),-1,dtype=np.int64); ids=np.nonzero(MOD%5==4)[0]; stt=T1a[ids]-4*MIN; pp=np.searchsorted(T5a,stt); okk=pp<len(T5a); okk[okk]&=(T5a[pp[okk]]==stt[okk]); J5a[ids[okk]]=pp[okk]; J5=J5a.tolist(); del J5a

def third_fri(y,m):
    d=pd.Timestamp(y,m,1); d=d+pd.Timedelta(days=(4-d.dayofweek)%7); return d+pd.Timedelta(days=14)
roll=set()
for y in range(2015,2027):
    for m_ in (3,6,9,12):
        f=third_fri(y,m_)
        for k in range(0,9): roll.add(f-pd.Timedelta(days=k))
days=[]
for D in DATES:
    if D.dayofweek>=5: continue
    g0=ss(T1,D+9*H+30*M); g1=ss(T1,D+16*H)
    if g1-g0<300: continue
    if D in roll or D in BAD: continue
    days.append((D,g0,g1))
def absmove(g0,g1):
    s=pd.Series(Ca[g0:g1],index=MOD[g0:g1]).reindex(np.arange(570,960)).ffill().to_numpy()
    return np.abs(s/o1[g0]-1.0)
AM=[absmove(g0,g1) for D,g0,g1 in days]
CAL=np.array([days[j][0].toordinal() for j in range(14,len(days))]); NCAL=len(CAL); CALSET=set(CAL.tolist())
CHK=tuple(range(600,931,30)); FLAT=955
DAYC={}
def dayc(j):
    if j in DAYC: return DAYC[j]
    D,g0,g1=days[j]
    sg=np.nanmean(np.vstack(AM[j-14:j]),axis=0)
    pc=c1[days[j-1][2]-1]; o=o1[g0]
    ix={MODl[g]:g for g in range(g0,g1)}
    tp=(Ha[g0:g1]+La[g0:g1]+Ca[g0:g1])/3; vw=np.cumsum(tp*VOL[g0:g1])/np.cumsum(VOL[g0:g1])
    DAYC[j]=(sg.tolist(),max(o,pc),min(o,pc),o,ix,vw.tolist(),g0,g1,D.toordinal()); return DAYC[j]

def manage(S,a,b):
    s=S['s']; Oe,He,Le,Ce=E[s]; L5=L5e[s]; kind=S['kind']
    so=S['st_o']; soc=S['st_o_close']; tgt=S['tgt']; e=S['e']; R=S['R']; jmin=S['jmin']
    trail=S['trail']; last=S['last']; armed=S['armed']; best=S['best']
    t5c=(kind=='T5C'); trailing=(kind!='BASE'); sot=so if (so is not None and not soc) else NEG
    n=len(Oe)
    for g in range(a,b+1):
        o=Oe[g]; h=He[g]; l=Le[g]; c=Ce[g]
        if h>best: best=h
        S['best']=best
        tt=NEG if t5c else trail
        lv=sot if sot>tt else tt
        if lv>NEG and l<=lv:
            return (g,(o if o<lv else lv),('stop' if sot>=tt else 'trail'),lv,STOPX,g)
        if tgt is not None and h>=tgt:
            return (g,(o if o>tgt else tgt),'target',tgt,0.0,g)
        if soc and so is not None and c<=so:
            nx=g+1 if g+1<n else g
            return (g,Oe[nx],'stop',so,STOPX,nx)
        if t5c and c<=trail:
            nx=g+1 if g+1<n else g
            return (g,Oe[nx],'trail',trail,0.0,nx)
        if trailing:
            if kind=='T5_05R' and not armed and h>=e+0.5*R: armed=True
            j=J5[g]
            if j>=jmin:
                if kind=='T5_2':
                    if j-1>=jmin: last=L5[j] if L5[j]<L5[j-1] else L5[j-1]
                else: last=L5[j]
            if last is not None and (armed or kind!='T5_05R') and last>trail: trail=last
    S['trail']=trail; S['last']=last; S['armed']=armed; S['best']=best
    return None

def pnl_of(e,px,extra): return (px-SLIP-extra)-(e+SLIP)-2*COMM

def run_list(T,kind,cap):
    s=T['s']; Oe,He,Le,Ce=E[s]; st0=s*T['st']; tg=None if T['tg'] is None else s*T['tg']; end=T['end']
    recs=[]; g=T['g']; nre=0; reent=False
    while True:
        e=Ce[g]
        S=dict(s=s,kind=kind,e=e,R=e-st0,st_o=st0,st_o_close=False,tgt=tg,trail=NEG,last=None,armed=False,jmin=int(np.searchsorted(T5a,T1a[g]+MIN)),best=e)
        r=manage(S,g+1,end)
        if r is None: px=Ce[end]; why='time'; extra=0.0; xi=end; lvl=None
        else: px=r[1]; why=r[2]; lvl=r[3]; extra=r[4]; xi=r[5]
        recs.append((pnl_of(e,px,extra),S['R'],why,reent,T['date'],s,g))
        if why in ('stop','trail') and nre<cap:
            fnd=None
            for g2 in range(xi,end):
                if J5[g2]>=0 and MODl[g2]+1<=T['cut'] and Ce[g2]>lvl:
                    c2=Ce[g2]
                    if st0<c2 and (tg is None or tg>c2) and c2-st0>=0.5: fnd=g2; break
            if fnd is not None: g=fnd; nre+=1; reent=True; continue
        break
    return recs

def noise_day(j,kind,cap,trig,orig):
    sg,U0,L0,o,ix,vw,g0,g1,dk=dayc(j)
    S=None; recs=[]; last=None; nre=0
    def mk(p,fg,s_,reent):
        e=p*o1[fg]; R=0.5*s_*o
        return dict(s=p,kind=kind,e=e,R=R,st_o=(e-R if orig else None),st_o_close=True,tgt=None,trail=NEG,last=None,armed=False,jmin=int(np.searchsorted(T5a,T1a[fg])),best=e,sc=fg,re=reent)
    def rec(S,px,why,extra,gi): recs.append((pnl_of(S['e'],px,extra),S['R'],why,S['re'],dk,S['s'],gi))
    for c in CHK+(FLAT,):
        ip=ix.get(c-1); io=ix.get(c)
        if ip is None or io is None: continue
        while True:
            if S is not None:
                r=manage(S,S['sc'],ip)
                if r is None: S['sc']=max(S['sc'],ip+1); break
                rec(S,r[1],r[2],r[4],r[5]); last=(S['s'],S['best'],r[5]); S=None
            if last is not None and trig=='fast' and nre<cap:
                p=last[0]; fnd=None
                for g in range(last[2],ip+1):
                    if J5[g]>=0 and MODl[g]+1<=930:
                        s_=sg[MODl[g]-570]; cg=c1[g]
                        if p*cg>last[1] and ((cg>U0*(1+s_)) if p>0 else (cg<L0*(1-s_))): fnd=(g,s_); break
                if fnd is not None:
                    nre+=1; S=mk(p,fnd[0]+1,fnd[1],True); last=None; continue
            break
        px=c1[ip]; s_=sg[c-1-570]; U=U0*(1+s_); L_=L0*(1-s_); fill=o1[io]
        if c==FLAT:
            if S is not None: rec(S,S['s']*fill,'time',0.0,io); S=None
            break
        if S is not None:
            p=S['s']; v=vw[ip-g0]
            if (p>0 and px<=max(U,v)) or (p<0 and px>=min(L_,v)):
                rec(S,p*fill,'thesis',0.0,io); S=None; last=None
        if S is None and (px>U or px<L_):
            p=1 if px>U else -1
            if last is not None and last[0]==p:
                if trig=='chk' and nre<cap: nre+=1; S=mk(p,io,s_,True); last=None
            else: S=mk(p,io,s_,False); last=None
    return recs

# ---------- entry lists for the list strategies
def lst_from_gens(trs,cut):
    out=[]
    for P,chk,i,d,stop,target,inv,end,date in trs:
        if date not in CALSET: continue
        base=-1 if P is P5n else 1
        s=d*base
        if P is P1: g=i; ge=end
        else:
            g=int(np.searchsorted(T1a,T5a[i]+4*MIN,side='right'))-1; ge=int(np.searchsorted(T1a,T5a[end]+4*MIN,side='right'))-1
        if ge<=g: continue
        Ce=E[s][3]; e=Ce[g]; se=d*stop; te=None if target is None else d*target
        if not (se<e and (te is None or te>e)) or abs(e-se)<0.5: continue
        out.append(dict(g=g,s=s,st=base*stop*(1 if True else 1)*(1) if False else s*se,tg=None if te is None else s*te,end=ge,date=date,cut=cut))
    return out
def orb_list():
    out=[]
    for j in range(14,len(days)):
        D,g0,g1=days[j]; mod=MOD[g0:g1]
        rm=(mod>=570)&(mod<585)
        if rm.sum()<12: continue
        hi=Ha[g0:g1][rm].max(); lo=La[g0:g1][rm].min()
        sig=np.nonzero((mod>=585)&(mod<690))[0]; fnd=None
        for k in sig:
            cc=Ca[g0+k]
            if cc>hi: fnd=(g0+k,1,lo); break
            if cc<lo: fnd=(g0+k,-1,hi); break
        if fnd is None: continue
        g,s,stp=fnd; e=Ca[g]; R=abs(e-stp)
        if R<0.5: continue
        end=g0+int(np.nonzero(mod<955)[0].max())
        if end<=g: continue
        out.append(dict(g=g,s=s,st=stp,tg=e+s*2*R,end=end,date=D.toordinal(),cut=685))
    return out

# ---------- stats
def summarise(recs):
    n=len(recs); idx=np.searchsorted(CAL,[r[4] for r in recs]) if n else np.array([],int)
    pn=np.array([r[0] for r in recs]); Rr=np.array([r[1] for r in recs]); dts=np.array([r[4] for r in recs]); fl=np.array([r[3] for r in recs],bool)
    daily=np.zeros(NCAL)
    if n: np.add.at(daily,idx,pn)
    cnt=np.bincount(idx,minlength=NCAL) if n else np.zeros(NCAL,int)
    out=dict(n=n,tpd=n/NCAL)
    if n:
        w=pn[pn>0]; lo=pn[pn<=0]
        out.update(win=len(w)/n,avgwin=w.mean() if len(w) else 0,avgloss=lo.mean() if len(lo) else 0,mean=pn.mean(),meanR=(pn/Rr).mean(),t=clt(pn,dts))
    out.update(ppd=daily.mean(),sharpe=daily.mean()/daily.std()*math.sqrt(252) if daily.std()>0 else float('nan'),t_day=clt(daily,CAL))
    for nm,mk in (('design',CAL<=D_END),('hold',CAL>D_END),('l2y',CAL>=L2)):
        out['ppd_'+nm]=daily[mk].mean(); out['t_'+nm]=clt(daily[mk],CAL[mk])
    td=cnt>0; out['traded_days']=int(td.sum())
    out['share150']=float((daily[td]*6>=150).mean()) if td.any() else float('nan')
    out['worst_day']=float(daily.min()*6); r10=np.convolve(daily,np.ones(10),'valid'); out['worst10']=float(r10.min()*6)
    out['n_re']=int(fl.sum()); out['n_first']=int((~fl).sum())
    out['win_re']=float((pn[fl]>0).mean()) if fl.any() else float('nan'); out['mean_re']=float(pn[fl].mean()) if fl.any() else float('nan')
    out['win_first']=float((pn[~fl]>0).mean()) if (~fl).any() else float('nan'); out['mean_first']=float(pn[~fl].mean()) if (~fl).any() else float('nan')
    return out,daily
def pdiff(d,ref):
    x=d-ref; out=dict(d_ppd=x.mean(),d_t=clt(x,CAL),zero=not np.any(x))
    for nm,mk in (('design',CAL<=D_END),('hold',CAL>D_END),('l2y',CAL>=L2)):
        out['d_ppd_'+nm]=x[mk].mean(); out['d_t_'+nm]=clt(x[mk],CAL[mk])
    return out

def parse(v):
    if v=='BASE_pub': return 'BASE',999,'chk'
    m=re.match(r'^(.*)_c(\d)(?:_(chk|fast))?$',v); return m.group(1),int(m.group(2)),m.group(3) or 'chk'

rows=[]
def do(strat,variants,fn):
    ref=None; tmp=[]
    for v in variants:
        kind,cap,trig=parse(v)
        recs=fn(kind,cap,trig)
        s,daily=summarise(recs); s.update(strategy=strat,variant=v,kind=kind,cap=cap,trig=trig)
        if ref is None: ref=daily
        s.update(pdiff(daily,ref)); tmp.append(s)
    rows.extend(tmp); print(strat,'done',round(time.time()-t00),flush=True)
    r0=tmp[0]; print('  ref',strat,r0['n'],round(r0.get('mean',0),2),round(r0['ppd'],2),flush=True)

NV=SP['variants']['noise_N2_C30']; LV=SP['variants']['list_ORB15_B3_C2_C3']
JS=range(14,len(days))
for strat,orig in (('N2',True),('C30',False)):
    do(strat,NV,lambda k,c,t,orig=orig:[r for j in JS for r in noise_day(j,k,c,t,orig)])
LL={'ORB15':orb_list(),'B3_OR5':lst_from_gens(gen_B3(5),625),'C2':lst_from_gens(gen_C2(),930),'C3':lst_from_gens(gen_C3(),930)}
for strat,tl in LL.items():
    print(strat,'entries',len(tl),flush=True)
    do(strat,LV,lambda k,c,t,tl=tl:[r for T in tl for r in run_list(T,k,c)])
df=pd.DataFrame(rows)
df.to_csv(OUT+'_trail5_raw.csv',index=False)
print('saved',len(df),round(time.time()-t00))
