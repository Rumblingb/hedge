"""The blackbox: one orchestrator that runs the whole desk end to end in five phases. PAPER AND SHADOW ONLY: it sends nothing, imports no broker, no guard, no exec_jev, no run_daily, reads no key, never creates algo/ARMED.

  python3 -m algo.blackbox run --phase preopen|dip|close|weekly|monthly|auto [--force] [--any-time] [--dry-run] [--for-date YYYY-MM-DD] [--fresh-state] [--no-health]
  python3 -m algo.blackbox status      rewrite desk/BLACKBOX_STATUS.md and desk/BLACKBOX_ALERT.md without running anything
  python3 -m algo.blackbox plist       print the launchd file this code generates (desk/ops/com.rajiv.blackbox.plist is written from it)
  python3 -m algo.blackbox ack ID      acknowledge an alert by hand after looking at it (a person does this, nothing else does)

Phases (UK time, see SCHEDULE):
  preopen 14:05 Mon to Fri   pre open brief, intents check, total risk, news tone if the local Ollama passes its health check. Information, plans nothing.
  dip     20:50 Mon to Fri   the SPY and IWM overnight dip check (paper journal).
  close   21:25 every day    state, gamma, true book marks, risk guard, genie plan, intents, settle, intraday paper, shadow book, second portfolio, evidence, ladder, prereg, health, status.
  weekly  Sat 09:00          bt stats, card harness, replay, multiple testing, true book, second portfolio replay, scorecard, edge scoreboard (desk/SCOREBOARD.md), timing review (desk/TIMING_REVIEW.md), discovery check.
  monthly day 1 10:00        true book review, risk limits, payout and capital plan.
  --for-date D               run a MISSED period late: the marker and the alert belong to period D (UK date), not to today, so today's own run is not blocked
  auto                       what launchd calls: it picks the phase whose slot is due now (see TOLERANCE) so one plist can cover every phase.

One run per phase per period, whoever calls (this code, algo.living daily, a cloud task, launchd, a person):
  * a lock (fcntl flock on algo/data/blackbox/locks/PHASE.lock, released by the OS even on a crash) means a second caller at the same moment sees "busy" and does nothing
  * a marker algo/data/blackbox/markers/PHASE_KEY.json (key: the UK date, or the ISO week for weekly, or the month for monthly) means a finished run is never repeated. A failed run may be retried, three attempts at most. --force overrides, by a person only.
Fail closed: the first step that raises blocks every LATER step that would plan risk (genie plan, intents, shadow book, second portfolio, capital sizing). Steps that only settle, record or report still run so the alert is accurate.
Every run writes desk/HEALTH.md, desk/BLACKBOX_STATUS.md and desk/BLACKBOX_ALERT.md. An alert stays open until its phase later runs ok or a person acknowledges it.
"""
from __future__ import annotations
import contextlib, fcntl, importlib, io, json, os, sys
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
from algo import journal, log

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
PHASES = ("preopen", "dip", "close", "weekly", "monthly")
MAX_ATTEMPTS = 3
# (phase, hour, minute, weekdays Mon=0 or None for every day, day_of_month or None)
SCHEDULE = [("preopen", 14, 5, (0, 1, 2, 3, 4), None), ("dip", 20, 50, (0, 1, 2, 3, 4), None), ("close", 21, 25, None, None), ("weekly", 9, 0, (5,), None), ("monthly", 10, 0, None, 1)]
EARLIEST = {"preopen": time(13, 0), "dip": time(20, 40), "close": time(21, 20), "weekly": time(9, 0), "monthly": time(9, 0)}
DAYS = {"preopen": (0, 1, 2, 3, 4), "dip": (0, 1, 2, 3, 4), "close": None, "weekly": (5, 6), "monthly": None}
TOLERANCE = {"preopen": timedelta(hours=3), "dip": timedelta(minutes=20), "close": timedelta(hours=2, minutes=30), "weekly": timedelta(hours=40), "monthly": timedelta(days=5)}
LAUNCHD_LABEL = "com.rajiv.blackbox"


def bdir(*parts) -> str:
    d = os.path.join(journal.data_dir(), "blackbox", *parts); os.makedirs(d, exist_ok=True); return d


def desk_path(name: str) -> str:
    return os.path.join(journal.data_dir(), name) if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", name)


def _now(now=None) -> datetime:
    return (now.astimezone(UK) if now.tzinfo else now.replace(tzinfo=UK)) if now else datetime.now(UK)


def period_key(phase: str, now: datetime) -> str:
    if phase == "weekly": y, w, _ = now.isocalendar(); return f"{y}W{w:02d}"
    if phase == "monthly": return f"{now:%Y-%m}"
    return f"{now:%Y-%m-%d}"


