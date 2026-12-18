"""Pre registrations and their append only evidence logs (desk/prereg). Research only: no orders, no keys, no sizing.

Two frozen convexity hypotheses (from outputs/robust/r14_100x.md, frozen 2026-10-05, no refinement allowed):
  NFP_OPTION_ENTRY_v1         QQQ 0DTE call and put bought at 10:30 ET on payrolls day, premium near $0.10, held to the close. 24 fresh events needed.
  EARNINGS_WING_CHEAP_IV_v1   earnings wings at 2.0 implied moves when the implied move is below the stock's own median past move. 40 qualifying fresh events needed (held out names).

Each has desk/prereg/<id>.md (the frozen text) and desk/prereg/<id>.log.jsonl (the evidence log). The log is APPEND ONLY and hash chained: every line carries the sha256 of the line before it,
so an edited or removed line breaks the chain and verify_chain says so. The first line records the sha256 of the frozen text; if the text ever changes, a prereg_file_changed line is appended.
The living daily run (check) appends a line only when a qualifying fresh event occurs: an NFP day after the freeze date whose session has finished, or an earnings report after the freeze
whose reaction day has finished AND whose supplied inputs (algo/data/prereg/earnings_inputs.json) satisfy the rule. Outcomes are appended only by record_outcome with real entry and exit data.

  python3 -m algo.prereg            print the status of both logs
"""
from __future__ import annotations
import hashlib, json, math, os, sys
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np

UK, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN = "2026-10-05"
SPECS = {"NFP_OPTION_ENTRY_v1": {"needed": 24, "kind": "nfp", "halves": 12}, "EARNINGS_WING_CHEAP_IV_v1": {"needed": 40, "kind": "earnings", "halves": 20}}
R14_18 = "AAPL ADBE AMD AMZN AVGO COIN CRM GOOGL META MSFT MSTR MU NFLX NVDA ORCL PLTR SMCI TSLA".split()
MIN_PAST, BOOT_N, BOOT_SEED, FILLS = 4, 10_000, 20261005, ("trade_print", "bid_ask")


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def prereg_dir() -> str:
    return os.environ.get("PREREG_DIR") or (os.path.join(data_dir(), "prereg_docs") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "prereg"))


def work_dir() -> str:
    d = os.path.join(data_dir(), "prereg"); os.makedirs(d, exist_ok=True); return d


def md_path(pid: str) -> str: return os.path.join(prereg_dir(), f"{pid}.md")
def log_path(pid: str) -> str: return os.path.join(prereg_dir(), f"{pid}.log.jsonl")
def _h(b) -> str: return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


# ------------------------------------------------------------------ the append only chained log
def _raw_lines(pid: str) -> list[str]:
    p = log_path(pid)
    return [ln for ln in open(p).read().split("\n") if ln.strip()] if os.path.exists(p) else []


def read_log(pid: str) -> list[dict]:
    return [json.loads(ln) for ln in _raw_lines(pid)]


def verify_chain(pid: str) -> tuple[bool, str]:
    """True when every line carries the hash of the line before it and the sequence numbers run 1, 2, 3, ..."""
    prev = ""
    for i, ln in enumerate(_raw_lines(pid), 1):
        try: r = json.loads(ln)
        except ValueError: return False, f"line {i} is not valid JSON"
        if r.get("seq") != i: return False, f"line {i} has seq {r.get('seq')}"
        if r.get("prev") != prev: return False, f"line {i} does not carry the hash of line {i - 1}: an earlier line was edited or removed"
        prev = _h(ln)
    return True, "chain intact"


def append(pid: str, rec: dict) -> dict:
    """Append one line (never edit or delete). Refuses when the frozen text is missing or the chain is already broken."""
    if pid not in SPECS: raise KeyError(pid)
    if not os.path.exists(md_path(pid)): raise FileNotFoundError(f"frozen text {md_path(pid)} is missing")
    ok, msg = verify_chain(pid)
    if not ok: raise RuntimeError(f"{pid} log is broken: {msg}")
    lines = _raw_lines(pid); full = {"seq": len(lines) + 1, "logged_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prev": _h(lines[-1]) if lines else "", **rec}
    os.makedirs(prereg_dir(), exist_ok=True)
    with open(log_path(pid), "a") as f: f.write(json.dumps(full, sort_keys=True) + "\n")
    return full


def ensure_log(pid: str) -> str:
    """Create the log with its freeze line, and record any later change of the frozen text. Returns 'created', 'ok' or 'text_changed'."""
    sha = _h(open(md_path(pid), "rb").read())
    if not _raw_lines(pid):
        append(pid, {"type": "freeze", "prereg": pid, "prereg_sha256": sha, "frozen_on": FROZEN, "needed": SPECS[pid]["needed"]}); return "created"
    last = [r for r in read_log(pid) if r["type"] in ("freeze", "prereg_file_changed")][-1]
    if last["prereg_sha256"] != sha:
        append(pid, {"type": "prereg_file_changed", "prereg_sha256": sha, "warning": "the frozen text no longer matches the text that was frozen; results are void unless the change is explained"}); return "text_changed"
    return "ok"


