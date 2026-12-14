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
