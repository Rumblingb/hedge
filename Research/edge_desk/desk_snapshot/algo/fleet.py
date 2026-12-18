"""Fleet manager: the expansion engine for the multi shot bet. SHADOW ONLY.

Goal: "when I give you API and accounts, the system takes our multi shot bet: we start with one and keep expanding with each payout."
This module is the planner. It reads files only. It never imports a broker, never calls a network, never reads a key, never sends or cancels an order.
Going live is Rajiv's own action (keys in his environment, his algo/ARMED file, his ladder_human.json entries and the per account enabled flag).

  python3 -m algo.fleet status                              one screen summary
  python3 -m algo.fleet plan                                rewrite desk/FLEET.md (the blackbox close phase does this)
  python3 -m algo.fleet record-payout ACCOUNT AMOUNT DATE   append to algo/data/payouts.csv and the fleet ledger
  python3 -m algo.fleet record-fee ACCOUNT AMOUNT DATE      append to the fleet ledger (add --own when it came from your own money, not the fee fund)
  python3 -m algo.fleet record-fail ACCOUNT DATE            an account failed (the pause rule reads these)
  python3 -m algo.fleet record-deposit ACCOUNT AMOUNT DATE  you moved money into the Alpaca account
  python3 -m algo.fleet simulate                            24 month Monte Carlo of the whole fleet, writes desk/FLEET_SIM.md
  python3 -m algo.fleet simulate --payouts file.csv         replay a payout list through the expansion policy only

Inputs a person controls: algo/data/accounts.json (hand typed, extra optional fields below), algo/data/fleet_policy.json (the numbers),
algo/data/payouts.csv and algo/data/fleet_ledger.csv (typed through the record commands), algo/data/ladder_human.json (Rajiv only).
Extra optional accounts.json fields read here (algo/accounts.py ignores them): status (planned, combine, active, passed, failed, closed), size ("50K"),
high_water, trailing_floor, daily_loss_limit, risk_per_trade, strategies (list of rule names), fleet_type ("TOPSTEP_LIVE" for a Live Funded account), day_pnl, day_losses (today, typed).
"""
from __future__ import annotations
import csv, json, math, os, re, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
COMBINE, XFA, LIVE, ALPACA, IBKR = "TOPSTEP_COMBINE", "TOPSTEP_XFA", "TOPSTEP_LIVE", "ALPACA", "IBKR"
TYPES = (COMBINE, XFA, LIVE, ALPACA, IBKR)
TOPSTEP = (COMBINE, XFA, LIVE)
TYPE_MAP = {"topstep_combine": COMBINE, "topstep_xfa": XFA, "topstep_live": LIVE, "alpaca_paper": ALPACA, "alpaca_live": ALPACA, "ibkr": IBKR}
STATUSES = ("planned", "combine", "active", "passed", "failed", "closed")
STARTED = ("combine", "active", "passed")
STAGE_RANK = {"IDEA": 0, "TESTED": 1, "WATCH": 2, "PAPER": 3, "SMALL_LIVE": 4, "FULL": 5}
LEDGER_COLS = ["date", "kind", "account", "amount", "note", "source"]
LEDGER_KINDS = ("payout", "fee", "fail", "deposit")

# The 12 rule risk parity row of 1 Oct 2026 from the r27 walk forward test (P2, research only). Used only when the series file is missing.
R27_P2_OCT_2026 = {"IBS_MULTI": 0.0835, "IBS_QQQ": 0.0384, "TURN_OF_MONTH": 0.1074, "BTC_TREND": 0.0172, "SPY_NEG_GAMMA_5D": 0.031, "SPY_OVERNIGHT_DIP": 0.0999,
                   "IWM_OVERNIGHT_DIP": 0.0615, "monday_rebound_qqq": 0.1755, "GLD_DONCHIAN55": 0.0501, "OVERNIGHT_QQQ": 0.0338, "tlt_monthend_lastday": 0.2313, "NOISE_NQ": 0.0705}

_GEN = "per the frozen spec in algo/genie_edges.py"
DEFAULT_POLICY = {
    "version": 1, "status": "DRAFT for Rajiv to review. Everything ships in SHADOW.",
    "start": {"topstep_combines": 1, "topstep_size": "50K", "alpaca": "paper"},
    "expansion": {"combine_fee_usd": None, "combine_fee_note": "null means use combine_fee_unit_usd from capital_policy.json (a placeholder until set from your Topstep invoices)",
                  "spare_attempts": 1, "max_active_express": 5, "pending_combines_count_toward_cap": True,
                  "pause_after_failures": 2, "pause_window_days": 30, "governor_floor": 1.0},
    "topstep": {"local_only": False,
                "local_only_note": ("Topstep prohibits API orders from a VPS, VPN or remote server, and ProjectX cannot trade Live Funded accounts. Set local_only to true only after Topstep confirms "
                                    "your exact setup in writing (desk/TOPSTEP-QUESTIONS-20261002.md) and only when the software runs on your own personal device. TOPSTEP_LIVE accounts are always manual tickets."),
                "flat_by_et": "15:55",
                "sizes": {"50K": {"mll": 2000.0, "dll": 1000.0, "target": 3000.0, "cap_std": 4000.0}}},
    "sizing": {"risk_pct_of_drawdown": 0.15, "mnq_point_value": 2.0, "max_contracts_mnq": 2, "internal_daily_stop_pct_of_dll": 0.5, "max_losses_per_day": 2, "risk_fraction_of_room": 0.5,
               "fallback_stop_points": 100.0},
    "live_gate": {"small_live_size_factor": 0.5, "full_size_factor": 1.0},
    "rules": {
        "NOISE_NQ": {"venue": "topstep", "kind": "intraday", "symbols": ["MNQ"], "topstep_legal": True, "sizing_stop_pct": 0.004, "universe_size": 1,
                     "entry": "NQ noise area breakout, checked every 30 minutes from 10:00 to 15:30 ET: long above the upper band, short below the lower band",
                     "exit": "flat by 15:55 ET at the latest (the rule exit)"},
        "NOISE_STOP05": {"venue": "topstep", "kind": "intraday", "symbols": ["MNQ"], "topstep_legal": True, "sizing_stop_pct": 0.004, "universe_size": 1,
                         "entry": "same as NOISE_NQ", "exit": "stop at 0.5 band width checked every minute, otherwise flat by 15:55 ET"},
        "IBS_MULTI": {"venue": "alpaca", "kind": "daily", "symbols": ["QQQ", "SPY", "IWM", "DIA", "EFA", "EWJ", "EWG", "EWU", "EEM"], "universe_size": 9,
                      "entry": "buy at the next open when RSI(2) < 10 and IBS < 0.25 at the close", "exit": "sell at the close of the first session with RSI(2) above 50"},
        "IBS_QQQ": {"venue": "alpaca", "kind": "daily", "symbols": ["QQQ"], "universe_size": 1,
                    "entry": "buy at the close when RSI(2) < 10 and IBS < 0.25", "exit": "sell at the close when RSI(2) is above 50"},
        "TURN_OF_MONTH": {"venue": "alpaca", "kind": "daily", "symbols": ["SPY"], "universe_size": 1, "entry": "turn of the month window " + _GEN, "exit": "time exit " + _GEN},
        "BTC_TREND": {"venue": "alpaca", "kind": "daily", "symbols": ["BTC/USD"], "universe_size": 1, "entry": "long while BTC closes above its 100 day average", "exit": "flat when it closes below"},
        "SPY_NEG_GAMMA_5D": {"venue": "alpaca", "kind": "daily", "symbols": ["SPY"], "universe_size": 1, "entry": "negative gamma window " + _GEN, "exit": "5 day time exit " + _GEN},
        "SPY_OVERNIGHT_DIP": {"venue": "alpaca", "kind": "daily", "symbols": ["SPY"], "universe_size": 1, "entry": "overnight dip " + _GEN, "exit": "time exit " + _GEN},
        "IWM_OVERNIGHT_DIP": {"venue": "alpaca", "kind": "daily", "symbols": ["IWM"], "universe_size": 1, "entry": "overnight dip " + _GEN, "exit": "time exit " + _GEN},
        "monday_rebound_qqq": {"venue": "alpaca", "kind": "daily", "symbols": ["QQQ"], "universe_size": 1, "entry": "Monday rebound " + _GEN, "exit": "time exit " + _GEN},
        "GLD_DONCHIAN55": {"venue": "alpaca", "kind": "daily", "symbols": ["GLD"], "universe_size": 1, "entry": "55 day Donchian breakout " + _GEN, "exit": "channel exit " + _GEN},
        "OVERNIGHT_QQQ": {"venue": "alpaca", "kind": "daily", "symbols": ["QQQ"], "universe_size": 1, "entry": "overnight hold " + _GEN, "exit": "sell at the next open"},
        "tlt_monthend_lastday": {"venue": "alpaca", "kind": "daily", "symbols": ["TLT"], "universe_size": 1, "entry": "month end last day " + _GEN, "exit": "time exit " + _GEN},
    },
    "alpaca": {"book_rules": ["IBS_MULTI", "IBS_QQQ", "TURN_OF_MONTH", "BTC_TREND", "SPY_NEG_GAMMA_5D", "SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP", "monday_rebound_qqq",
                              "GLD_DONCHIAN55", "OVERNIGHT_QQQ", "tlt_monthend_lastday"],
               "scale": 1.0, "lookback_days": 756, "min_days": 252, "shrink": 0.4, "series_file": "book_true_series.parquet", "weights_file": "fleet_weights.json",
               "fallback_weights": R27_P2_OCT_2026,
               "note": "risk parity on a shrunk correlation matrix (r27 method P2), recomputed once a month from the series file, NOISE_NQ left out because it is a futures rule. Weights sum to 1: each rule's notional is its weight times the account equity."},
}


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def policy_path() -> str: return os.path.join(data_dir(), "fleet_policy.json")
def ledger_path() -> str: return os.path.join(data_dir(), "fleet_ledger.csv")
def status_path() -> str: return os.path.join(data_dir(), "fleet_status.json")
def out_dir() -> str: return data_dir() if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk")