# ------------------------------------------------------------------ events
def nfp_days(start: date, end: date) -> list[date]:
    """NFP release days in (start, end]: the official dates in algo/data/prereg/nfp_dates.json when present, else the first Friday of each month."""
    p = os.path.join(work_dir(), "nfp_dates.json")
    if os.path.exists(p):
        try: return sorted(d for d in (date.fromisoformat(x) for x in json.load(open(p))) if start < d <= end)
        except (ValueError, TypeError): pass
    out, y, m = [], start.year, start.month
    while date(y, m, 1) <= end:
        d = date(y, m, 1); d += timedelta((4 - d.weekday()) % 7)
        if start < d <= end: out.append(d)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def earnings_events(cache: dict | None = None, universe=None) -> list[dict]:
    """Reports from the genie earnings cache: ticker, report date (ET), whether it is after the close, the reaction day, and primary or secondary universe."""
    from algo import genie_edges as E, shadow_rules as R
    if cache is None:
        p = os.path.join(data_dir(), "genie_earnings_cache.json"); cache = json.load(open(p)) if os.path.exists(p) else {}
    out = []
    for t in (universe or E.EARN_UNIVERSE):
        for ds in cache.get(t + "|all", {}).get("dates", []):
            dt = datetime.fromisoformat(ds)
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            et = dt.astimezone(NY); after = et.hour >= 16
            rep = et.date(); react = R.next_session(rep) if after else rep
            out.append({"event_id": f"EARN-{t}-{rep}", "ticker": t, "report_date": str(rep), "after_close": after, "reaction_day": str(react), "universe": "secondary" if t in R14_18 else "primary"})
    return sorted(out, key=lambda e: e["report_date"])


def qualifies_earnings(inp: dict | None) -> tuple[bool, str]:
    """The frozen rule: implied move strictly below the stock's own median past reaction, with at least 4 past events."""
    if not inp: return False, "awaiting inputs"
    try: im, med, n = float(inp["implied_move"]), float(inp["median_past_move"]), int(inp["n_past"])
    except (KeyError, TypeError, ValueError): return False, "inputs incomplete"
    if not (math.isfinite(im) and math.isfinite(med)) or im <= 0 or med <= 0: return False, "inputs not usable"
    if n < MIN_PAST: return False, f"only {n} past events (need {MIN_PAST})"
    return (im < med), f"implied move {im:.3f} against own median past move {med:.3f}" + ("" if im < med else ": not cheap")


def check(now: datetime | None = None, last_session: date | None = None, cache: dict | None = None) -> dict:
    """Daily step. Appends a line only for a qualifying fresh event; everything else is reported and, for earnings, kept in the working file pending.json (not evidence)."""
    from algo import journal
    now = now or datetime.now(UK); last = last_session or journal.last_complete("SPY", now.astimezone(timezone.utc)); out = {"created": [], "nfp_logged": [], "earnings_logged": [], "pending": 0, "notes": []}
    freeze = date.fromisoformat(FROZEN)
    for pid in SPECS:
        if not os.path.exists(md_path(pid)): out["notes"].append(f"{pid}: frozen text missing, nothing logged"); continue
        st = ensure_log(pid)
        if st != "ok": out["created" if st == "created" else "notes"].append(f"{pid}: {st}")
    if os.path.exists(md_path("NFP_OPTION_ENTRY_v1")):
        have = {r.get("event_id") for r in read_log("NFP_OPTION_ENTRY_v1") if r["type"] == "event"}
        for d in nfp_days(freeze, last):
            eid = f"NFP-{d}"
            if eid in have: continue
            append("NFP_OPTION_ENTRY_v1", {"type": "event", "event_id": eid, "date": str(d), "qualifies": True, "universe": "QQQ", "entry": "10:30 ET, one OTM call and one OTM put nearest $0.10",
                                           "exit": "16:00 ET close", "status": "awaiting_outcome", "note": "payrolls day after the freeze; outcome is appended only with real entry and exit data"})
            out["nfp_logged"].append(eid)
    pid = "EARNINGS_WING_CHEAP_IV_v1"
    if os.path.exists(md_path(pid)):
        have = {r.get("event_id") for r in read_log(pid) if r["type"] == "event"}; pend_p = os.path.join(work_dir(), "pending.json")
        try: inputs = json.load(open(os.path.join(work_dir(), "earnings_inputs.json")))
        except Exception: inputs = {}
        try: pend = json.load(open(pend_p))
        except Exception: pend = {}
        try: evs = earnings_events(cache)
        except Exception as e: evs = []; out["notes"].append(f"earnings cache unavailable ({type(e).__name__})")
        for e in evs:
            if date.fromisoformat(e["report_date"]) <= freeze or date.fromisoformat(e["reaction_day"]) > last or e["event_id"] in have: continue
            ok, why = qualifies_earnings(inputs.get(e["event_id"]))
            if ok:
                append(pid, {"type": "event", **e, "qualifies": True, "inputs": inputs[e["event_id"]], "rule_check": why, "status": "awaiting_outcome"}); out["earnings_logged"].append(e["event_id"]); pend.pop(e["event_id"], None)
            else: pend[e["event_id"]] = {**e, "state": "awaiting_inputs" if why in ("awaiting inputs", "inputs incomplete") else "did_not_qualify", "why": why}
        json.dump(pend, open(pend_p, "w"), indent=1); out["pending"] = len(pend)
    return out


