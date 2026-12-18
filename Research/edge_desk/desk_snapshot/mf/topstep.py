"""Topstep 50K payout engine, exact published mechanics (help.topstep.com, 24 Sept 2026).

COMBINE   target $3,000; max loss $2,000 trailing on end of day balance, locks at
          the start balance; daily loss limit $1,000 (chosen at checkout, which is
          what doubles the payout caps); 55 percent consistency: if the best day
          exceeds 55 percent of the target, the target rises to best day / 0.55.
XFA STD   balance starts at $0, floor at -$2,000 trailing end of day, locks at $0.
          Payout: 5 winning days of $150 or more, positive net since last payout,
          up to 50 percent of balance, capped at $4,000 (with DLL). The request day
          does not count toward the next five. After a payout the floor is $0 for
          good. Split 90/10. Minimum $125.
XFA CONS  same floor; payout after 3 trading days with a trade, if the largest day is
          at most 40 percent of net profit since the last payout; cap $6,000 (DLL).
FLEET     at most 5 XFAs at once. A failed account is replaced by buying a new
          Combine. Combine price is NOT settled from public pages in this pass,
          so it is a parameter with a sensitivity range.

User policy knobs, all explicit:
  risk_usd     dollars risked per trade, turned into whole MNQ contracts
  buffer       never withdraw below this balance
  week_lock    once a payout is requested, stop trading until next week
  path         "standard" or "consistency"
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

MNQ_PT = 2.0


@dataclass
class Policy:
    risk_usd: float = 300.0
    buffer: float = 1500.0
    week_lock: bool = True
    path: str = "standard"
    combine_fee: float = 95.0          # per attempt; sensitivity 49 to 165
    max_contracts: int = 50
    target: float = 3000.0      # Combine profit target
    mll: float = 2000.0         # maximum loss limit
    dll: float = 1000.0         # daily loss limit chosen at checkout
    cap_std: float = 4000.0     # Standard payout cap with DLL
    cap_cons: float = 6000.0    # Consistency payout cap with DLL


SIZES = {  # help.topstep.com, 24 Sept 2026
    "50K": dict(target=3000.0, mll=2000.0, dll=1000.0, cap_std=4000.0, cap_cons=6000.0, max_contracts=50),
    "100K": dict(target=6000.0, mll=3000.0, dll=2000.0, cap_std=6000.0, cap_cons=8000.0, max_contracts=100),
    "150K": dict(target=9000.0, mll=4500.0, dll=3000.0, cap_std=10000.0, cap_cons=12000.0, max_contracts=150),
}


def day_pnl_usd(trades_by_day: dict, day, policy: Policy) -> tuple[float, int]:
    """Dollar P&L for one day, stopping at the $1,000 daily loss limit."""
    tot, n = 0.0, 0
    for pnl_pts, risk_pts in trades_by_day.get(day, []):
        c = int(min(policy.max_contracts, policy.risk_usd // max(1e-9, risk_pts * MNQ_PT)))
        if c < 1:
            continue
        tot += pnl_pts * MNQ_PT * c
        n += 1
        if tot <= -policy.dll:
            tot = -policy.dll
            break
    return tot, n


def run_combine(days, tbd, pol: Policy, i0: int):
    """Returns (passed, index_after)."""
    bal, floor, peak, target, best = 0.0, -pol.mll, 0.0, pol.target, 0.0
    for i in range(i0, len(days)):
        p, n = day_pnl_usd(tbd, days[i], pol)
        bal += p
        if bal <= floor:
            return False, i + 1
        if p > best:
            best = p
            target = max(pol.target, best / 0.55)
        if bal > peak:
            peak = bal
            floor = min(max(floor, peak - pol.mll), 0.0)
        if bal >= target:
            return True, i + 1
    return False, len(days)


def run_xfa(days, tbd, pol: Policy, i0: int, weeks):
    """Returns (list of (day_index, net_paid), index_when_dead_or_end)."""
    bal, floor, peak = 0.0, -pol.mll, 0.0
    locked = False
    paid = []
    win_days, cyc_days, cyc_net, cyc_best = 0, 0, 0.0, 0.0
    lock_week = None
    for i in range(i0, len(days)):
        if pol.week_lock and lock_week is not None and weeks[i] == lock_week:
            continue
        p, n = day_pnl_usd(tbd, days[i], pol)
        bal += p
        if bal <= floor:
            return paid, i + 1
        if not locked and bal > peak:
            peak = bal
            floor = max(floor, peak - pol.mll)
            if floor >= 0.0:
                floor, locked = 0.0, True
        if n > 0:
            cyc_days += 1
        cyc_net += p
        cyc_best = max(cyc_best, p)
        win_days += int(p >= 150.0)
        if pol.path == "standard":
            eligible = win_days >= 5 and cyc_net > 0
            cap = pol.cap_std
        else:
            eligible = cyc_days >= 3 and cyc_net > 0 and cyc_best <= 0.40 * cyc_net
            cap = pol.cap_cons
        if eligible:
            amt = min(cap, 0.5 * bal, bal - pol.buffer)
            if amt >= 125.0:
                bal -= amt
                paid.append((i, amt * 0.90))
                floor, locked = 0.0, True           # floor resets to $0 for good
                win_days = cyc_days = 0
                cyc_net = cyc_best = 0.0
                lock_week = weeks[i]
    return paid, len(days)


def run_fleet(days, tbd, pol: Policy, weeks, n_accounts=5, horizon_days=252,
              stagger=5, start=0, max_combines=None):
    """Up to n_accounts running in parallel, each looping Combine -> XFA -> fail
    -> new Combine, staggered by `stagger` trading days. Returns totals."""
    end = min(len(days), start + horizon_days)
    fees, paid_total, n_pay, n_combines, first_pay = 0.0, 0.0, 0, 0, None
    timeline = []
    for a in range(n_accounts):
        i = start + a * stagger
        while i < end:
            if max_combines is not None and n_combines >= max_combines:
                break
            fees += pol.combine_fee; n_combines += 1
            ok, i = run_combine(days[:end], tbd, pol, i)
            if not ok:
                continue
            pays, i = run_xfa(days[:end], tbd, pol, i, weeks)
            for di, amt in pays:
                paid_total += amt; n_pay += 1
                timeline.append((di, amt))
    timeline.sort()
    cum, t100 = 0.0, None
    for di, amt in timeline:
        cum += amt
        if t100 is None and cum - fees >= 100_000:
            t100 = di - start
    return {"paid": paid_total, "fees": fees, "net": paid_total - fees,
            "payouts": n_pay, "combines": n_combines,
            "days_to_100k_net": t100}
