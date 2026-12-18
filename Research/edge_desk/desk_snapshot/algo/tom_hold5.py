"""TOM_HOLD5_v1 stage 1: the pre registered historical evaluation, exactly as desk/prereg/TOM_HOLD5_v1.md says. Research only, no orders.

Run once:  python3 -m algo.tom_hold5 --write      (without --write it only prints). It refuses to run if the rule text hash in the prereg file does not match.
Writes desk/prereg/TOM_HOLD5_v1_result.md, appends one hash chained line to desk/prereg/TOM_HOLD5_v1.log.jsonl and fills the TOM_HOLD5_v1 row of algo/data/tests_ledger.csv (a copy of the old file is kept).
Stage 2 (forward events from 30 Oct 2026) is NOT done here.
"""
from __future__ import annotations
import csv, hashlib, json, math, os, shutil, sys, tempfile
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, harness, multitest, shadow_rules as R

ID = "TOM_HOLD5_v1"
EXPECT_SHA = "96f5dd746d2a643fce4f5905ba28919a2eacad75a4e63d9f126e03a5f2e5562b"
LAST_ENTRY, LAST_EXIT = date(2026, 9, 30), date(2026, 10, 7)          # the last month end whose exit session is complete before the freeze
HOLD, SEED, TRIALS, HEADLINE_BP, STRESS_BP, ALPHA, PLACEBO_MAX = 5, 20261008, 10_000, 1.0, 5.0, 0.05, 0.10
UK = ZoneInfo("Europe/London")
PREREG = os.path.join(journal.ROOT, "desk", "prereg")


def rule_sha(md_text: str) -> str:
    sec = md_text.split("## Exact rule")[1].split("Rule text sha256")[0]
    return hashlib.sha256("\n".join(l for l in sec.splitlines() if l.startswith("* ")).encode()).hexdigest()


def month_ends(first: date, last: date) -> list:
    """The last NYSE session of every calendar month from first to last (the rule based calendar in shadow_rules)."""
    out, d = [], pd.Timestamp(first).date()
    while d <= last:
        if R.is_session(d) and R.last_of_month(d): out.append(d)
        d = d + timedelta(days=1)
    return out


def nth_session_after(d: date, n: int) -> date:
    for _ in range(n): d = R.next_session(d)
    return d


def events(close: pd.Series, last_entry: date = LAST_ENTRY, last_exit: date = LAST_EXIT) -> tuple:
    """(DataFrame of events, dropped list). A month end or exit session with no SPY price is dropped and counted."""
    px = {pd.Timestamp(i).date(): float(v) for i, v in close.dropna().items()}; first = min(px); rows, dropped = [], []
    for m in month_ends(first, last_entry):
        x = nth_session_after(m, HOLD)
        if x > last_exit: continue
        if m not in px or x not in px: dropped.append((str(m), str(x), "no SPY price")); continue
        rows.append((pd.Timestamp(m), px[m], pd.Timestamp(x), px[x]))
    ev = pd.DataFrame(rows, columns=["entry_date", "entry", "exit_date", "exit"]); ev["gross"] = ev["exit"] / ev["entry"] - 1
    return ev, dropped


def stats(ev: pd.DataFrame, close: pd.Series, seed: int = SEED, trials: int = TRIALS) -> dict:
    cost = 2 * HEADLINE_BP / 1e4; x = ev["gross"].values - cost; n = len(x); mon = ev.entry_date.dt.to_period("M").astype(str).values; yr = ev.entry_date.dt.year.values
    t_m, se_m = harness.clustered_t(x, mon); t_y, se_y = harness.clustered_t(x, yr); half = n // 2
    stress = ev["gross"].values - 2 * STRESS_BP / 1e4
    c = close.dropna().values; idx = close.dropna().index
    pool = pd.Series(c[HOLD:] / c[:-HOLD] - 1 - cost, index=idx[:-HOLD]); pool = pool[(pool.index >= ev.entry_date.min()) & (pool.index <= ev.entry_date.max())]
    rng = np.random.default_rng(seed); pm = rng.choice(pool.values, size=(n, trials)).mean(axis=0); pp = float((pm >= x.mean()).mean())
    last24 = ev.sort_values("entry_date").tail(24); y = last24["gross"].values - cost
    return {"n": n, "first": str(ev.entry_date.iloc[0].date()), "last": str(ev.entry_date.iloc[-1].date()), "mean_bp": float(x.mean() * 1e4), "sd_bp": float(x.std(ddof=1) * 1e4),
            "gross_mean_bp": float(ev["gross"].mean() * 1e4), "hit": float((x > 0).mean()), "worst_bp": float(x.min() * 1e4), "best_bp": float(x.max() * 1e4),
            "t_month": float(t_m), "t_year": float(t_y), "p_one_sided": multitest.one_sided_p(t_m), "half1_bp": float(x[:half].mean() * 1e4), "half2_bp": float(x[half:].mean() * 1e4),
            "placebo_p": pp, "placebo_mean_bp": float(pm.mean() * 1e4), "pool_n": int(len(pool)), "stress_mean_bp": float(stress.mean() * 1e4),
            "last24_n": int(len(y)), "last24_first": str(last24.entry_date.iloc[0].date()), "last24_last": str(last24.entry_date.iloc[-1].date()),
            "last24_mean_bp": float(y.mean() * 1e4), "last24_hit": float((y > 0).mean()), "last24_worst_bp": float(y.min() * 1e4)}


