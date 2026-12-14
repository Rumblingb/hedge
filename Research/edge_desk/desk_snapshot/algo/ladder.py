"""Promotion ladder: how an edge earns its way up, and falls back down. Stored in <data dir>/ladder.json.

Stages: IDEA, TESTED, WATCH, PAPER, SMALL_LIVE, FULL, OFF.
For each edge evaluate() reads its journal (algo/journal.py): n settled trades, mean bp, sd, t, cumulative bp against
expected = n x backtest mean and floor = expected - 2 x backtest sd x sqrt(n).
Rows have a source: "intent" (written by the genie before the entry, algo/intents.py: forward), "replay" (walk forward replay of the last 252 days, algo/replay.py),
"reconstructed" (built after the fact: never forward evidence, never counts toward small live) or "paper"/"live" (forward only when is_forward proves the capture came first).
Rules:
  WATCH to PAPER          test_passed (the harness gate, algo/harness.py, or the confidence gate) AND replay plus forward rows give
                          n >= 30 (or 40 trading days with n >= 10), mean > 0, cumulative above the floor
  PAPER to SMALL_LIVE     never automatic. FORWARD rows only (replay never counts): at n >= 60, mean > 0, t >= 2 and above the floor
                          it is only FLAGGED (small_live_eligible). Both eligibility and current human permission are required for a stage change
  any stage to WATCH      all-row or independently verified forward cumulative below its floor (n >= 5); replay cannot mask forward losses
  OFF                     only via ladder_human.json {"off": [...]} (or a registry OFF at seeding)
ladder_human.json records Rajiv's explicit decisions: {"off": ["EDGE"], "small_live": ["EDGE"], "full": ["EDGE"]}.
A stage change here never places an order. Real orders need run_daily.py, guard.py and ARMED, which this module never touches.
"""
from __future__ import annotations
import json, math, os
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
from algo import journal

UK = ZoneInfo("Europe/London")
STAGES = ["IDEA", "TESTED", "WATCH", "PAPER", "SMALL_LIVE", "FULL", "OFF"]
MIN_N_DEMOTE, PROMOTE_N, PROMOTE_DAYS, PROMOTE_MIN_N, ELIGIBLE_N, ELIGIBLE_T = 5, 30, 40, 10, 60, 2.0


def path(): return os.path.join(journal.data_dir(), "ladder.json")
def human_path(): return os.path.join(journal.data_dir(), "ladder_human.json")


def load() -> dict:
    return json.load(open(path())) if os.path.exists(path()) else {"updated": None, "edges": {}}


def save(L: dict):
    os.makedirs(journal.data_dir(), exist_ok=True); json.dump(L, open(path(), "w"), indent=1)


def human() -> dict:
    if not os.path.exists(human_path()): return {}
    try:
        H = json.load(open(human_path()))
        if not isinstance(H, dict): raise ValueError("control object required")
        for key in ("off", "small_live", "full"):
            value = H.get(key, [])
            if not isinstance(value, list) or any(not isinstance(v, str) for v in value):
                raise ValueError("control lists must contain edge names")
        return H
    except Exception:
        return {"invalid": True}  # preserves OFF and refuses new promotions



def stage_of(name: str):
    H = human()
    if H.get("invalid"): return "OFF"  # unknown controls cannot grant risk
    if name in H.get("off", []): return "OFF"
    e = load()["edges"].get(name); return e["stage"] if e else None


def _raw_stats(name):
    """Backtest mean and sd per active day in bp from edges_raw.parquet (1x notional daily returns), if the edge is there."""
    try:
        import pandas as pd
        x = pd.read_parquet(os.path.join(journal.ROOT, "algo", "data", "edges_raw.parquet"), columns=[name])[name].dropna()
        x = x[x != 0] * 1e4
        return round(float(x.mean()), 1), round(float(x.std()), 1)
    except Exception: return None


def bt_stats_file() -> dict:
    """Computed backtest stats (algo/bt_stats.py). They replace the estimated mean and sd on the ladder."""
    try: return json.load(open(os.environ.get("BT_STATS") or os.path.join(journal.ROOT, "algo", "data", "bt_stats.json")))["edges"]
    except Exception: return {}


