"""Medium frequency engine: sleeves of leading and risk premium signals, held
about two weeks through staggered tranches, sized by dollar volatility.

Timing contract, enforced everywhere:
  a signal is computed from data that closed on day t or earlier
  the position it implies earns the P&L of day t+1 onward
  COT rows become usable only on their `usable` date (Tuesday report + 6 days)

Holding: K tranches, each rebalanced every H trading days, offset from each
other. With H = 10 each tranche is one roughly two week trade (12 to 15
calendar days), and staggering removes the luck of which day you started on
(Hoffstein's rebalance timing luck).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .panel import SPECS, BY

H_DEFAULT, K_DEFAULT = 10, 5


def dollar_vol(pnl: pd.DataFrame, span: int = 36) -> pd.DataFrame:
    """EWMA dollar volatility per contract, known at the close (no look ahead)."""
    v = pnl.pow(2).ewm(span=span, min_periods=20).mean().pow(0.5)
    return v.clip(lower=v.rolling(252, min_periods=60).median() * 0.3)


def _z(x: pd.DataFrame, win: int = 252) -> pd.DataFrame:
    mu = x.rolling(win, min_periods=win // 3).mean()
    sd = x.rolling(win, min_periods=win // 3).std()
    return (x - mu) / sd


# ---------------------------------------------------------------- signals ---
def sig_trend(pnl, vol, looks=(21, 63, 126, 252)):
    """Time series momentum, the benchmark. Price based, and honest about it:
    it is the risk premium every other sleeve has to beat."""
    zs = []
    for k in looks:
        cum = pnl.rolling(k, min_periods=int(k * 0.8)).sum()
        zs.append(cum / (vol * np.sqrt(k)))
    return (sum(zs) / len(zs) / 1.0).clip(-2, 2) / 2


def sig_bond_carry(px, aux, cols=("ZF", "ZN", "ZB")):
    """Curve carry and roll down: long duration when the curve is steep."""
    slope = aux["y10"] - aux["bill"]
    z = ((slope - slope.rolling(504, min_periods=120).mean())
         / slope.rolling(504, min_periods=120).std())
    s = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    for c in cols:
        s[c] = (np.sign(slope) * 0.5 + z.clip(-2, 2) * 0.25).clip(-1, 1)
    return s


def sig_macro_momentum(px, aux):
    """Brooks (AQR 2017), monetary policy theme: rising front end yields are bad
    for bonds and for equities over the next weeks."""
    d = aux["y5"].diff(63)
    z = (d / d.rolling(504, min_periods=120).std()).clip(-2, 2) / 2
    s = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    for c in ("ES", "NQ", "YM", "ZF", "ZN", "ZB"):
        s[c] = -z
    return s


def sig_vrp(px, aux, pnl):
    """Variance risk premium: implied minus realised variance on the S&P.
    High VRP means insurance is expensive, so the equity premium ahead is high."""
    rv = (aux["spx"].pct_change().rolling(21, min_periods=15).std() * np.sqrt(252) * 100)
    vrp = aux["vix"] ** 2 - rv ** 2
    z = _z(vrp.to_frame("v"), 504)["v"].clip(-2, 2) / 2
    s = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    for c in ("ES", "NQ", "YM"):
        s[c] = z
    return s


COT_MAP = {"E6": "6E", "J6": "6J"}


def sig_cot_flow(px, cot, markets=("GC", "SI", "HG", "PL", "CL", "NG", "HO",
                                     "ZC", "ZL", "ZW", "LE")):
    """Kang, Rouwenhorst and Tang (2020): fade the WEEKLY CHANGE in speculator
    net positions in commodities. Hedgers supply liquidity, speculators demand
    it, and the price concession reverses over the following one to two weeks.
    Joined on `usable`, the Monday after the Friday release, never on the
    Tuesday report date."""
    s = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    for sym in markets:
        c = cot[cot.symbol == sym].copy()
        if c.empty:
            continue
        c["spec_net"] = (c["noncomm_long"] - c["noncomm_short"]) / c["open_interest"]
        c["d"] = c["spec_net"].diff()
        c["z"] = (c["d"] / c["d"].rolling(52, min_periods=20).std()).clip(-2, 2) / 2
        z = c.set_index("usable")["z"].sort_index()
        z = z[~z.index.duplicated(keep="last")]
        s[COT_MAP.get(sym, sym)] = -z.reindex(px.index, method="ffill", limit=7).fillna(0)
    return s


def month_pos(index) -> pd.DataFrame:
    """Trading day position within the month, from the start and from the end."""
    df = pd.DataFrame(index=index)
    ym = index.to_period("M")
    df["from_start"] = pd.Series(1, index=index).groupby(ym).cumsum().to_numpy()
    df["from_end"] = pd.Series(1, index=index)[::-1].groupby(ym[::-1]).cumsum()[::-1].to_numpy()
    return df


def sig_calendar(px):
    """Forced flows that need no data beyond a calendar.
    Treasuries: long into month end (index extension, insurer duration buying).
    Equity index: Etula et al dash for cash, weak T-8..T-4, strong T-3..T+3."""
    m = month_pos(px.index)
    s = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    # signal at close t sets the position for t+1, so to HOLD on the last three
    # trading days, the signal is on when the NEXT day is within the last three
    nxt_end = m["from_end"].shift(-1)
    nxt_start = m["from_start"].shift(-1)
    bond_on = (nxt_end <= 3).astype(float)
    eq = np.where(nxt_end.between(4, 8), -0.5, 0.0) + np.where(
        (nxt_end <= 3) | (nxt_start <= 3), 1.0, 0.0)
    for c in ("ZF", "ZN", "ZB"):
        s[c] = bond_on.to_numpy()
    for c in ("ES", "NQ", "YM"):
        s[c] = eq
    return s


# ------------------------------------------------------------- portfolio ---
def tranche_positions(signal: pd.DataFrame, vol: pd.DataFrame, risk_usd: float,
                      H: int = H_DEFAULT, K: int = K_DEFAULT, hold_daily=False):
    """Contracts per market. Each tranche samples the target on its own
    rebalance days and holds it for H days. `hold_daily` bypasses tranching,
    for short calendar sleeves whose whole point is the exact day."""
    target = signal * risk_usd / vol
    if hold_daily:
        return target.fillna(0)
    n = len(target)
    idx = np.arange(n)
    parts = []
    for k in range(K):
        on = ((idx - k * (H // K)) % H) == 0
        t = target.where(pd.Series(on, index=target.index), np.nan)
        parts.append(t.ffill().fillna(0))
    return sum(parts) / K


def run(pnl: pd.DataFrame, positions: pd.DataFrame, cost_mode: str = "full"):
    """Daily USD P&L of a position book. Positions decided at close t earn t+1."""
    pos = positions.reindex(pnl.index).fillna(0)
    held = pos.shift(1).fillna(0)
    gross = (held * pnl.fillna(0)).sum(axis=1)
    rt = pd.Series({s.sym: (s.rt_cost if cost_mode == "full" else (s.rt_cost_micro or s.rt_cost))
                    for s in SPECS})
    traded = pos.diff().abs().fillna(0)
    costs = (traded * (rt.reindex(traded.columns) / 2)).sum(axis=1)
    return pd.DataFrame({"gross": gross, "costs": costs, "net": gross - costs,
                         "gross_exposure": (held.abs() * 1).sum(axis=1)})


def stats(daily: pd.Series, label: str = "") -> dict:
    d = daily.dropna()
    if len(d) < 60 or d.std() == 0:
        return {"label": label, "n_days": len(d)}
    ann = d.mean() * 252
    vol = d.std() * np.sqrt(252)
    eq = d.cumsum()
    dd = (eq - eq.cummax()).min()
    return {"label": label, "n_days": len(d), "sharpe": ann / vol,
            "ann_usd": ann, "vol_usd": vol, "max_dd_usd": dd,
            "hit_2w": float((d.rolling(10).sum()[9::10] > 0).mean())}