def window_open(phase: str, now: datetime) -> tuple:
    """(ok, why not). The earliest UK time of the day and the allowed weekdays. Not a latest time: a late run is still better than none, the markers stop repeats."""
    if DAYS[phase] is not None and now.weekday() not in DAYS[phase]: return False, f"{phase} runs only on {'/'.join('Mon Tue Wed Thu Fri Sat Sun'.split()[d] for d in DAYS[phase])}"
    if now.time() < EARLIEST[phase]: return False, f"too early: {phase} starts at {EARLIEST[phase]:%H:%M} UK, now {now:%H:%M}"
    return True, ""


def due_phase(now: datetime) -> str | None:
    """The phase whose slot is the latest one that has started within its tolerance and has no finished marker yet."""
    best = None
    for ph, h, m, wd, dom in SCHEDULE:
        base = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if ph == "weekly":
            if now.weekday() not in (5, 6): continue
            if now.weekday() == 6: base -= timedelta(days=1)
        elif ph == "monthly": base = now.replace(day=dom, hour=h, minute=m, second=0, microsecond=0)
        elif wd is not None and now.weekday() not in wd: continue
        if not (timedelta(0) <= now - base <= TOLERANCE[ph]): continue
        if read_marker(ph, period_key(ph, now)).get("status") == "ok": continue
        if best is None or base > best[0]: best = (base, ph)
    return best[1] if best else None


# ------------------------------------------------------------------ markers, lock, claim
def marker_path(phase: str, key: str) -> str: return os.path.join(bdir("markers"), f"{phase}_{key}.json")


def read_marker(phase: str, key: str) -> dict:
    try:
        with open(marker_path(phase, key)) as f: return json.load(f)
    except (OSError, ValueError): return {}


def write_marker(phase: str, key: str, rec: dict):
    p = marker_path(phase, key); tmp = p + ".tmp"
    with open(tmp, "w") as f: json.dump(rec, f, indent=1, default=str)
    os.replace(tmp, p)


class Claim:
    """Holds the phase lock. finish() writes the marker and releases the lock. Use as the only way to run a phase."""
    def __init__(self, phase, key, fd, rec, marked, now):
        self.phase, self.key, self.fd, self.rec, self.marked, self.now, self.done = phase, key, fd, rec, marked, now, False

    def finish(self, ok: bool, steps=None, note: str = "", alert: str | None = None):
        if self.done: return
        self.done = True
        try:
            if self.marked:
                self.rec.update(status="ok" if ok else "failed", finished_at=datetime.now(UK).isoformat(timespec="seconds"), steps=steps or [], note=note, alert=alert); write_marker(self.phase, self.key, self.rec)
        finally:
            with contextlib.suppress(OSError): fcntl.flock(self.fd, fcntl.LOCK_UN)
            with contextlib.suppress(OSError): os.close(self.fd)

    def __enter__(self): return self
    def __exit__(self, et, ev, tb):
        if not self.done: self.finish(False, note=f"stopped by {et.__name__ if et else 'exit'}")
        return False


def claim(phase: str, now=None, caller: str = "blackbox", force: bool = False, any_time: bool = False, external: bool = False, mark: bool = True, key_now=None):
    """(Claim or None, reason). reason is "" when claimed, else "busy", "already_done", "gave_up" or "too_early: ...".
    external=True is for another entry point (algo.living daily): outside the phase window it runs UNMARKED (no marker read or written) so a manual morning run never blocks the evening one."""
    now = _now(now); key = period_key(phase, _now(key_now) if key_now else now); ok, why = window_open(phase, now)        # key_now: run a missed period late, the marker belongs to that period
    if not ok and not any_time:
        if external: return Claim(phase, key, os.open(os.devnull, os.O_RDONLY), {}, False, now), ""
        return None, why
    path = os.path.join(bdir("locks"), f"{phase}.lock"); fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: os.close(fd); return None, "busy"
    if not mark:                                                     # a dry run: the lock only, no marker read or written
        os.ftruncate(fd, 0); os.write(fd, json.dumps({"pid": os.getpid(), "caller": caller, "dry": True}).encode()); return Claim(phase, key, fd, {}, False, now), ""
    try:
        os.ftruncate(fd, 0); os.write(fd, json.dumps({"pid": os.getpid(), "caller": caller, "since": now.isoformat(timespec="seconds")}).encode())
        mk = read_marker(phase, key)
        if mk.get("status") == "ok" and not force: fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd); return None, "already_done"
        attempts = int(mk.get("attempts", 0))
        if mk.get("status") in ("failed", "running") and attempts >= MAX_ATTEMPTS and not force: fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd); return None, "gave_up"
        rec = {"phase": phase, "key": key, "status": "running", "attempts": attempts + 1, "caller": caller, "started_at": now.isoformat(timespec="seconds"), "history": (mk.get("history") or []) + ([{"status": mk["status"], "at": mk.get("finished_at") or mk.get("started_at"), "caller": mk.get("caller")}] if mk else [])}
        write_marker(phase, key, rec)
    except BaseException:
        with contextlib.suppress(OSError): fcntl.flock(fd, fcntl.LOCK_UN)
        with contextlib.suppress(OSError): os.close(fd)
        raise
    return Claim(phase, key, fd, rec, True, now), ""