def _gate_from_confidence(name) -> bool:
    """Edges with a tested series in edges_raw.parquet count as test passed when P(edge > 0) >= 0.85."""
    try:
        from algo import confidence
        t = confidence.table(); return bool(name in t.index and t.loc[name, "P(edge > 0)"] >= confidence.GATE)
    except Exception: return False


def seed(use_raw: bool = True) -> list[str]:
    """Add registry edges the ladder does not know yet. Existing stages are never overwritten."""
    from algo import genie_edges as E, confidence
    L, added = load(), []
    for name, spec in E.REGISTRY.items():
        if name in L["edges"]: continue
        st = spec["status"]
        stage = "PAPER" if st == "PAPER" else "OFF" if st == "OFF" else "WATCH"
        # New candidates must satisfy the evidence ladder; a status label is insufficient.
        bt = spec.get("bt") or {}; m, sd, note = bt.get("mean_bp"), bt.get("sd_bp"), bt.get("src", "no journal: handled by another desk journal")
        raw = _raw_stats(name) if use_raw and name in ("IBS_QQQ", "BTC_TREND") else None
        if raw: m, sd, note = raw[0], raw[1], "edges_raw.parquet, per active day, 1x notional"
        L["edges"][name] = {"stage": stage, "since": datetime.now(UK).strftime("%Y-%m-%d"), "bt_mean_bp": m, "bt_sd_bp": sd,
                            "notes": f"seeded from registry status {st}. {note}", "small_live_eligible": False, "off_by_human": False, "history": []}
        added.append(name)
    changed = bool(added)
    for name, e in L["edges"].items():
        if "test_passed" not in e: e["test_passed"] = _gate_from_confidence(name); changed = True
    for name, s in bt_stats_file().items():
        e = L["edges"].get(name)
        if e and not e.get("bt_locked") and s.get("mean_bp") is not None and (e["bt_mean_bp"], e["bt_sd_bp"]) != (s["mean_bp"], s["sd_bp"]):
            e["bt_mean_bp"], e["bt_sd_bp"], e["notes"] = s["mean_bp"], s["sd_bp"], f"backtest from bt_stats.json: {s['source']}"; changed = True
    if changed: save(L)
    return added


def register_tested(name: str, passed: bool, mean_bp: float, sd_bp: float, note: str) -> str:
    """Called by the harness. A pass registers the edge as TESTED (or marks an existing edge test_passed) with its backtest mean and sd;
    a fail on an existing edge sets test_passed False so it cannot be promoted. Returns what happened."""
    L, now = load(), datetime.now(UK).strftime("%Y-%m-%d"); e = L["edges"].get(name)
    if e is None and not passed: return "not on the ladder"
    if e is None:
        e = L["edges"][name] = {"stage": "TESTED", "since": now, "small_live_eligible": False, "off_by_human": False, "history": []}
        e["history"].append({"date": now, "from": "IDEA", "to": "TESTED", "why": note}); what = "registered as TESTED"
    else: what = "test_passed set" if passed else "test_passed cleared"
    e["test_passed"] = bool(passed)
    if passed: e.update(bt_mean_bp=round(mean_bp, 2), bt_sd_bp=round(sd_bp, 2), bt_locked=True, notes=f"backtest from the harness gate: {note}")
    save(L); return what


def register_watch(name: str, passed: bool, mean_bp: float, sd_bp: float, note: str) -> str:
    """Put an edge on the ladder as WATCH (never above WATCH here) with its backtest mean and sd. An existing edge keeps its stage.
    test_passed records the honest gate result; the ladder still needs forward rows before any promotion."""
    L, now = load(), datetime.now(UK).strftime("%Y-%m-%d"); e = L["edges"].get(name); what = "already on the ladder, stats updated"
    if e is None:
        e = L["edges"][name] = {"stage": "WATCH", "since": now, "small_live_eligible": False, "off_by_human": False, "history": []}
        e["history"].append({"date": now, "from": "IDEA", "to": "WATCH", "why": note}); what = "registered as WATCH"
    e["test_passed"] = bool(passed)
    e.update(bt_mean_bp=round(mean_bp, 2), bt_sd_bp=round(sd_bp, 2), bt_locked=True, notes=f"backtest from the intraday lab: {note}")
    save(L); return what


