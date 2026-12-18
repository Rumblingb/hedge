"""Order tickets for the fleet. SHADOW by default, manual by design.

Turns each account's planned trades (algo/fleet.py) into order tickets: symbol, side, size, entry rule, stop, exit rule, account id. They go to algo/data/tickets/YYYY-MM-DD.jsonl and desk/TICKETS.md
so Rajiv can place them by hand. route() is the ONLY way a ticket can reach a broker adapter, and it reaches one only when EVERY gate below holds. Otherwise the ticket is logged as SHADOW with
every reason it was refused. This module adds no network call and no new send code: when all gates pass it hands the order to the existing adapter stubs, whose own refusal logic
(algo/brokers/base.py, algo/broker_alpaca.py) and algo/guard.py still apply, and which today refuse every real transport.

Gates (all must hold):
  1. algo/ARMED exists                          2. algo/KILL does not exist
  3. the account's enabled flag is true         4. the account has started (not a preview)
  5. the rule is SMALL_LIVE or FULL in ladder_human.json, the ladder agrees and PROOF.md shows no kill flag
  6. the broker's keys exist in the environment (names only are checked, values are never read into a log)
  7. algo/guard.py limits pass (check_order: symbol allow list, order size, gross, day loss, data age)
  8. Topstep only: fleet_policy.json topstep.local_only is true (Topstep prohibits API orders from a VPS, VPN or remote server, and ProjectX cannot trade Live Funded accounts),
     and a TOPSTEP_LIVE account is always manual tickets
  9. the ticket is not conditional on an in session signal, and the account is not Alpaca live (no live adapter exists)

  python3 -m algo.fleet_tickets          write today's tickets and desk/TICKETS.md (report only)
  python3 -m algo.fleet_tickets route    dry run every ticket through route(): SHADOW unless every gate holds
"""
from __future__ import annotations
import hashlib, json, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
from algo import fleet

UK = ZoneInfo("Europe/London")
KEYS = {fleet.ALPACA: (("ALPACA_API_KEY", "APCA_API_KEY_ID"), ("ALPACA_SECRET_KEY", "APCA_API_SECRET_KEY")),
        fleet.IBKR: (("IBKR_HOST",), ("IBKR_PORT",), ("IBKR_CLIENT_ID",), ("IBKR_ACCOUNT",))}
for _t in fleet.TOPSTEP: KEYS[_t] = (("PROJECTX_USERNAME",), ("PROJECTX_API_KEY",), ("PROJECTX_ACCOUNT_ID",))
MNQ_POINT = 2.0


def data_dir() -> str: return fleet.data_dir()
def tickets_dir() -> str: return os.path.join(data_dir(), "tickets")
def status_path() -> str: return os.path.join(data_dir(), "tickets_status.json")


def missing_keys(account_type: str, env=None) -> list:
    """Names (never values) of the environment variables still missing for this account type. A group with alternatives is shown as 'A or B'."""
    env = os.environ if env is None else env
    return [" or ".join(g) for g in KEYS.get(account_type, ()) if not any(env.get(n) for n in g)]


def tickets_from_plan(plan: dict) -> list:
    """One ticket per planned trade of every account. Pure."""
    out = []
    for p in plan["plans"]:
        for t in p["trades"]:
            tid = hashlib.sha1("|".join(str(x) for x in (plan["trade_day"], p["account"], t["rule"], t["symbol"], t["side"])).encode()).hexdigest()[:12]
            tk = {"ticket_id": tid, "day": plan["trade_day"], "account": p["account"], "account_type": p["type"], "account_mode": p.get("mode", "paper"), "rule": t["rule"], "symbol": t["symbol"], "side": t["side"],
                  "entry_rule": t["entry"], "stop": t["stop"], "exit_rule": t["exit"], "conditional": bool(t.get("conditional")), "shadow_only": bool(t["shadow_only"]), "live_eligible": bool(t["live_eligible"]),
                  "ready": bool(t["ready"]), "manual_only": bool(t.get("manual_only")), "gate_reasons": list(t["gate_reasons"]), "data_date": t.get("data_date"), "mode": "SHADOW",
                  "preview": not t["ready"], "blocked_symbol": t.get("blocked_symbol")}
            if "contracts" in t: tk.update(contracts=t["contracts"], stop_points=t["stop_points"], risk_usd=round(t["risk_usd"], 2), price_ref=t.get("price_ref"), notional=round((t.get("price_ref") or 0) * t["contracts"] * MNQ_POINT, 2) or None)
            else: tk["notional"] = t["notional"]
            out.append(tk)
    return sorted(out, key=lambda k: (k["account"], k["rule"], k["symbol"]))


