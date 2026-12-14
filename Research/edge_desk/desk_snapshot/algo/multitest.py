"""Multiple testing honesty for the test ledger (algo/data/tests_ledger.csv). Research only, no orders, no keys.

What the harness has always called "P(mean>0 after a 50 percent haircut)" is called the HAIRCUT SCORE from now on. It is the normal CDF of half the clustered
t statistic: a heuristic ranking number, NOT a calibrated probability that a selected strategy is real, and it knows nothing about how many variants were tried.

This module adds, from the ledger itself (every run of every card and every intraday lab variant is one line):
  * the family wise count: how many different variants were tried in each family of related ideas (and how many runs);
  * a Holm adjusted p value for every variant (one sided, from the clustered t, Holm step down over the family, so it is the p value after correcting for the family size);
  * a deflated Sharpe ratio (Bailey and Lopez de Prado): the chance the best of N trials beats what the best of N pure noise trials would show.
    The ledger has no skew or kurtosis, so returns are taken as normal (skew 0, kurtosis 3). Lottery shaped edges are therefore flattered; read it as an upper bound.
A rule that passed the harness gate but fails the adjusted test (Holm p above 0.05 or deflated Sharpe below 0.95) is FLAGGED FOR REVIEW. Nothing is demoted automatically
and no past verdict is changed: the harness gate result stays exactly as it was recorded.

  python3 -m algo.multitest        print the family table and the flagged rules
"""
from __future__ import annotations
import csv, math, os
from statistics import NormalDist

ND, EULER = NormalDist(), 0.5772156649015329
LABEL = "haircut score"
NOTE = ("The haircut score is a heuristic from the t statistic (the normal CDF of half the clustered t). It is not a calibrated probability that a selected strategy is real "
        "and it ignores how many variants were tried.")
ALPHA, DSR_MIN = 0.05, 0.95
# family name, substrings of the card id or edge name (lower case). The first family that matches wins.
FAMILIES = [
    ("intraday lab (NQ, ES, overnight ETFs)", ("lab:",)),
    ("Connors rules", ("connors",)),
    ("pairs", ("chan_pairs",)),
    ("overnight and dips", ("overnight", "_dip")),
    ("event and earnings", ("pead", "earnings", "payrolls", "gold_rates")),
    ("volatility and gamma", ("vix", "vrp", "short_vol", "gamma")),
    ("crypto", ("btc",)),
    ("trend and momentum", ("trend", "carver", "kaufman", "clenow", "sector_mom", "xasset", "mom_12", "30y_high")),
    ("calendar and seasonal", ("turn_of_month", "tom_", "opex", "monday", "tlt_monthend", "preholiday")),
]
# studies reported in a document but not in the ledger: the variants still count against anyone who picks a winner from them
REPORTED = {
    "QQQ 0DTE far OTM buys (outputs/robust/r14_100x.md)": {"variants": 264, "passes": 0, "source": "r14 study, 4 entry times, premium targets, hold or ladder, 11 filters"},
    "earnings wings (outputs/robust/r14_100x.md)": {"variants": 66, "passes": 0, "source": "r14 study, strikes at 1.0, 1.5, 2.0 implied moves, call and put, hold or ladder"},
    "chart breakouts (outputs/robust/breakouts.md)": {"variants": 232, "passes": 3, "survivors": 1, "source": "6 Oct 2026 study, 232 planned tests; 1 PROMOTE (GLD B1 N=55 k=2, now GLD_DONCHIAN55), 2 KEEP TESTING (NQ A1 t0=30 exit T and TR, NQ_PDH_PDL_BREAK is the TR one)"},
}


def path() -> str:
    from algo import journal
    return os.path.join(journal.data_dir(), "tests_ledger.csv")


def family_of(cid: str, edge: str = "") -> str:
    s, e = (cid or "").lower(), (edge or "").lower()
    for fam, keys in FAMILIES:
        if any(k in s or k in e for k in keys): return fam
    return "other"


def _f(v):
    try:
        x = float(v); return x if math.isfinite(x) else float("nan")
    except (TypeError, ValueError): return float("nan")


def latest(p: str | None = None) -> dict:
    """id -> latest ledger row (floats parsed) with 'runs' = how many times that id was run. Empty when there is no ledger."""
    p = p or path(); out: dict = {}
    if not os.path.exists(p): return out
    for r in csv.DictReader(open(p)):
        i = r["id"]; runs = out.get(i, {}).get("runs", 0) + 1
        out[i] = {"id": i, "edge": r.get("edge") or i, "n": _f(r.get("n")), "mean_bp": _f(r.get("mean_bp")), "t": _f(r.get("t_clustered")), "haircut_score": _f(r.get("p_haircut")),
                  "placebo_p": _f(r.get("placebo_p")), "gate_pass": str(r.get("gate_pass")) == "True", "run_uk": r.get("run_uk"), "runs": runs}
    return out


def one_sided_p(t: float) -> float:
    return 1.0 if not math.isfinite(t) else float(1 - ND.cdf(t))


def holm(pmap: dict) -> dict:
    """Holm step down adjusted p values (monotone, capped at 1)."""
    items = sorted(pmap.items(), key=lambda kv: kv[1]); m = len(items); out, run = {}, 0.0
    for j, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - j) * p)); out[k] = run
    return out


def expected_max_z(n_trials: int) -> float:
    """The largest t statistic the best of n pure noise trials is expected to show (Bailey and Lopez de Prado, in t units)."""
    if n_trials < 2: return 0.0
    return (1 - EULER) * ND.inv_cdf(1 - 1 / n_trials) + EULER * ND.inv_cdf(1 - 1 / (n_trials * math.e))


