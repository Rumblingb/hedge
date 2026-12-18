"""Daily health check for the living algo. Fails loudly when a trading day is missing an output.

For every finished US trading session since START (default 5 Oct 2026, the last 8 sessions at most) it checks:
  * the living daily ran on that UK date and EVERY step logged status ok with a non empty summary (algo/logs/YYYYMMDD.jsonl)
  * the shadow book wrote desk/shadow/pnl_YYYYMMDD.md and has an equity row for the session
  * the genie plan (genie_plan_YYYYMMDD.json) and the evidence receipt (receipt_YYYYMMDD.json) exist for that date
A problem is not hidden by a later catch up run: a missed evening run stays a problem until it is acknowledged on purpose
in algo/data/health_ack.json (a list of session dates, written by a person).

  python3 -m algo.health          prints the result, exit 1 on any problem
Run inside `python3 -m algo.living daily` as its last step (non zero exit, a line in the daily output, desk/HEALTH.md).
Reads files only. Never calls a vendor and never sends anything.
"""
from __future__ import annotations
import csv, glob, json, os, sys
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
START = date(2026, 10, 5)
STEP_SINCE = {"fwdrules": date(2026, 10, 6)}            # a step added later is required only for sessions from the day it was added
MAX_SESSIONS = 8
STEPS = ("state", "fwdrules", "gamma", "booktrue", "genie", "settle", "intraday", "btcsunday", "shadow", "evidence", "ladder", "prereg")   # the living daily steps that run every day (scorecard is Fridays only, health is this check)


def _data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def _logdir() -> str:
    from algo import log
    return log.LOGDIR


def _report_dir() -> str:
    from algo import shadow_book
    return shadow_book.report_dir()


def _start() -> date:
    v = os.environ.get("HEALTH_START")
    return date.fromisoformat(v) if v else START


def acknowledged() -> set:
    try: return {str(x) for x in json.load(open(os.path.join(_data_dir(), "health_ack.json")))}
    except Exception: return set()


def sessions(now: datetime | None = None) -> list:
    """Finished US sessions from START up to the last complete one (at most MAX_SESSIONS, newest last)."""
    from algo import journal, shadow_rules as R
    now = now or datetime.now(timezone.utc); last = journal.last_complete("SPY", now); d, out = _start(), []
    while d <= last:
        if R.is_session(d): out.append(d)
        d += timedelta(days=1)
    return out[-MAX_SESSIONS:]


def _log_entries(day: date, logdir: str) -> list:
    p = os.path.join(logdir, f"{day:%Y%m%d}.jsonl"); out = []
    if not os.path.exists(p): return out
    for line in open(p):
        try: out.append(json.loads(line))
        except Exception: continue
    return out


def check(now: datetime | None = None, logdir: str | None = None, steps=STEPS) -> dict:
    """Returns {"ok": bool, "problems": [...], "sessions": [...], "checked": n}. Never raises for a missing file, that is a problem."""
    logdir = logdir or _logdir(); dd = _data_dir(); rd = _report_dir(); ack = acknowledged(); problems = []; days = sessions(now)
    try: eq = {r["date"] for r in csv.DictReader(open(os.path.join(dd, "shadow", "equity.csv")))}
    except Exception: eq = set()
    for D in days:
        s = str(D); tag = f"{D:%a %d %b}"; found = []
        if s in ack: continue
        ents = _log_entries(D, logdir)
        if not ents: found.append("no living daily run logged on that date")
        else:
            last = {}
            for e in ents:
                n = str(e.get("step", ""))
                if n.startswith("living."): last[n[7:]] = e                                # the latest entry per step wins (a re run repairs a failure)
            for n in steps:
                if D < STEP_SINCE.get(n, START): continue
                e = last.get(n)
                if e is None: found.append(f"step {n} produced no log line")
                elif e.get("status") != "ok": found.append(f"step {n} status {e.get('status')}")
                elif not str(e.get("summary") or "").strip(): found.append(f"step {n} produced no output")
        if not (os.path.exists(os.path.join(rd, f"pnl_{D:%Y%m%d}.md")) and os.path.getsize(os.path.join(rd, f"pnl_{D:%Y%m%d}.md")) > 0): found.append("no shadow report pnl_" + f"{D:%Y%m%d}.md")
        if s not in eq: found.append("no shadow equity row")
        if not os.path.exists(os.path.join(dd, f"genie_plan_{D:%Y%m%d}.json")): found.append("no genie plan")
        if not glob.glob(os.path.join(dd, "evidence", f"receipt_{D:%Y%m%d}.json")): found.append("no evidence receipt")
        problems += [f"{tag}: {f}" for f in found]
    today = (now or datetime.now(UK)).astimezone(UK).date()                             # today's run too, even before today's session has finished: a step that failed or said nothing is a problem now
    if today not in days:
        last = {}
        for e in _log_entries(today, logdir):
            n = str(e.get("step", ""))
            if n.startswith("living."): last[n[7:]] = e
        for n in steps:
            e = last.get(n)
            if e is not None and (e.get("status") != "ok" or not str(e.get("summary") or "").strip()) and str(today) not in ack:
                problems.append(f"{today:%a %d %b} run: step {n} " + (f"status {e.get('status')}" if e.get("status") != "ok" else "produced no output"))
    try:
        from algo import insider_feed
        problems += insider_feed.health_problems()                                       # the last INSIDER_BUY_100K feed run did not complete (network or parse problem)
    except Exception: pass
    try:
        from algo import proof
        problems += proof.health_problems()                                              # the last proof tracker run failed (desk/PROOF.md may be stale)
    except Exception: pass
    for mod in ("fleet", "fleet_tickets"):
        try:
            m = __import__("algo." + mod, fromlist=["health_problems"])
            problems += m.health_problems()                                                 # the last fleet plan or ticket run failed (desk/FLEET.md or desk/TICKETS.md may be stale)
        except Exception: pass
    return {"ok": not problems, "problems": problems, "sessions": [str(d) for d in days], "checked": len(days)}


def line(r: dict) -> str:
    if r["ok"]: return f"HEALTH OK: {r['checked']} trading days checked ({', '.join(r['sessions'][-3:]) or 'none yet'}), every step logged output, shadow report written for each."
    return f"HEALTH FAILED: {len(r['problems'])} problems over {r['checked']} trading days. " + "; ".join(r["problems"][:6]) + (" ..." if len(r["problems"]) > 6 else "")


def write(r: dict, path: str | None = None, by: str = "python3 -m algo.living daily") -> str:
    if path is None:
        from algo import journal
        path = os.path.join(_data_dir(), "HEALTH.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(journal.ROOT, "desk", "HEALTH.md")
    L = ["# Daily health check", "", f"Written {datetime.now(UK):%a %d %b %Y %H:%M} UK by {by}.", "", line(r), ""]
    if r["problems"]: L += ["## Problems", ""] + [f"* {p}" for p in r["problems"]] + ["", "A missed run stays listed on purpose. After checking it, a person can add the date to algo/data/health_ack.json (a list of dates)."]
    else: L.append("No problems.")
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w").write("\n".join(L) + "\n"); return path


def main(argv=None) -> int:
    r = check(); print(line(r)); [print("  " + p) for p in r["problems"]]; write(r); return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