def stats(name: str, which: str = "all") -> dict:
    """which: all, forward (intents and verified paper or live rows: is_forward), replay, or reconstructed (built after the fact: shown, never counted as forward)."""
    rows = journal.settled(name)
    if which == "forward": rows = [r for r in rows if journal.is_forward(r)]
    elif which == "replay": rows = [r for r in rows if r.get("source") == "replay"]
    elif which == "reconstructed": rows = [r for r in rows if r.get("source") == "reconstructed"]
    x = np.array([float(r["result_bp"]) for r in rows]); n = len(x)
    out = {"n": n, "mean": None, "sd": None, "t": None, "cum": round(float(x.sum()), 1) if n else 0.0, "first": None, "last": None, "days": 0}
    if n:
        d = sorted(r["exit_date"] or r["date"] for r in rows); out.update(mean=round(float(x.mean()), 2), first=d[0], last=d[-1],
                                                                          days=int(np.busday_count(d[0], d[-1])) + 1)
    if n >= 2 and x.std(ddof=1) > 0:
        out["sd"] = round(float(x.std(ddof=1)), 2); out["t"] = round(float(x.mean() / (x.std(ddof=1) / math.sqrt(n))), 2)
    return out


def evidence_label(name: str) -> str:
    """The evidence status of an edge from the latest evidence receipt (algo/evidence.py): REPLAY_ONLY, FORWARD_EARLY, UNVERIFIED and so on. Never guessed: NO_RECEIPT when none exists."""
    try:
        from algo import evidence
        return evidence.status_label(name)
    except Exception: return "NO_RECEIPT"


def demote(name: str, to: str, why: str, today: datetime | None = None) -> bool:
    """A recorded step DOWN the ladder for a stated reason (for example a failed cross market replication): the same history entry and stage fields evaluate() writes when it demotes, saved to ladder.json.
    Never goes up, never to OFF (OFF is only via ladder_human.json), never touches ladder_human.json. Returns False when nothing changed. evaluate() keeps the edge there until its own rules move it."""
    L = load(); e = L["edges"].get(name); now = (today or datetime.now(UK)).strftime("%Y-%m-%d")
    if e is None or to not in STAGES or to == "OFF" or STAGES.index(to) >= STAGES.index(e["stage"]): return False
    e["history"].append({"date": now, "from": e["stage"], "to": to, "why": why}); e["stage"], e["since"] = to, now
    e["small_live_eligible"] = False; e["notes"] = (e.get("notes") or "") + f" | {now} demoted to {to}: {why}"
    save(L); return True


def expected_floor(e: dict, n: int):
    m, sd = e.get("bt_mean_bp"), e.get("bt_sd_bp")
    if m is None or sd is None: return None, None
    return round(n * m, 1), round(n * m - 2 * sd * math.sqrt(n), 1)