# ------------------------------------------------------------------ alerts (append only)
def alerts_path() -> str: return os.path.join(bdir("alerts"), "alerts.jsonl")
def ack_path() -> str: return os.path.join(bdir(), "alerts_ack.json")


def _alerts() -> list:
    out = []
    if os.path.exists(alerts_path()):
        for line in open(alerts_path()):
            try: out.append(json.loads(line))
            except ValueError: continue
    return out


def add_alert(phase: str, key: str, failed: list, blocked: list, now: datetime) -> str:
    aid = f"{phase}_{key}"
    rec = {"id": aid, "type": "failed", "phase": phase, "key": key, "at": now.isoformat(timespec="seconds"), "failed": failed, "blocked": blocked}
    with open(alerts_path(), "a") as f: f.write(json.dumps(rec) + "\n")
    return aid


def resolve_alert(phase: str, key: str, now: datetime):
    aid = f"{phase}_{key}"
    if any(a["id"] == aid and a["type"] == "failed" for a in _alerts()) and not any(a["id"] == aid and a["type"] == "resolved" for a in _alerts()):
        with open(alerts_path(), "a") as f: f.write(json.dumps({"id": aid, "type": "resolved", "at": now.isoformat(timespec="seconds")}) + "\n")


def acknowledged() -> set:
    try: return {str(x) for x in json.load(open(ack_path()))}
    except Exception: return set()


def acknowledge(aid: str) -> bool:
    """A person's acknowledgement, kept in a list. Nothing in the blackbox calls this on its own."""
    cur = sorted(acknowledged() | {aid}); json.dump(cur, open(ack_path(), "w"), indent=1); return True


def open_alerts() -> list:
    al = _alerts(); res = {a["id"] for a in al if a["type"] == "resolved"}; ack = acknowledged()
    return [a for a in al if a["type"] == "failed" and a["id"] not in res and a["id"] not in ack]


# ------------------------------------------------------------------ steps
class Step:
    def __init__(self, name, fn, risk=False, logname=None, always=False, needs=()):
        self.name, self.fn, self.risk, self.logname, self.always, self.needs = name, fn, risk, logname or f"blackbox.{name}", always, tuple(needs)


def _living(name: str, risk: bool = False) -> Step:
    """A living daily step run under the same log name living.NAME, so desk health reads it exactly as before."""
    def f(ctx):
        from algo import living
        return getattr(living, "s_" + name)(ctx["argv"])
    return Step(name, f, risk, logname=f"living.{ {'book_true': 'booktrue', 'btc_sunday': 'btcsunday'}.get(name, name) }", needs=(f"algo.living:s_{name}",))


def b_accounts_guard(ctx):
    """The risk guard: total open risk and every hard limit before any new risk is planned. A breach raises, so later risk planning is blocked."""
    from algo import accounts
    agg = accounts.aggregate(); ch = accounts.check_limits(agg); hard = [c for c in ch if c["level"] == "HARD"]
    if hard: raise RuntimeError(f"{len(hard)} hard risk limit(s) breached: " + "; ".join(f"{c['where']}: {c['msg']}" for c in hard[:3]))
    sh = agg["shadow"]
    return (f"all hard limits hold; shadow open risk {100 * sh['open_risk_pct']:.2f}% of equity, governor x{sh['governor']:.2f}; {agg['enabled']} account(s) enabled" if sh.get("available") else f"all hard limits hold; shadow book: {sh.get('why')}; {agg['enabled']} account(s) enabled")


def b_accounts_report(ctx):
    from algo import accounts
    agg = accounts.aggregate(); ch = accounts.check_limits(agg)
    return f"{agg['enabled']} account(s) enabled, total open risk ${agg['total_open_risk_usd']:,.0f}, {sum(1 for c in ch if c['level'] == 'HARD')} hard breaches, {sum(1 for c in ch if c['level'] == 'WARN')} warnings"


def b_portfolio2(ctx):
    from algo import portfolio2
    r = portfolio2.run(log=lambda *a, **k: None)
    return f"{portfolio2.summary_line()}; processed {', '.join(r['processed']) or 'none'}; target written {r['target_written']}; ledger {r['ledger']} lines"