def deflated_sharpe(t: float, n: float, n_trials: int) -> float:
    """Deflated Sharpe ratio: P(true Sharpe > 0) after deflating for the number of trials, normal returns. SR is per trade (t over root n), T the trade count.
    The variance of the trial Sharpe ratios is set to its value under the null (1 over T per trial), because the ledger's trials have very different lengths and a few
    clear losers would otherwise inflate it."""
    if not (math.isfinite(t) and n and n > 2): return float("nan")
    sr = t / math.sqrt(n); s0 = math.sqrt(1.0 / n) * expected_max_z(n_trials)
    return float(ND.cdf((sr - s0) * math.sqrt(n - 1) / math.sqrt(1 + 0.5 * sr * sr)))


def table(p: str | None = None) -> dict:
    """The whole picture: families (variants, runs, passes), per id adjusted numbers, the flagged list, the reported studies and the overall count."""
    L = latest(p); fams: dict = {}
    for i, r in L.items(): r["family"] = family_of(i, r["edge"]); fams.setdefault(r["family"], []).append(i)
    ids, out_f = {}, {}
    for fam, members in sorted(fams.items()):
        pm = {i: one_sided_p(L[i]["t"]) for i in members}; adj = holm(pm)
        for i in members:
            r = L[i]; d = deflated_sharpe(r["t"], r["n"], len(members))
            surv = bool(adj[i] <= ALPHA and math.isfinite(d) and d >= DSR_MIN)
            ids[i] = {**r, "p_raw": round(pm[i], 5), "p_holm": round(adj[i], 4), "dsr": None if not math.isfinite(d) else round(d, 3), "family_variants": len(members),
                      "survives_adjusted_test": surv, "flagged_for_review": bool(r["gate_pass"] and not surv)}
        out_f[fam] = {"variants": len(members), "runs": sum(L[i]["runs"] for i in members), "passes": sum(1 for i in members if L[i]["gate_pass"]),
                      "survivors": sum(1 for i in members if ids[i]["survives_adjusted_test"] and L[i]["gate_pass"]), "members": sorted(members)}
    flagged = sorted(i for i, r in ids.items() if r["flagged_for_review"])
    return {"ledger": p or path(), "label": LABEL, "note": NOTE, "alpha": ALPHA, "dsr_min": DSR_MIN, "families": out_f, "ids": ids, "flagged_for_review": flagged, "reported_studies": REPORTED,
            "overall": {"variants": len(L), "runs": sum(r["runs"] for r in L.values()), "passes": sum(1 for r in L.values() if r["gate_pass"]) }}


def annotate(cid: str, edge: str, p: str | None = None) -> dict:
    """The adjusted numbers for one id as of now (call after the ledger line was written). Merged into card results and the verdict text."""
    try:
        T = table(p); r = T["ids"].get(cid)
        if r is None: return {}
        return {"haircut_score": r["haircut_score"], "family": r["family"], "family_variants": r["family_variants"], "p_holm": r["p_holm"], "dsr": r["dsr"],
                "survives_adjusted_test": r["survives_adjusted_test"], "flagged_for_review": r["flagged_for_review"], "multitest_note": NOTE}
    except Exception as e:
        return {"multitest_error": f"{type(e).__name__}: {str(e)[:80]}"}


def sentence(a: dict) -> str:
    """One plain sentence for a verdict or a report."""
    if not a or "p_holm" not in a: return ""
    d = "n/a" if a.get("dsr") is None else f"{a['dsr']:.2f}"
    s = (f" Family '{a['family']}': {a['family_variants']} variants tried, Holm adjusted p {a['p_holm']:.3f}, deflated Sharpe {d} (normal returns assumed).")
    return s + (" FLAGGED FOR REVIEW: it passed the gate but not the adjusted test (no automatic change)." if a.get("flagged_for_review") else "")


def lines(T: dict | None = None) -> list[str]:
    """Plain lines for the scorecard and EVIDENCE.md."""
    T = T or table(); L = [f"{LABEL.capitalize()}: {NOTE}", "", f"Variants tried in the ledger: {T['overall']['variants']} ids, {T['overall']['runs']} runs, {T['overall']['passes']} passed the harness gate. "
                          f"Adjusted test: Holm p at most {ALPHA} and deflated Sharpe at least {DSR_MIN}.", "",
                          "| family | variants tried | runs | passed the gate | pass the adjusted test too |", "|---|---|---|---|---|"]
    for fam, f in T["families"].items(): L.append(f"| {fam} | {f['variants']} | {f['runs']} | {f['passes']} | {f['survivors']} |")
    for name, f in T["reported_studies"].items(): L.append(f"| {name}, reported only | {f['variants']} | n/a | {f['passes']} | {f.get('survivors', 0)} |")
    L += ["", "| id | family | n | t | haircut score | Holm p | deflated Sharpe | gate | adjusted test |", "|---|---|---|---|---|---|---|---|---|"]
    for i, r in sorted(T["ids"].items(), key=lambda kv: (kv[1]["family"], -kv[1]["gate_pass"], kv[0])):
        if not r["gate_pass"]: continue
        L.append(f"| {i} | {r['family']} | {int(r['n'])} | {r['t']:.2f} | {r['haircut_score']:.3f} | {r['p_holm']:.3f} | {'n/a' if r['dsr'] is None else format(r['dsr'], '.2f')} | passed | {'passes' if r['survives_adjusted_test'] else 'FLAGGED FOR REVIEW'} |")
    L += ["", f"Flagged for review (passed the gate, fail the adjusted test, no automatic demotion): {', '.join(T['flagged_for_review']) or 'none'}."]
    return L


if __name__ == "__main__":
    print("\n".join(lines()))