def evaluate(today: datetime | None = None) -> dict:
    """Apply the rules to every edge, save ladder.json and ladder_report_YYYYMMDD.json, print the changes in plain English."""
    seed(); L, H, now = load(), human(), today or datetime.now(UK)
    rows, changes = [], []

    def move(name, e, new, why):
        if new == e["stage"]: return
        changes.append({"edge": name, "from": e["stage"], "to": new, "why": why})
        e["history"].append({"date": now.strftime("%Y-%m-%d"), "from": e["stage"], "to": new, "why": why}); e["stage"], e["since"] = new, now.strftime("%Y-%m-%d")

    for name, e in L["edges"].items():
        s, sf, sr, sc = stats(name), stats(name, "forward"), stats(name, "replay"), stats(name, "reconstructed"); exp, floor = expected_floor(e, s["n"])
        f_exp, f_floor = expected_floor(e, sf["n"])
        forward_alarm = bool(f_floor is not None and sf["n"] >= MIN_N_DEMOTE and sf["cum"] < f_floor)
        alarm = forward_alarm or bool(floor is not None and s["n"] >= MIN_N_DEMOTE and s["cum"] < floor)
        eligible = bool(e.get("test_passed") and f_floor is not None and sf["n"] >= ELIGIBLE_N
                        and (sf["mean"] or 0) > 0 and (sf["t"] or 0) >= ELIGIBLE_T and sf["cum"] >= f_floor)
        above = floor is None or s["cum"] >= floor
        if H.get("invalid"):
            if e["stage"] != "OFF": move(name, e, "WATCH", "human control file invalid; risk blocked")
        elif name in H.get("off", []):
            e["off_by_human"] = True; move(name, e, "OFF", "listed as off in ladder_human.json")
        elif e["stage"] == "OFF" and e.get("off_by_human"):
            e["off_by_human"] = False; move(name, e, "WATCH", "no longer listed as off in ladder_human.json")
        elif e["stage"] in ("PAPER", "SMALL_LIVE", "FULL") and alarm:
            move(name, e, "WATCH", "verified forward losses below their floor" if forward_alarm else f"cumulative {s['cum']:+.0f}bp fell below the 2 sigma floor {floor:+.0f}bp after {s['n']} trades")
        elif not alarm and e["stage"] in ("WATCH", "TESTED") and e.get("test_passed") and floor is not None and s["mean"] is not None and s["mean"] > 0 and above and \
                (s["n"] >= PROMOTE_N or (s["days"] >= PROMOTE_DAYS and s["n"] >= PROMOTE_MIN_N)):
            move(name, e, "PAPER", f"test passed; {s['n']} settled trades ({sr['n']} replay, {sf['n']} forward), mean {s['mean']:+.1f}bp, cumulative {s['cum']:+.0f}bp above the floor {floor:+.0f}bp")
        if e["stage"] == "FULL" and name not in H.get("full", []):
            move(name, e, "PAPER", "current full-stage permission withdrawn")
        if e["stage"] in ("SMALL_LIVE", "FULL") and not eligible:
            move(name, e, "PAPER", "verified forward eligibility unavailable; live promotion withdrawn")
        if eligible and not H.get("invalid") and name in H.get("small_live", []) and e["stage"] == "PAPER": move(name, e, "SMALL_LIVE", "Rajiv listed it in ladder_human.json")
        elif eligible and not H.get("invalid") and name in H.get("full", []) and e["stage"] == "SMALL_LIVE": move(name, e, "FULL", "Rajiv listed it in ladder_human.json")
        elif e["stage"] == "SMALL_LIVE" and name not in H.get("small_live", []) and name not in H.get("full", []):
            move(name, e, "PAPER", "no longer listed in ladder_human.json")
        e["small_live_eligible"] = bool(e["stage"] == "PAPER" and eligible and not H.get("invalid"))
        rows.append({"edge": name, "stage": e["stage"], **s, "expected": exp, "floor": floor, "alarm": alarm, "small_live_eligible": e["small_live_eligible"],
                     "test_passed": bool(e.get("test_passed")), "evidence": evidence_label(name), "forward": sf, "replay": sr, "reconstructed": sc, "unverified_n": s["n"] - sf["n"] - sr["n"] - sc["n"]})
    L["updated"] = now.strftime("%Y-%m-%d %H:%M:%S"); save(L)
    rep = {"generated_uk": L["updated"], "changes": changes, "edges": rows}
    json.dump(rep, open(os.path.join(journal.data_dir(), f"ladder_report_{now:%Y%m%d}.json"), "w"), indent=1)
    print_report(rep); return rep


def print_report(rep: dict):
    print(f"LADDER {rep['generated_uk']} UK")
    for r in rep["edges"]:
        t = f"mean {r['mean']:+.1f}bp, total {r['cum']:+.0f}bp vs floor {r['floor']:+.0f}bp" if r["n"] and r["floor"] is not None else "no settled trades yet"
        flag = "  ALARM below floor" if r["alarm"] else "  small live eligible (flag only, needs Rajiv)" if r["small_live_eligible"] else ""
        print(f"  {r['stage']:10s} {r['edge']:19s} n {r['n']:3d} (replay {r['replay']['n']}, reconstructed {r.get('reconstructed', {}).get('n', 0)}, forward {r['forward']['n']}) test {'passed' if r['test_passed'] else 'not passed'}, evidence {r.get('evidence', 'NO_RECEIPT')}  {t}{flag}")
    for c in rep["changes"]: print(f"  CHANGE {c['edge']}: {c['from']} to {c['to']} because {c['why']}")
    if not rep["changes"]: print("  no stage changes")


if __name__ == "__main__":
    evaluate()
