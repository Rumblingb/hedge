import pickle, time, statistics as st
from gens import *
import desc
rng=np.random.default_rng(11)
df=pd.read_csv(OUT+'results.csv'); ALL=pickle.load(open(OUT+'res.pkl','rb'))['ALL']
V={v['id']:v for v in SPEC['variants']}
def build(v):
    f=v['family']; p=v['params']
    return {'A2':lambda:gen_A2(p['k']),'A3':lambda:gen_A3(p['k'],p['T']),'B2':lambda:gen_B2(p['orm']),'B3':lambda:gen_B3(p['orm']),
     'B4':lambda:gen_B4(p['orm']),'C2':gen_C2,'C3':gen_C3,'D':lambda:gen_D(p['fractal'],p['mode'],p['tgt'])}[f]()
def modeof(e):
    if e=='E0': return 0,0
    if e=='E1': return 1,0
    return 2,int(e.split('_')[1])
def fmt(x,d=2):
    if x is None or (isinstance(x,float) and x!=x): return 'na'
    return f'{x:.{d}f}' if isinstance(x,(float,np.floating)) else str(x)
def table(hdr,rows):
    return '\n'.join(['| '+' | '.join(hdr)+' |','|'+'|'.join([':--']*len(hdr))+'|']+['| '+' | '.join(str(c) for c in r)+' |' for r in rows])
L=[]
def W(s=''): L.append(s)
sha=open(OUT+'spec.sha').read().split()[0]
W('# NQ style study: Asia, open, close, lower highs, invalidation exits')
W(f'Spec sha256: {sha} (spec.json, 34 variants, never changed after the first results)')
W(f'Data: NQ 1 minute, {DATES[0].date()} to {DATES[-1].date()} (New York time), {len(ASIA)} Asia sessions, {len(DAYB)} open windows, {len(DAYC)} close windows. {len(BAD)} evening sessions dropped for contract roll jumps. Costs: 0.555 pts per side, plus 0.25 on stop exits. All numbers are NQ points per trade after costs. One contract, price only, research only.')
W('Gates for EDGE: mean above zero with clustered t above 2, Holm p below 0.05 across all 34 variants, positive in 2016 to 2021, 2022 on, and the last two years.')
# ---- A1
rows,reach,eqr,eqd=desc.a1()
W('\n## A1 Asia descriptive: does price move away and come back to the open?')
t1=desc.bucket_table(rows,0,(1,2))
W('By final size of the biggest move away from the Asia open (as a multiple of the 14 day average), chance price touches the open again AFTER that peak:')
W(table(['bucket','sessions','back by 03:00','back by 09:30'],[(a,b,f'{c[0]*100:.0f}%',f'{c[1]*100:.0f}%') for a,b,c in t1]))
ev=[]
for mm in (0.5,1.0,1.5):
    s=[x for x in reach if x[0]==mm]
    ev.append((f'{mm}x',len(s),f'{np.mean([x[1] for x in s])*100:.0f}%',f'{np.mean([x[2] for x in s])*100:.0f}%',int(np.median([x[3] for x in s]))))
