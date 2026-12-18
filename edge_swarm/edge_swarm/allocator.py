"""Risk allocation. ERC (equal risk contribution) as in L1, plus the broker vol target. Produces numbers only."""
import json
import math
import os
import numpy as np
import pandas as pd

REG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'registry.json')


def load_registry(path=REG):
    return json.load(open(path))


def sleeves(reg, status=None):
    return {s['id']: s for s in reg['sleeves'] if status is None or s['status'] == status}


def erc_weights(returns, shrink=0.7, iters=2000):
    """Capital weights (sum 1) giving equal risk contributions, covariance shrunk to the diagonal (L1 lib.py)."""
    S = np.cov(np.asarray(returns, float).T)
    S = np.atleast_2d(S)
    S = shrink * S + (1 - shrink) * np.diag(np.diag(S))
    w = np.ones(len(S)) / len(S)
    for _ in range(iters):
        rc = w * (S @ w)
        w = w * np.sqrt(rc.mean() / rc)
        w /= w.sum()
    return w


def risk_shares(reg, ids):
    """Registry risk shares (from the L1 ERC fit) rescaled to sum to 1 over the sleeves given."""
    raw = np.array([sleeves(reg)[i]['sizing']['risk_share_book'] for i in ids], float)
    return dict(zip(ids, raw / raw.sum()))


def broker_targets(reg, rets, target=None, per_gbp=None):
    """rets: DataFrame of daily sleeve returns at 1x notional (columns = broker sleeve ids).
    Notional (x capital, when the sleeve is on) so that risk shares hold and the book hits the vol target."""
    b = reg['broker']
    target, per_gbp = target or b['vol_target'], per_gbp or b['per_gbp']
    ids = list(rets.columns)
    sh = risk_shares(reg, ids)
    cov = rets.cov().values * 252
    raw = np.array([sh[i] / math.sqrt(cov[k, k]) for k, i in enumerate(ids)])
    c = target / math.sqrt(raw @ cov @ raw)
    note = c * raw
    return {i: dict(risk_share=round(float(sh[i]), 4), notional_x=round(float(note[k]), 3), gbp_when_on=round(float(note[k] * per_gbp)),
                    sleeve_vol_ann=round(float(math.sqrt(cov[k, k])), 4)) for k, i in enumerate(ids)}


def vol_target_multiplier(pnl, win=20, lo=0.5, hi=2.0, design_end='2021-12-31', as_of=None):
    """W2A vol target for the NQ prop sleeves. pnl: daily P&L of N2 plus signal c (zeros on no trade days, oldest first).
    Multiplier = design period daily sd / sd of the last `win` days, clipped to [lo, hi]. Lagged one day: the value for a date uses
    only days before it. With as_of=None returns the full series (value at t uses data to t-1); with a date returns the single
    multiplier for that date. Falls back to 1.0 when there is too little history."""
    s = pd.Series(pnl, dtype=float).sort_index()
    tgt = s[s.index <= pd.Timestamp(design_end)].std()
    vol = s.rolling(win, min_periods=10).std().shift(1)
    m = (tgt / vol).clip(lo, hi).fillna(1.0)
    if as_of is None:
        return m
    prior = s[s.index < pd.Timestamp(as_of)]
    v = prior.iloc[-win:].std() if len(prior) >= 10 else float('nan')
    return float(min(max(tgt / v, lo), hi)) if v and v == v and v > 0 else 1.0


def prop_size_mnq(mult, base=1, cap=1, floor=1):
    """Resulting MNQ: base x multiplier rounded down, floored at `floor`, capped by the account rule (registry sizing.max)."""
    return int(max(floor, min(cap, math.floor(base * mult + 1e-9))))