def b_intents_check(ctx):
    """Every hash chain of intents verifies and the next entries are on record. Raises on a broken chain."""
    from algo import path_intents as PI, portfolio2, intents
    bad, n = [], 0
    for rule in sorted({f.split(".")[0] for f in os.listdir(PI.dir_()) if f.endswith(".jsonl") and ".outcomes" not in f}) if os.path.isdir(PI.dir_()) else []:
        ok, k = PI.verify_chain(rule); n += k
        if not ok: bad.append(rule)
    ok2, k2 = portfolio2.verify_chain()
    if not ok2: bad.append("portfolio2 targets")
    if bad: raise RuntimeError("intent chain broken: " + ", ".join(bad))
    ic = intents.counts(); w = PI.waiting()
    return f"chains ok ({n} path intents, {k2} portfolio targets); genie intents {ic['intents']} ({ic['settled']} priced, {ic['waiting']} waiting); path intents waiting {len(w)}"


def b_preopen_brief(ctx):
    from algo import living
    rc, out = living._captured(living.preopen)
    if rc not in (0, None): raise RuntimeError(f"pre open brief returned {rc}")
    head = next((l for l in out.splitlines() if l.startswith("Headline:")), "brief written")
    return head[:200]


def b_dip(ctx):
    from algo import overnight_dip
    _, out = living_captured(overnight_dip.check)
    return "; ".join(l.strip() for l in out.splitlines() if l.strip())[:600] or "dip check ran, no output"


def living_captured(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): r = fn(*a, **k)
    return r, buf.getvalue()


def b_news(ctx):
    from algo import local_ai
    return local_ai.news_step(ctx)


def b_health(ctx):
    """The health check plus any open blackbox alert. Writes desk/HEALTH.md. Raises on any problem so the phase is not reported ok."""
    from algo import health
    r = health.check(); extra = [f"blackbox alert open: {a['phase']} {a['key']}, failed {', '.join(x['step'] for x in a['failed'])}" for a in open_alerts() if not (a["phase"] == ctx["phase"] and a["key"] == (ctx.get("key") or period_key(ctx["phase"], ctx["now"])))]
    if extra: r = dict(r, ok=False, problems=r["problems"] + extra)
    health.write(r, by="python3 -m algo.blackbox"); ln = health.line(r)
    if not r["ok"]: raise RuntimeError(ln)
    return ln


def b_capital(ctx):
    from algo import capital
    d = capital.decide(ctx["now"], apply=True); p = capital.write(ctx["now"])
    return f"size dial {d['action']} x{d['from']:g} to x{d['to']:g}; {capital.summary_line()}; plan written {os.path.basename(p)}"


def b_fleet(ctx):
    """Report only: the fleet plan (desk/FLEET.md). run_safe never raises: a failure is written to fleet_status.json, which algo/health.py reports. Never feeds risk planning."""
    from algo import fleet
    r = fleet.run_safe(ctx["now"]); return ("fleet plan written: " + r["headline"]) if r["ok"] else f"FLEET PLAN FAILED (shows in health): {r['error']}"


def b_tickets(ctx):
    """Report only: order tickets (algo/data/tickets and desk/TICKETS.md), all SHADOW. Never routes a ticket and never raises."""
    from algo import fleet_tickets
    r = fleet_tickets.run_safe(ctx["now"]); return ("tickets written: " + r["headline"]) if r["ok"] else f"TICKETS FAILED (shows in health): {r['error']}"


def b_book_review(ctx):
    from algo import book_true, evidence
    o = book_true.run(log=lambda *a, **k: None, refresh=True); r = evidence.latest_receipt()
    fl = len(r["multitest"]["flagged_for_review"]) if r else 0
    return f"true book through {o['asof']}, {o['n_sources']} sources, scale {o['scale']['recommended']}, demoted now {', '.join(o['demoted_now']) or 'none'}; {fl} rules flagged for review in the latest receipt"


def b_btstats(ctx):
    from algo import bt_stats
    rc, _ = living_captured(bt_stats.main)
    if rc: raise RuntimeError(f"bt_stats returned {rc}")
    return "backtest stats recomputed"


def b_harness(ctx):
    from algo import harness
    rc, out = living_captured(harness.main, ["--all"])
    if rc: raise RuntimeError("a card errored: " + (out.strip().splitlines() or [""])[-1][:120])
    return (out.strip().splitlines() or ["harness ran"])[-1][:200]


def b_replay(ctx):
    from algo import replay
    living_captured(replay.run); return "walk forward replay rows refreshed"


def b_multitest(ctx):
    from algo import multitest
    n = len(multitest.lines()); return f"multiple testing table rebuilt ({n} lines)"


