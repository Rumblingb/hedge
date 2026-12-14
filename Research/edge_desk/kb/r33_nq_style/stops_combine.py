import pandas as pd, numpy as np, math
OUT='/Users/brain/data/research/edge_desk_kb/r33_nq_style/'
df=pd.concat([pd.read_csv(OUT+'_rows1.csv'),pd.read_csv(OUT+'_rows2.csv')],ignore_index=True)
df['p_diff']=[1.0 if (t!=t or v=='S0') else math.erfc(abs(t)/math.sqrt(2)) for t,v in zip(df['dt'],df['variant'])]
m=(df.variant!='S0'); idx=df[m].sort_values('p_diff').index; M=len(idx); mx=0; h={}
for r,ix in enumerate(idx):
    mx=max(mx,min(1,(M-r)*df.loc[ix,'p_diff'])); h[ix]=mx
df['holm_p_diff']=pd.Series(h)
df['pos_both']=(df['mean_design']>0)&(df['mean_hold']>0)&(df['t_design']>2)&(df['t_hold']>2)
cols=['setup','variant','n','win','avgwin','avgloss','mean','meanR','pf','t','dmean','dt','holm_p_diff','dmean_design','dt_design','dmean_hold','dt_hold','dmean_l2y','dt_l2y','mean_design','t_design','mean_hold','t_hold','mean_l2y','t_l2y','armed','be_exits','shake_reach','shake_s0win','s0_win_rate','mean_session','n_sessions','pos_both']
df[cols].to_csv(OUT+'stops_results.csv',index=False)
print('tests',M)
f=lambda x,d=2:'na' if x!=x else f'{x:.{d}f}'
for s,g in df.groupby('setup',sort=False):
    g=g[g.variant!='S0']; b=g.loc[g['mean'].idxmax()]; w=g.loc[g['mean'].idxmin()]
    s0=df[(df.setup==s)&(df.variant=='S0')].iloc[0]
    print(s,'S0',f(s0['mean']),'t',f(s0['t']),'| best',b.variant,f(b['mean']),'d',f(b.dmean),'t',f(b['dt']),'| worst',w.variant,f(w['mean']),'d',f(w.dmean),'t',f(w['dt']))
print('BE mean diff avg',df[df.variant.isin(['BE1','BE05'])].groupby('variant')[['dmean','dt']].mean().round(2).to_dict())
be=df[df.variant.isin(['BE1','BE05'])]
print(be[['setup','variant','dmean','dt','armed','be_exits','shake_reach','shake_s0win','s0_win_rate']].round(2).to_string())
print('pos_both',df[df.pos_both][['setup','variant','mean','t_design','t_hold']].round(2).to_string())
print('sig diffs',df[(df.holm_p_diff<0.05)][['setup','variant','dmean','dt','holm_p_diff']].round(3).to_string())
print('pos-diff count by variant',df[m].groupby('variant').apply(lambda g:(g.dmean>0).sum()).to_dict(),'of',df[m].groupby('variant').size().to_dict())
print(df[df.setup=='N2'][['variant','n','win','avgwin','avgloss','mean','meanR','pf','t','dmean','dt','dmean_design','dt_design','dmean_hold','dt_hold','dmean_l2y','dt_l2y','mean_design','mean_hold','mean_l2y','holm_p_diff','shake_reach']].round(2).to_string())
