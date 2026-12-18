"""WATCH sleeves. Paper only, no sizing, nothing is traded. Each one gets forward evidence in the journal."""
import numpy as np
import pandas as pd
from .. import data as D

GTAA = ('SPY', 'EFA', 'IEF', 'VNQ', 'DBC')


def spy200_backtest(start='2016-07-08'):
    c = D.load_daily('SPY').Close
    ma = c.rolling(200).mean()
    w = (c > ma).astype(float).where(ma.notna(), 0.0)
    r = w.shift(1).fillna(0) * c.pct_change().fillna(0) - (w.shift(1).fillna(0) - w.shift(2).fillna(0)).abs() * 0.0002
    return r[r.index >= start]


def spy200_intent(date):
    c = D.load_daily('SPY').Close
    c = c[c.index <= pd.Timestamp(date)]
    ma = c.rolling(200).mean().iloc[-1]
    return dict(sleeve='SPY200', long=bool(c.iloc[-1] > ma), close=round(float(c.iloc[-1]), 2), ma200=round(float(ma), 2))


def _gtaa_weights(date=None, n=10):
    px = D.daily_close(GTAA)
    if date is not None:
        px = px[px.index <= pd.Timestamp(date)]
    me = px.groupby([px.index.year, px.index.month]).tail(1)
    on = (me > me.rolling(n).mean()).astype(float).where(me.rolling(n).mean().notna(), 0.0) / len(GTAA)
    return px, on


def gtaa_backtest(start='2016-07-08'):
    px, on = _gtaa_weights()
    w = on.reindex(px.index).ffill().shift(1).fillna(0.0)          # month end signal, held from the next day
    r = (w.shift(1).fillna(0) * px.pct_change().fillna(0)).sum(axis=1) - ((w - w.shift(1)).abs() * 0.0002).sum(axis=1)
    return r[r.index >= start]


def gtaa_intent(date):
    px, on = _gtaa_weights(date)
    return dict(sleeve='GTAA10', as_of=str(on.index[-1].date()), weights={k: round(float(v), 3) for k, v in on.iloc[-1].items()},
                note='Weights are from the last month end signal; cash for the rest.')


def month_end_backtest(start='2016-07-08'):
    """r34 V1: SPY, last 5 trading days of the month, against the 60/40 SPY/IEF drift."""
    A = pd.DataFrame({'SPY': D.load_daily('SPY').Close, 'IEF': D.load_daily('IEF').Close}).dropna()
    r = A.pct_change()
    ym = A.index.to_period('M')
    g = (1 + r).groupby(ym).cumprod()
    dev = 0.6 * g.SPY / (0.6 * g.SPY + 0.4 * g.IEF) - 0.6
    sig = dev.shift(1)
    sig[ym != pd.Series(ym, index=A.index).shift(1).values] = 0.0
    pos_in = pd.Series(1, index=A.index).groupby(ym).cumsum()
    n = pd.Series(1, index=A.index).groupby(ym).transform('sum')
    p = (-np.sign(sig)).where(n - pos_in <= 4, 0.0)
    out = (p * r.SPY - 0.0002 * p.abs()).reindex(D.load_daily('SPY').index).fillna(0.0)
    return out[out.index >= start]


def month_end_intent(date):
    A = pd.DataFrame({'SPY': D.load_daily('SPY').Close, 'IEF': D.load_daily('IEF').Close}).dropna()
    A = A[A.index <= pd.Timestamp(date)]
    m = A[A.index.to_period('M') == A.index[-1].to_period('M')]
    r = (1 + m.pct_change().fillna(0)).cumprod()
    dev = 0.6 * r.SPY / (0.6 * r.SPY + 0.4 * r.IEF) - 0.6
    return dict(sleeve='MONTHEND', month_to_date_drift=round(float(dev.iloc[-1]), 4), direction_if_window=int(-np.sign(dev.iloc[-1])),
                note='Only acts in the last 5 trading days of the month; direction is against the drift.')


def pead_intent(date):
    return dict(sleeve='PEAD_GAP20', status='STUB', note='Needs an earnings calendar and a stock universe feed (L3 fetch_L3.py). Long the gap day names, hold 20 days. No data wired in.')


def condor_intent(date):
    return dict(sleeve='CONDOR_0DTE', status='STUB', note='Needs real bid and ask snapshots first (L2 verdict: WATCH). The proxy results are not enough to size anything.')