def b_p2_replay(ctx):
    from algo import portfolio2
    s = portfolio2.replay_summary(log=lambda *a, **k: None)
    return f"second portfolio replay {s['from']} to {s['to']}: growth {100 * s['cagr']:.1f}% a year, Sharpe {s['sharpe']:.2f}, max drawdown {100 * s['max_drawdown']:.1f}% (replay, never forward)"


def b_scorecard(ctx):
    from algo import scorecard
    return f"wrote {scorecard.write()}"


def b_scoreboard(ctx):
    from algo import scoreboard
    o = scoreboard.build(ctx["now"]); p = scoreboard.write(ctx["now"]); msg = f"wrote {os.path.basename(p)}: {scoreboard.headline(o)}"
    try:                                                         # the proof tracker runs right after the scoreboard; it never raises, an error is loud in the message and in algo/health.py
        from algo import proof
        msg += " | " + proof.summary_line(proof.run_safe())
    except Exception as e: msg += f" | PROOF ERROR ({type(e).__name__}: {str(e)[:80]})"
    return msg


def b_timing(ctx):
    from algo import timing_review
    o = timing_review.build(ctx["now"]); p = timing_review.write(ctx["now"]); return f"wrote {os.path.basename(p)}: {timing_review.headline(o)}"


def b_discovery_check(ctx):
    """Discovery itself is an AI research task (Claude scheduled research, desk/run_research.sh). The blackbox does not start it: it only checks that it ran this week."""
    import glob
    fs = sorted(glob.glob(os.path.join(ROOT, "desk", "runs", "*.log")), key=os.path.getmtime)
    if not fs: return "no research run logs found in desk/runs (the Claude scheduled research task has not run, or logs are elsewhere)"
    age = (datetime.now(UK) - datetime.fromtimestamp(os.path.getmtime(fs[-1]), UK)).days
    return f"latest research log {os.path.basename(fs[-1])}, {age} day(s) old" + ("; OLDER THAN A WEEK, check the Claude scheduled research task" if age > 7 else "")


def b_status(ctx):
    p = write_status(ctx); return f"wrote {os.path.basename(p)}"


def _close_steps(argv) -> list:
    st = [_living("state"), _living("gamma"), _living("book_true"), Step("accounts", b_accounts_guard, risk=False, logname="blackbox.close.accounts", needs=("algo.accounts:aggregate",)),
          _living("genie", True), _living("fwdrules", True), _living("settle"), _living("intraday"), _living("btc_sunday"), _living("shadow", True),
          Step("portfolio2", b_portfolio2, risk=True, logname="blackbox.close.portfolio2", needs=("algo.portfolio2:run",)), _living("evidence"), _living("ladder"), _living("prereg"),
          Step("fleet", b_fleet, risk=False, logname="blackbox.close.fleet", needs=("algo.fleet:run_safe",)), Step("tickets", b_tickets, risk=False, logname="blackbox.close.tickets", needs=("algo.fleet_tickets:run_safe",))]
    if "--scorecard" in argv or datetime.now(UK).weekday() == 4: st.append(_living("scorecard"))
    if "--no-health" not in argv: st.append(Step("health", b_health, always=True, logname="living.health", needs=("algo.health:check",)))
    return st + [Step("status", b_status, always=True, logname="blackbox.close.status", needs=())]


def steps_for(phase: str, argv=None) -> list:
    argv = argv or []
    if phase == "preopen": return [Step("brief", b_preopen_brief, logname="blackbox.preopen.brief", needs=("algo.living:preopen",)), Step("intents", b_intents_check, logname="blackbox.preopen.intents", needs=("algo.path_intents:verify_chain", "algo.portfolio2:verify_chain", "algo.intents:counts")), Step("accounts", b_accounts_report, logname="blackbox.preopen.accounts", needs=("algo.accounts:check_limits",)),
                                   Step("news", b_news, logname="blackbox.preopen.news", needs=("algo.local_ai:news_step",)),
                                   Step("health", b_health, always=True, logname="blackbox.preopen.health", needs=("algo.health:check",)), Step("status", b_status, always=True, logname="blackbox.preopen.status", needs=())]
    if phase == "dip": return [Step("dip", b_dip, logname="blackbox.dip.check", needs=("algo.overnight_dip:check",)), Step("status", b_status, always=True, logname="blackbox.dip.status", needs=())]
    if phase == "close": return _close_steps(argv)
    if phase == "weekly": return [Step("btstats", b_btstats, needs=("algo.bt_stats:main",)), Step("harness", b_harness, needs=("algo.harness:main",)), Step("replay", b_replay, needs=("algo.replay:run",)), Step("multitest", b_multitest, needs=("algo.multitest:lines",)), Step("book_review", b_book_review, needs=("algo.book_true:run", "algo.evidence:latest_receipt")), Step("p2_replay", b_p2_replay, needs=("algo.portfolio2:replay_summary",)),
                                  Step("scorecard", b_scorecard, needs=("algo.scorecard:write",)), Step("scoreboard", b_scoreboard, needs=("algo.scoreboard:write", "algo.scoreboard:build")), Step("timing", b_timing, needs=("algo.timing_review:write", "algo.timing_review:build")), Step("discovery", b_discovery_check, needs=()), Step("health", b_health, always=True, needs=("algo.health:check",)), Step("status", b_status, always=True, needs=())]
    if phase == "monthly": return [Step("book_review", b_book_review, needs=("algo.book_true:run", "algo.evidence:latest_receipt")), Step("accounts", b_accounts_guard, needs=("algo.accounts:aggregate",)), Step("capital", b_capital, risk=True, needs=("algo.capital:decide", "algo.capital:write")), Step("health", b_health, always=True, needs=("algo.health:check",)), Step("status", b_status, always=True, needs=())]
    raise SystemExit(f"unknown phase {phase}")


