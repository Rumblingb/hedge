import pandas as pd,numpy as np
d=pd.read_pickle('../yf.pkl')
A=d['Adj Close'][['SPY','IEF']].dropna(); O=d['Open']['SPY'].reindex(A.index); C=d['Close']['SPY'].reindex(A.index)
r=A.pct_change()
ym=A.index.to_period('M')
# month to date growth, reset at month end close
g=(1+r).groupby(ym).cumprod()
we=0.6*g.SPY/(0.6*g.SPY+0.4*g.IEF); dev=(we-0.6)
sig_prev=dev.shift(1)            # known at close t-1 (dev at t-1 within its month)
# on first day of new month, previous dev belongs to old month: drift reset => use 0
first=ym!=pd.Series(ym,index=A.index).shift(1).values
sig_prev[first]=0.0
# trading day rank from month end
pos_in=pd.Series(1,index=A.index).groupby(ym).cumsum(); n=pd.Series(1,index=A.index).groupby(ym).transform('sum')
left=n-pos_in   # 0 = last day
last5=left<=4; last5x=(left<=4)&(left>=1)
sd=sig_prev.rolling(252).std()
cc=r.SPY; oc=C/O-1
cost=2e-4
def st(x,name):
    x=x.dropna(); x=x[x!=0] if False else x
    t=x.mean()/x.std()*np.sqrt(len(x)) if len(x)>2 else np.nan
    return f"{name:34s} n {len(x):5d} mean {x.mean()*1e4:+6.1f} bp  t {t:+5.2f}  hit {(x>0).mean()*100:4.0f}%"
IS=(A.index>='2003-01-01')&(A.index<='2023-03-17'); OS=A.index>'2023-03-17'
rows=[]
for vn,pos,mask in [('V1 sign last5',-np.sign(sig_prev),last5),('V2 scaled last5',-(sig_prev/sd).clip(-2,2),last5),('V3 sign last5 ex final',-np.sign(sig_prev),last5x),('PLACEBO V1 other days',-np.sign(sig_prev),~last5)]:
    for rn,ret in [('CC',cc),('OC',oc)]:
        p=pos.where(mask,0.0)
        pnl=(p*ret-cost*p.abs())[p!=0]
        for per,m in [('IS',IS),('OOS',OS)]:
            print(st(pnl[pnl.index.isin(A.index[m])],f"{vn} {rn} {per}"))
# strategy Sharpe annual (daily series incl zeros), V1 CC and OC
for rn,ret in [('CC',cc),('OC',oc)]:
    p=(-np.sign(sig_prev)).where(last5,0.0); s=(p*ret-cost*p.abs())
    for per,m in [('IS',IS),('OOS',OS)]:
        x=s[m]; print(f"V1 {rn} {per} annual ret {x.mean()*252*100:+.1f}%  vol {x.std()*np.sqrt(252)*100:.1f}%  Sharpe {x.mean()/x.std()*np.sqrt(252):+.2f}")
print('signal dev sd', round(dev.std()*100,2),'%  data',A.index[0].date(),A.index[-1].date())
