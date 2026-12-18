import pandas as pd, numpy as np
from load import load
d=load()
g=d.index.to_series().diff().dt.total_seconds()/60
j=(d['open']-d['close'].shift())
rel=j.abs()/d['close']
m=(g<=5)&(rel>0.0004)
x=j[m]
print(len(x))
t=x.index
print(pd.Series(t.strftime('%a %H:%M')).value_counts().head(12).to_string())
print(x[x.index.dayofweek!=6].describe())
s=x[x.index.dayofweek==6]
print(len(s)); print(s.groupby(s.index.year).apply(lambda a:list(a.round(0))).to_string())
nz=x[x.index.dayofweek!=6]; print(nz.abs().sort_values().tail(8).to_string())
# big gaps not weekend
gg=g[(g>1500)]; print(gg[(gg.index.dayofweek!=6)].to_string()[:1500])
print(d.index[-1])
