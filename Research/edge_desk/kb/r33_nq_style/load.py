import pandas as pd, numpy as np
R='/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/cache/lse/'
def load():
    ds=[pd.read_parquet(R+f+'.parquet') for f in ['NQ.F_1m_full','NQ.F_1m_ext','NQ.F_1m_ext2']]
    d=pd.concat(ds).drop_duplicates('ts',keep='last').sort_values('ts')
    d['ts']=pd.to_datetime(d['ts'],utc=True).dt.tz_convert('America/New_York')
    d=d.set_index('ts')[['open','high','low','close']].astype('float64')
    return d
if __name__=='__main__':
    d=load()
    print(d.shape,d.index[0],d.index[-1])
    g=d.index.to_series().diff().dt.total_seconds()/60
    print('gaps>120min',(g>120).sum(),'gaps>1d',(g>1440).sum())
    big=g[g>1440]; print(big.tail(8).to_string())
    # coverage between files
    yr=d.groupby(d.index.year).size(); print(yr.to_dict())
    j=d['open']-d['close'].shift(); jj=j[(g<=5)&(j.abs()>40)]; print('intraday jumps>40pts',len(jj)); print(jj.head(10).to_string())
    # session boundary jumps
    k=j[(g>45)&(g<90)]; print('halt-gap jump abs>100:',(k.abs()>100).sum(), 'median abs',k.abs().median())
