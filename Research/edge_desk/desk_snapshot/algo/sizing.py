"""Sizing: portfolio Kelly with shrinkage, binary Kelly, drawdown governor.

All inputs are daily returns of 10% vol sleeves (algo/edges.py). Outputs are sleeve weights:
weight 1.0 = one 10% vol sleeve of that edge.
"""
from __future__ import annotations
import math
import numpy as np, pandas as pd

# Provisional research ceiling. Observed history cannot guarantee future losses.
BOOK_SCALE_OF_HALF_KELLY = 0.29


def estimate(scaled: pd.DataFrame, edges, haircut=0.5, cov_shrink=0.5):
    """Mean vector (haircut: keep this share of the backtest mean) and covariance
    (common-window sample covariance shrunk toward its diagonal)."""
    if not 0 <= haircut <= 1 or not 0 <= cov_shrink <= 1:
        raise ValueError("invalid shrinkage policy")
    X = scaled[edges].dropna()  # one observed common window for mean and covariance
    if len(X) < 250 or not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("at least 250 complete finite daily observations required")
    if (X.std() <= 0).any(): raise ValueError("zero variance sleeve cannot be sized")
    mu = X.mean() * haircut
    cov = X.cov()
    d = np.diag(np.diag(cov.values))
    cov = pd.DataFrame((1 - cov_shrink) * cov.values + cov_shrink * d, index=edges, columns=edges)
    return mu, cov


def kelly_weights(mu: pd.Series, cov: pd.DataFrame, fraction=0.5, long_only=True, max_w=None):
    """Continuous time Kelly: w* = cov^-1 mu, scaled by the Kelly fraction."""
    w = np.linalg.solve(cov.values, mu.values)
    if long_only:
        # simple active set: drop negatives and resolve
        keep = np.ones(len(w), bool)
        for _ in range(len(w)):
            neg = (w < 0) & keep
            if not neg.any(): break
            keep &= ~neg
            w = np.zeros(len(w))
            idx = np.where(keep)[0]
            if len(idx): w[idx] = np.linalg.solve(cov.values[np.ix_(idx, idx)], mu.values[idx])
    w = w * fraction
    if max_w is not None: w = np.minimum(w, max_w)
    return pd.Series(w, index=mu.index)


def growth(mu, cov, w):
    """Expected daily log growth of weights w: w.mu - w.cov.w/2 (annualised x252)."""
    w = np.asarray(w); return 252 * (w @ mu.values - 0.5 * w @ cov.values @ w)


def binary_kelly(p: float, price: float, fraction=0.25, shrink_to_market=0.5):
    """Kelly stake (share of bankroll) for a binary contract that pays 1 and costs `price`.
    p is our probability; it is shrunk toward the market price first."""
    p = shrink_to_market * price + (1 - shrink_to_market) * p
    b = (1 - price) / price; q = 1 - p
    f = (p * b - q) / b
    return max(0.0, f * fraction)


def total_wealth_multiplier(account: float, reserve: float, multiple_of_cash_in: float,
                            cap=4.0, derisk_at=10.0, derisk_to=0.5):
    """Exposure multiplier for 'risk more while small': Kelly on (account + refill reserve), i.e.
    (A + R) / A, capped. Once the account is `derisk_at` x the cash put in, drop to `derisk_to`.
    Off unless the caller opts in (see scale_schedule study, 27 Sep 2026)."""
    if multiple_of_cash_in >= derisk_at: return derisk_to
    if account <= 0: return 0.0
    return float(min(cap, max(1.0, (account + reserve) / account)))


def governor(drawdown: float, start=0.10, zero_at=0.25, floor=0.25):
    """Exposure multiplier: 1.0 until `start` drawdown, then linear down to `floor` at `zero_at`."""
    try:
        drawdown, start, zero_at, floor = (float(v) for v in (drawdown, start, zero_at, floor))
    except (TypeError, ValueError, OverflowError): return 0.0
    if not all(math.isfinite(v) for v in (drawdown, start, zero_at, floor)): return 0.0
    if not 0 <= start < zero_at <= 1 or not 0 <= floor <= 1:
        raise ValueError("invalid drawdown governor policy")
    if drawdown <= start: return 1.0
    x = 1 - (drawdown - start) / (zero_at - start) * (1 - floor)
    return max(floor, x)