def verdict(s: dict, holm_p: float) -> dict:
    """The prereg success and kill criteria. Gate 6 (last 2 years) only caps at KEEP TESTING. The 24 event forward test is stage 2, not decided here."""
    g = {1: s["mean_bp"] > 0, 2: s["half1_bp"] > 0 and s["half2_bp"] > 0, 3: holm_p <= ALPHA, 4: s["placebo_p"] <= PLACEBO_MAX, 5: s["stress_mean_bp"] > 0}
    last_ok = s["last24_mean_bp"] >= 0
    if s["mean_bp"] <= 0 or s["half1_bp"] <= 0 or s["half2_bp"] <= 0: v, why = "KILL", "net mean at 1 bp per side, or a half, is at or below zero"
    elif all(g.values()) and last_ok: v, why = "STAGE 1 PASS, NOT YET PROMOTED", "gates 1 to 5 pass and the last 2 years are not negative; promotion also needs the 24 event forward net mean above zero, which is stage 2 and not yet possible"
    elif g[1] and g[2] and g[5]: v, why = "KEEP TESTING", "gates 1, 2 and 5 pass but " + ", ".join(n for n, k in (("gate 3 (Holm)", g[3]), ("gate 4 (placebo)", g[4]), ("the last 2 year sign", last_ok)) if not k) + " fails"
    else: v, why = "NOT PROMOTED", "gates 1 and 2 pass but gate 5 (stress at 5 bp per side) fails, an outcome the prereg does not list: no promotion, no paper size, forward events only"
    return {"gates": g, "last2_ok": last_ok, "verdict": v, "why": why}


def _fmt(s: dict, m: dict, v: dict, dropped: list, sha: str, holm_n: int) -> str:
    p = lambda b: "PASS" if b else "FAIL"; g = v["gates"]
    return f"""# TOM_HOLD5_v1 result (stage 1, historical)

Run {datetime.now(UK):%Y-%m-%d %H:%M} UK, once, exactly as desk/prereg/TOM_HOLD5_v1.md says. Rule text sha256 {sha} (matches the prereg file). Research only, no orders.

## Verdict: {v['verdict']}

{v['why']}.

Stage 2 (forward events from Fri 30 Oct 2026, judged at 24 events) has not started. Whatever stage 1 says, the rule cannot be PROMOTED before stage 2.

## Data

SPY daily close, dividend adjusted (harness load_daily series). {s['n']} month ends, entry {s['first']} to {s['last']} (last exit Wed 7 Oct 2026). Dropped for a missing SPY price: {len(dropped)}{(' ' + str(dropped)) if dropped else ''}.
Trade: buy at the close of the last NYSE session of the month, sell at the close of the 5th session after. Costs 1 bp per side headline (2 bp round trip), 5 bp per side stress.

## Gates

| gate | statistic | result |
|---|---|---|
| 1 net mean at 1 bp per side above zero | {s['mean_bp']:+.2f} bp per trade (gross {s['gross_mean_bp']:+.2f}), sd {s['sd_bp']:.1f} bp, hit rate {100 * s['hit']:.1f}% | {p(g[1])} |
| 2 both halves above zero | first half {s['half1_bp']:+.2f} bp, second half {s['half2_bp']:+.2f} bp | {p(g[2])} |
| 3 Holm adjusted one sided p at most 0.05 (calendar and seasonal family, m = {holm_n}) | t by month {s['t_month']:.2f} (by year {s['t_year']:.2f}), raw one sided p {s['p_one_sided']:.4f}, Holm p {m['p_holm']:.4f} | {p(g[3])} |
| 4 placebo p at most 0.10 | p {s['placebo_p']:.4f}, placebo mean {s['placebo_mean_bp']:+.2f} bp ({TRIALS} draws of {s['n']} random 5 session windows from {s['pool_n']} possible, seed {SEED}) | {p(g[4])} |
| 5 stress: net mean at 5 bp per side above zero | {s['stress_mean_bp']:+.2f} bp per trade | {p(g[5])} |
| 6 last 2 years not negative (caps at KEEP TESTING) | {s['last24_n']} month ends {s['last24_first']} to {s['last24_last']}: mean {s['last24_mean_bp']:+.2f} bp, hit rate {100 * s['last24_hit']:.1f}%, worst {s['last24_worst_bp']:+.1f} bp (full sample worst {s['worst_bp']:+.1f} bp) | {p(v['last2_ok'])} |

Other numbers: deflated Sharpe {m.get('dsr')}, family variants {m.get('family_variants')}. The placebo reads "10,000 random 5 session windows" as 10,000 placebo means of {s['n']} random windows each (the harness method), compared with the rule's mean.

## Caveats from the prereg, unchanged

The turn of month idea is published, so the history is not a clean out of sample test. Days 1 to 3 of this trade are the same returns as TURN_OF_MONTH, so this is not independent evidence of that rule. With one trade a month the 24 event forward test has almost no power: it can kill the rule or fail to confirm it, it cannot prove it. Nothing here changes the rule; a different hold, filter or instrument is a new pre registration.
"""