# ------------------------------------------------------------------ the run
def run_phase(phase: str, now=None, argv=None, force=False, any_time=False, dry=False, caller="blackbox", steps=None, quiet=False, for_date=None) -> dict:
    """Run one phase under the lock and marker. Returns {"result": ok|failed|busy|already_done|gave_up|refused|dry, "steps": [...], ...}. Never raises for a step error."""
    now = _now(now); argv = argv or []; kn = datetime.combine(for_date, time(12, 0), UK) if for_date else None; out = {"phase": phase, "result": "", "steps": [], "failed": [], "blocked": [], "reason": ""}
    if phase not in PHASES: raise SystemExit(f"unknown phase {phase}")
    if dry:                                                          # takes the lock to prove it works, writes no marker and runs nothing
        c, why = claim(phase, now, caller, force=True, any_time=True, mark=False, key_now=kn)
        if c is None: out.update(result="busy" if why == "busy" else "refused", reason=why); return out
        try:
            for s in (steps or steps_for(phase, argv)):
                status = "would run"
                for nd in s.needs:                                   # every module and function the step calls must import and exist
                    mod, _, attr = nd.partition(":")
                    try:
                        m = importlib.import_module(mod)
                        if attr and not hasattr(m, attr): status = f"WIRING PROBLEM: {mod} has no {attr}"
                    except Exception as e: status = f"WIRING PROBLEM: {mod} ({type(e).__name__}: {str(e)[:60]})"
                if not callable(s.fn): status = "WIRING PROBLEM: not callable"
                if status != "would run": out["failed"].append({"step": s.name, "error": status})
                out["steps"].append({"step": s.name, "status": status, "risk": s.risk, "msg": f"log name {s.logname}" + (", plans risk" if s.risk else "")})
        finally: c.finish(True)
        out["result"] = "dry" if not out["failed"] else "failed"; return out
    c, why = claim(phase, now, caller, force, any_time, key_now=kn)
    if c is None:
        out.update(result={"busy": "busy", "already_done": "already_done", "gave_up": "gave_up"}.get(why, "refused"), reason=why); return out
    if for_date: c.rec["for_date"] = str(for_date); c.rec["caught_up_at"] = now.isoformat(timespec="seconds")
    ctx = {"argv": argv, "now": now, "phase": phase, "results": out["steps"], "key": c.key}; failed_first = None
    try:
        for s in (steps or steps_for(phase, argv)):
            if failed_first and s.risk and not s.always:
                out["steps"].append({"step": s.name, "status": "BLOCKED", "msg": f"not run: step {failed_first} failed, so no new risk is planned"}); out["blocked"].append(s.name); continue
            try:
                with log.step(s.logname) as S:
                    msg = s.fn(ctx)
                    S["summary"] = msg or "ok"
                out["steps"].append({"step": s.name, "status": "ok", "msg": msg or "ok"})
            except (Exception, SystemExit) as e:
                msg = f"{type(e).__name__}: {str(e)[:300]}"; out["steps"].append({"step": s.name, "status": "FAILED", "msg": msg}); out["failed"].append({"step": s.name, "error": msg})
                if failed_first is None and s.name not in ("status",): failed_first = s.name
    finally:
        ok = not out["failed"]; aid = None
        if not ok: aid = add_alert(phase, c.key, out["failed"], out["blocked"], now)
        else: resolve_alert(phase, c.key, now)
        out["result"] = "ok" if ok else "failed"; out["alert"] = aid
        try: write_alert_file(now)
        except Exception: pass
        c.finish(ok, [{"step": x["step"], "status": x["status"], "msg": x.get("msg", "")[:200]} for x in out["steps"]], alert=aid)
        try: write_status({"now": now, "phase": phase, "results": out["steps"], "last": out})                  # the final picture, after the marker exists
        except Exception: pass
    return out