def refusals(ticket: dict, account: dict, plan: dict, env=None, today: date | None = None, use_guard: bool = True) -> list:
    """EVERY reason this ticket may not go to a broker adapter. An empty list means every gate holds. No early return, so the person sees all of them."""
    env = os.environ if env is None else env; today = today or datetime.now(UK).date(); why = []; typ = ticket["account_type"]
    from algo import guard
    if not os.path.exists(os.path.join(guard.HERE, "ARMED")): why.append("algo/ARMED does not exist (only a person creates it)")
    if guard.killed(): why.append("algo/KILL exists, nothing is ever sent while it does")
    if not (account or {}).get("enabled"): why.append("the account's enabled flag is false in accounts.json")
    if not ticket.get("ready"): why.append("the account has not started (status planned), so this is a preview")
    g = (plan.get("gates") or {}).get(ticket["rule"])
    if g is None: why.append(f"rule {ticket['rule']} is unknown to the fleet policy")
    elif not g["live_ok"]: why += [f"rule {ticket['rule']} is shadow: {r}" for r in g["reasons"]]
    if ticket.get("shadow_only"): why.append("the rule is below PAPER on the ladder: shadow only")
    miss = missing_keys(typ, env)
    if miss: why.append("keys missing from the environment: " + ", ".join(miss))
    if ticket.get("conditional"): why.append("conditional intraday ticket (the side depends on the in session signal): manual only")
    if typ == fleet.LIVE: why.append("TOPSTEP_LIVE accounts are always manual tickets: ProjectX cannot trade Live Funded accounts and Topstep prohibits API orders from a VPS, VPN or remote server")
    if typ in fleet.TOPSTEP and not plan.get("local_only"): why.append("Topstep local_only is false in fleet_policy.json: Topstep prohibits API orders from a VPS, VPN or remote server, so only manual tickets until Topstep confirms your setup in writing")
    if typ == fleet.ALPACA and ticket.get("account_mode") == "live": why.append("Alpaca live: no live adapter exists (algo/broker_alpaca.py is the paper host only and its writes are disabled), so manual tickets only")
    if use_guard: why += _guard_reasons(ticket, account or {}, today)
    return why


def _guard_reasons(ticket: dict, account: dict, today: date) -> list:
    from algo import guard
    side = ticket["side"] if ticket["side"] in ("buy", "sell") else None; notional = ticket.get("notional")
    order = {"symbol": ticket["symbol"], "side": side, "notional": notional, "adds_risk": True, "edge": ticket["rule"]}
    bal = float(account.get("balance") or 0.0); acct = {"equity": bal, "last_equity": bal - float(account.get("day_pnl") or 0.0) if bal else bal}
    try: dd = date.fromisoformat(ticket["data_date"]) if ticket.get("data_date") else today
    except ValueError: dd = today
    try: return ["guard: " + r for r in guard.check_order(order, acct, float(notional or 0.0), dd)]
    except Exception as e: return [f"guard: error {type(e).__name__}"]


