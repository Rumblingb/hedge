"""IBS dip buy on equity ETFs (r40 F1). IBS = (close - low) / (high - low).
Enter long at the close when IBS < 0.2. Exit at a close above the prior day high, or after 5 days. Equal weight across the basket."""
import numpy as np
import pandas as pd
from .. import data as D

BASKET = ('SPY', 'QQQ', 'IWM', 'EFA')
L1_BASKET = BASKET + ('EEM',)       # the five ETF basket L1 measured
COST = 0.0002


def positions(h, l, c):
    """pos[t] = 1 means long after the close of day t (return earned from t+1)."""
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    ib = (c - l) / np.where(h > l, h - l, np.nan)
    pos, t0 = np.zeros(len(c)), None
    for t in range(1, len(c)):
        if np.isnan(c[t]) or np.isnan(ib[t]):
            continue
        if t0 is not None:
            if c[t] > h[t - 1] or t - t0 >= 5:
                t0 = None
                continue
            pos[t] = 1
            continue
        if ib[t] < 0.2:
            t0 = t
            pos[t] = 1
    return pos, ib


def _frames(tickers):
    idx = D.load_daily('SPY').index
    g = lambda k: pd.DataFrame({t: D.load_daily(t)[k].reindex(idx) for t in tickers})
    return g('Close'), g('High'), g('Low')


def backtest(tickers=BASKET, start='2016-07-08'):
    """Daily return of the equal weight basket at 1x notional when on, 2 bp a side."""
    C, H, L = _frames(tickers)
    POS = pd.DataFrame({a: pd.Series(positions(H[a], L[a], C[a])[0], index=C.index) for a in tickers})
    W = POS.div(C.notna().sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    w1, w2 = W.shift(1).fillna(0), W.shift(2).fillna(0)
    r = (w1 * C.pct_change().fillna(0)).sum(axis=1) - ((w1 - w2).abs() * COST).sum(axis=1)
    return r[r.index >= start]


def intent(date, tickers=BASKET):
    date = pd.Timestamp(date).normalize()
    C, H, L = _frames(tickers)
    C, H, L = C[C.index <= date], H[H.index <= date], L[L.index <= date]
    out = {}
    for a in tickers:
        pos, ib = positions(H[a], L[a], C[a])
        now, prev = pos[-1], pos[-2] if len(pos) > 1 else 0
        act = 'ENTER' if now and not prev else 'HOLD' if now else 'EXIT' if prev else 'FLAT'
        out[a] = dict(action=act, long=bool(now), ibs=None if np.isnan(ib[-1]) else round(float(ib[-1]), 3),
                      exit_above=round(float(H[a].iloc[-1]), 2) if now else None, last_close=round(float(C[a].iloc[-1]), 2))
    return dict(sleeve='IBS_BASKET', account='BROKER_SHADOW', as_of=str(C.index[-1].date()), weight_each=1.0 / len(tickers), legs=out,
                rule='Long when IBS < 0.2 at the close. Exit at a close above the prior day high or after 5 days. Equal weight, shadow only.')
