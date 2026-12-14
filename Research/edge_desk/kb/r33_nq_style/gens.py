from core import *

def gen_A2(k):
    out=[]; mr=MINR['A2']
    for s in ASIA:
        a,b,op,E=s['a'],s['b'],s['op'],s['E']; thr=k*E
        Hh=-1e18; Ll=1e18; mxc=-1e18; mnc=1e18
        for i in range(a,b-1):
            Hh=max(Hh,h5[i]); Ll=min(Ll,l5[i]); mxc=max(mxc,c5[i]); mnc=min(mnc,c5[i])
            if i==a: continue
            up=Hh-op>=thr; dn=op-Ll>=thr
            if not (up or dn): continue
            side=1 if (up and (not dn or c5[i]>op)) else -1
            if side==1:
                if h5[i]<h5[i-1] and c5[i]<o5[i] and c5[i]>op:
                    stop=Hh+0.25*E
                    if stop-c5[i]>=mr:
                        out.append((P5,None,i,-1,stop,op,mxc,b-1,s['date'])); break
            else:
                if l5[i]>l5[i-1] and c5[i]>o5[i] and c5[i]<op:
                    stop=Ll-0.25*E
                    if c5[i]-stop>=mr:
                        out.append((P5,None,i,1,stop,op,mnc,b-1,s['date'])); break
    return out

def gen_A3(k,T):
    out=[]
    for s in ASIA:
        a,b,op,E=s['a'],s['b'],s['op'],s['E']; thr=k*E
        Hh=-1e18; Ll=1e18; side=0; pb=None
        for i in range(a,b-1):
            Hh=max(Hh,h5[i]); Ll=min(Ll,l5[i])
            if side==0:
                up=Hh-op>=thr; dn=op-Ll>=thr
                if up or dn:
                    side=1 if (up and (not dn or c5[i]>op)) else -1
                    P=P5 if side==1 else P5n
                    o,h,l,c=P
                    pb=None
                continue
            if pb is None:
                if h[i]<h[i-1]: pb=i; pbref=h[i-1]; plow=l[i]
                continue
            if c[i]>h[i-1]:
                stop=min(plow,l[i]); R=c[i]-stop
                if R>=MINR['A3']:
                    out.append((P,None,i,1,stop,c[i]+T*R,None,b-1,s['date']))
                break
            plow=min(plow,l[i])
            if h[i]>pbref: pb=None
    return out

def gen_B2(orm):
    out=[]
    for s in DAYB:
        D=s['D']; a=ss(T1,D+9*H+30*M); ae=ss(T1,D+9*H+(30+orm)*M)
        if ae-a<orm-1: continue
        hi=max(h1[a:ae]); lo=min(l1[a:ae]); e1=ss(T1,D+10*H+25*M); end=ss(T1,D+10*H+30*M)-1
        for i in range(ae,e1):
            c=c1[i]
            if c>hi:
                R=c-lo
                if R>=MINR['B2']: out.append((P1,CHK1,i,1,lo,c+2*R,hi,end,s['date']))
                break
            if c<lo:
                R=hi-c
                if R>=MINR['B2']: out.append((P1,CHK1,i,-1,hi,c-2*R,lo,end,s['date']))
                break
    return out

def gen_B3(orm):
    out=[]
    for s in DAYB:
        D=s['D']; a=ss(T1,D+9*H+30*M); ae=ss(T1,D+9*H+(30+orm)*M)
        if ae-a<orm-1: continue
        hi=max(h1[a:ae]); lo=min(l1[a:ae]); e1=ss(T1,D+10*H+25*M); end=ss(T1,D+10*H+30*M)-1
        st=0
        for i in range(ae,e1):
            c=c1[i]
            if st==0:
                if c>hi: st=1; ext=h1[i]
                elif c<lo: st=-1; ext=l1[i]
                continue
            if st==1:
                ext=max(ext,h1[i])
                if c<hi and c>=lo:
                    R=ext-c
                    if R>=MINR['B3'] and c-lo>0: out.append((P1,None,i,-1,ext,lo,None,end,s['date']))
                    break
                if c<lo: break
            else:
                ext=min(ext,l1[i])
                if c>lo and c<=hi:
                    R=c-ext
                    if R>=MINR['B3'] and hi-c>0: out.append((P1,None,i,1,ext,hi,None,end,s['date']))
                    break
                if c>hi: break
    return out

