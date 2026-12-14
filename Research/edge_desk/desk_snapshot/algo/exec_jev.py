"""Jev execution adapter (SHADOW ONLY until Rajiv provides a key and approves).

Jev (TypeSafe decision model) is the planned fast execution layer. No key or API documentation is on this Mac,
so this adapter records what it WOULD send, with timings, and refuses to call any endpoint unless:
  - JEV_API_KEY and JEV_ENDPOINT are in the environment, AND
  - algo/ARMED exists and algo/KILL does not, AND
  - the edge passes the 85% confidence gate (algo/confidence.py), AND
  - JEV_MODE=paper (live is not supported here).
Every decision is logged to algo/logs/.
"""
from __future__ import annotations
import os, time
from algo.log import write
from algo import guard, confidence


def route(order: dict) -> dict:
    t0 = time.perf_counter()
    ok_conf = confidence.allowed(order.get("edge", ""))
    have_key = bool(os.environ.get("JEV_API_KEY") and os.environ.get("JEV_ENDPOINT"))
    mode = os.environ.get("JEV_MODE", "shadow")
    reasons = []
    if not ok_conf: reasons.append("below 85% edge confidence or edge not allowed by BOOK status")
    if not have_key: reasons.append("no Jev key or endpoint")
    if not guard.armed(): reasons.append("not armed")
    if mode != "paper": reasons.append(f"mode {mode}")
    decision = "SHADOW" if reasons else "SEND_PAPER"
    rec = {"step": "jev.route", "order": order, "decision": decision, "reasons": reasons,
           "ms": round((time.perf_counter() - t0) * 1000, 1)}
    if decision == "SEND_PAPER":
        # Intentionally not implemented: the Jev API contract is unknown. Fail closed.
        rec["decision"] = "SHADOW"; rec["reasons"].append("Jev API contract not implemented yet")
    write(rec)
    return rec