def _default_adapter(typ: str):
    if typ == fleet.ALPACA:
        from algo.broker_alpaca import AlpacaPaper
        return AlpacaPaper()
    if typ == fleet.IBKR:
        from algo.brokers.ibkr import IBKRBroker
        return IBKRBroker(mode="paper")
    from algo.brokers.topstepx import TopstepXBroker
    return TopstepXBroker(mode="paper")


def route(ticket: dict, account: dict, plan: dict, adapters: dict | None = None, shadow_path: str | None = None, env=None, today: date | None = None, log_path: str | None = None) -> dict:
    """The only path from a ticket to an adapter. Refuses unless every gate holds, and even then hands the order to the existing adapter, which applies its own checks and refusals.
    Returns {"ticket_id", "decision": SHADOW | ADAPTER_REFUSED | SENT_TO_ADAPTER | ADAPTER_ERROR, "reasons": [...]}. Never raises."""
    today = today or datetime.now(UK).date()
    try: why = refusals(ticket, account, plan, env, today)
    except Exception as e: why = [f"gate check failed: {type(e).__name__}"]
    res = {"ticket_id": ticket["ticket_id"], "account": ticket["account"], "rule": ticket["rule"], "decision": "SHADOW", "reasons": why, "at": datetime.now(UK).isoformat(timespec="seconds")}
    order = {"symbol": ticket["symbol"], "side": ticket["side"], "notional": ticket.get("notional"), "edge": ticket["rule"], "adds_risk": True}
    if why:
        try:
            from algo.brokers.shadow import ShadowBroker
            bal = float((account or {}).get("balance") or 0.0)
            ShadowBroker(acct={"equity": bal, "last_equity": bal}, path=shadow_path).record_intent(order, None, float(ticket.get("notional") or 0.0), today)
        except Exception: pass
    else:
        try:
            ad = (adapters or {}).get(ticket["account_type"]); ad = ad() if callable(ad) else ad or _default_adapter(ticket["account_type"])
            bal = float(account.get("balance") or 0.0); acct = {"equity": bal, "last_equity": bal}; dd = date.fromisoformat(ticket["data_date"]) if ticket.get("data_date") else today
            if hasattr(ad, "place_order"): res["result"] = str(ad.place_order(order, acct, float(order["notional"] or 0.0), dd)); res["decision"] = "SENT_TO_ADAPTER"
            else: res["result"] = str(ad.submit(ticket["symbol"], ticket["side"], notional=order["notional"])); res["decision"] = "SENT_TO_ADAPTER"
        except Exception as e:
            from algo.brokers.base import OrderRefused
            res["decision"] = "ADAPTER_REFUSED" if isinstance(e, OrderRefused) else "ADAPTER_ERROR"; res["reasons"] = getattr(e, "reasons", [f"{type(e).__name__}"])
    try:
        p = log_path or os.path.join(tickets_dir(), f"route_{ticket['day']}.jsonl"); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a") as f: f.write(json.dumps(res, default=str) + "\n")
    except OSError: pass
    return res


