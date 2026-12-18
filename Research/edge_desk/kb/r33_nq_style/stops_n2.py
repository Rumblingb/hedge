import time
import numpy as np, pandas as pd
from gens import *
import load as LD
t00=time.time()
MIN=60*10**9
HR=pd.Timedelta(hours=1); MN=pd.Timedelta(minutes=1)
T1a=np.asarray(T1); T5a=np.asarray(T5)
d0=pd.concat([pd.read_parquet(LD.R+f+'.parquet') for f in ['NQ.F_1m_full','NQ.F_1m_ext','NQ.F_1m_ext2']]).drop_duplicates('ts',keep='last').sort_values('ts')
vol=d0['volume'].astype(float).values; assert len(vol)==len(f1)
VOL=np.where(np.isfinite(vol)&(vol>0),vol,1.0)
O,H,L,C=[np.asarray(x) for x in (o1,h1,l1,c1)]
H5=np.asarray(h5); L5=np.asarray(l5)
LE={1:L5,-1:-H5}
MOD=np.asarray(wall.hour*60+wall.minute)
def third_fri(y,m):
    d=pd.Timestamp(y,m,1); d=d+pd.Timedelta(days=(4-d.dayofweek)%7); return d+pd.Timedelta(days=14)
roll=set()
for y in range(2015,2027):
    for m in (3,6,9,12):
        f=third_fri(y,m)
        for k in range(0,9): roll.add(f-pd.Timedelta(days=k))
days=[]
for D in DATES:
    if D.dayofweek>=5: continue
    g0=ss(T1,D+9*HR+30*MN); g1=ss(T1,D+16*HR)
    if g1-g0<300: continue
    if D in roll or D in BAD: continue
    days.append((D,g0,g1))
def absmove(g0,g1):
    s=pd.Series(C[g0:g1],index=MOD[g0:g1]).reindex(np.arange(570,960)).ffill().to_numpy()
    return np.abs(s/O[g0]-1.0)
AM=[absmove(g0,g1) for D,g0,g1 in days]
CHK=tuple(range(600,931,30)); FLAT=955
KIND={'S0':None,'BE1':'BE','BE05':'BE','TR_R':'TR_R','TR_SW':'TR_SW','TR_BAR':'TR_BAR'}
ARM={'BE1':1.0,'BE05':0.5}

def sess(j,var):
    D,g0,g1=days[j]
    sg=np.nanmean(np.vstack(AM[j-14:j]),axis=0)
    pc=C[days[j-1][2]-1]; o=O[g0]; U0,L0=max(o,pc),min(o,pc)
    mod=MOD[g0:g1]; ix={int(m):g0+n for n,m in enumerate(mod)}
    tp=(H[g0:g1]+L[g0:g1]+C[g0:g1])/3; vw=np.cumsum(tp*VOL[g0:g1])/np.cumsum(VOL[g0:g1])
    kind=KIND[var]; arm=ARM.get(var,1.0)
    out=[]; S=dict(pos=0,ent=0.0,R=0.0,armed=False,st=0.0,best=0.0,cand=None,jmin=0,sc=0)
    def close(px,why,gi):
        p=S['pos']; pnl=p*(px-S['ent'])-SLIP-SLIP-(STOPX if why=='stop' else 0)-2*COMM
        be=(why=='stop' and S['armed'] and kind=='BE')
        reach=False
        if be:
            lvl=S['ent']+p*2*S['R']; fl=ix.get(FLAT,g1-1)
            seg=H[gi:fl+1] if p>0 else L[gi:fl+1]
            reach=bool((seg.max()>=lvl) if p>0 else (seg.min()<=lvl))
        out.append((pnl,S['R'],why,gi,S['armed'],be,reach,0,p,D.toordinal(),gi,gi)); S['pos']=0
    def scan(a,b):
        p=S['pos']; ee=p*S['ent']
        for g in range(a,b+1):
            z=p*C[g]
            if z<=S['st']:
                nxt=g+1 if g+1<g1 else g
                close(O[nxt],'stop',nxt); return
            if z>S['best']: S['best']=z
            if kind is not None and not S['armed'] and z>=ee+arm*S['R']: S['armed']=True
            if kind in ('TR_SW','TR_BAR') and MOD[g]%5==4:
                jj=int(np.searchsorted(T5a,T1a[g]-4*MIN))
                if jj<len(T5a) and T5a[jj]==T1a[g]-4*MIN and jj>=S['jmin']:
                    A=LE[p]
                    if kind=='TR_BAR': S['cand']=A[jj]
                    else:
                        q=jj-2
                        if q>=S['jmin'] and A[q]<A[q-1] and A[q]<A[q-2] and A[q]<A[q+1] and A[q]<A[q+2]: S['cand']=A[q]-0.25
            if S['armed']:
                if kind=='BE': S['st']=max(S['st'],ee)
                elif kind=='TR_R': S['st']=max(S['st'],S['best']-S['R'])
                elif S['cand'] is not None: S['st']=max(S['st'],S['cand'])
    for c in list(CHK)+[FLAT]:
        ip=ix.get(c-1); io=ix.get(c)
        if ip is None or io is None: continue
        if S['pos']:
            scan(S['sc'],ip); S['sc']=ip+1
        px=C[ip]; s_=sg[c-1-570]; U=U0*(1+s_); L_=L0*(1-s_); fill=O[io]
        if c==FLAT:
            if S['pos']: close(fill,'time',io)
            break
        if S['pos']>0 and px<=max(U,vw[ip-g0]): close(fill,'trail',io)
        elif S['pos']<0 and px>=min(L_,vw[ip-g0]): close(fill,'trail',io)
        if S['pos']==0 and (px>U or px<L_):
            p=1 if px>U else -1
            S.update(pos=p,ent=float(fill),R=0.5*s_*o,armed=False,cand=None,sc=io,jmin=int(np.searchsorted(T5a,T1a[io])))
            S['st']=p*fill-S['R']; S['best']=p*fill
    return out

def pdiff(a,b,dates):
    d=np.asarray(a)-np.asarray(b); dts=np.asarray(dates)
    out=dict(dmean=d.mean(),dt=clt(d,dts))
    for nm,mk in (('design',dts<=D_END),('hold',dts>D_END),('l2y',dts>=L2)):
        out['dmean_'+nm]=d[mk].mean() if mk.any() else float('nan'); out['dt_'+nm]=clt(d[mk],dts[mk]) if mk.sum()>3 else float('nan')
    return out
rows=[]; base=None
js=range(14,len(days))
dts=[days[j][0].toordinal() for j in js]
for var in KIND:
    tr=[]; sp=[]
    for j in js:
        r=sess(j,var); tr+=r; sp.append(sum(x[0] for x in r))
    s=summ(tr); s.update(setup='N2',variant=var)
    if var=='S0': base=sp
    s.update(pdiff(sp,base,dts)); s['mean_session']=float(np.mean(sp)); s['n_sessions']=len(sp)
    if var.startswith('BE'):
        nb=sum(x[5] for x in tr); s.update(armed=sum(x[4] for x in tr),be_exits=nb,shake_reach=sum(x[6] for x in tr)/nb if nb else float('nan'))
    rows.append(s); print(var,s['n'],round(s['mean'],2),round(s['t'],2),round(s['dmean'],2),round(s['dt'],2),round(time.time()-t00),flush=True)
pd.DataFrame(rows).to_csv(OUT+'_rows2.csv',index=False)
