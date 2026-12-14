"""Hard safety checks that every order must pass. A failed check blocks the order and is logged.

Switches (files in algo/):
  KILL   if present, nothing is sent, ever (Rajiv or the desk can create it any time)
  ARMED  must exist for any order to be sent; without it the system only plans (dry run)
"""
from __future__ import annotations
import os
import math
from datetime import date, datetime
from algo.log import write

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOW = {"QQQ", "SPY", "GLD", "SLV", "BTC/USD", "BTCUSD"}
MAX_ORDER_PCT = 0.60        # one order may not exceed 60% of equity in notional
MAX_GROSS_X = 2.0           # total notional after orders may not exceed 2x equity
MAX_DAY_LOSS_PCT = 0.03     # no new risk once the account is down 3% on the day
MAX_DATA_AGE_DAYS = 4       # signal data must be this fresh (calendar days)


def armed():
    return os.path.exists(os.path.join(HERE, "ARMED")) and not killed()


def killed():
    return os.path.exists(os.path.join(HERE, "KILL"))


def check_order(o: dict, acct: dict, gross_after: float, data_date: date) -> list[str]:
    """Fail closed on malformed or unvalued inputs before applying the fixed risk caps.

    Quantity orders need price_bound from a trusted current valuation source, and
    notional must conservatively cover qty * price_bound. Callers must reserve
    existing positions and pending orders in gross_after; this function cannot
    establish broker ownership or verify a self supplied quote.
    """
    why = []
    def number(value, label, positive=True):
        try:
            if isinstance(value, bool): raise ValueError
            v = float(value)
            if not math.isfinite(v) or (v <= 0 if positive else v < 0): raise ValueError
            return v
        except (ValueError, TypeError, OverflowError):
            why.append(f"invalid {label}: finite {'positive' if positive else 'nonnegative'} value required")
            return None
    if not isinstance(o, dict) or not isinstance(acct, dict):
        return ["order and account must be dictionaries"]
    eq = number(acct.get("equity"), "equity")
    last = number(acct.get("last_equity"), "last_equity")
    gross = number(gross_after, "gross exposure", positive=False)
    notional = number(o.get("notional"), "order notional")
    if o.get("side") not in ("buy", "sell"): why.append("invalid order side")
    if not isinstance(o.get("symbol"), str) or o["symbol"] not in ALLOW:
        why.append("symbol not on allow list")
    if "adds_risk" in o and not isinstance(o["adds_risk"], bool): why.append("adds_risk must be boolean")
    if "qty" in o:
        qty = number(o["qty"], "quantity")
        bound = number(o.get("price_bound"), "quantity price_bound")
        if qty is not None and bound is not None:
            value = qty * bound
            if not math.isfinite(value): why.append("quantity valuation overflow")
            elif notional is not None and notional < value:
                why.append("order notional understates quantity at price_bound")
    if type(data_date) is not date:
        why.append("signal data_date must be a date")
    else:
        age = (date.today() - data_date).days
        if age < 0: why.append("signal data date is in the future")
        elif age > MAX_DATA_AGE_DAYS: why.append(f"signal data stale ({data_date})")
    if killed(): why.append("KILL switch present")
    if eq is not None and notional is not None and notional > MAX_ORDER_PCT * eq:
        why.append("order notional above 60% of equity")
    if eq is not None and gross is not None and gross > MAX_GROSS_X * eq:
        why.append("gross exposure would exceed 2x equity")
    if o.get("adds_risk", True) and gross is not None and notional is not None and gross < notional:
        why.append("gross exposure does not reserve this order")
    if o.get("adds_risk", True) and eq is not None and last is not None and (eq / last - 1) < -MAX_DAY_LOSS_PCT:
        why.append("account down more than 3% today")
    if acct.get("trading_blocked") or acct.get("account_blocked"): why.append("account blocked")
    write({"step": "guard.check", "order": o, "blocked": why})
    return why
