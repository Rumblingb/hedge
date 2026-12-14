"""Swing prop account simulator.

Rules are Phidias Premium 50K as sourced 23 September 2026 (phidiaspropfirm.com/rules):
  evaluation   +$4,000 target, $2,500 end of day trailing floor, no daily loss
               limit, no consistency rule
  funded       floor trails until it reaches $50,100, then locks
               payouts every 5 trading days, cap $2,000 per cycle, request needs
               balance >= $52,600, balance after >= $50,100
               30 percent best day consistency, qualifying day >= $150
               split 75, 80, 85, 90 percent, then 100 percent from payout 5

CONSERVATIVE CHOICES WHERE THE RULES ARE NOT PRECISE
  * Phidias trails its floor on REALIZED balance only, which is kinder to a
    holder than marking open profit. A two week tranche book realizes a slice
    every couple of days, so realized and marked equity sit close together.
    This simulator trails on END OF DAY MARKED equity, which is the harsher
    DayTraders style rule. Results here are a floor, not a ceiling, for Phidias.
  * Open losses can liquidate at any time. Only daily closes exist, so the
    breach test uses close equity minus half a day of book volatility as an
    intraday low.
  * The number of $150 qualifying days needed per payout is not published
    precisely. Five per cycle is assumed.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np


@dataclass
class Rules:
    name: str = "Phidias Premium 50K"
    start: float = 50_000.0
    eval_fee: float = 200.0
    target: float = 4_000.0
    dd: float = 2_500.0
    lock_at: float = 50_100.0
    payout_every: int = 5
    request_min: float = 52_600.0
    keep_min: float = 50_100.0
    cap: float = 2_000.0
    consistency: float = 0.30
    qual_day: float = 150.0
    qual_needed: int = 5
    splits: tuple = (0.75, 0.80, 0.85, 0.90, 1.00)
    dll: float | None = None          # daily loss limit, None = no limit


def run_account(daily: np.ndarray, book_sd: float, r: Rules = Rules(),
                max_days: int = 504) -> dict:
    """One account life: evaluation, then funded with payouts, until the floor
    is hit or max_days pass. `daily` is the account's daily net P&L path."""
    eq = r.start
    floor = r.start - r.dd
    peak = eq
    phase = "eval"
    day_pass = None
    paid = 0.0
    n_pay = 0
    cyc_days, cyc_best, cyc_profit, cyc_qual = 0, 0.0, 0.0, 0
    for t, p in enumerate(daily[:max_days]):
        if r.dll is not None and p < -r.dll:
            p = -r.dll                                  # desk flattens the book
        eq += p
        intraday_low = eq - 0.5 * book_sd
        if intraday_low <= floor:
            return {"passed": phase == "funded", "day_pass": day_pass, "paid": paid,
                    "n_pay": n_pay, "dead_day": t, "alive": False}
        # floor trails end of day equity, then locks in the funded phase
        if eq > peak:
            peak = eq
            new_floor = peak - r.dd
            if phase == "funded":
                new_floor = min(new_floor, r.lock_at)
            floor = max(floor, new_floor)
        if phase == "eval":
            if eq - r.start >= r.target:
                phase, day_pass = "funded", t
                eq = r.start                            # funded account starts fresh
                peak, floor = eq, r.start - r.dd
                cyc_days = cyc_qual = 0; cyc_best = cyc_profit = 0.0
            continue
        cyc_days += 1
        cyc_profit += p
        cyc_best = max(cyc_best, p)
        cyc_qual += int(p >= r.qual_day)
        consistent = cyc_profit > 0 and cyc_best <= r.consistency * cyc_profit
        if (cyc_days >= r.payout_every and eq >= r.request_min and consistent
                and cyc_qual >= r.qual_needed):
            gross = min(r.cap, eq - r.keep_min)
            split = r.splits[min(n_pay, len(r.splits) - 1)]
            paid += gross * split
            eq -= gross
            n_pay += 1
            cyc_days = cyc_qual = 0; cyc_best = cyc_profit = 0.0
    return {"passed": phase == "funded", "day_pass": day_pass, "paid": paid,
            "n_pay": n_pay, "dead_day": None, "alive": True}


def block_paths(src: np.ndarray, n_paths: int, length: int, block: int = 10, seed=1):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(length / block))
    starts = rng.integers(0, len(src) - block, size=(n_paths, nb))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n_paths, -1)[:, :length]
    return src[idx]


def summarize(results: list[dict], fee: float) -> dict:
    passed = np.array([x["passed"] for x in results])
    paid = np.array([x["paid"] for x in results])
    dp = np.array([x["day_pass"] for x in results if x["day_pass"] is not None])
    return {"P_pass": passed.mean(),
            "median_days_to_pass": float(np.median(dp)) if len(dp) else np.nan,
            "P_any_payout": float((paid > 0).mean()),
            "mean_paid": float(paid.mean()),
            "median_paid": float(np.median(paid)),
            "p90_paid": float(np.percentile(paid, 90)),
            "EV_net_of_fee": float(paid.mean() - fee),
            "EV_per_fee_dollar": float(paid.mean() / fee)}
