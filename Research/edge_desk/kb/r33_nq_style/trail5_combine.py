import pandas as pd, numpy as np, math, sys
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
df=pd.read_csv(OUT+'_trail5_raw.csv')
isref=df.variant.isin(['BASE_pub','BASE_c0'])
df['p_diff']=[1.0 if (r or z or t!=t) else math.erfc(abs(t)/math.sqrt(2)) for r,z,t in zip(isref,df['zero'],df['d_t'])]
m=(~isref)&(~df['zero']); idx=df[m].sort_values('p_diff').index; M=len(idx); mx=0; h={}
for r,ix in enumerate(idx):
    mx=max(mx,min(1,(M-r)*df.loc[ix,'p_diff'])); h[ix]=mx
df['holm_p']=pd.Series(h)
cols=['strategy','variant','kind','cap','trig','n','tpd','win','avgwin','avgloss','mean','meanR','t','ppd','sharpe','t_day','ppd_design','t_design','ppd_hold','t_hold','ppd_l2y','t_l2y','d_ppd','d_t','holm_p','d_ppd_design','d_t_design','d_ppd_hold','d_t_hold','d_ppd_l2y','d_t_l2y','share150','worst_day','worst10','traded_days','n_first','mean_first','win_first','n_re','mean_re','win_re']
df[cols].to_csv(OUT+'trail5_results.csv',index=False)
f=lambda x,d=2:'na' if x!=x else f'{x:.{d}f}'
print('tests',M)
for s,g in df.groupby('strategy',sort=False):
    ref=g.iloc[0]; print('==',s,'ref',ref.variant,'n',ref.n,'tpd',f(ref.tpd),'win',f(ref.win),'mean',f(ref['mean']),'ppd',f(ref.ppd),'sh',f(ref.sharpe),'s150',f(ref.share150),'wd',f(ref.worst_day,0),'w10',f(ref.worst10,0),'t_day',f(ref.t_day),'des/hold/l2y',f(ref.ppd_design),f(ref.ppd_hold),f(ref.ppd_l2y))
    gg=g[g.variant!=ref.variant]
    b=gg.loc[gg.ppd.idxmax()]; w=gg.loc[gg.ppd.idxmin()]
    for tag,x in (('best',b),('worst',w)):
        print(' ',tag,x.variant,'n',x.n,'tpd',f(x.tpd),'ppd',f(x.ppd),'sh',f(x.sharpe),'s150',f(x.share150),'wd',f(x.worst_day,0),'w10',f(x.worst10,0),'d',f(x.d_ppd),'dt',f(x.d_t),'holm',f(x.holm_p,3),'| halves ppd',f(x.ppd_design),f(x.ppd_hold),f(x.ppd_l2y),'t',f(x.t_design),f(x.t_hold),'| mean',f(x['mean']),'win',f(x.win),'t_day',f(x.t_day))
    for v in ['T5_c0','T5C_c0','T5_05R_c0','T5_2_c0']:
        x=g[g.variant==v].iloc[0]; print('  ',v,'ppd',f(x.ppd),'sh',f(x.sharpe),'s150',f(x.share150),'n',x.n,'win',f(x.win),'mean',f(x['mean']),'d',f(x.d_ppd),'dt',f(x.d_t),'halves d t',f(x.d_t_design),f(x.d_t_hold),'ppd',f(x.ppd_design),f(x.ppd_hold),f(x.ppd_l2y))
    for v in ['BASE_c3','BASE_c3_chk','BASE_c3_fast','T5_c3','T5_c3_chk','T5_c3_fast']:
        q=g[g.variant==v]
        if len(q):
            x=q.iloc[0]; print('  ',v,'ppd',f(x.ppd),'d',f(x.d_ppd),'dt',f(x.d_t),'n_re',x.n_re,'win_re',f(x.win_re),'mean_re',f(x.mean_re),'mean_first',f(x.mean_first))
print('SIG holm<0.1');print(df[df.holm_p<0.1][['strategy','variant','d_ppd','d_t','holm_p','d_t_design','d_t_hold']].round(3).to_string())
pos=df[(~isref)&(df.ppd>0)&(df.t_design>2)&(df.t_hold>2)];print('pos both halves t>2');print(pos[['strategy','variant','ppd','t_design','t_hold']].round(2).to_string())
# overall effect of trail
nz=df[~isref]
print(nz.groupby(['strategy','kind']).d_ppd.mean().unstack().round(2).to_string())
print('mean d_ppd by cap (kind BASE vs T*)');print(nz.groupby(['strategy','cap']).d_ppd.mean().unstack().round(2).to_string())
print('reentry pooled by strategy');
for s,g in df.groupby('strategy',sort=False):
    x=g[g.n_re>0]; 
    if len(x): print(s,'avg win_re',f((x.win_re*x.n_re).sum()/x.n_re.sum()),'mean_re',f((x.mean_re*x.n_re).sum()/x.n_re.sum()))
print('fast vs chk (noise) mean d_ppd');print(nz[nz.trig.isin(['chk','fast'])&(nz.cap>0)&nz.strategy.isin(['N2','C30'])].groupby(['strategy','trig']).d_ppd.mean().round(2).to_string())
