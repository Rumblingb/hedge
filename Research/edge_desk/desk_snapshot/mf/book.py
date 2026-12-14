"""Turn the research book into something a $50K account can actually hold.

The research numbers use fractional contracts. A real account holds whole
contracts, and a $50K prop account with a $2,500 floor can only hold about one
micro per market. Rounding changes the book: small targets round to zero,
others round up and overweight. This module builds the INTEGER book and
reports exactly what it cost.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .panel import SPECS, BY
from . import engine as E

# markets that have a micro, or whose full contract is small enough to hold one
PROP_UNIVERSE = ["ES", "NQ", "YM", "GC", "SI", "HG", "CL", "NG", "ZC", "ZL", "ZW",
                 "6E", "6J", "ZF", "ZN"]


def sleeve_positions(pnl, px, aux, cot, vol, risk=1000.0):
    """Fractional FULL contract positions per sleeve, same construction as run_mf."""
    defs = {
        "TREND": (E.sig_trend(pnl, vol), False),
        "BOND CARRY": (E.sig_bond_carry(px, aux), False),
        "MACRO MOMENTUM": (E.sig_macro_momentum(px, aux), False),
        "VRP": (E.sig_vrp(px, aux, pnl), False),
        "COT FLOW": (E.sig_cot_flow(px, cot), False),
        "CALENDAR": (E.sig_calendar(px), True),
    }
    return {k: E.tranche_positions(s, vol, risk, hold_daily=d) for k, (s, d) in defs.items()}


def combine(pos_by_sleeve, pnl, weights_from=("2000", "2014"), sleeves=None):
    """Equal risk combination, weights from the design period only
    (first live year for a sleeve with no design data, as in run_mf2)."""
    sleeves = sleeves or list(pos_by_sleeve)
    total = None
    for k in sleeves:
        daily = E.run(pnl, pos_by_sleeve[k])["net"]
        sd = daily.loc[weights_from[0]:weights_from[1]].std()
        if not np.isfinite(sd) or sd <= 0:
            live = daily[daily != 0]
            sd = live.loc[live.index.min(): live.index.min() + pd.Timedelta(days=365)].std()
        w = pos_by_sleeve[k] / sd
        total = w if total is None else total.add(w, fill_value=0)
    return total


def integer_book(frac_full: pd.DataFrame, pnl: pd.DataFrame, target_daily_usd: float,
                 scale_from=("2000", "2014"), universe=PROP_UNIVERSE, hysteresis=0.6):
    """Whole contracts, micros where they exist.

    1  restrict to the universe a 50K account can hold
    2  scale so the FRACTIONAL book has `target_daily_usd` daily volatility,
       using design period data only
    3  convert to micro units and round with hysteresis, so a target hovering
       around 0.5 does not flip in and out every day and pay costs each time
    """
    f = frac_full[universe]
    raw = E.run(pnl[universe], f)["gross"]
    k = target_daily_usd / raw.loc[scale_from[0]:scale_from[1]].std()
    f = f * k
    units, mults, costs = {}, {}, {}
    for sym in universe:
        s = BY[sym]
        if s.micro_mult:
            units[sym] = f[sym] * s.mult / s.micro_mult     # in micro contracts
            mults[sym] = s.micro_mult / s.mult
            costs[sym] = s.rt_cost_micro
        else:
            units[sym] = f[sym]
            mults[sym] = 1.0
            costs[sym] = s.rt_cost
    U = pd.DataFrame(units)
    held = np.zeros(U.shape[1])
    out = np.zeros(U.shape)
    arr = U.fillna(0).to_numpy()
    for i in range(len(arr)):
        tgt = arr[i]
        diff = tgt - held
        move = np.abs(diff) >= hysteresis
        held = np.where(move, np.round(tgt), held)
        out[i] = held
    I = pd.DataFrame(out, index=U.index, columns=U.columns)
    per_unit_pnl = pnl[universe].mul(pd.Series(mults))
    heldlag = I.shift(1).fillna(0)
    gross = (heldlag * per_unit_pnl.fillna(0)).sum(axis=1)
    c = (I.diff().abs().fillna(0) * pd.Series(costs) / 2).sum(axis=1)
    return {"units": I, "daily": pd.DataFrame({"gross": gross, "costs": c,
                                               "net": gross - c}),
            "scale": k, "frac": f}
