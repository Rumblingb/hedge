"""Parameterised noise area engine for robustness work.

Same rule as legends.noise_area with every assumption exposed:
  lookback   days in the sigma profile (default 14)
  k          band multiplier on sigma (default 1.0)
  spacing    minutes between checks (default 30), offset shifts the clock
  delay      minutes between the signal and the fill (default 0: next open)
  vwap_trail use max(band, VWAP) as the exit line (default True)
  slip       ticks of slippage per side, comm_usd round turn per micro
Each trade also carries the three crowd tags measured before entry
(order flow, volume, gap), so crowd sizing can be scored under any setting.
"""
from __future__ import annotations
from math import erf, sqrt
import numpy as np
import pandas as pd

RTH0, RTH1, FLAT, TICK, MNQ_PT = 570, 960, 955, 0.25, 2.0
_erf = np.vectorize(erf)


class Prep:
    def __init__(self, days: dict, skip: set):
        self.dates = list(days.keys())
        self.days = days
        self.skip = skip
        grid = np.arange(RTH0, RTH1)
        rows, closes = [], {}
        for d in self.dates:
            a = days[d]
            s = pd.Series(a["close"], index=a["mod"]).reindex(grid).ffill().bfill().to_numpy()
            closes[d] = s
            rows.append(np.abs(s / a["open"][0] - 1.0))
        self.M = np.vstack(rows)
        self.pc = {d: (days[self.dates[j - 1]]["close"][-1] if j else np.nan) for j, d in enumerate(self.dates)}
        self.sig1 = {d: (float(np.std(np.diff(days[self.dates[j - 1]]["close"]))) if j else np.nan)
                     for j, d in enumerate(self.dates)}
        vols = np.vstack([np.nan_to_num(pd.Series(days[d]["volume"], index=days[d]["mod"]).reindex(grid).fillna(0).to_numpy())
                          for d in self.dates])
        self.cumvol = np.cumsum(vols, axis=1)
        self.vols = vols

    def win_vol(self, j, c):
        a, b = c - 30 - RTH0, c - RTH0
        return self.cumvol[j, b - 1] - (self.cumvol[j, a - 1] if a > 0 else 0.0)


def run(P: Prep, lookback=14, k=1.0, spacing=30, offset=0, delay=0, vwap_trail=True,
        first=600, last=930):
    checks = list(range(first + offset, last + 1, spacing))
    out = []
    for j, d in enumerate(P.dates):
        if j < max(lookback, 20) or d in P.skip or not np.isfinite(P.pc[d]):
            continue
        sig = P.M[j - lookback:j].mean(axis=0)
        a = P.days[d]; o = a["open"][0]; pc = P.pc[d]
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl, vol = a["mod"], a["open"], a["close"], np.nan_to_num(a["volume"])
        tp = (a["high"] + a["low"] + cl) / 3
        vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1)
        idx = {m: i for i, m in enumerate(md)}
        pos, entry, e_mod, risk, tags = 0, 0.0, 0, 0.0, None
        for c in checks + [FLAT]:
            ip, io = idx.get(c - 1), idx.get(min(c + delay, FLAT))
            if ip is None or io is None:
                continue
            px, s_ = cl[ip], k * sig[c - 1 - RTH0]
            U, L = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            if c == FLAT:
                if pos:
                    out.append((d, pos, entry, fill, risk, e_mod, *tags))
                break
            if pos > 0 and px <= (max(U, vw[ip]) if vwap_trail else U):
                out.append((d, 1, entry, fill, risk, e_mod, *tags)); pos = 0
            elif pos < 0 and px >= (min(L, vw[ip]) if vwap_trail else L):
                out.append((d, -1, entry, fill, risk, e_mod, *tags)); pos = 0
            if pos == 0 and (px > U or px < L):
                side = 1 if px > U else -1
                k0 = idx.get(c - 30)
                if k0 is not None and np.isfinite(P.sig1[d]) and P.sig1[d] > 0:
                    z = np.diff(cl[k0:ip + 1]) / P.sig1[d]; vv = vol[k0 + 1:ip + 1]
                    imb = (vv * _erf(z / sqrt(2))).sum() / max(vv.sum(), 1)
                else:
                    imb = 0.0
                base = np.mean([P.win_vol(jj, c) for jj in range(j - 20, j)])
                tags = (bool(np.sign(imb) == side), bool(P.win_vol(j, c) >= base), bool(np.sign(o - pc) == side))
                pos, entry, e_mod, risk = side, fill, c, max(s_ * o, 2.0)
    t = pd.DataFrame(out, columns=["date", "side", "entry", "exit", "risk_pts", "mod", "flow", "volume", "gap"])
    t["gross_pts"] = t.side * (t.exit - t.entry)
    t["score"] = t[["flow", "volume", "gap"]].sum(axis=1)
    t["year"] = pd.to_datetime(t.date).dt.year
    return t


def cost_pts(slip_ticks=1.0, comm_usd=1.22):
    """Round turn cost in NQ points per micro: commission plus slippage both sides."""
    return comm_usd / MNQ_PT + 2 * slip_ticks * TICK


def weights(t, scheme="plain"):
    if scheme == "plain":
        return np.ones(len(t))
    if scheme == "flow":
        return t.flow.astype(float).to_numpy()
    if scheme == "crowd":
        return np.where(~t.flow, 0.0, np.where(t.score == 3, 2.0, 1.0))
    raise ValueError(scheme)


def score(t, cost, scheme="plain", mask=None):
    """Per trade R after cost (weighted), and day level t statistic."""
    if mask is not None:
        t = t[mask]
    if len(t) < 20:
        return {"n": len(t), "mean_R": np.nan, "t": np.nan, "sharpe": np.nan}
    w = weights(t, scheme)
    R = w * (t.gross_pts - cost) / t.risk_pts
    keep = w > 0
    day = pd.Series(R.to_numpy(), index=t.date).groupby(level=0).sum()
    allday = day  # days with no trade are zero; use trading days only for t, calendar for Sharpe below
    sh = day.mean() / day.std() * np.sqrt(252 * len(day) / max(len(day), 1)) if day.std() > 0 else np.nan
    return {"n": int(keep.sum()), "mean_R": float(R[keep].mean()),
            "t": float(day.mean() / day.std() * np.sqrt(len(day))) if day.std() > 0 else np.nan,
            "sum_R": float(R.sum())}
