"""One simulator for several futures prop firms, 50K accounts.

Rules pulled from each firm's help centre and 2026 rule guides on
24 September 2026. Anything a source left vague is marked [interp].

Balances are profit relative to the starting balance (0 = start).
Drawdown floors trail the END OF DAY balance and stop trailing at `lock`.
Like topstep.py, breaches are checked on the end of day balance with any
daily loss limit applied, so real intraday breaches come a little sooner.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable
import numpy as np

MNQ_PT = 2.0


def flat(n):
    return lambda bal: n


@dataclass
class Firm:
    name: str
    fee: float                      # per evaluation attempt
    monthly: bool                   # True: fee again every 21 trading days in evaluation
    target: float
    dd: float
    eval_cons: float | None = None  # best day must be <= cons x profit (target rises)
    eval_min_days: int = 1
    eval_dll: float | None = None
    eval_micros: int = 50
    activation: float = 0.0
    f_dd: float = 2000.0
    f_lock: float = 100.0           # floor stops at start + f_lock
    f_dll: float | None = None
    f_scale: Callable = field(default_factory=lambda: flat(50))
    pay_mode: str = "wins"          # wins | daily | every10
    win_n: int = 5
    win_min: float = 150.0
    caps: tuple = (2000.0,)         # cap per request by payout number, last repeats
    pct: float = 1.0                # max share of profit per request
    keep: float = 0.0               # profit the firm makes you leave in
    min_req_profit: float = 0.0     # profit needed before any request
    min_pay: float = 125.0
    split: float = 0.9
    f_cons: float | None = None     # best day since last payout <= cons x cycle profit
    floor_after_pay: float | None = None   # Topstep: floor set to 0 after a payout
    max_accounts: int = 5
    note: str = ""


def _contracts(risk_usd, risk_pts, cap):
    return int(min(cap, risk_usd // max(1e-9, risk_pts * MNQ_PT)))


OWN_DLL = None      # optional self imposed daily stop, set by the runner


def day_pnl(trades, risk_usd, cap, dll):
    if OWN_DLL is not None:
        dll = OWN_DLL if dll is None else min(dll, OWN_DLL)
    tot, n = 0.0, 0
    for p, r in trades:
        c = _contracts(risk_usd, r, cap)
        if c < 1:
            continue
        tot += p * MNQ_PT * c; n += 1
        if dll is not None and tot <= -dll:
            return -dll, n
    return tot, n


def run_eval(f: Firm, tbd, risk, i0, end):
    bal, floor, peak, best, days = 0.0, -f.dd, 0.0, 0.0, 0
    fees = f.fee
    for i in range(i0, end):
        if f.monthly and (i - i0) > 0 and (i - i0) % 21 == 0:
            fees += f.fee
        p, n = day_pnl(tbd.get(i, []), risk, f.eval_micros, f.eval_dll)
        bal += p; days += int(n > 0)
        if bal <= floor:
            return False, i + 1, fees
        best = max(best, p)
        tgt = f.target if f.eval_cons is None else max(f.target, best / f.eval_cons)
        if bal > peak:
            peak = bal; floor = min(max(floor, peak - f.dd), 0.0)
        if bal >= tgt and days >= f.eval_min_days:
            return True, i + 1, fees
    return False, end, fees


def run_funded(f: Firm, tbd, risk, own_buffer, i0, end):
    bal, floor, peak = 0.0, -f.f_dd, 0.0
    paid, n_pay = [], 0
    wins, cyc_net, cyc_best, last_pay = 0, 0.0, 0.0, i0
    for i in range(i0, end):
        cap_c = f.f_scale(bal)
        p, n = day_pnl(tbd.get(i, []), risk, cap_c, f.f_dll)
        bal += p
        if bal <= floor:
            return paid, i + 1
        if bal > peak:
            peak = bal; floor = min(max(floor, peak - f.f_dd), f.f_lock)
        cyc_net += p; cyc_best = max(cyc_best, p); wins += int(p >= f.win_min)
        if f.pay_mode == "wins":
            ok = wins >= f.win_n and cyc_net > 0
        elif f.pay_mode == "daily":
            ok = True
        else:                                   # every10: 14 calendar days
            ok = i - last_pay >= 10
        if f.f_cons is not None and cyc_net > 0:
            ok = ok and cyc_best <= f.f_cons * cyc_net
        ok = ok and bal >= f.min_req_profit
        if ok:
            cap = f.caps[min(n_pay, len(f.caps) - 1)]
            amt = min(cap, f.pct * max(bal - (f.keep if f.pay_mode == "every10" else 0.0), 0.0),
                      bal - max(f.keep, own_buffer))
            if amt >= f.min_pay:
                bal -= amt
                paid.append((i, amt * f.split)); n_pay += 1
                wins, cyc_net, cyc_best, last_pay = 0, 0.0, 0.0, i
                if f.floor_after_pay is not None:
                    floor = max(floor, f.floor_after_pay)
                peak = bal
    return paid, end


def run_fleet(f: Firm, tbd, risk, own_buffer, horizon=252, stagger=5, max_evals=None, n_accounts=None):
    n_acc = n_accounts or f.max_accounts
    fees, paid_total, n_pay, n_eval = 0.0, 0.0, 0, 0
    for a in range(n_acc):
        i = a * stagger
        while i < horizon:
            if max_evals is not None and n_eval >= max_evals:
                break
            n_eval += 1
            ok, i, fe = run_eval(f, tbd, risk, i, horizon)
            fees += fe
            if not ok:
                continue
            fees += f.activation
            pays, i = run_funded(f, tbd, risk, own_buffer, i, horizon)
            for _, amt in pays:
                paid_total += amt; n_pay += 1
    return {"net": paid_total - fees, "paid": paid_total, "fees": fees,
            "evals": n_eval, "payouts": n_pay}


# ------------------------------------------------------------ the firms --
def topstep_scale(bal):             # [interp] 2 lots to $1,500, 3 lots to $2,000, then 5
    return 20 if bal < 1500 else (30 if bal < 2000 else 50)


def tradeify_select_scale(bal):     # [interp] 2 minis until $2,000 profit, then 4
    return 20 if bal < 2000 else 40


FIRMS = [
    Firm("Topstep 50K (no activation fee path)", fee=95, monthly=True, target=3000, dd=2000,
         eval_cons=0.55 * 3000 / 3000, eval_dll=1000, eval_micros=50,
         f_dd=2000, f_lock=0.0, f_dll=1000, f_scale=topstep_scale, pay_mode="wins",
         win_n=5, win_min=150, caps=(4000,), pct=0.5, min_pay=125, split=0.9,
         floor_after_pay=0.0, max_accounts=5,
         note="consistency: best day <= 55% of target, modelled as target >= best/0.55"),
    Firm("FundedNext Flex 50K", fee=79.99, monthly=False, target=2500, dd=1500, eval_cons=0.40,
         eval_micros=30, f_dd=1500, f_lock=100, pay_mode="wins", win_n=5, win_min=200,
         caps=(1500,), pct=0.5, min_pay=100, split=0.8, max_accounts=5, f_scale=flat(30)),
    Firm("FundedNext Legacy 50K", fee=149.99, monthly=False, target=3000, dd=2000, eval_cons=0.40,
         eval_micros=30, f_dd=2000, f_lock=100, pay_mode="wins", win_n=5, win_min=200,
         caps=(6000,), pct=0.5, min_pay=100, split=0.8, max_accounts=5, f_scale=flat(50)),
    Firm("Tradeify Select Flex 50K", fee=165, monthly=False, target=3000, dd=2000, eval_cons=0.40,
         eval_min_days=3, eval_micros=40, f_dd=2000, f_lock=100, pay_mode="wins", win_n=5,
         win_min=150, caps=(2500,), pct=0.5, min_pay=250, split=0.9, max_accounts=5,
         f_scale=tradeify_select_scale),
    Firm("Tradeify Growth 50K", fee=145, monthly=False, target=3000, dd=2000, eval_dll=1250,
         eval_micros=40, f_dd=2000, f_lock=100, f_dll=1250, pay_mode="wins", win_n=5, win_min=150,
         caps=(1500, 2000, 2500, 3000), min_req_profit=3000, keep=2100, min_pay=500, split=0.9,
         f_cons=0.35, max_accounts=5, f_scale=flat(40)),
    Firm("MFFU Rapid EOD 50K", fee=157, monthly=False, target=3000, dd=2000, eval_cons=0.30,
         eval_min_days=4, eval_micros=30, f_dd=2000, f_lock=100, pay_mode="daily",
         caps=(10_000,), keep=2100, min_pay=500, split=0.9, max_accounts=3, f_scale=flat(30)),
    Firm("MFFU Pro 50K", fee=114, monthly=True, target=3000, dd=2000, eval_cons=0.50,
         eval_min_days=2, eval_micros=30, f_dd=2000, f_lock=100, pay_mode="every10",
         caps=(100_000,), pct=0.6, keep=2100, min_pay=1000, split=0.8, max_accounts=5,
         f_scale=flat(30)),
]
