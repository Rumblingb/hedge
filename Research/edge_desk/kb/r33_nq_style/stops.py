import json, math, time
import numpy as np, pandas as pd
from gens import *
import core
t00=time.time()
SS=json.load(open(OUT+'spec_stops.json'))
T1a=np.asarray(T1); T5a=np.asarray(T5)
NEGP=lambda P:([-x for x in P[0]],[-x for x in P[2]],[-x for x in P[1]],[-x for x in P[3]])
EFF={('1',1):P1,('1',-1):NEGP(P1),('5',1):P5,('5',-1):NEGP(P5)}
MIN=60*10**9

def simv(tf,s,i,stop,target,end,kind,arm,jmin):
    o,h,l,c=EFF[(tf,s)]; o5,h5,l5,c5=EFF[('5',s)]
    e=c[i]; R=e-stop; pe=e+SLIP
    armed=False; best=-1e18; st=stop; cand=None; typ='e'; gx=c[end]; k=end
    lvl=e+arm*R if arm else None
    tgt_scan=target if target is not None else e+2*R
    for kk in range(i+1,end+1):
        if l[kk]<=st: gx=min(st,o[kk]); typ='s'; k=kk; break
        hk=h[kk]
        if target is not None and hk>=target: gx=max(target,o[kk]); typ='g'; k=kk; break
        if kind is None: continue
        if hk>best: best=hk
        if not armed and hk>=lvl: armed=True
        if kind in ('TR_SW','TR_BAR'):
            jc=-1
            if tf=='5': jc=kk
            elif CHK1[kk]:
                j=int(np.searchsorted(T5a,T1a[kk]-4*MIN))
                if j<len(T5a) and T5a[j]==T1a[kk]-4*MIN: jc=j
            if jc>=jmin:
                if kind=='TR_BAR': cand=l5[jc]
                else:
                    j=jc-2
                    if j>=jmin and l5[j]<l5[j-1] and l5[j]<l5[j-2] and l5[j]<l5[j+1] and l5[j]<l5[j+2]: cand=l5[j]-0.25
        if armed:
            if kind=='BE': st=max(st,e)
            elif kind=='TR_R': st=max(st,best-R)
            elif cand is not None: st=max(st,cand)
    sx=SLIP+(STOPX if typ=='s' else 0)
    pnl=(gx-sx)-pe-2*COMM
    be=(typ=='s' and armed and kind=='BE' and st>=e-1e-9 and st<=e+1e-9 and gx<=e+1e-9)
    reach=False
    if be:
        for kk in range(k+1,end+1):
            if h[kk]>=tgt_scan: reach=True; break
    return pnl,R,typ,k,armed,be,reach

def prep(trades):
    out=[]
    for P,chk,i,d,stop,target,inv,end,date in trades:
        tf='1' if P is P1 else '5'
        if i>=end: continue
        base=-1 if P is P5n else 1
        s=d*base
        o,h,l,c=EFF[(tf,s)]
        e=c[i]; se=d*stop; te=None if target is None else d*target
        # core.run's validity filter, in the effective frame
        if not (se<e and (te is None or te>e)): continue
        if abs(e-se)<0.5: continue
        jmin=i+1 if tf=='5' else int(np.searchsorted(T5a,T1a[i]+MIN))
        out.append((tf,s,i,se,te,end,date,jmin))
    return out

def runv(tr,var):
    kind,arm,tg=var['kind'],var['arm_R'],var['target']
    res=[]
    for tf,s,i,se,te,end,date,jmin in tr:
        t=None if tg=='none' else te
        r=simv(tf,s,i,se,t,end,kind,arm,jmin)
        res.append((r[0],r[1],r[2],r[3],r[4],r[5],r[6],0,s,date,i,i))
    return res

def build(sp):
    f=sp['family']; p=sp['params']
    return {'A2':lambda:gen_A2(p['k']),'A3':lambda:gen_A3(p['k'],p['T']),'B2':lambda:gen_B2(p['orm']),'B3':lambda:gen_B3(p['orm']),
      'B4':lambda:gen_B4(p['orm']),'C2':gen_C2,'C3':gen_C3,'D':lambda:gen_D(p['fractal'],p['mode'],p['tgt'])}[f]()

def pdiff(a,b,dates):
    d=np.asarray(a)-np.asarray(b); dts=np.asarray(dates)
    out=dict(dmean=d.mean(),dt=clt(d,dts))
    for nm,mk in (('design',dts<=D_END),('hold',dts>D_END),('l2y',dts>=L2)):
        out['dmean_'+nm]=d[mk].mean() if mk.any() else float('nan'); out['dt_'+nm]=clt(d[mk],dts[mk]) if mk.sum()>3 else float('nan')
    return out

rows=[]; shake=[]
old=pd.read_csv(OUT+'results.csv').set_index('id')
chkmap={'A2_k0.75':'A2_k0.75_E0','A3_k0.75_T2R':'A3_k0.75_T2R','B2_OR5':'B2_OR5_E0','B2_OR10':'B2_OR10_E0','B3_OR5':'B3_OR5','B4_OR5':'B4_OR5_E0','B4_OR10':'B4_OR10_E0','C2':'C2','C3':'C3_E0','D_f2_first_2R':'D_f2_first_2R_E0','D_f3_first_2R':'D_f3_first_2R_E0'}
for sp in SS['setups']:
    tr=prep(build(sp)); notgt=all(x[4] is None for x in tr)
    base=None
    for var in SS['variants']:
        if notgt and var['id'].endswith('_N'): continue
        res=runv(tr,var)
        if var['id']=='S0':
            base=res; o=old.loc[chkmap[sp['id']]]
            print('check',sp['id'],len(res),int(o['n']),round(np.mean([r[0] for r in res]),3),round(o['mean'],3),flush=True)
        s=summ(res); s.update(setup=sp['id'],variant=var['id'])
        s.update(pdiff([r[0] for r in res],[r[0] for r in base],[r[9] for r in base]))
        if var['kind']=='BE':
            nb=sum(r[5] for r in res); na=sum(r[4] for r in res)
            sw=sum(1 for r,b in zip(res,base) if r[5] and b[2]=='g')
            s.update(armed=na,be_exits=nb,shake_reach=sum(r[6] for r in res if r[5])/nb if nb else float('nan'),shake_s0win=sw/nb if nb else float('nan'),s0_win_rate=np.mean([b[2]=='g' for b in base]))
        rows.append(s)
    print(sp['id'],len(tr),round(time.time()-t00),flush=True)

pd.DataFrame(rows).to_csv(OUT+'_rows1.csv',index=False)
print('done1',len(rows),round(time.time()-t00))