def bp(ia,n,end,date):
    hi=max(h5[ia:ia+n]); lo=min(l5[ia:ia+n]); i=ia+n
    while i<end:
        if c5[i]>hi or c5[i]<lo: break
        i+=1
    else: return None
    s=1 if c5[i]>hi else -1
    P=P5 if s==1 else P5n
    o,h,l,c=P
    lev=hi if s==1 else -lo
    inpb=False
    for j in range(i+1,end):
        if l[j]<=lev: return None
        if c[j]<o[j]:
            if not inpb: inpb=True; plow=l[j]
            else: plow=min(plow,l[j])
        elif c[j]>o[j] and inpb:
            stop=min(plow,l[j]); R=c[j]-stop
            if R<3: return None
            return (P,None,j,1,stop,c[j]+2*R,lev,end,date)
    return None

def gen_B4(orm):
    out=[]; n=orm//5
    for s in DAYB:
        a=s['a']; end=s['b']-1
        if end-a<10: continue
        t=bp(a,n,end,s['date'])
        if t: out.append(t)
    return out

def gen_C3():
    out=[]
    for s in DAYC:
        a=s['a']; end=ss(T5,s['D']+15*H+55*M)-1
        if end-a<9: continue
        t=bp(a,3,end,s['date'])
        if t: out.append(t)
    return out

def gen_C2():
    out=[]
    for s in DAYC:
        a=s['a']; D=s['D']; end=ss(T5,D+15*H+55*M)-1
        a14=ss(T5,D+14*H)
        a930=ss(T5,D+9*H+30*M)
        if a-a14<10 or a<1 or T5[a930]!=ts(D+9*H+30*M) or end-a<9: continue
        rh=max(h5[a14:a]); rl=min(l5[a14:a]); mid=(rh+rl)/2; i=a-1; c=c5[i]; do=o5[a930]
        if c>do and c>mid and c-rl>=MINR['C2']: out.append((P5,None,i,1,rl,None,None,end,s['date']))
        elif c<do and c<mid and rh-c>=MINR['C2']: out.append((P5,None,i,-1,rh,None,None,end,s['date']))
    return out

def windows():
    W=[]
    for s in ASIA: W.append((s['a'],s['b'],s['date']))
    for s in DAYB: W.append((s['a'],s['b'],s['date']))
    for s in DAYC: W.append((s['a'],s['b'],s['date']))
    return W

def gen_D_dir(P,a,b,fr,first,tp,date):
    o,h,l,c=P; SH=[]; used=-1; pb=False; blk=-1; curleg=-1; dead=-1; out=[]
    for i in range(a,b-1):
        j=i-fr
        if j-fr>=a:
            hj=h[j]
            if all(hj>h[x] for x in range(j-fr,j)) and all(hj>h[x] for x in range(j+1,j+fr+1)): SH.append((j,hj))
        if len(SH)<2 or i<=blk: continue
        j2,LH=SH[-1]; j1,p1=SH[-2]
        if LH>=p1: continue
        if not min(l[j1:i+1])<min(l[a:j1+1]): continue
        if curleg!=j2: curleg=j2; pb=False
        if dead==j2: continue
        if h[i]>=LH: dead=j2; pb=False; continue
        seg=l[j2:i+1]; legLow=min(seg); li=j2+seg.index(legLow)
        if h[i]>=legLow+0.5*(LH-legLow): pb=True
        if pb and c[i]<l[i-1] and not (first and used==j2):
            stop=LH+0.25; R=stop-c[i]
            if R<MINR['D']: continue
            inv=max(h[li:i+1])
            target=None if tp=='runner' else c[i]-2*R
            tr=(P,None,i,-1,stop,target,inv,b-1,date)
            r=sim(P,i,-1,stop,target,b-1,inv,1 if tp=='runner' else 0,0,1.0,None)
            blk=r[3]; used=j2; pb=False
            out.append(tr)
    return out

def gen_D(fr,mode,tp):
    out=[]
    for a,b,date in windows():
        t=gen_D_dir(P5,a,b,fr,mode=='first',tp,date)+gen_D_dir(P5n,a,b,fr,mode=='first',tp,date)
        t.sort(key=lambda x:x[2]); last=-1
        for x in t:
            if x[2]<=last: continue
            r=sim(x[0],x[2],x[3],x[4],x[5],x[7],x[6],1 if tp=='runner' else 0,0,1.0,None)
            last=r[3]; out.append(x)
    return out