def _num(x, default=None):
    try:
        if isinstance(x, bool): return default
        v = float(x)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError): return default


def _merge(base, user):
    out = json.loads(json.dumps(base))
    for k, v in (user or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and k not in ("rules", "fallback_weights", "sizes"): out[k] = _merge(out[k], v)
        else: out[k] = v
    return out


def ensure_policy() -> bool:
    """Create the policy once. Never overwrites a file a person has edited."""
    if os.path.exists(policy_path()): return False
    os.makedirs(data_dir(), exist_ok=True)
    with open(policy_path(), "w") as f: json.dump(DEFAULT_POLICY, f, indent=1)
    return True


def load_policy() -> dict:
    """{"policy": dict, "valid": bool, "problems": [...]}. An invalid policy blocks every purchase step until a person fixes it."""
    ensure_policy(); problems = []
    try: user = json.load(open(policy_path()))
    except (OSError, ValueError) as e: return {"policy": json.loads(json.dumps(DEFAULT_POLICY)), "valid": False, "problems": [f"fleet_policy.json unreadable ({type(e).__name__})"]}
    pol = _merge(DEFAULT_POLICY, user); ex, sz = pol["expansion"], pol["sizing"]
    if not (isinstance(ex["max_active_express"], int) and 1 <= ex["max_active_express"] <= 5): problems.append("expansion.max_active_express must be a whole number from 1 to 5 (the desk never runs more than 5)")
    if not (isinstance(ex["spare_attempts"], int) and ex["spare_attempts"] >= 0): problems.append("expansion.spare_attempts must be a whole number, 0 or more")
    if not (isinstance(ex["pause_after_failures"], int) and ex["pause_after_failures"] >= 1 and _num(ex["pause_window_days"], 0) > 0): problems.append("expansion pause settings must be positive")
    if ex["combine_fee_usd"] is not None and not (_num(ex["combine_fee_usd"], 0) > 0): problems.append("expansion.combine_fee_usd must be null or above 0")
    if not (0 < _num(sz["risk_pct_of_drawdown"], 0) <= 0.5 and _num(sz["mnq_point_value"], 0) > 0 and isinstance(sz["max_contracts_mnq"], int) and sz["max_contracts_mnq"] >= 1): problems.append("sizing: need 0 < risk_pct_of_drawdown <= 0.5, a point value and max_contracts_mnq of 1 or more")
    if not (0 < _num(sz["internal_daily_stop_pct_of_dll"], 0) <= 1): problems.append("sizing.internal_daily_stop_pct_of_dll must be above 0 and at most 1")
    for name, s in pol["topstep"]["sizes"].items():
        if not all(_num(s.get(k), 0) > 0 for k in ("mll", "dll", "target")): problems.append(f"topstep.sizes.{name} needs mll, dll and target above 0")
    return {"policy": pol, "valid": not problems, "problems": problems}


def fee_of(policy: dict, cap_policy: dict) -> float:
    f = _num(policy["expansion"].get("combine_fee_usd"))
    return float(f if f else cap_policy.get("combine_fee_unit_usd", 100.0))


# ------------------------------------------------------------------ ledger
def load_ledger(path: str | None = None) -> dict:
    """{"rows": [...], "problems": [...]}. A bad line is reported and ignored, never fixed."""
    p = path or ledger_path(); rows, problems = [], []
    if not os.path.exists(p): return {"rows": rows, "problems": problems}
    with open(p, newline="") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            if not any((v or "").strip() for v in r.values()): continue
            try:
                d = date.fromisoformat((r.get("date") or "").strip()); kind = (r.get("kind") or "").strip().lower(); acct = (r.get("account") or "").strip()
                amt = float((r.get("amount") or "0").replace(",", "") or 0)
                if kind not in LEDGER_KINDS: raise ValueError(f"kind must be one of {', '.join(LEDGER_KINDS)}")
                if not acct: raise ValueError("account is empty")
                if kind != "fail" and not (amt > 0 and math.isfinite(amt)): raise ValueError("amount must be above 0")
            except (ValueError, TypeError) as e: problems.append(f"fleet_ledger.csv line {n}: {e}"); continue
            rows.append({"date": d, "kind": kind, "account": acct, "amount": amt, "note": (r.get("note") or "").strip(), "source": (r.get("source") or "fund").strip().lower() or "fund"})
    return {"rows": sorted(rows, key=lambda x: (x["date"], x["kind"], x["account"])), "problems": problems}


def _append_csv(path: str, cols: list, row: dict):
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(cols)
        w.writerow([row.get(c, "") for c in cols])


def append_ledger(kind: str, account: str, amount: float, day: date, note: str = "", source: str = "fund", path: str | None = None):
    _append_csv(path or ledger_path(), LEDGER_COLS, {"date": day.isoformat(), "kind": kind, "account": account, "amount": f"{amount:.2f}", "note": note, "source": source})


# ------------------------------------------------------------------ accounts
def parse_accounts(raw: dict | None, ledger_rows: list, payout_rows: list, policy: dict) -> dict:
    """Turn the hand typed accounts.json into fleet accounts. A typing mistake is a problem, never silently repaired."""
    out, problems, seen = [], [], set(); sizes = policy["topstep"]["sizes"]
    failed = {r["account"]: r["date"] for r in ledger_rows if r["kind"] == "fail"}
    for i, a in enumerate((raw or {}).get("accounts") or []):
        name = str(a.get("name") or f"account_{i}")
        if name in seen: problems.append(f"{name}: duplicate name"); continue
        seen.add(name); override = str(a.get("fleet_type") or "").upper(); bt = a.get("type")
        typ = override if override in TYPES else TYPE_MAP.get(bt) or (str(bt).upper() if str(bt).upper() in TYPES else None)
        if typ is None: problems.append(f"{name}: type {bt!r} is not one the fleet knows"); continue
        status = str(a.get("status") or "planned").lower()
        if status not in STATUSES: problems.append(f"{name}: status must be one of {', '.join(STATUSES)}"); status = "planned"
        if name in failed: status = "failed"
        size = str(a.get("size") or ("50K" if typ in TOPSTEP else "")).upper()
        sz = sizes.get(size) if typ in TOPSTEP else None
        if typ in TOPSTEP and sz is None: problems.append(f"{name}: size {size!r} is not in fleet_policy.json topstep.sizes, so it cannot be sized")
        bal = _num(a.get("balance"), 0.0); hw = _num(a.get("high_water"), bal); floor = _num(a.get("trailing_floor"))
        if floor is None and sz and status in ("combine", "active", "passed") and hw: floor = hw - sz["mll"]
        room = _num(a.get("loss_room"), 0.0)
        if not room and floor is not None and bal: room = max(0.0, bal - floor)
        if not room and sz and status in ("combine", "active"): room = sz["mll"]
        caps = {str(k).upper(): _num(v, 0) for k, v in (a.get("contract_caps") or {}).items()}
        strat = a.get("strategies"); strat = [str(s) for s in strat] if isinstance(strat, list) and strat else None
        out.append({"name": name, "type": typ, "base_type": bt, "mode": "live" if bt == "alpaca_live" else "paper", "size": size, "status": status, "enabled": bool(a.get("enabled")),
                    "balance": bal, "high_water": hw, "floor": floor, "loss_room": room, "dll": _num(a.get("daily_loss_limit"), sz["dll"] if sz else 0.0),
                    "risk_per_trade": _num(a.get("risk_per_trade")), "strategies": strat, "contract_caps": caps, "day_pnl": _num(a.get("day_pnl"), 0.0), "day_losses": int(_num(a.get("day_losses"), 0)),
                    "failed_on": failed.get(name), "notes": str(a.get("notes", "")),
                    "payouts": sum(r["amount"] for r in payout_rows if r["account"] == name), "fees_paid": sum(r["amount"] for r in ledger_rows if r["kind"] == "fee" and r["account"] == name)})
    return {"accounts": out, "problems": problems}


# ------------------------------------------------------------------ money: the payout split, fee fund and reserve
def money(cap_policy: dict, payout_rows: list, ledger_rows: list) -> dict:
    """Every recorded payout split with capital_policy.json (the same function algo/capital.py uses). payouts.csv is the one source of payouts, the ledger only holds fees, failures and deposits."""
    from algo import capital
    al = capital.allocations(cap_policy, payout_rows); t = al["totals"]
    fund_fees = sum(r["amount"] for r in ledger_rows if r["kind"] == "fee" and r["source"] != "own")
    own_fees = sum(r["amount"] for r in ledger_rows if r["kind"] == "fee" and r["source"] == "own")
    deposits = sum(r["amount"] for r in ledger_rows if r["kind"] == "deposit")
    alpaca_alloc = t["alpaca_core"] + t["alpaca_tilts"]
    return {"payouts_total": al["amount"], "reserve": t["reserve"], "reserve_target": float(cap_policy["reserve_target_usd"]), "fee_fund_in": t["new_combine_fees"], "fee_fund_spent": fund_fees,
            "fee_fund": t["new_combine_fees"] - fund_fees, "own_fees": own_fees, "fees_total": fund_fees + own_fees, "alpaca_core": t["alpaca_core"], "alpaca_tilts": t["alpaca_tilts"],
            "alpaca_alloc": alpaca_alloc, "deposits": deposits, "deposit_due": alpaca_alloc - deposits, "net_cash": al["amount"] - fund_fees - own_fees}


# ------------------------------------------------------------------ the expansion policy
def decide_expansion(accounts: list, fund: float, fee: float, failure_dates: list, today: date, governor, policy: dict, policy_problems: list | None = None) -> dict:
    """The one purchase decision. Pure: no files, no network.
    Start with exactly one Topstep combine (own money). After that buy the next combine only when the fee fund covers the fee plus the spare attempts, fewer than max_active_express
    Express accounts are active (a combine in progress counts too, since passing it would add an Express account), expansion is not paused (2 failures in 30 days, or the desk
    drawdown governor below 1.0, or unknown) and the policy file is valid."""
    ex = policy["expansion"]; blocked = list(policy_problems or [])
    tops = [a for a in accounts if a["type"] in (COMBINE, XFA, LIVE)]
    ever = any(a["status"] != "planned" for a in tops) or bool(failure_dates)
    active_x = sum(1 for a in accounts if a["type"] == XFA and a["status"] == "active")
    pending = sum(1 for a in accounts if a["type"] == COMBINE and a["status"] == "combine")
    cap = int(ex["max_active_express"]); slots = cap - active_x - (pending if ex["pending_combines_count_toward_cap"] else 0)
    n_names = sum(1 for a in tops if a["type"] in (COMBINE, XFA)); window = int(_num(ex["pause_window_days"], 30)); need = int(ex["pause_after_failures"])
    recent = sorted(d for d in failure_dates if timedelta(0) <= (today - d) < timedelta(days=window))
    paused_until = None
    if len(recent) >= need:
        paused_until = recent[-need] + timedelta(days=window)
        blocked.append(f"expansion paused: {len(recent)} accounts failed in the last {window} days ({', '.join(str(d) for d in recent)}); resumes on {paused_until}")
    if governor is None: blocked.append("the desk drawdown governor is unknown (no shadow book data), so expansion is paused")
    elif governor < float(ex["governor_floor"]): blocked.append(f"the desk drawdown governor is x{governor:.2f}, below x{float(ex['governor_floor']):g}: expansion paused")
    need_fund = fee * (1 + int(ex["spare_attempts"]))
    out = {"fee": fee, "fund": fund, "need_fund": need_fund, "active_express": active_x, "pending_combines": pending, "cap": cap, "slots": max(0, slots), "paused_until": paused_until,
           "recent_failures": [str(d) for d in recent], "blocked": blocked, "buy_now": 0, "cost": 0.0, "next_name": None, "action": "WAIT", "text": "", "own_money": False}
    planned = [a["name"] for a in tops if a["type"] == COMBINE and a["status"] == "planned"]
    top_n = max([int(m.group(1)) for a in tops for m in [re.fullmatch(r"topstep_combine_(\d+)", a["name"])] if m] + [n_names])
    ordinal = sum(1 for a in tops if a["type"] in (COMBINE, XFA) and a["status"] != "planned") + 1
    nxt = lambda k: planned[k] if k < len(planned) else f"topstep_combine_{top_n + 1 + k - len(planned)}"
    if not ever:
        out.update(action="START", buy_now=1, cost=fee, next_name=nxt(0), own_money=True,
                   text=f"Buy combine 1 ({policy['start']['topstep_size']}) on Topstep: ${fee:,.0f}. This one is your own money, the fee fund starts empty.")
        out["blocked"] = [b for b in blocked if "policy" in b]
        return out
    reasons = list(blocked)
    if slots <= 0: reasons.append(f"no free slot: {active_x} Express active and {pending} combine(s) in progress against a cap of {cap}")
    if fund < need_fund: reasons.append(f"the fee fund ${fund:,.2f} is below ${need_fund:,.2f} (one ${fee:,.0f} fee plus {int(ex['spare_attempts'])} spare attempt)")
    if not reasons:
        k, f = 0, fund
        while slots - k > 0 and f >= need_fund: f -= fee; k += 1
        out.update(action="BUY_COMBINE", buy_now=k, cost=k * fee, next_name=nxt(0), fund_after=f,
                   text=f"Buy combine {ordinal} on Topstep: ${fee:,.0f} from the fee fund (balance ${fund:,.2f}, ${f:,.2f} after)" + (f". You can buy {k} now." if k > 1 else "."))
    else:
        out["action"] = "PAUSED" if (paused_until or any("governor" in b for b in blocked)) else "AT_CAP" if slots <= 0 else "WAIT"
        out["text"] = "No purchase. " + reasons[0] + ("." if not reasons[0].endswith(".") else "")
        out["blocked"] = reasons
    return out


def replay_payouts(rows: list, policy: dict, cap_policy: dict, fails: list | None = None, start: date | None = None, governor: float = 1.0) -> list:
    """Replay a payout list through the expansion policy only (no trading). Every combine bought is assumed to pass, so it counts as an active Express account.
    rows: [{"date": date, "amount": float}] in date order. fails: [(date, "account_name")] applied in date order with the payouts. Returns one step per event."""
    fee = fee_of(policy, cap_policy); start = start or (rows[0]["date"] if rows else date.today())
    accts = [{"name": "topstep_combine_1", "type": XFA, "status": "active"}]; fees_logged = [("topstep_combine_1", fee, True)]
    events = sorted([(r["date"], "payout", r["amount"]) for r in rows] + [(d, "fail", n) for d, n in (fails or [])], key=lambda e: (e[0], e[1] != "fail"))
    reserve = fund = 0.0; fail_dates = []; steps = []; total = 0.0
    for d, kind, v in events:
        if kind == "fail":
            for a in accts:
                if a["name"] == v and a["status"] == "active": a["status"] = "failed"
            fail_dates.append(d); steps.append({"date": d, "event": f"{v} failed", "accounts": sum(1 for a in accts if a["status"] == "active"), "reserve": reserve, "fund": fund, "bought": 0}); continue
        sp = _split(v, cap_policy, reserve); reserve += sp["reserve"]; fund += sp["new_combine_fees"]; total += v; bought = 0
        while True:
            dec = decide_expansion(accts, fund, fee, fail_dates, d, governor, policy)
            if dec["action"] != "BUY_COMBINE": break
            fund -= fee; bought += 1; fees_logged.append((dec["next_name"], fee, False)); accts.append({"name": dec["next_name"], "type": XFA, "status": "active"})
        steps.append({"date": d, "event": f"payout ${v:,.2f}", "accounts": sum(1 for a in accts if a["status"] == "active"), "reserve": reserve, "fund": fund, "bought": bought,
                      "reason": dec["blocked"][0] if dec["blocked"] else dec["text"]})
    return steps


def _split(amount: float, cap_policy: dict, reserve_so_far: float) -> dict:
    from algo import capital
    return capital.split(amount, "payout", cap_policy, reserve_so_far)


# ------------------------------------------------------------------ the live eligibility gate, one per rule
def rule_gate(rule: str, stages: dict, human: dict, proof: dict, policy: dict) -> dict:
    """A rule may trade real money only if Rajiv listed it under small_live or full in ladder_human.json AND the ladder agrees (the forward proof gate in algo/ladder.py put it at SMALL_LIVE or FULL)
    AND PROOF.md shows no kill flag. Anything else is SHADOW for every account. Returns {"live_ok", "reasons", "factor", "stage", "evidence"}."""
    h = human or {}; stage = stages.get(rule); p = (proof or {}).get(rule) or {}; why = []
    if h.get("invalid"): why.append("ladder_human.json is invalid, so no rule can go live")
    elif rule in h.get("off", []): why.append("set OFF in ladder_human.json")
    full_listed = rule in h.get("full", []); listed = full_listed or rule in h.get("small_live", [])
    if not listed: why.append("not set to SMALL_LIVE or FULL in ladder_human.json (only Rajiv does that)")
    if stage is None: why.append("not on the ladder")
    elif stage not in ("SMALL_LIVE", "FULL"): why.append(f"ladder stage is {stage}, not SMALL_LIVE or FULL (the forward proof gate has not passed)")
    if p.get("kill"): why.append("PROOF.md shows a kill flag")
    lg = policy["live_gate"]; factor = float(lg["full_size_factor"]) if (stage == "FULL" and full_listed) else float(lg["small_live_size_factor"])
    ev = f"{p.get('n', 0)} forward trades" + (f", about {p['n_needed']} needed for t = 2" if p.get("n_needed") else "") if p else "no forward trades on record"
    return {"live_ok": not why, "reasons": why, "factor": factor, "stage": stage, "evidence": ev}


# ------------------------------------------------------------------ the risk parity book for the Alpaca account
def risk_parity_weights(returns, shrink: float = 0.4, min_days: int = 252, iters: int = 500) -> dict:
    """Long only risk parity on a shrunk correlation matrix, the r27 method P2. returns: DataFrame of daily returns (columns are rules, NaN before a rule starts).
    A rule needs min_days non empty days in the window or it gets weight 0. Vol from each rule's own window, correlation from pairwise overlaps shrunk toward the constant average
    correlation, eigenvalues floored so the matrix is positive definite, then the Spinu fixed point for equal risk contributions. Weights sum to 1."""
    import numpy as np
    r = returns.dropna(axis=1, how="all"); keep = [c for c in r.columns if r[c].notna().sum() >= min_days and r[c].std() > 0]
    if not keep: return {}
    r = r[keep]; n = len(keep); vol = r.std().values.astype(float)
    C = r.corr(min_periods=60).fillna(0.0).values.astype(float); np.fill_diagonal(C, 1.0)
    rho = (C.sum() - n) / (n * (n - 1)) if n > 1 else 0.0; T = np.full((n, n), rho); np.fill_diagonal(T, 1.0)
    C = (1 - shrink) * C + shrink * T; ev, V = np.linalg.eigh((C + C.T) / 2); C = (V * np.clip(ev, 1e-6, None)) @ V.T; d = np.sqrt(np.diag(C)); C = C / np.outer(d, d)
    S = C * np.outer(vol, vol); w = 1.0 / vol; w /= w.sum(); b = np.full(n, 1.0 / n)
    for _ in range(iters):
        w_old = w.copy()
        for i in range(n):
            a_ = S[i, i]; c_ = S[i] @ w - a_ * w[i]; w[i] = (-c_ + math.sqrt(c_ * c_ + 4 * a_ * b[i])) / (2 * a_)
        if np.abs(w - w_old).max() < 1e-12: break
    w = w / w.sum()
    return {k: float(x) for k, x in zip(keep, w)}


def fallback_weights(policy: dict) -> dict:
    a = policy["alpaca"]; book = a["book_rules"]; fb = {k: float(v) for k, v in a["fallback_weights"].items() if k in book and _num(v, 0) > 0}; s = sum(fb.values())
    return {k: v / s for k, v in fb.items()} if s > 0 else {}


def book_weights(policy: dict, now: datetime) -> dict:
    """The weights for this month. Cached in fleet_weights.json, recomputed when the month changes. Falls back to the r27 row of 1 Oct 2026 when the series file is missing."""
    a = policy["alpaca"]; month = f"{now:%Y-%m}"; cache = os.path.join(data_dir(), a["weights_file"])
    try:
        c = json.load(open(cache))
        if c.get("month") == month and c.get("weights"): return c
    except (OSError, ValueError): pass
    src = os.path.join(data_dir(), a["series_file"]); out = None
    try:
        import pandas as pd
        s = pd.read_parquet(src); cols = [c for c in a["book_rules"] if c in s.columns]; s = s[cols].tail(int(a["lookback_days"]))
        w = risk_parity_weights(s, float(a["shrink"]), int(a["min_days"]))
        if w: out = {"month": month, "asof": str(s.index[-1].date()), "source": f"recomputed from {a['series_file']}: {len(s)} days, shrink {a['shrink']}", "weights": w}
    except Exception: out = None
    if out is None: out = {"month": month, "asof": "2026-10-01", "source": "fallback: the r27 P2 row of 1 Oct 2026 without NOISE_NQ, renormalised (series file missing or unreadable)", "weights": fallback_weights(policy)}
    try:
        os.makedirs(os.path.dirname(cache), exist_ok=True); json.dump(out, open(cache, "w"), indent=1)
    except OSError: pass
    return out


# ------------------------------------------------------------------ sizing on a Topstep account (MNQ)
def stop_points_for(rule: str, policy: dict, nq_price) -> float:
    meta = policy["rules"].get(rule) or {}; pct = _num(meta.get("sizing_stop_pct"))
    pts = pct * nq_price if (pct and nq_price) else float(policy["sizing"]["fallback_stop_points"])
    return math.ceil(pts * 4) / 4


def size_mnq(acct: dict, stop_points: float, policy: dict, fresh_day: bool = True) -> dict:
    """MNQ contracts from the dollars risked per trade. Risk per trade is 15 percent of the trailing drawdown (the account's own typed risk_per_trade may only lower it), also capped by
    the remaining internal daily stop (50 percent of the daily loss limit), half of the loss room left, and hard contract caps (policy, the account's contract_caps and the desk
    Topstep micro cap in algo/accounts.py). Returns contracts (0 means blocked), dollars at risk and every reason."""
    sz = policy["sizing"]; spec = policy["topstep"]["sizes"].get(acct["size"]); why = []
    if spec is None: return {"contracts": 0, "risk_usd": 0.0, "blocked": [f"size {acct['size']!r} unknown"], "stop_points": stop_points}
    pv = float(sz["mnq_point_value"]); mll = spec["mll"]; dll = acct["dll"] or spec["dll"]
    rpt = sz["risk_pct_of_drawdown"] * mll
    if acct.get("risk_per_trade"): rpt = min(rpt, acct["risk_per_trade"])
    day_loss = 0.0 if fresh_day else max(0.0, -acct["day_pnl"]); day_left = sz["internal_daily_stop_pct_of_dll"] * dll - day_loss
    budget = min(rpt, day_left); room = acct["loss_room"] or mll
    if sz["risk_fraction_of_room"]: budget = min(budget, sz["risk_fraction_of_room"] * room)
    if not fresh_day and acct["day_losses"] >= sz["max_losses_per_day"]: why.append(f"stopped for the day after {acct['day_losses']} losses")
    if day_left <= 0: why.append(f"internal daily stop reached (${sz['internal_daily_stop_pct_of_dll'] * dll:,.0f}, half the daily loss limit)")
    per = max(stop_points, 0.25) * pv
    from algo import accounts as A
    cap = min(int(sz["max_contracts_mnq"]), int(A.TOPSTEP_MICRO_CAP))
    if acct["contract_caps"].get("MNQ"): cap = min(cap, int(acct["contract_caps"]["MNQ"]))
    n = min(cap, int(budget // per)) if budget > 0 else 0
    if n < 1 and not why: why.append(f"one MNQ with a {stop_points:g} point stop risks ${per:,.0f}, above the ${max(budget, 0):,.0f} risk budget")
    return {"contracts": 0 if why else n, "risk_usd": 0.0 if why else n * per, "stop_points": stop_points, "budget": budget, "risk_per_trade": rpt, "cap": cap, "blocked": why}


# ------------------------------------------------------------------ the plan: what every account would do on the next trading day
def _guard_allow() -> set:
    """The symbols algo/guard.py allows, read as text from the file (this module never imports the guard)."""
    import ast
    try:
        for n in ast.walk(ast.parse(open(os.path.join(HERE, "guard.py")).read())):
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "ALLOW" for t in n.targets): return set(ast.literal_eval(n.value))
    except Exception: pass
    return set()


def _next_weekday(d: date) -> date:
    d += timedelta(days=1)
    while d.weekday() >= 5: d += timedelta(days=1)
    return d


def plan_account(a: dict, ctx: dict, gates: dict) -> dict:
    pol = ctx["policy"]; rules = pol["rules"]; stages = ctx["stages"]; typ = a["type"]; res = {"account": a["name"], "type": typ, "status": a["status"], "enabled": a["enabled"], "mode": a["mode"],
                                                                                                "trades": [], "rules": [], "blocked": [], "notes": []}
    ready = a["status"] in ("combine", "active") if typ in (COMBINE, XFA) else a["status"] == "active"
    res["ready"] = ready
    if a["status"] == "planned": res["blocked"].append("account not started yet (status planned): the trades below are a preview of what it would do")
    if a["status"] in ("failed", "closed", "passed"): res["blocked"].append(f"status {a['status']}: nothing is planned")
    if a["status"] in ("failed", "closed"): return res
    if not a["enabled"]: res["blocked"].append("enabled is false: shadow only for this account")
    venue = "topstep" if typ in TOPSTEP else "alpaca"
    if typ == IBKR and not a["strategies"]: res["blocked"].append("IBKR has no default routing: type strategies in accounts.json to assign rules"); return res
    names = [r for r, m in rules.items() if m["venue"] == venue and (typ not in TOPSTEP or m.get("topstep_legal"))]
    if a["strategies"]: names = [r for r in names if r in a["strategies"]]
    if typ in TOPSTEP and a["size"] not in pol["topstep"]["sizes"]: res["blocked"].append(f"size {a['size']!r} is unknown, so nothing can be sized"); return res
    if typ == LIVE: res["notes"].append("TOPSTEP_LIVE is always manual tickets: ProjectX cannot trade Live Funded accounts and Topstep prohibits API orders from remote servers")
    allow = ctx.get("allow") or set(); w = (ctx.get("weights") or {}).get("weights", {}); feed = ctx.get("feed") or set(); sig = ctx.get("signals") or {}
    if typ in (ALPACA, IBKR):
        if a["balance"] <= 0: res["blocked"].append("balance is 0 in accounts.json: type the account equity so positions can be sized")
        if typ == ALPACA and a["mode"] == "live": res["notes"].append("Alpaca live: no live adapter exists, so this account is manual tickets only")
    for r in names:
        meta = rules[r]; stage = stages.get(r); rank = STAGE_RANK.get(stage, -1); g = gates[r]
        route = "TRADE" if rank >= STAGE_RANK["PAPER"] else "SHADOW_ONLY" if rank >= 0 else "OFF"
        row = {"rule": r, "stage": stage, "route": route, "gate_live_ok": g["live_ok"], "gate_reasons": g["reasons"], "factor": g["factor"], "note": ""}
        res["rules"].append(row)
        if route == "OFF": row["note"] = "not on the ladder or OFF: skipped"; continue
        live = bool(g["live_ok"] and a["enabled"] and ready and route == "TRADE")
        base = {"rule": r, "shadow_only": route == "SHADOW_ONLY", "live_eligible": live, "gate_reasons": g["reasons"], "entry": meta["entry"], "exit": meta["exit"], "factor": g["factor"], "ready": ready,
                "manual_only": typ == LIVE or (typ == ALPACA and a["mode"] == "live")}
        if typ in TOPSTEP:
            pts = stop_points_for(r, pol, ctx.get("prices", {}).get("NQ")); sz = size_mnq(a, pts, pol, fresh_day=True)
            if sz["blocked"]: row["note"] = "; ".join(sz["blocked"]); res["blocked"] += [f"{r}: {b}" for b in sz["blocked"]]; continue
            n = max(1, int(sz["contracts"] * (g["factor"] if g["live_ok"] else 1.0))) if sz["contracts"] else 0
            row["note"] = f"{n} MNQ, {pts:g} point stop, about ${n * pts * float(pol['sizing']['mnq_point_value']):,.0f} at risk"
            res["trades"].append(dict(base, symbol="MNQ", side="per rule signal in session (long above the upper band, short below the lower band)", conditional=True, contracts=n, stop_points=pts,
                                      risk_usd=n * pts * float(pol["sizing"]["mnq_point_value"]), stop=f"{pts:g} point protective stop placed when the rule fires, plus the rule exit",
                                      price_ref=ctx.get("prices", {}).get("NQ")))
            continue
        weight = w.get(r)
        if not weight: row["note"] = "no weight in this month's risk parity book"; continue
        if a["balance"] <= 0: row["note"] = "no balance typed, so nothing is sized"; continue
        full = a["balance"] * weight * float(pol["alpaca"]["scale"]); row["note"] = f"weight {100 * weight:.1f}%, up to ${full:,.0f} when on"
        sigs = sig.get(r) or []
        if r not in feed: row["note"] += "; no signal feed for this rule yet, so no trade can be planned"; continue
        if not sigs: row["note"] += "; no signal for the next session"; continue
        for s in sigs:
            sym = s["symbol"]; side = "buy" if s["side"] in ("long", "buy") else "sell"
            if not sym: continue
            usd = full / max(1, int(meta.get("universe_size", 1))) * (g["factor"] if g["live_ok"] else 1.0)
            t = dict(base, symbol=sym, side=side, notional=round(usd, 2), conditional=False, stop="none: the rule exits by its own exit rule", data_date=s.get("data_date"), source=s.get("source"))
            if allow and sym not in allow: t["blocked_symbol"] = f"{sym} is not on the guard allow list (algo/guard.py), so this can only be a manual ticket"
            res["trades"].append(t)
    return res


def build_plan(ctx: dict) -> dict:
    """Everything in one dict, from the context only. Pure: no files, no network."""
    pol = ctx["policy"]; cap = ctx["cap_policy"]; fee = fee_of(pol, cap); mon = money(cap, ctx["payouts"], ctx["ledger"])
    fails = [r["date"] for r in ctx["ledger"] if r["kind"] == "fail"]
    exp = decide_expansion(ctx["accounts"], mon["fee_fund"], fee, fails, ctx["today"], ctx["governor"], pol, [f"policy problem: {p}" for p in ctx.get("policy_problems", [])])
    gates = {r: rule_gate(r, ctx["stages"], ctx["human"], ctx["proof"], pol) for r in pol["rules"]}
    plans = [plan_account(a, ctx, gates) for a in ctx["accounts"]]
    todo = []
    if exp["action"] in ("START", "BUY_COMBINE"): todo.append(exp["text"] + f" Then set its status to combine in algo/data/accounts.json and run: python3 -m algo.fleet record-fee {exp['next_name']} {exp['fee']:.0f} {ctx['today']}" + (" --own" if exp["own_money"] else ""))
    else: todo.append(exp["text"])
    if mon["deposit_due"] > 0.5: todo.append(f"Move ${mon['deposit_due']:,.2f} into the Alpaca account (core ${mon['alpaca_core']:,.2f} plus tilts ${mon['alpaca_tilts']:,.2f} allocated, ${mon['deposits']:,.2f} already recorded), then run: python3 -m algo.fleet record-deposit alpaca_account {mon['deposit_due']:.2f} {ctx['today']}")
    if mon["reserve"] < mon["reserve_target"] - 0.5 and mon["payouts_total"] > 0: todo.append(f"The reserve holds ${mon['reserve']:,.2f} of its ${mon['reserve_target']:,.0f} target. Keep it as cash, it is not for trading.")
    for p in plans:
        if p["status"] in ("combine", "active") and any("balance is 0" in b for b in p["blocked"]): todo.append(f"Type the real balance and loss room of {p['account']} in algo/data/accounts.json.")
    live_rules = [r for r, g in gates.items() if g["live_ok"]]
    if not live_rules: todo.append("Nothing can go live yet: no rule is set to SMALL_LIVE or FULL in algo/data/ladder_human.json and proven by the ladder. Everything stays shadow. This is correct while the edges have about 30 forward trades.")
    blocked = []
    for b in exp["blocked"]: blocked.append(f"expansion: {b}")
    for p in plans:
        for b in p["blocked"]: blocked.append(f"{p['account']}: {b}")
    groups: dict = {}
    for r, g in gates.items():
        if not g["live_ok"]: groups.setdefault("; ".join(g["reasons"]), []).append(r)
    for why, rs in groups.items(): blocked.append(f"shadow for every account, {', '.join(rs)}: {why}")
    for p in ctx.get("problems", []): blocked.append(f"input problem: {p}")
    seen, uniq = set(), []
    for b in blocked:
        if b not in seen: seen.add(b); uniq.append(b)
    return {"generated_uk": f"{ctx['now']:%Y-%m-%d %H:%M}", "today": str(ctx["today"]), "trade_day": str(ctx["trade_day"]), "armed": ctx["armed"], "killed": ctx["killed"], "local_only": bool(pol["topstep"]["local_only"]),
            "fee": fee, "money": mon, "expansion": exp, "gates": gates, "accounts": ctx["accounts"], "plans": plans, "todo": todo, "blocked": uniq, "weights": ctx.get("weights"), "governor": ctx["governor"],
            "live_rules": live_rules}


# ------------------------------------------------------------------ gathering the context from files (no network)
def load_signals(trade_day: date, ddir: str | None = None) -> dict:
    """{"rules": {rule: [{"symbol", "side", "source", "data_date"}]}, "feed": set of rule names the files can speak for}. Reads the latest genie plan and the IBS_MULTI path intents. Never raises."""
    ddir = ddir or data_dir(); sig, feed = {}, set()
    try:
        files = sorted(f for f in os.listdir(ddir) if re.fullmatch(r"genie_plan_\d{8}\.json", f))
        if files:
            plan = json.load(open(os.path.join(ddir, files[-1])))
            for e in plan.get("edges", []):
                feed.add(e.get("name"))
                if e.get("fire") and e.get("side") in ("long", "short", "buy", "sell"):
                    x = e.get("extra") or {}; sym = x.get("symbol") or next((o.get("symbol") for o in (e.get("orders") or []) if o.get("symbol")), None)
                    if sym: sig.setdefault(e["name"], []).append({"symbol": sym, "side": e["side"], "source": f"genie plan {files[-1][11:19]}", "data_date": x.get("data_date")})
    except Exception: pass
    try:
        p = os.path.join(ddir, "intents_path", "IBS_MULTI.jsonl")
        if os.path.exists(p):
            feed.add("IBS_MULTI")
            for line in open(p).read().splitlines()[-200:]:
                try: r = json.loads(line)
                except ValueError: continue
                if r.get("rule") == "IBS_MULTI" and r.get("decision") == "trade" and r.get("planned_session") == str(trade_day):
                    sig.setdefault("IBS_MULTI", []).append({"symbol": r.get("symbol"), "side": r.get("side", "long"), "source": "IBS_MULTI path intent", "data_date": r.get("reference_date")})
    except Exception: pass
    return {"rules": sig, "feed": feed}


def gather(now: datetime | None = None) -> dict:
    """Read every input file into one context. Reads only. Each optional source fails to an empty value that shows as a blocked reason, never as an exception."""
    from algo import accounts as A, capital, ladder
    now = now or datetime.now(UK); today = now.date(); problems = []
    pi = load_policy(); pol = pi["policy"]; cpi = capital.load_policy(); cap = cpi["policy"]
    if not cpi["valid"]: problems += [f"capital_policy.json: {p}" for p in cpi["problems"]]
    pay = capital.load_payouts(); problems += pay["problems"]; led = load_ledger(); problems += led["problems"]
    A.ensure_template()
    try: raw = json.load(open(A.path()))
    except (OSError, ValueError) as e: raw = {}; problems.append(f"accounts.json unreadable ({type(e).__name__})")
    pa = parse_accounts(raw, led["rows"], pay["rows"], pol); problems += pa["problems"]
    try:
        snap = A.shadow_snapshot(); gov = float(snap["governor"]) if snap.get("available") else None
    except Exception: gov = None
    stages = {}
    for r in pol["rules"]:
        try: stages[r] = ladder.stage_of(r)
        except Exception: stages[r] = None
    try: human = ladder.human()
    except Exception: human = {"invalid": True}
    proof = {}
    try:
        from algo import proof as P
        for row in P.build(now)["rows"]: proof[row["edge"]] = {"n": row.get("n", 0), "kill": bool(row.get("kill")), "n_needed": row.get("n_needed")}
    except Exception: pass
    plan_files = []
    try: plan_files = sorted(f for f in os.listdir(data_dir()) if re.fullmatch(r"genie_plan_\d{8}\.json", f))
    except OSError: pass
    trade_day = _next_weekday(today)
    sg = load_signals(trade_day); prices = {}
    try:
        rows = list(csv.DictReader(open(os.path.join(data_dir(), "nq_rth_daily.csv")))); prices["NQ"] = float(rows[-1]["c"])
    except Exception: pass
    return {"now": now, "today": today, "trade_day": trade_day, "policy": pol, "policy_problems": [] if pi["valid"] else pi["problems"], "cap_policy": cap, "accounts": pa["accounts"],
            "payouts": pay["rows"], "ledger": led["rows"], "governor": gov, "stages": stages, "human": human, "proof": proof, "signals": sg["rules"], "feed": sg["feed"],
            "weights": book_weights(pol, now), "prices": prices, "allow": _guard_allow(), "problems": problems,
            "armed": os.path.exists(os.path.join(HERE, "ARMED")), "killed": os.path.exists(os.path.join(HERE, "KILL"))}


# ------------------------------------------------------------------ desk/FLEET.md
def _usd(x) -> str: return ("n/a" if x is None else f"-${abs(x):,.0f}" if x < -0.5 else f"${abs(x):,.0f}")


def render(plan: dict) -> str:
    m, e = plan["money"], plan["expansion"]; L = ["# Fleet", ""]
    L += [f"Written {plan['generated_uk']} UK by python3 -m algo.fleet plan. Plan for the trading day {plan['trade_day']}. SHADOW ONLY: this page plans and records, it never sends anything, "
          "never touches a broker and never reads a key.", "",
          f"Switches now: {'algo/ARMED EXISTS (a person made it)' if plan['armed'] else 'NOT ARMED'}; {'algo/KILL PRESENT, nothing can be sent' if plan['killed'] else 'no KILL file'}; Topstep local_only is {str(plan['local_only']).lower()}. "
          f"Rules that may trade real money: {', '.join(plan['live_rules']) if plan['live_rules'] else 'none'}.", "",
          "The edges have about 30 forward trades, so shadow is the default. A rule goes live only when Rajiv sets it in ladder_human.json and the forward proof gate in PROOF.md agrees.", ""]
    L += ["## What you must do", ""] + [f"{i}. {t}" for i, t in enumerate(plan["todo"], 1)] + [""]
    L += ["## Next expansion step", "", f"Action: {e['action']}. {e['text']}", "",
          f"* active Express accounts {e['active_express']}, combines in progress {e['pending_combines']}, cap {e['cap']}, free slots {e['slots']}",
          f"* fee fund {_usd(e['fund'])}, a purchase needs {_usd(e['need_fund'])} (one {_usd(e['fee'])} fee plus the spare attempt)",
          f"* recent failures {', '.join(e['recent_failures']) or 'none'}" + (f", paused until {e['paused_until']}" if e["paused_until"] else ""),
          f"* desk drawdown governor {'unknown' if plan['governor'] is None else 'x%.2f' % plan['governor']}", ""]
    L += ["## Accounts", "", "| account | type | size | status | enabled | balance | loss room | floor | payouts | fees paid |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a in plan["accounts"]:
        L.append(f"| {a['name']} | {a['type']}{' (' + a['mode'] + ')' if a['type'] == ALPACA else ''} | {a['size'] or ''} | {a['status']} | {'yes' if a['enabled'] else 'no'} | {_usd(a['balance'])} | {_usd(a['loss_room'])} | "
                 f"{_usd(a['floor']) if a['floor'] is not None else 'n/a'} | {_usd(a['payouts'])} | {_usd(a['fees_paid'])} |")
    if not plan["accounts"]: L.append("| none typed yet | | | | | | | | | |")
    L += ["", "## Money buckets", "", f"Payouts recorded {_usd(m['payouts_total'])}. Split from capital_policy.json (reserve, combine fees, Alpaca core, Alpaca tilts).", "",
          "| bucket | balance | note |", "|---|---|---|",
          f"| reserve | {_usd(m['reserve'])} | target {_usd(m['reserve_target'])}, kept as cash |",
          f"| combine fee fund | {_usd(m['fee_fund'])} | in {_usd(m['fee_fund_in'])}, spent {_usd(m['fee_fund_spent'])}; fees from your own money {_usd(m['own_fees'])} |",
          f"| Alpaca core | {_usd(m['alpaca_core'])} | runs the risk parity daily book |",
          f"| Alpaca tilts | {_usd(m['alpaca_tilts'])} | tracked apart, but in this version funds the same book |",
          f"| still to deposit into Alpaca | {_usd(m['deposit_due'])} | allocated {_usd(m['alpaca_alloc'])}, deposits recorded {_usd(m['deposits'])} |",
          f"| net cash so far | {_usd(m['net_cash'])} | payouts minus every fee recorded |", ""]
    L += ["## Live eligibility gate, per rule", "", "| rule | ladder stage | forward evidence | live? | why not |", "|---|---|---|---|---|"]
    for r, g in plan["gates"].items(): L.append(f"| {r} | {g['stage'] or 'none'} | {g['evidence']} | {'LIVE OK x%g' % g['factor'] if g['live_ok'] else 'SHADOW'} | {'; '.join(g['reasons'])} |")
    w = (plan.get("weights") or {})
    if w.get("weights"):
        L += ["", f"## Alpaca risk parity book, {w.get('month')}", "", f"Source: {w.get('source')}. As of {w.get('asof')}.", "", "| rule | weight |", "|---|---|"]
        L += [f"| {k} | {100 * v:.1f}% |" for k, v in sorted(w["weights"].items(), key=lambda kv: -kv[1])]
    L += ["", "## What each account would do on " + plan["trade_day"], ""]
    for p in plan["plans"]:
        L.append(f"### {p['account']} ({p['type']}, {p['status']}, {'enabled' if p['enabled'] else 'shadow'})"); L.append("")
        if p["notes"]: L += [f"* note: {n}" for n in p["notes"]]
        for t in p["trades"]:
            tag = "SHADOW ONLY RULE" if t["shadow_only"] else "LIVE ELIGIBLE" if t["live_eligible"] else "shadow"
            if "contracts" in t: L.append(f"* [{tag}] {t['rule']}: {t['contracts']} {t['symbol']}, {t['side']}. Stop {t['stop']}. Exit: {t['exit']}.")
            else: L.append(f"* [{tag}] {t['rule']}: {t['side']} {t['symbol']} about ${t['notional']:,.0f}. Exit: {t['exit']}." + (f" BLOCKED: {t['blocked_symbol']}." if t.get("blocked_symbol") else ""))
        if not p["trades"]: L.append("* no trade planned" + (": " + p["blocked"][0] if p["blocked"] else "."))
        for r in p["rules"]:
            if not any(t["rule"] == r["rule"] for t in p["trades"]): L.append(f"* {r['rule']} ({r['stage']}, {r['route']}): {r['note'] or 'no action'}")
        L.append("")
    L += ["## Every blocked reason", ""] + ([f"* {b}" for b in plan["blocked"]] or ["* none"]) + [""]
    return "\n".join(L) + "\n"


def write_plan(plan: dict) -> str:
    os.makedirs(out_dir(), exist_ok=True); p = os.path.join(out_dir(), "FLEET.md"); open(p, "w").write(render(plan))
    json.dump(plan, open(os.path.join(data_dir(), "fleet_plan.json"), "w"), indent=1, default=str)
    return p


def run_safe(now: datetime | None = None) -> dict:
    """Build the plan and write desk/FLEET.md. NEVER raises: the result is written to fleet_status.json, which algo/health.py reads, so a failure is loud in health and silent in risk planning."""
    now = now or datetime.now(UK)
    try:
        plan = build_plan(gather(now)); path = write_plan(plan); e = plan["expansion"]
        res = {"ok": True, "run_uk": f"{now:%Y-%m-%d %H:%M}", "path": path, "headline": f"{e['action']}: {e['text']} Live rules: {len(plan['live_rules'])}. {len(plan['blocked'])} blocked reasons.", "error": None}
    except Exception as ex:
        res = {"ok": False, "run_uk": f"{now:%Y-%m-%d %H:%M}", "path": None, "headline": "fleet plan failed", "error": f"{type(ex).__name__}: {str(ex)[:200]}"}
    try:
        os.makedirs(data_dir(), exist_ok=True); json.dump(res, open(status_path(), "w"), indent=1)
    except OSError: pass
    return res


def health_problems() -> list:
    try: s = json.load(open(status_path()))
    except (OSError, ValueError): return []
    return [] if s.get("ok") else [f"fleet plan failed at {s.get('run_uk')}: {s.get('error')} (desk/FLEET.md may be stale)"]


# ------------------------------------------------------------------ record commands: files only, never a broker
def record(kind: str, account: str, amount: float | None, day: date, own: bool = False, note: str = "", force_unknown: bool = False) -> str:
    """Validate and append one record. Raises ValueError with a plain reason; writes only algo/data/payouts.csv and the fleet ledger."""
    from algo import accounts as A, capital
    account = (account or "").strip()
    if not account: raise ValueError("account is empty")
    if kind != "fail" and not (amount is not None and amount > 0 and math.isfinite(amount)): raise ValueError("amount must be a number above 0")
    known = set()
    try: known = {str(x.get("name")) for x in json.load(open(A.path())).get("accounts", [])}
    except (OSError, ValueError): pass
    if account not in known and not force_unknown: raise ValueError(f"{account!r} is not in algo/data/accounts.json (known: {', '.join(sorted(known)) or 'none'}). Add it there first.")
    led = load_ledger()["rows"]
    if kind == "payout":
        capital.ensure_files()
        for r in capital.load_payouts()["rows"]:
            if r["date"] == day and r["account"] == account and abs(r["amount"] - amount) < 0.005: raise ValueError("this payout is already recorded")
        _append_csv(capital.payouts_path(), ["date", "account", "kind", "amount", "currency", "note"], {"date": day.isoformat(), "account": account, "kind": "payout", "amount": f"{amount:.2f}", "currency": "USD", "note": note or "recorded by algo.fleet"})
    else:
        for r in led:
            if r["kind"] == kind and r["date"] == day and r["account"] == account and abs(r["amount"] - (amount or 0)) < 0.005: raise ValueError(f"this {kind} is already recorded")
    append_ledger(kind, account, amount or 0.0, day, note or "recorded by algo.fleet", "own" if own else "fund")
    return f"recorded {kind} {account} {'' if amount is None else f'${amount:,.2f} '}{day}" + (" (own money)" if own and kind == "fee" else "")


# ------------------------------------------------------------------ the simulation: the whole fleet over 24 months
class _Acct:
    __slots__ = ("name", "phase", "bal", "floor", "peak", "target", "best", "locked", "win", "cd", "cn", "cb", "lock_week", "born")

    def __init__(self, name, born, spec):
        self.name, self.born, self.phase = name, born, "combine"; self._reset(spec, True)

    def _reset(self, spec, combine):
        self.bal = self.peak = self.best = self.cn = self.cb = 0.0; self.floor = -spec["mll"]; self.target = spec["target"]; self.locked = False; self.win = self.cd = 0; self.lock_week = None


def _step(a, p, wk, spec, buffer):
    """One trading day of one account, the published Topstep 50K mechanics as in mf/topstep.py (help.topstep.com, 24 Sept 2026). Returns (event or None, net payout paid out)."""
    mll = spec["mll"]
    if a.phase == "combine":
        a.bal += p
        if a.bal <= a.floor: return "fail", 0.0
        if p > a.best: a.best = p; a.target = max(spec["target"], p / 0.55)
        if a.bal > a.peak: a.peak = a.bal; a.floor = min(max(a.floor, a.peak - mll), 0.0)
        if a.bal >= a.target: return "pass", 0.0
        return None, 0.0
    if a.lock_week is not None and wk == a.lock_week: return None, 0.0
    a.bal += p
    if a.bal <= a.floor: return "fail", 0.0
    if not a.locked and a.bal > a.peak:
        a.peak = a.bal; a.floor = max(a.floor, a.peak - mll)
        if a.floor >= 0.0: a.floor, a.locked = 0.0, True
    if p != 0: a.cd += 1
    a.cn += p; a.cb = max(a.cb, p); a.win += 1 if p >= 150.0 else 0
    if a.win >= 5 and a.cn > 0:
        amt = min(spec["cap_std"], 0.5 * a.bal, a.bal - buffer)
        if amt >= 125.0:
            a.bal -= amt; a.floor, a.locked = 0.0, True; a.win = a.cd = 0; a.cn = a.cb = 0.0; a.lock_week = wk
            return None, amt * 0.90
    return None, 0.0


def sim_path(pnl: list, dates: list, pol: dict, cap_policy: dict, fee: float, own_restarts: int = 3, size: str = "50K", governor: float = 1.0) -> dict:
    """One path of the whole fleet. Start with one combine bought with own money on day 0. Every account trades the same daily dollar series (the same rule on the same days, so failures cluster).
    A combine that passes becomes an Express account. Each payout is split by capital_policy.json. The expansion policy decides every purchase. If no account is left alive and the policy
    allows no purchase from the fee fund, up to own_restarts combines are bought with own money (a person's decision, counted in fees). Returns monthly snapshots and totals."""
    spec = pol["topstep"]["sizes"][size]; buffer = 0.5 * spec["mll"]; N = len(pnl); accts, hist, fail_dates = [], [], []
    reserve = fund = core = tilts = pay_tot = fee_tot = 0.0; n_pay = n_buy = n_fail = n_pass = 0; restarts = own_restarts; max_alive = max_x = 0; snaps = []; paused_ever = False; first_pay = None
    need = fee * (1 + int(pol["expansion"]["spare_attempts"]))

    def buy(i, own):
        nonlocal n_buy, fee_tot, fund
        a = _Acct(f"c{n_buy + 1}", i + 1, spec); accts.append(a); hist.append({"name": a.name, "type": COMBINE, "status": "combine", "obj": a}); n_buy += 1; fee_tot += fee
        if not own: fund -= fee
    buy(-1, True)
    for i in range(N):
        wk = i // 5; p = pnl[i]
        for a in list(accts):
            if a.born > i: continue
            ev, net = _step(a, p, wk, spec, buffer)
            if net:
                pay_tot += net; n_pay += 1; first_pay = i if first_pay is None else first_pay; sp = _split(net, cap_policy, reserve); reserve += sp["reserve"]; fund += sp["new_combine_fees"]; core += sp["alpaca_core"]; tilts += sp["alpaca_tilts"]
            if ev == "fail":
                accts.remove(a); n_fail += 1; fail_dates.append(dates[i])
                for h in hist:
                    if h["obj"] is a: h["status"] = "failed"
            elif ev == "pass":
                n_pass += 1; a.phase = "xfa"; a._reset(spec, False)
                for h in hist:
                    if h["obj"] is a: h["type"], h["status"] = XFA, "active"
        alive = len(accts)
        if fund >= need or alive == 0:
            while True:
                view = [{"name": h["name"], "type": h["type"], "status": h["status"]} for h in hist]
                dec = decide_expansion(view, fund, fee, fail_dates, dates[i], governor, pol)
                if dec["paused_until"]: paused_ever = True
                if dec["action"] == "BUY_COMBINE" and dec["buy_now"] > 0: buy(i, False); continue
                if alive == 0 and not accts and restarts > 0 and not dec["paused_until"] and dec["action"] != "BUY_COMBINE" and "slots" in dec and dec["slots"] > 0: buy(i, True); restarts -= 1; continue
                break
        alive = len(accts); xs = sum(1 for a in accts if a.phase == "xfa"); max_alive = max(max_alive, alive); max_x = max(max_x, xs)
        if (i + 1) % 21 == 0 or i == N - 1:
            snaps.append({"m": (i + 1) / 21.0, "alive": alive, "xfa": xs, "combines": alive - xs, "payouts": pay_tot, "fees": fee_tot, "net": pay_tot - fee_tot, "reserve": reserve, "fund": fund})
    return {"snaps": snaps, "payouts": pay_tot, "fees": fee_tot, "net": pay_tot - fee_tot, "n_payouts": n_pay, "combines": n_buy, "failures": n_fail, "passes": n_pass, "max_alive": max_alive, "max_xfa": max_x,
            "paused": paused_ever, "reserve": reserve, "fund": fund, "core": core, "tilts": tilts, "first_payout_day": first_pay}


def _daily_series(pol: dict):
    """(returns Series on 1x NQ notional since 2022, source text). The NOISE_NQ daily series of algo/data/book_true_series.parquet, else a stated synthetic stand in."""
    import numpy as np, pandas as pd
    try:
        s = pd.read_parquet(os.path.join(data_dir(), pol["alpaca"]["series_file"]), columns=["NOISE_NQ"])["NOISE_NQ"].dropna(); s = s[s.index >= "2022-01-01"]
        if len(s) > 250: return s, f"NOISE_NQ daily series in book_true_series.parquet, {len(s)} sessions from {s.index[0].date()} to {s.index[-1].date()} (the 2022 to 2026 window, as the earlier r20 payout studies used)"
    except Exception: pass
    rng = np.random.default_rng(7); s = pd.Series(rng.normal(0.00035, 0.0050, 1000)); return s, "ASSUMPTION: no NOISE_NQ daily series found, so a synthetic normal series (mean 0.035 percent, sd 0.50 percent a day) stands in"


def simulate(months: int = 24, paths: int = 200, seed: int = 7, now: datetime | None = None) -> dict:
    """Monte Carlo of the whole fleet for three edge cases (backtest edge, half edge, zero edge). Block bootstrap of the daily series (blocks of 5 sessions, the same draws for all three cases).
    Daily dollars for one MNQ = return x the latest NQ close x 2, times the contracts the sizing rules give, with losses cut at the internal daily stop (half the daily loss limit)."""
    import numpy as np
    from algo import capital
    now = now or datetime.now(UK); pi = load_policy(); pol = pi["policy"]; cap = capital.load_policy()["policy"]; fee = fee_of(pol, cap); ser, src = _daily_series(pol)
    level = 29439.5
    try: level = float(list(csv.DictReader(open(os.path.join(data_dir(), "nq_rth_daily.csv"))))[-1]["c"])
    except Exception: pass
    acct = {"size": "50K", "dll": 0.0, "risk_per_trade": None, "loss_room": 0.0, "contract_caps": {}, "day_pnl": 0.0, "day_losses": 0}
    pts = stop_points_for("NOISE_NQ", pol, level); sz = size_mnq(acct, pts, pol); n = max(1, sz["contracts"]); pv = float(pol["sizing"]["mnq_point_value"])
    spec = pol["topstep"]["sizes"]["50K"]; stop = pol["sizing"]["internal_daily_stop_pct_of_dll"] * spec["dll"]
    N = months * 21; r = ser.values.astype(float); mean = float(r.mean()); rng = np.random.default_rng(seed); block = 5
    idx = np.empty((paths, N), dtype=int)
    for k in range(paths):
        j = []
        while len(j) < N: s0 = int(rng.integers(0, len(r) - block)); j.extend(range(s0, s0 + block))
        idx[k] = j[:N]
    dates, d = [], date(2026, 11, 2)
    while len(dates) < N:
        if d.weekday() < 5: dates.append(d)
        d += timedelta(days=1)
    cases = {"backtest edge": r, "half edge": r - 0.5 * mean, "zero edge": r - mean}; out = {}
    for name, series in cases.items():
        res = []
        for k in range(paths):
            usd = np.maximum(series[idx[k]] * level * pv * n, -stop); res.append(sim_path(usd.tolist(), dates, pol, cap, fee))
        out[name] = res
    return {"cases": out, "months": months, "paths": paths, "fee": fee, "level": level, "contracts": n, "stop_points": pts, "risk_usd": sz["risk_usd"], "source": src, "mean_daily_usd": mean * level * pv * n,
            "seed": seed, "generated_uk": f"{now:%Y-%m-%d %H:%M}", "internal_stop": stop}


def _pct(v, q):
    import numpy as np
    return float(np.percentile(v, q))


def render_sim(S: dict) -> str:
    import numpy as np
    L = ["# Fleet simulation, 24 months", "", f"Written {S['generated_uk']} UK by python3 -m algo.fleet simulate. Research only, shadow, nothing here sends an order. {S['paths']} bootstrap paths per case, seed {S['seed']}.", "",
         "## Headline", ""]
    for name, res in S["cases"].items():
        net = [x["net"] for x in res]; mx = [x["max_alive"] for x in res]
        L.append(f"* {name}: accounts reached (most alive at once) median {int(_pct(mx, 50))}, best tenth {int(_pct(mx, 90))}; net cash at {S['months']} months median {_usd(_pct(net, 50))} "
                 f"(10th to 90th percentile {_usd(_pct(net, 10))} to {_usd(_pct(net, 90))}); chance net cash is above zero {100 * np.mean([v > 0 for v in net]):.0f}%.")
    L += ["", "## Assumptions, stated plainly", "",
          f"* Strategy: NOISE_NQ on MNQ. Source: {S['source']}. Returns are on a 1x NQ notional per day, scaled to one MNQ at the latest NQ close {S['level']:,.1f} (MNQ is $2 a point): about ${S['mean_daily_usd']:,.1f} a day on average in the backtest case.",
          f"* Sizing from the fleet rules: risk per trade 15 percent of the $2,000 trailing drawdown ($300), a {S['stop_points']:g} point sizing stop (0.4 percent of price), so {S['contracts']} MNQ at about ${S['risk_usd']:,.0f} risk. Losing days are cut at the internal daily stop of ${S['internal_stop']:,.0f} (half the $1,000 daily loss limit). That cut is optimistic: it assumes the stop fills exactly, and a daily series cannot show an intraday gap through it.",
          "* Topstep 50K mechanics as in mf/topstep.py (help.topstep.com, 24 Sept 2026): combine target $3,000 with a $2,000 trailing drawdown and the 55 percent best day rule, Express standard path with 5 winning days of $150 or more, payout up to half the balance and $4,000, a buffer of $1,000, 90 percent to the trader, one payout then no trading until next week. No activation fee is charged for Express. Payout terms for this exact account are unconfirmed.",
          f"* Fee: ${S['fee']:,.0f} a combine (the placeholder in capital_policy.json). The earlier research range was $49 to $165.",
          "* Fleet policy: start with 1 combine bought with own money on day 1. Each payout is split 40/20/25/15 (reserve to $3,000, fee fund, Alpaca core, Alpaca tilts). A new combine is bought only when the fee fund covers the fee plus one spare attempt, fewer than 5 Express accounts are active (a combine in progress counts) and expansion is not paused. Pause: 2 accounts fail within 30 days. The desk drawdown governor is held at 1.0 here.",
          "* If every account has failed and the fee fund cannot pay, up to 3 combines are bought with own money (counted in fees), unless the pause rule is on.",
          "* All accounts trade the same days with the same rule, so a bad run fails them together. The real fleet would be no better diversified.",
          "* Net cash is payouts received minus every fee. The Alpaca core and tilts are money moved into the Alpaca account from payouts, not spent, and no return on them is counted. Taxes, data fees and the API fee are not counted.",
          "* The edge is a backtest. About 30 forward trades exist. The half and zero edge cases are the ones to plan with until forward proof builds up.", ""]
    for name, res in S["cases"].items():
        L += [f"## {name}", "", "Medians across paths, each column on its own, so the columns need not add up. Accounts alive means combines plus Express accounts not failed.", "", "| month | accounts alive | Express active | combines running | payouts so far | fees so far | net cash | reserve | fee fund |", "|---|---|---|---|---|---|---|---|---|"]
        for m in (3, 6, 9, 12, 15, 18, 21, 24):
            if m > S["months"]: continue
            def med(key): return float(np.median([next(s for s in x["snaps"] if abs(s["m"] - m) < 1e-6)[key] for x in res]))
            L.append(f"| {m} | {med('alive'):.1f} | {med('xfa'):.1f} | {med('combines'):.1f} | {_usd(med('payouts'))} | {_usd(med('fees'))} | {_usd(med('net'))} | {_usd(med('reserve'))} | {_usd(med('fund'))} |")
        pays = [x["n_payouts"] for x in res]; comb = [x["combines"] for x in res]; fl = [x["failures"] for x in res]; fp = [x["first_payout_day"] for x in res if x["first_payout_day"] is not None]
        L += ["", f"* payouts per path: median {int(_pct(pays, 50))}, 90th percentile {int(_pct(pays, 90))}; paths with no payout at all {100 * np.mean([p == 0 for p in pays]):.0f}%",
              f"* combines bought: median {int(_pct(comb, 50))}; accounts failed: median {int(_pct(fl, 50))}; expansion paused at least once in {100 * np.mean([x['paused'] for x in res]):.0f}% of paths",
              f"* first payout: median day {int(_pct(fp, 50)) if fp else 'none'} of trading; fees paid median {_usd(_pct([x['fees'] for x in res], 50))}; payouts received median {_usd(_pct([x['payouts'] for x in res], 50))}",
              f"* at the end: reserve median {_usd(_pct([x['reserve'] for x in res], 50))}, moved to Alpaca (core plus tilts) median {_usd(_pct([x['core'] + x['tilts'] for x in res], 50))}", ""]
    L += ["## Honest reading", "", "Read the half edge and zero edge cases first. Zero edge shows what the structure costs when the strategy has nothing: the fleet pays fees and rarely gets a payout. "
          "The backtest case is an upper bound because the edge was found on the same history and the daily stop is assumed to fill perfectly. Nothing here is a forecast.", ""]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ command line
def _payout_file(path: str) -> list:
    rows = []
    for n, r in enumerate(csv.DictReader(open(path, newline="")), start=2):
        try: rows.append({"date": date.fromisoformat((r.get("date") or "").strip()), "amount": float((r.get("amount") or "").replace(",", ""))})
        except (ValueError, TypeError): print(f"line {n}: skipped, unreadable")
    return sorted([r for r in rows if r["amount"] > 0], key=lambda r: r["date"])


def _date_arg(s: str) -> date:
    try: return date.fromisoformat(s)
    except ValueError: raise SystemExit(f"date must be YYYY-MM-DD, got {s!r}")


def _amount_arg(s: str) -> float:
    try: v = float(s.replace(",", ""))
    except ValueError: raise SystemExit(f"amount must be a number, got {s!r}")
    return v


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv); cmd = argv[0] if argv else "status"
    if cmd == "plan":
        r = run_safe(); print(("OK " if r["ok"] else "FAILED ") + (r["headline"] if r["ok"] else r["error"])); return 0 if r["ok"] else 1
    if cmd == "status":
        plan = build_plan(gather()); e = plan["expansion"]; m = plan["money"]
        print(f"FLEET for {plan['trade_day']}: {'ARMED' if plan['armed'] else 'not armed'}, {'KILL' if plan['killed'] else 'no kill'}, live rules {len(plan['live_rules'])}, accounts {len(plan['accounts'])}")
        print(f"next step: {e['action']}. {e['text']}"); print(f"money: payouts ${m['payouts_total']:,.2f}, reserve ${m['reserve']:,.2f}, fee fund ${m['fee_fund']:,.2f}, Alpaca still to deposit ${m['deposit_due']:,.2f}, net cash ${m['net_cash']:,.2f}")
        for t in plan["todo"]: print("  TODO " + t)
        return 0
    if cmd in ("record-payout", "record-fee", "record-fail", "record-deposit"):
        kind = cmd.split("-")[1]; rest = [a for a in argv[1:] if not a.startswith("--")]; flags = {a for a in argv[1:] if a.startswith("--")}
        need = 2 if kind == "fail" else 3
        if len(rest) != need or not flags <= {"--own", "--force-unknown"}:
            print(f"usage: python3 -m algo.fleet {cmd} ACCOUNT " + ("" if kind == "fail" else "AMOUNT ") + "YYYY-MM-DD" + (" [--own]" if kind == "fee" else "")); return 2
        try: print(record(kind, rest[0], None if kind == "fail" else _amount_arg(rest[1]), _date_arg(rest[-1]), own="--own" in flags, force_unknown="--force-unknown" in flags))
        except ValueError as e: print(f"refused: {e}"); return 1
        return 0
    if cmd == "simulate":
        if "--payouts" in argv:
            path = argv[argv.index("--payouts") + 1]; pi = load_policy(); from algo import capital; cap = capital.load_policy()["policy"]
            for s in replay_payouts(_payout_file(path), pi["policy"], cap):
                print(f"{s['date']}  {s['event']:<22} accounts active {s['accounts']}  bought {s['bought']}  reserve ${s['reserve']:,.0f}  fee fund ${s['fund']:,.0f}" + (f"  ({s['reason']})" if s.get("reason") else ""))
            return 0
        paths = int(argv[argv.index("--paths") + 1]) if "--paths" in argv else 200; months = int(argv[argv.index("--months") + 1]) if "--months" in argv else 24
        S = simulate(months=months, paths=paths); os.makedirs(out_dir(), exist_ok=True); p = os.path.join(out_dir(), "FLEET_SIM.md"); open(p, "w").write(render_sim(S)); print("wrote " + p)
        import numpy as np
        for name, res in S["cases"].items(): print(f"{name}: accounts reached median {int(np.median([x['max_alive'] for x in res]))}, net cash median ${np.median([x['net'] for x in res]):,.0f}")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