def write_alert_file(now=None) -> str:
    now = _now(now); oa = open_alerts(); L = ["# Blackbox alert", "", f"Written {now:%a %d %b %Y %H:%M} UK.", ""]
    if not oa: L.append("STATUS: NO OPEN ALERT. Every phase that ran last ended ok, or its alert was resolved by a later ok run or acknowledged by a person.")
    else:
        L += [f"STATUS: ALERT, {len(oa)} open.", ""]
        for a in sorted(oa, key=lambda x: x["at"], reverse=True):
            L += [f"## {a['phase']} {a['key']} (raised {a['at'][:16]} UK, id {a['id']})", ""] + [f"* FAILED {x['step']}: {x['error']}" for x in a["failed"]] + [f"* blocked, not run: {b}" for b in a["blocked"]]
            what = ("steps that would plan new risk did not run: " + ", ".join(a["blocked"])) if a["blocked"] else "no step was blocked, but a step or the health check failed"
            L += ["", f"What it means: {what}. Fix the cause, then run: python3 -m algo.blackbox run --phase {a['phase']} (a failed phase may be retried, three attempts a day). To close it by hand after checking: python3 -m algo.blackbox ack {a['id']}", ""]
    L += ["", "Paper and shadow only. Nothing here sends an order."]
    p = desk_path("BLACKBOX_ALERT.md"); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write("\n".join(L) + "\n")
    return p


def _section(title, fn):
    try: return ["", f"## {title}", ""] + fn()
    except Exception as e: return ["", f"## {title}", "", f"* unavailable ({type(e).__name__}: {str(e)[:100]})"]


def write_status(ctx=None) -> str:
    """desk/BLACKBOX_STATUS.md, rewritten by every run: alerts, the five phases, this run's steps, total risk, both shadow portfolios, capital and intents."""
    ctx = ctx or {}; now = _now(ctx.get("now")); phase = ctx.get("phase", "status"); L = [f"# Blackbox status, {now:%a %d %b %Y %H:%M} UK", ""]
    armed = os.path.exists(os.path.join(HERE, "ARMED"))
    L += [f"Last phase run: {phase}. {'algo/ARMED EXISTS (a person made it).' if armed else 'NOT ARMED. Paper and shadow only: nothing here sends an order.'}", ""]
    oa = open_alerts(); L.append(f"ALERT: {len(oa)} open. " + "; ".join(f"{a['phase']} {a['key']} failed {', '.join(x['step'] for x in a['failed'])}" for a in oa[:3]) + " (see desk/BLACKBOX_ALERT.md)" if oa else "No open alert.")
    def phases():
        out = ["| phase | scheduled (UK) | this period | status | attempts | finished |", "|---|---|---|---|---|---|"]
        for ph, h, m, wd, dom in SCHEDULE:
            mk = read_marker(ph, period_key(ph, now)); when = f"{h:02d}:{m:02d} " + ("Mon to Fri" if wd == (0, 1, 2, 3, 4) else "Saturday" if wd == (5,) else "day 1" if dom else "daily")
            out.append(f"| {ph} | {when} | {period_key(ph, now)} | {mk.get('status', 'not yet')} | {mk.get('attempts', 0)} | {(mk.get('finished_at') or '')[:16]} |")
        return out
    L += _section("Phases this period", phases)
    res = ctx.get("results") or []
    if res: L += ["", "## Steps of this run", ""] + [f"* {r['status']:8s} {r['step']}: {(r.get('msg') or '')[:230]}" for r in res]
    def health_l():
        from algo import health
        r = health.check(); return [health.line(r)] + [f"* {p}" for p in r["problems"][:5]]
    L += _section("Health", health_l)
    def risk():
        from algo import accounts
        return accounts.lines()
    L += _section("Total risk across accounts (hard limits)", risk)
    def books():
        from algo import portfolio2, accounts
        sh = accounts.shadow_snapshot(); a = [f"* Current shadow book: " + (f"equity ${sh['equity']:,.0f} as of {sh['date']}, drawdown {100 * sh['drawdown']:.2f}%, {sh['lots']} open lots, {sh['days']} sessions" if sh.get("available") else str(sh.get("why")))]
        return a + [f"* {portfolio2.summary_line()}", "* Both are simulations and both started within days of each other: no skill claim is possible yet. Details: desk/shadow, desk/PORTFOLIO2.md."]
    L += _section("Shadow book next to the second shadow portfolio", books)
    def cap():
        from algo import capital
        return [f"* {capital.summary_line()}", "* Plan and payout split: desk/CAPITAL_PLAN.md. Payouts are typed by Rajiv in algo/data/payouts.csv, never inferred."]
    L += _section("Capital", cap)
    def ev():
        from algo import evidence, path_intents as PI, intents
        r = evidence.latest_receipt(); ic = intents.counts(); w = PI.waiting()
        a = [f"* Genie intents {ic['intents']} ({ic['settled']} priced, {ic['waiting']} waiting); path intents waiting {len(w)}: " + (", ".join(f"{i['rule']} for {i['planned_session']}" for i in w[:6]) or "none")]
        if r: a.append(f"* Evidence receipt {r['date']}: forward settled {r['counts']['forward_settled']}, reconstructed {r['counts']['reconstructed']}, replay rows {r['counts']['replay_rows']}, open {r['counts']['open']}; flagged for review {len(r['multitest']['flagged_for_review'])}")
        return a
    L += _section("Evidence and intents", ev)
    L += ["", "How this runs: desk/BLACKBOX.md. Paper and shadow only. Nothing here sends an order."]
    p = desk_path("BLACKBOX_STATUS.md"); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write("\n".join(L) + "\n")
    return p


