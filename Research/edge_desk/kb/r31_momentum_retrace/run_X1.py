from r31lib import *
CACHE="/tmp/r31cache/"; SPL=pd.Timestamp("2021-06-01"); L2=pd.Timestamp("2024-10-10")
out={}
for m in ["NQ","ES"]:
    A=pickle.load(open(f"{CACHE}{m}_5.pkl","rb"))
    for k in [3]:
        ev=find_events(A,k)
        for H in [6,12]:
            rows=[]; last=-1
            for (t,d,S,E,leg,atr) in ev:
                e=t+1; x=e+H
                if t<last or x>=A.dend[t] or A.mod[e]>930: continue
                g=d*(A.c[x]-A.o[e]); rows.append((A.ts[e],A.week[e],d,g,2*CPS[m],atr)); last=x
            df=pd.DataFrame(rows,columns=["ts","week","d","gross","cost","atr"]); net=(df.gross-df.cost).values
            ts=pd.to_datetime(df.ts)
            r=lambda msk: (int(msk.sum()),round(float(net[msk.values].mean()),2),round(clt(net[msk.values],df.week.values[msk.values]),2))
            out[f"{m}_k{k}_H{H}"]=dict(n=len(df),net=round(float(net.mean()),2),t=round(clt(net,df.week.values),2),gross=round(float(df.gross.mean()),2),design=r(ts<SPL),holdout=r(ts>=SPL),last2=r(ts>=L2),up=r(df.d>0),down=r(df.d<0),meanATR=round(float(df.atr.mean()),1))
            print(m,k,H,out[f"{m}_k{k}_H{H}"],flush=True)
json.dump(out,open(OUT+"results_X1_exploratory.json","w"),indent=1)
