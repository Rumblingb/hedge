"""Weekly scorecard for the living algo: desk/scorecards/scorecard_YYYYMMDD.md (or <data dir>/scorecards under LIVING_DATA_DIR).
Per edge: stage, trades, mean bp, total, versus expected, floor, alarms, results by regime, and this week's promotions and demotions.
Plain words, no dashes as punctuation.   Run: python3 -m algo.scorecard
"""
from __future__ import annotations
import json, os
from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from algo import journal, ladder

UK = ZoneInfo("Europe/London")


def out_dir() -> str:
    return os.path.join(journal.data_dir(), "scorecards") if os.environ.get("LIVING_DATA_DIR") else os.path.join(journal.ROOT, "desk", "scorecards")


def regimes(edge: str) -> str:
    """Mean bp and count of settled trades split by each regime tag value."""
    groups = defaultdict(list)
    for r in journal.settled(edge):
        try: tags = json.loads(r["regime_tags"] or "{}")
        except Exception: tags = {}
        for k, v in tags.items(): groups[f"{k} {v}"].append(float(r["result_bp"]))
    return "; ".join(f"{k}: {len(v)} trades, mean {sum(v) / len(v):+.1f}bp" for k, v in sorted(groups.items())) or "no settled trades yet"


def render(now: datetime | None = None) -> str:
    now = now or datetime.now(UK); L = ladder.load(); week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    lines, moves, alarms, tot_n, best = [f"# Living algo scorecard, {now:%a %d %b %Y}", ""], [], [], 0, []
    for name, e in L["edges"].items():
        s = ladder.stats(name); exp, floor = ladder.expected_floor(e, s["n"]); sf, sr, sc = ladder.stats(name, "forward"), ladder.stats(name, "replay"), ladder.stats(name, "reconstructed")
        alarm = bool(floor is not None and s["n"] >= ladder.MIN_N_DEMOTE and s["cum"] < floor); tot_n += s["n"]
        if alarm: alarms.append(name)
        if s["mean"] is not None: best.append((s["mean"], name))
        for h in e.get("history", []):
            if h["date"] >= week_ago: moves.append(f"{name}: {h['from']} to {h['to']} on {h['date']} because {h['why']}")
        lines += [f"## {name}, stage {e['stage']} since {e['since']}",
                  f"* Evidence status from the latest evidence receipt: {ladder.evidence_label(name)} (replay never counts as forward proof; desk/EVIDENCE.md has the table).",
                  f"* Trades settled: {s['n']}. Mean {s['mean'] if s['mean'] is not None else 'n/a'} bp, total {s['cum']:+.0f} bp, t {s['t'] if s['t'] is not None else 'n/a'}.",
                  f"* FORWARD rows (intent written before the entry, or a capture proven by timestamps): {sf['n']} trades, mean {sf['mean'] if sf['mean'] is not None else 'n/a'} bp, total {sf['cum']:+.0f} bp. "
                  f"RECONSTRUCTED rows (built after the fact, never forward evidence, never counted toward small live): {sc['n']} trades, mean {sc['mean'] if sc['mean'] is not None else 'n/a'} bp, total {sc['cum']:+.0f} bp. "
                  f"Replay rows (walk forward replay of history, not counted for small live): {sr['n']} trades, mean {sr['mean'] if sr['mean'] is not None else 'n/a'} bp, total {sr['cum']:+.0f} bp.",
                  f"* Test gate: {'passed' if e.get('test_passed') else 'not passed'}.",
                  f"* Backtest mean {e.get('bt_mean_bp') if e.get('bt_mean_bp') is not None else 'n/a'} bp per trade. Expected total {exp if exp is not None else 'n/a'} bp, 2 sigma floor {floor if floor is not None else 'n/a'} bp.",
                  f"* Alarms: {'BELOW THE FLOOR' if alarm else 'none'}." + (" Flagged small live eligible, needs Rajiv." if e.get("small_live_eligible") else ""),
                  f"* Results by regime: {regimes(name)}.", ""]
    try:
        from algo import intents
        ic = intents.counts(); fwd = sum(ladder.stats(n, "forward")["n"] for n in L["edges"]); rec = sum(ladder.stats(n, "reconstructed")["n"] for n in L["edges"])
        lines += ["## Evidence counts", f"* Forward (settled intents and verified captures): {fwd} trades. Reconstructed after the fact (not forward evidence): {rec} trades.",
                  f"* Intents written by the genie: {ic['intents']} ({ic['settled']} priced, {ic['waiting']} waiting for their entry or exit session).", ""]
    except Exception as ex: lines += ["## Evidence counts", f"* unavailable ({type(ex).__name__})", ""]
    try:
        from algo import multitest
        lines += ["## Haircut score, family wise counts and adjusted tests", ""] + multitest.lines() + [""]
    except Exception as ex: lines += ["## Haircut score and adjusted tests", f"* unavailable ({type(ex).__name__})", ""]
    lines += ["## Promotions and demotions this week"] + ([f"* {m}" for m in moves] or ["* none"]) + [""]
    stages = defaultdict(list)
    for name, e in L["edges"].items(): stages[e["stage"]].append(name)
    top = (f" The best average so far is {max(best)[1]} at {max(best)[0]:+.1f} bp a trade." if best and max(best)[0] > 0
           else " No edge has a positive average yet." if best else "")
    summary = (f"{len(L['edges'])} edges are on the ladder: " + ", ".join(f"{len(v)} at {k}" for k, v in stages.items()) + f". {tot_n} paper {'trade has' if tot_n == 1 else 'trades have'} settled in total."
               f"{top} " + (f"Alarms: {', '.join(alarms)} fell below the floor and go back to WATCH. " if alarms else "No edge is below its floor. ")
               + (f"{len(moves)} stage changes this week. " if moves else "No stage changes this week. ")
               + "Nothing here is live: promotion to small live is Rajiv's decision only.")
    lines += ["## Summary", summary, ""]
    return "\n".join(lines)


def write(now: datetime | None = None) -> str:
    now = now or datetime.now(UK); os.makedirs(out_dir(), exist_ok=True)
    p = os.path.join(out_dir(), f"scorecard_{now:%Y%m%d}.md"); open(p, "w").write(render(now)); return p


if __name__ == "__main__":
    print(write())