# ------------------------------------------------------------------ launchd file (generated, never loaded by this code)
def plist(python: str = "/opt/homebrew/bin/python3") -> str:
    inter = []
    for ph, h, m, wd, dom in SCHEDULE:
        if dom is not None: inter.append(f"    <dict><key>Day</key><integer>{dom}</integer><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer></dict>")
        elif wd is None: inter.append(f"    <dict><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer></dict>")
        else: inter += [f"    <dict><key>Weekday</key><integer>{d + 1 if d < 6 else 0}</integer><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer></dict>" for d in wd]
    logs = os.path.join(ROOT, "algo", "logs")
    return "\n".join(['<?xml version="1.0" encoding="UTF-8"?>', '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
                      "<!-- STAGED ONLY. NOT LOADED. Rajiv loads it by hand with the one line in desk/BLACKBOX.md. The Mac clock must be Europe/London. -->",
                      '<plist version="1.0">', "<dict>", f"  <key>Label</key><string>{LAUNCHD_LABEL}</string>", "  <key>ProgramArguments</key>", "  <array>",
                      f"    <string>{python}</string>", "    <string>-m</string>", "    <string>algo.blackbox</string>", "    <string>run</string>", "    <string>--phase</string>", "    <string>auto</string>", "  </array>",
                      f"  <key>WorkingDirectory</key><string>{ROOT}</string>", "  <key>StartCalendarInterval</key>", "  <array>", *inter, "  </array>",
                      f"  <key>StandardOutPath</key><string>{logs}/blackbox_launchd.out</string>", f"  <key>StandardErrorPath</key><string>{logs}/blackbox_launchd.err</string>",
                      "  <key>RunAtLoad</key><false/>", "  <key>EnvironmentVariables</key>", "  <dict><key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string><key>TZ</key><string>Europe/London</string></dict>", "</dict>", "</plist>", ""])


# ------------------------------------------------------------------ command line
def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv); cmd = a[0] if a else ""
    if cmd == "status": print(write_alert_file()); print(write_status()); return 0
    if cmd == "plist": print(plist()); return 0
    if cmd == "ack":
        if len(a) < 2: raise SystemExit("usage: python3 -m algo.blackbox ack ID")
        acknowledge(a[1]); print(write_alert_file()); return 0
    if cmd != "run" or "--phase" not in a: raise SystemExit("usage: python3 -m algo.blackbox run --phase preopen|dip|close|weekly|monthly|auto [--force] [--any-time] [--dry-run] | status | plist | ack ID")
    ph = a[a.index("--phase") + 1]; now = datetime.now(UK); fd = date.fromisoformat(a[a.index("--for-date") + 1]) if "--for-date" in a else None
    if ph == "auto":
        ph = due_phase(now)
        if ph is None: print(f"blackbox {now:%a %d %b %H:%M} UK: no phase is due now"); return 0
    flags = [x for x in a if x in ("--fresh-state", "--no-health", "--scorecard")]
    r = run_phase(ph, now, flags, force="--force" in a, any_time="--any-time" in a, dry="--dry-run" in a, caller=os.environ.get("BLACKBOX_CALLER", "cli"), for_date=fd)
    print(f"BLACKBOX {ph} {now:%a %d %b %Y %H:%M} UK: {r['result'].upper()}" + (f" ({r['reason']})" if r["reason"] else ""))
    for s in r["steps"]: print(f"  {s['status']:9s} {s['step']:12s} {(s.get('msg') or '')[:200]}")
    if r["result"] == "failed": print(f"FAILED STEPS: {', '.join(x['step'] for x in r['failed'])}; blocked: {', '.join(r['blocked']) or 'none'}")
    return {"ok": 0, "dry": 0, "already_done": 0, "failed": 1, "refused": 3, "busy": 5, "gave_up": 6}.get(r["result"], 1)


if __name__ == "__main__":
    sys.exit(main())