def render(tickets: list, plan: dict) -> str:
    L = ["# Order tickets", "", f"Written {plan['generated_uk']} UK by python3 -m algo.fleet_tickets for the trading day {plan['trade_day']}. NOTHING HERE WAS SENT. These are tickets for you to place by hand, or previews. "
         "Every ticket is SHADOW until all the gates in algo/fleet_tickets.py hold (ARMED, no KILL, account enabled, rule set to SMALL_LIVE or FULL by you, keys in the environment, guard limits, and for Topstep local_only).", "",
         "How to use a ticket by hand: place it only if its status line says LIVE ELIGIBLE and you have decided to trade that account. A line marked PREVIEW or SHADOW is a record of what the system would do, not an instruction.", ""]
    if not tickets: L += ["No tickets for this day: no account has a trade planned.", ""]
    acct = {a["name"]: a for a in plan["accounts"]}
    for name in sorted({t["account"] for t in tickets}):
        L += [f"## {name}", "", "| ticket | rule | symbol | side | size | entry rule | stop | exit rule | status |", "|---|---|---|---|---|---|---|---|---|"]
        for t in [x for x in tickets if x["account"] == name]:
            size = f"{t['contracts']} contract{'s' if t['contracts'] != 1 else ''}" if "contracts" in t else f"about ${t['notional']:,.0f}"
            status = "PREVIEW (account not started)" if t["preview"] else "SHADOW ONLY RULE" if t["shadow_only"] else "LIVE ELIGIBLE (still needs every gate at send time)" if t["live_eligible"] else "SHADOW"
            L.append(f"| {t['ticket_id']} | {t['rule']} | {t['symbol']} | {t['side']} | {size} | {t['entry_rule']} | {t['stop']} | {t['exit_rule']} | {status} |")
        sample = next(x for x in tickets if x["account"] == name)
        why = refusals(sample, acct.get(name, {}), plan, use_guard=False)
        L += ["", "Why these tickets are not sent by the system (checked without the guard; the guard limits are checked at send time): " + ("; ".join(why) if why else "every non guard gate holds"), ""]
    return "\n".join(L) + "\n"


def write_tickets(tickets: list, plan: dict) -> dict:
    """algo/data/tickets/YYYY-MM-DD.jsonl (an older different file for the same day is renamed with a suffix, never deleted) and desk/TICKETS.md."""
    os.makedirs(tickets_dir(), exist_ok=True); p = os.path.join(tickets_dir(), f"{plan['trade_day']}.jsonl"); body = "".join(json.dumps(t, sort_keys=True, default=str) + "\n" for t in tickets)
    if os.path.exists(p) and open(p).read() != body: os.rename(p, p + f".superseded-{datetime.now(UK):%H%M%S}")
    if not os.path.exists(p): open(p, "w").write(body)
    os.makedirs(fleet.out_dir(), exist_ok=True); md = os.path.join(fleet.out_dir(), "TICKETS.md"); open(md, "w").write(render(tickets, plan))
    return {"jsonl": p, "md": md, "n": len(tickets)}


def run_safe(now: datetime | None = None) -> dict:
    """Build the plan, write tickets and desk/TICKETS.md. Report only: it never calls route(). NEVER raises, the result goes to tickets_status.json which algo/health.py reads."""
    now = now or datetime.now(UK)
    try:
        plan = fleet.build_plan(fleet.gather(now)); tk = tickets_from_plan(plan); w = write_tickets(tk, plan)
        res = {"ok": True, "run_uk": f"{now:%Y-%m-%d %H:%M}", "headline": f"{w['n']} ticket(s) for {plan['trade_day']}, {sum(1 for t in tk if t['live_eligible'])} live eligible, all SHADOW", "error": None, **w}
    except Exception as ex:
        res = {"ok": False, "run_uk": f"{now:%Y-%m-%d %H:%M}", "headline": "ticket run failed", "error": f"{type(ex).__name__}: {str(ex)[:200]}"}
    try:
        os.makedirs(data_dir(), exist_ok=True); json.dump(res, open(status_path(), "w"), indent=1)
    except OSError: pass
    return res


def health_problems() -> list:
    try: s = json.load(open(status_path()))
    except (OSError, ValueError): return []
    return [] if s.get("ok") else [f"fleet tickets failed at {s.get('run_uk')}: {s.get('error')} (desk/TICKETS.md may be stale)"]


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "route":
        plan = fleet.build_plan(ctx := fleet.gather()); acct = {a["name"]: a for a in ctx["accounts"]}
        for t in tickets_from_plan(plan):
            r = route(t, acct.get(t["account"], {}), plan); print(f"{r['decision']:<16} {t['account']} {t['rule']} {t['symbol']}: {len(r['reasons'])} reason(s)")
        return 0
    r = run_safe(); print(("OK " if r["ok"] else "FAILED ") + (r["headline"] if r["ok"] else r["error"])); return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
