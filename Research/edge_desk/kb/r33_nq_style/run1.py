import pickle, time, sys
from gens import *
t0=time.time()
print('sessions',len(ASIA),'dayB',len(DAYB),'dayC',len(DAYC),'bad roll dates',len(BAD),'range',DATES[0].date(),DATES[-1].date())
cache={}
def entries(v):
    f=v['family']; p=v['params']
    if f=='A2': key=('A2',p['k']); fn=lambda:gen_A2(p['k'])
    elif f=='A3': key=('A3',p['k'],p['T']); fn=lambda:gen_A3(p['k'],p['T'])
    elif f=='B2': key=('B2',p['orm']); fn=lambda:gen_B2(p['orm'])
    elif f=='B3': key=('B3',p['orm']); fn=lambda:gen_B3(p['orm'])
    elif f=='B4': key=('B4',p['orm']); fn=lambda:gen_B4(p['orm'])
    elif f=='C2': key=('C2',); fn=gen_C2
    elif f=='C3': key=('C3',); fn=gen_C3
    elif f=='D': key=('D',p['fractal'],p['mode'],p['tgt']); fn=lambda:gen_D(p['fractal'],p['mode'],p['tgt'])
    if key not in cache: cache[key]=fn()
    return cache[key]
def modeof(e):
    if e=='E0': return 0,0
    if e=='E1': return 1,0
    return 2,int(e.split('_')[1])
ALL={}; rows=[]
for v in SPEC['variants']:
    tr=entries(v); m,N=modeof(v['exit'])
    r0=run(tr,m,N); s=summ(r0)
    rl=summ(run(tr,m,N,lat=1)); rd=summ(run(tr,m,N,cm=2.0))
    ALL[v['id']]=r0
    s.update(id=v['id'],family=v['family'],exit=v['exit'],lat_mean=rl.get('mean',float('nan')),lat_n=rl.get('n',0),dbl_mean=rd.get('mean',float('nan')))
    rows.append(s)
    print(v['id'],s['n'],round(s.get('mean',0),2),round(s.get('t',0),2),round(time.time()-t0),flush=True)
df=pd.DataFrame(rows)
df['p']=[pval(t) for t in df['t']]
o=df['p'].rank(method='first').astype(int)
order=df['p'].sort_values().index; m=len(df); holm={}; mx=0
for r,ix in enumerate(order):
    mx=max(mx,min(1,(m-r)*df.loc[ix,'p'])); holm[ix]=mx
df['holm_p']=pd.Series(holm)
def verdict(x):
    g=[x['mean']>0 and x['t']>2, x['holm_p']<0.05, x['mean_design']>0 and x['mean_hold']>0, x['mean_l2y']>0]
    if all(g): return 'EDGE'
    if x['mean']>0 and sum(not y for y in g)==1: return 'WATCH'
    return 'DEAD'
df['gates']=df.apply(verdict,axis=1)
df.to_csv(OUT+'results.csv',index=False)
pickle.dump(dict(ALL=ALL,cache={k:len(v) for k,v in cache.items()}),open(OUT+'res.pkl','wb'))
print(df[['id','n','win','avgwin','avgloss','pf','mean','t','holm_p','mean_design','mean_hold','mean_l2y','lat_mean','dbl_mean','gates']].round(2).to_string())
