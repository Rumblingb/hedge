"""BTC above its 50 day MA (r40 F7, L4 C_BTC_TREND). Closes are on the SPY weekday calendar, as in research. Cost 10 bp a side."""
import pandas as pd
from .. import data as D

COST, N = 0.001, 50


def _close():
    return D.load_daily('BTC-USD').Close.reindex(D.load_daily('SPY').index)


def backtest(start='2016-07-08'):
    b = _close()
    ma = b.rolling(N).mean()
    w = (b > ma).astype(float).where(ma.notna(), 0.0)
    w1, w2 = w.shift(1).fillna(0), w.shift(2).fillna(0)
    r = w1 * b.pct_change().fillna(0) - (w1 - w2).abs() * COST
    return r[r.index >= start]


def intent(date):
    date = pd.Timestamp(date).normalize()
    b = D.load_daily('BTC-USD').Close
    b = b[b.index <= date]
    wk = _close()
    wk = wk[wk.index <= date].dropna()
    ma = wk.rolling(N).mean().iloc[-1]
    long = bool(wk.iloc[-1] > ma)
    return dict(sleeve='BTC50', account='BROKER_SHADOW', as_of=str(wk.index[-1].date()), long=long, close=round(float(b.iloc[-1]), 2),
                ma50=round(float(ma), 2), gap_pct=round(float(wk.iloc[-1] / ma - 1) * 100, 2),
                rule='Long BTC while the weekday close is above its 50 day average. Flat otherwise. Shadow only; fees of 10 bp a side are assumed.')