W('\nOnce the move first reaches a size, chance of a return to the open (events, no hindsight):')
W(table(['reached','sessions','back by 03:00','back by 09:30','median bars left'],ev))
ta=desc.bucket_table(eqr,0,(1,)); tb=desc.bucket_table(eqd,0,(1,))
W('\nFair test against a random anchor. Same 6 hour horizon, real Asia open vs a random bar in the first 3 hours used as the "open" (5 draws per session). Chance of touching the anchor after the peak:')
W(table(['bucket','real n','real back','random n','random back'],[(a[0],a[1],f'{a[2][0]*100:.0f}%',b[1],f'{b[2][0]*100:.0f}%') for a,b in zip(ta,tb)]))
allr=np.mean([x[1] for x in eqr]); allq=np.mean([x[1] for x in eqd])
A1sent=f'In plain words: overall price gets back to the Asia open after its peak {allr*100:.0f}% of the time inside 6 hours, versus {allq*100:.0f}% for a random anchor. '
A1sent+=('The Asia open is a little special.' if allr-allq>0.04 else ('The Asia open is not special; any level in this range bound session gets revisited about as often.' if abs(allr-allq)<=0.04 else 'The Asia open is less likely to be revisited than a random level.'))
W(A1sent)
# ---- B1
b=desc.b1()
W('\n## B1 First 5 and 10 minutes after 09:30')
rb=[]
for nm in ('5','10'):
    mv=[abs(r[nm][0]) for r in b]; c=[r[nm][1] for r in b if r[nm][1] is not None]; c2=[r[nm][2] for r in b if r[nm][2] is not None]
    rb.append((nm+' min',len(b),f'{np.mean(mv):.1f}',f'{np.mean(c)*100:.0f}%',f'{np.mean(c2)*100:.0f}%',f'{np.mean([r[nm][3] for r in b])*100:.0f}%',f'{np.mean([r[nm][4] for r in b])*100:.0f}%'))
W(table(['window','days','mean abs move','continues to 10:30','continues to 16:00','high holds to 10:30','low holds to 10:30'],rb))
W('A coin flip for continuation is about 50%. Holding of the high or low is measured against all later bars to 10:30.')
# ---- C1
c=desc.c1()
cc=[x[0] for x in c if x[0] is not None]
W('\n## C1 The close')
W(table(['days','day direction continues 15:00 to 16:00','last hour range above 1x its 14 day average','mean last hour move vs average range'],[(len(c),f'{np.mean(cc)*100:.0f}%',f'{np.mean([x[1] for x in c])*100:.0f}%',f'{np.mean([x[2] for x in c]):.2f}')]))
# ---- variant tables
def vt(ids):
    r=[]
    for i in ids:
        x=df[df.id==i].iloc[0]
        r.append((i,int(x.n),f'{x.win*100:.0f}%',fmt(x.avgwin,1),fmt(x.avgloss,1),fmt(x.pf),fmt(x['mean']),fmt(x.meanR),fmt(x.t),fmt(x.holm_p),fmt(x.mean_design),fmt(x.mean_hold),fmt(x.mean_l2y),fmt(x.lat_mean),fmt(x.dbl_mean),x.gates))
    return table(['variant','n','win','avg win','avg loss','PF','mean pts','mean R','t','Holm p','design','holdout','last 2y','+1 bar','2x cost','verdict'],r)
for fam,title in (('A2','A2 Fade back to the Asia open'),('A3','A3 Follow the Asia move'),('B2','B2 Opening range breakout'),('B3','B3 Opening range failed break fade'),('B4','B4 First pullback after the break'),('C2','C2 Trend into the close'),('C3','C3 First pullback in the last hour'),('D','D Lower highs and first pullback')):
    W(f'\n## {title}'); W(vt([i for i in df.id if V[i]['family']==fam]))
# ---- pairs
W('\n## E Invalidation exits vs waiting for the stop (same entries)')
pairs=[('A2_k0.5_E0',['A2_k0.5_E1']),('A2_k0.75_E0',['A2_k0.75_E1','A2_k0.75_E2_3','A2_k0.75_E2_6']),('A2_k1.0_E0',['A2_k1.0_E1']),('B2_OR5_E0',['B2_OR5_E1']),('B2_OR10_E0',['B2_OR10_E1']),('C3_E0',['C3_E1','C3_E2_3','C3_E2_6']),('D_f2_first_2R_E0',['D_f2_first_2R_E1','D_f2_first_2R_E2_3','D_f2_first_2R_E2_6'])]
pr=[]; npos=0; ntot=0
for base,oth in pairs:
    B={r[10]:r for r in ALL[base]}
    for o in oth:
        O={r[10]:r for r in ALL[o]}; ks=sorted(set(B)&set(O))
        pb=np.array([B[k][0] for k in ks]); po=np.array([O[k][0] for k in ks]); dts=[B[k][9] for k in ks]
        lb=pb[pb<=0]; lo=po[po<=0]
        dd=po-pb; t=clt(dd,dts); ntot+=1; npos+=dd.mean()>0
        pr.append((o,'vs',base,len(ks),fmt(dd.mean()),fmt(lo.mean()-lb.mean()),fmt((po>0).mean()*100-(pb>0).mean()*100,1)+' pts',fmt(t)))
