from core import *
import random
random.seed(7)
BK=[(0,0.5,'<0.5x'),(0.5,1,'0.5-1x'),(1,1.5,'1-1.5x'),(1.5,99,'>1.5x')]
def touch(a,b,op,p0):
    for j in range(p0,b):
        if l5[j]<=op<=h5[j]: return True
    return False
def a1():
    rows=[]
    reach=[]  # real open
    for s in ASIA:
        a,b,op,E=s['a'],s['b'],s['op'],s['E']; D=s['D']
        b930=ss(T5,D+pd.Timedelta(days=1)+9*H+30*M)
        up=max(h5[a:b])-op; dn=op-min(l5[a:b]); m=max(up,dn)
        # peak bar
        pk=max(range(a,b),key=lambda j:max(h5[j]-op,op-l5[j]))
        r03=touch(a,b,op,pk+1); r930=touch(a,b930,op,pk+1)
        rows.append((m/E,r03,r930))
        # event based
        for mm in (0.5,1.0,1.5):
            ev=None
            for j in range(a,b):
                if max(h5[j]-op,op-l5[j])>=mm*E: ev=j;break
            if ev is not None: reach.append((mm,touch(a,b,op,ev+1),touch(a,b930,op,ev+1),b-ev))
    # equal horizon (72 bars) real vs random anchors
    eq_real=[]; eq_rand=[]
    for s in ASIA:
        a,b,E=s['a'],s['b'],s['E']
        for r in [a]+[random.randrange(a,a+36) for _ in range(5)]:
            op=o5[r]; e=min(r+72,b)
            pk=max(range(r,e),key=lambda j:max(h5[j]-op,op-l5[j]))
            m=max(h5[pk]-op,op-l5[pk])/E
            t=touch(r,e,op,pk+1)
            (eq_real if r==a else eq_rand).append((m,t))
    return rows,reach,eq_real,eq_rand
def bucket_table(items,idx_m=0,idx_t=(1,)):
    out=[]
    for lo,hi,nm in BK:
        sel=[x for x in items if lo<=x[idx_m]<hi]
        out.append((nm,len(sel),[ (sum(x[i] for x in sel)/len(sel)) if sel else float('nan') for i in idx_t]))
    return out
def b1():
    res=[]
    for s in DAYB:
        a=s['a']; D=s['D']
        i5=a; i10=a+1
        if T5[a+1]!=T5[a]+300*10**9: continue
        p1030=o5[s['b']] if s['b']<len(o5) and T5[s['b']]==ts(D+10*H+30*M) else None
        i16=ss(T5,D+16*H)-1
        if p1030 is None or i16<a+30 or T5[i16]!=ts(D+15*H+55*M): continue
        p16=c5[i16]
        row=dict()
        for nm,ie in (('5',a),('10',a+1)):
            mv=c5[ie]-o5[a]; pend=c5[ie]
            hi=max(h5[a:ie+1]); lo=min(l5[a:ie+1])
            hold_hi=max(h5[ie+1:s['b']])<=hi if ie+1<s['b'] else True
            hold_lo=min(l5[ie+1:s['b']])>=lo if ie+1<s['b'] else True
            row[nm]=(mv,np.sign(p1030-pend)==np.sign(mv) if mv!=0 else None,np.sign(p16-pend)==np.sign(mv) if mv!=0 else None,hold_hi,hold_lo)
        res.append(row)
    return res
def c1():
    out=[]; hist=[]
    for s in DAYC:
        a=s['a']; D=s['D']; a930=ss(T5,D+9*H+30*M)
        if T5[a930]!=ts(D+9*H+30*M) or s['b']-a<11: continue
        rng=max(h5[a:s['b']])-min(l5[a:s['b']])
        mv=c5[a-1]-o5[a930]; last=c5[s['b']-1]-c5[a-1]
        if len(hist)>=14:
            avg=sum(hist[-14:])/14
            out.append((np.sign(mv)==np.sign(last) if mv!=0 and last!=0 else None,rng>avg,abs(last)/avg))
        hist.append(rng)
    return out