def run(write: bool = False, close: pd.Series | None = None) -> dict:
    md = open(os.path.join(PREREG, "TOM_HOLD5_v1.md")).read(); sha = rule_sha(md)
    if sha != EXPECT_SHA: raise SystemExit(f"REFUSED: rule text sha256 {sha} does not match the preregistered {EXPECT_SHA}")
    close = harness.load_daily("SPY")["Close"] if close is None else close
    ev, dropped = events(close); s = stats(ev, close)
    cid_row = {"n": s["n"], "mean_bp": round(s["mean_bp"], 2), "t_clustered": round(s["t_month"], 2), "p_haircut": round(harness._ncdf(harness.HAIRCUT * s["t_month"]), 3), "placebo_p": round(s["placebo_p"], 3),
               "half1_bp": round(s["half1_bp"], 2), "half2_bp": round(s["half2_bp"], 2)}
    # Holm needs the row in the ledger first (the ledger is the family): compute with a temporary copy
    lp = multitest.path(); rows = list(csv.DictReader(open(lp))); fn = list(rows[0].keys())
    def put(rs, gate, reasons):
        out = []
        for r in rs:
            if r["id"] == ID: r = {**r, "run_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"), **{k: ("" if v is None else v) for k, v in cid_row.items()}, "gate_pass": str(gate), "reasons": reasons}
            out.append(r)
        return out
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "tests_ledger.csv")
        with open(tmp, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(put(rows, False, ""))
        T = multitest.table(tmp)["ids"][ID]
    v = verdict(s, T["p_holm"]); fam_n = T["family_variants"]
    gate = all(v["gates"].values()); reasons = "; ".join(f"gate {k} failed" for k, ok in v["gates"].items() if not ok) + ("" if v["last2_ok"] else "; last 2 years negative")
    out = {"stats": s, "multitest": {k: T[k] for k in ("p_raw", "p_holm", "dsr", "family_variants")}, "verdict": v, "dropped": dropped, "rule_sha256": sha}
    if not write: return out
    shutil.copy2(lp, lp + ".before-tomhold5")
    with open(lp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fn); w.writeheader(); w.writerows(put(rows, gate, reasons))
    open(os.path.join(PREREG, "TOM_HOLD5_v1_result.md"), "w").write(_fmt(s, T, v, dropped, sha, fam_n))
    lg = os.path.join(PREREG, "TOM_HOLD5_v1.log.jsonl"); prev = open(lg).read().splitlines() if os.path.exists(lg) else []
    prev_sha = hashlib.sha256(prev[-1].encode()).hexdigest() if prev else hashlib.sha256(b"").hexdigest()
    rec = {"type": "stage1_historical_result", "logged_at_uk": datetime.now(UK).isoformat(timespec="seconds"), "prev_sha256": prev_sha, "rule_sha256": sha, "events": s["n"], "first": s["first"], "last": s["last"],
           "mean_bp_1bp": round(s["mean_bp"], 2), "t_month": round(s["t_month"], 2), "p_holm": T["p_holm"], "placebo_p": round(s["placebo_p"], 4), "half1_bp": round(s["half1_bp"], 2),
           "half2_bp": round(s["half2_bp"], 2), "stress_mean_bp": round(s["stress_mean_bp"], 2), "last24_mean_bp": round(s["last24_mean_bp"], 2), "verdict": v["verdict"]}
    with open(lg, "a") as f: f.write(json.dumps(rec, sort_keys=True) + "\n")
    out["written"] = True; return out


if __name__ == "__main__":
    o = run(write="--write" in sys.argv[1:]); print(json.dumps({k: o[k] for k in ("stats", "multitest", "verdict", "dropped")}, indent=1, default=str))