W(table(['exit variant','','base','trades','change mean pts','change avg loss','change win rate','paired t'],pr))
W(f'Leaving early beat waiting for the stop in {npos} of {ntot} pairs on mean points per trade. B4 E1 never fires (the stop is always closer than the range edge), so it is identical to E0 and left out of this table.')
W('Where it helps it shrinks the average loss; it also cuts the win rate because some trades that would have recovered are closed. Whether the net change is positive is shown above.')
# ---- placebo + robustness for top candidates
_d=df.sort_values('t',ascending=False).drop_duplicates(['n','mean']); top=_d.head(3).id.tolist()
surv=df[df.gates=='EDGE'].id.tolist()
PL=[]
def placebo(i,reps=500):
    v=V[i]; tr=build(v); m,N=modeof(v['exit'])
    base=[]
    for P,chk,ii,d,stop,target,inv,end,date in tr:
        e=P[3][ii]
        if ii>=end or abs(e-stop)<0.5: continue
        base.append((P,chk,ii,e,abs(e-stop),None if target is None else abs(target-e),None if inv is None else abs(inv-e),end))
    real=np.mean([r[0] for r in run(tr,m,N)])
    means=[]
    for _ in range(reps):
        sg=rng.choice([-1,1],len(base)); tot=0
        for (P,chk,ii,e,R,T,dv,end),d in zip(base,sg):
            tot+=sim(P,ii,int(d),e-d*R,None if T is None else e+d*T,end,None if dv is None else e-d*dv,m,N,1.0,chk)[0]
        means.append(tot/len(base))
    means=np.array(means)
    return real,(means<real).mean()*100,means.mean(),means.std()
W('\n## Placebo and robustness')
plr=[]
for i in sorted(set(surv+top)):
    t0=time.time(); r=placebo(i); x=df[df.id==i].iloc[0]
    plr.append((i,'EDGE' if i in surv else 'not a survivor, shown for context',fmt(r[0]),fmt(r[2]),fmt(r[1],0)+'%',fmt(x.lat_mean),fmt(x.dbl_mean)))
    print('placebo',i,round(time.time()-t0),flush=True)
W(table(['variant','status','real mean','placebo mean','chance score','+1 bar latency mean','double cost mean'],plr))
W('Chance score = share of 500 random direction runs that the real result beats (95% or more would be notable).')
pickle.dump(dict(top=top,surv=surv),open(OUT+'tmp_top.pkl','wb'))
# ---- F sizing and Topstep
cal=sorted(set(s['date'] for s in DAYB)|set(r[9] for k in ALL for r in ALL[k]))
def daily(res,mode):
    dd={}
    for r in res:
        pnl,risk,typ,k,t1,xn,pe,e,d,date,i,i2=r
        add=0.0
        if t1>=0 and k>t1:
            pe2=e+d*risk+d*SLIP; add=d*(xn-pe2)-2*COMM
        v={'flat3':3*pnl*2,'flat5':5*pnl*2,'scale':3*pnl*2+2*add*2}[mode]
        dd[date]=dd.get(date,0)+v
    return dd