def record_outcome(pid: str, event_id: str, outcome: dict) -> dict:
    """Append the real entry and exit result of a logged event (once). outcome needs net_return (decimal, after costs), fill_basis (trade_print or bid_ask), entry and exit descriptions."""
    ev = [r for r in read_log(pid) if r["type"] == "event" and r["event_id"] == event_id]
    if not ev: raise KeyError(f"no logged qualifying event {event_id}")
    if any(r["type"] == "outcome" and r["event_id"] == event_id for r in read_log(pid)): raise ValueError(f"{event_id} already has an outcome (the log is append only)")
    nr = outcome.get("net_return")
    if not isinstance(nr, (int, float)) or not math.isfinite(nr): raise ValueError("net_return must be a finite number")
    if outcome.get("fill_basis") not in FILLS: raise ValueError(f"fill_basis must be one of {FILLS}")
    return append(pid, {"type": "outcome", "event_id": event_id, **outcome})


def _outcomes(pid: str) -> list[dict]:
    ev = {r["event_id"]: r for r in read_log(pid) if r["type"] == "event" and r.get("universe", "primary") != "secondary"}
    return [r for r in read_log(pid) if r["type"] == "outcome" and r["event_id"] in ev]


def evaluate(pid: str) -> dict:
    """The frozen pass condition. Returns {'status': 'not_yet', ...} until exactly the required number of events have outcomes; then the four tests and the verdict. Evaluate once."""
    need = SPECS[pid]["needed"]; o = _outcomes(pid)
    if len(o) < need: return {"status": "not_yet", "outcomes": len(o), "needed": need}
    o = o[:need]; x = np.array([r["net_return"] for r in o], float); h = SPECS[pid]["halves"]
    rng = np.random.default_rng(BOOT_SEED); boot = rng.choice(x, size=(BOOT_N, need)).mean(axis=1)
    p5 = float(np.percentile(boot, 5)); halves = (float(x[:h].mean()), float(x[h:].mean())); ex_best = float(np.delete(x, int(np.argmax(x))).mean()); n_bidask = sum(1 for r in o if r["fill_basis"] == "bid_ask")
    t = {"bootstrap_p5_above_zero": p5 > 0, "both_halves_positive": halves[0] > 0 and halves[1] > 0, "positive_without_best_event": ex_best > 0, "executable": n_bidask >= need // 2}
    core = t["bootstrap_p5_above_zero"] and t["both_halves_positive"] and t["positive_without_best_event"]
    verdict = ("PASS: stays alive as a hedge candidate, no size" if core and t["executable"] else "positive on prints or closes, UNVERIFIED as executable" if core else "FAIL: closed as a dead end")
    return {"status": "evaluated", "events": need, "mean": round(float(x.mean()), 4), "bootstrap_p5": round(p5, 4), "halves": [round(v, 4) for v in halves], "mean_without_best_event": round(ex_best, 4),
            "bid_ask_events": n_bidask, "tests": t, "verdict": verdict}


def summary() -> dict:
    """Per pre registration: qualifying fresh events logged (primary universe for earnings), outcomes, events needed, log path and chain state."""
    out = {}
    for pid, s in SPECS.items():
        try:
            ev = [r for r in read_log(pid) if r["type"] == "event" and r.get("universe", "primary") != "secondary"]; ok, msg = verify_chain(pid)
            out[pid] = {"events": len(ev), "outcomes": len(_outcomes(pid)), "needed": s["needed"], "log": os.path.relpath(log_path(pid), ROOT) if log_path(pid).startswith(ROOT) else log_path(pid), "chain": msg}
        except Exception as e: out[pid] = {"events": 0, "outcomes": 0, "needed": s["needed"], "log": f"unavailable ({type(e).__name__})", "chain": "unknown"}
    return out


if __name__ == "__main__":
    for k, v in summary().items(): print(f"{k}: {v['events']} events, {v['outcomes']} outcomes, need {v['needed']}, {v['chain']}, {v['log']}")
