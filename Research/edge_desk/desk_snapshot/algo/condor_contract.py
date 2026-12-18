"""The 0DTE condor journal contract: the fields every condor row carries so different lifecycles can be compared fairly. Research and shadow only, no orders.

Why: Codex's 2 Oct review found the condor P&L is the intrinsic value at the 16:00 cross, which says nothing about an executable pre close exit, assignment of a short ETF option leg,
or the residual share position that follows. A row now says which lifecycle it describes and flags the risks it cannot model.

Fields (all rows, including skipped days):
  exit_mode                  held_to_16_00 (modelled, intrinsic at the close) or pre_close_exit (a closing trade before 16:00; needs real quotes)
  exit_time_et               the time of the exit, 16:00 for a hold
  settlement_style           american_etf_physical (QQQ, SPY: shares are delivered on assignment) or cash_settled_index (SPX, XSP)
  quote_basis                trade_print_modelled (what exists today) or synchronized_bid_ask_with_size (needed before the condor can be called verified)
  fill_basis                 how the credit was set (fixed modelled credit today)
  short_legs_itm_at_close    0, 1 or 2 short legs in the money at the close
  assignment_risk_flag       True when a short leg of an American ETF option is in the money at the close (early or end of day assignment possible)
  residual_share_risk_flag   True when assignment would leave a residual share position and margin use that this model does not carry
  evidence_status            UNVERIFIED until synchronized quotes exist (algo/evidence.py)
  weight_applied             the shadow weight used (0 while unverified: journal only)
The journal only line is algo/data/shadow/condor_journal.csv, appended once per day (idempotent by date).
"""
from __future__ import annotations
import csv, os
from datetime import datetime, timezone

CONTRACT_VERSION = "condor_journal_v2_2026-10-05"
FIELDS = ["exit_mode", "exit_time_et", "settlement_style", "quote_basis", "fill_basis", "short_legs_itm_at_close", "assignment_risk_flag", "residual_share_risk_flag", "evidence_status", "weight_applied"]
COLS = ["date", "status", "why", "S", "short_call", "short_put", "wing", "contracts", "credit_assumed", "settle", "pnl_modelled_gross", "commissions", "max_loss"] + FIELDS + ["contract_version", "captured_at"]
EXIT_MODES = ("held_to_16_00", "pre_close_exit")
STYLES = ("american_etf_physical", "cash_settled_index")


def lifecycle(S=None, kc=None, kp=None, ST=None, exit_mode="held_to_16_00", style="american_etf_physical", quote_basis="trade_print_modelled", weight=0.0, status="UNVERIFIED") -> dict:
    """The lifecycle field set for one day. ST is the 16:00 settlement price of the underlying (None when the day was skipped)."""
    if exit_mode not in EXIT_MODES or style not in STYLES: raise ValueError(f"bad lifecycle {exit_mode} {style}")
    itm = None if ST is None or kc is None or kp is None else int(ST > kc) + int(ST < kp)
    held, american = exit_mode == "held_to_16_00", style == "american_etf_physical"
    flag = bool(itm and held and american)            # a pre close exit closes the legs first (when a real exit fill exists); cash settled index options deliver no shares
    return {"exit_mode": exit_mode, "exit_time_et": "16:00" if held else "before 16:00", "settlement_style": style, "quote_basis": quote_basis,
            "fill_basis": "fixed modelled credit, no quotes" if quote_basis == "trade_print_modelled" else "synchronized bid and ask with size",
            "short_legs_itm_at_close": itm, "assignment_risk_flag": flag, "residual_share_risk_flag": flag, "evidence_status": status, "weight_applied": weight}


def path(base: str) -> str:
    return os.path.join(base, "condor_journal.csv")


def append(base: str | None, rec: dict) -> bool:
    """Append one day to the journal only line. Idempotent by date (the first row for a date wins, nothing is rewritten). Returns True when a row was written."""
    if not base: return False
    os.makedirs(base, exist_ok=True); p = path(base); have = set()
    if os.path.exists(p):
        with open(p, newline="") as f: have = {r["date"] for r in csv.DictReader(f)}
    if rec["date"] in have: return False
    row = {c: rec.get(c, "") for c in COLS}; row["why"] = "; ".join(rec.get("why", [])) if isinstance(rec.get("why"), list) else rec.get("why", "")
    for k, v in (("contracts", rec.get("contracts", rec.get("contracts_would_be"))), ("credit_assumed", rec.get("credit")), ("pnl_modelled_gross", rec.get("pnl_gross"))): row[k] = "" if v is None else v
    row["contract_version"] = CONTRACT_VERSION; row["captured_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fresh = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if fresh: w.writeheader()
        w.writerow(row)
    return True