def combine(days,s):
    bal=100000.0; peak=bal; best=0
    for n,p in enumerate(days[s:],1):
        bal+=p; best=max(best,p); peak=max(peak,bal); lvl=min(peak-3000,100000)
        if bal<=lvl: return 'fail',n,s+n
        prof=bal-100000
        if prof>=6000 and best<0.5*prof: return 'pass',n,s+n
    return 'cens',len(days)-s,None
def funded(days,s0,maxd=60):
    bal=100000.0; peak=bal; lvl=97000.0; locked=True; wins=0; pays=0; cash=0.0; blown=0; seg=days[s0:s0+maxd]
    for p in seg:
        bal+=p; wins+=p>=150; peak=max(peak,bal)
        lvl=min(peak-3000,100000) if locked else peak-3000
        if bal<=lvl: blown=1;break
        if wins>=5 and bal>100000:
            pay=min(0.5*(bal-100000),3000)
            if pay>0: pays+=1; cash+=0.9*pay; bal-=pay; wins=0; peak=bal; lvl=bal-3000; locked=False
    return pays,cash,blown,len(seg)
W('\n## F Sizing and Topstep 100K approximation')
W('Labelled: none of these variants passed the gates, these are the three best by t only. Scale in means 3 MNQ, add 2 MNQ at +1R (price touch), same exit and stop, no break even stop. 1 NQ point = $2 per MNQ. Daily results include 0 for days without trades.')
fr=[]; ts_rows=[]
hold0=pd.Timestamp('2022-01-01').toordinal()
for i in top:
    res=ALL[i]
    for mode in ('flat3','scale','flat5'):
        dd=daily(res,mode); ser=np.array([dd.get(d,0.0) for d in cal])
        tr=[v for v in dd.values()]
        r10=min(ser[j:j+10].sum() for j in range(len(ser)-9))
        fr.append((i,mode,fmt(ser.mean(),0),fmt(np.percentile(tr,5),0),fmt(min(tr),0),fmt(r10,0),f'{np.mean([x>=150 for x in tr])*100:.0f}%',f'{np.mean(ser>=150)*100:.1f}%'))
        hs=np.array([dd.get(d,0.0) for d in cal if d>=hold0])
        out=[combine(list(hs),s) for s in range(len(hs)-1)]
        pas=[o for o in out if o[0]=='pass']; fl=[o for o in out if o[0]=='fail']; cn=[o for o in out if o[0]=='cens']
        pays=[]; 
        for o in pas:
            pays.append(funded(list(hs),o[2]))
        ts_rows.append((i,mode,len(out),f'{len(pas)/len(out)*100:.0f}%',f'{len(fl)/len(out)*100:.0f}%',f'{len(cn)/len(out)*100:.0f}%',fmt(st.median([o[1] for o in pas]),0) if pas else 'na',fmt(np.mean([p[0] for p in pays]),2) if pays else 'na',fmt(np.mean([p[1] for p in pays]),0) if pays else 'na',f'{np.mean([p[2] for p in pays])*100:.0f}%' if pays else 'na'))
W(table(['variant','size','mean $/day','5th pct trade day $','worst day $','worst 10 day $','traded days with $150+','all days with $150+'],fr))
W('\nTopstep 100K Combine, rolling start on every day from 2022 on (holdout). Combine: target $6,000, trailing MLL $3,000 on end of day balance locking at $100,000, best day under 50% of profit. Funded path: 5 days of $150+ per payout, payout min(50% of profit, $3,000), 90% split, MLL resets after a payout. First 60 days after passing.')
W(table(['variant','size','starts','pass','fail','unfinished','median days to pass','payouts in 60d','net $ in 60d','blown in 60d'],ts_rows))
W('Honest limits: end of day balance only (no intraday MLL breach), one trade type per account, no news days or contract limits, scaling rule simplified, payout rules approximated, and the variants have no proven edge so these numbers describe sizing mechanics, not expected profit.')
open(OUT+'REPORT_part.md','w').write('\n'.join(L))
print('\n'.join(L[:0]))
print('done',len(L))
