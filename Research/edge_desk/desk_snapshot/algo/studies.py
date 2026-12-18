"""Registered studies: backtest numbers copied from a finished study, frozen, labelled REPLAY_ONLY until forward intents exist. Research and paper only.

Today two rules from outputs/robust/breakouts.md (6 Oct 2026, rules frozen in outputs/robust/breakouts_prereg.json before any result was seen):
  NQ_PDH_PDL_BREAK   prop sleeve, journal only, never in the shadow book. Family A1, best of 24 variants, Holm inside a 70 test NQ family.
  GLD_DONCHIAN55     Alpaca sleeve, shadow book at the 0.29 book scale with the 6 percent worst day cap. Best of 6 ETF variants.
The numbers are copied, not recomputed: they are what the study printed, with the study file hashes next to them. The evidence receipt reads them as historical evidence, the ladder gets the backtest mean and sd,
and multiple testing flags both for review (no automatic change). register() is idempotent and never changes the stage of a rule already on the ladder.
"""
from __future__ import annotations
import json, os
from algo import journal

STUDY_FILES = {"breakouts.md": "fc00b45f2c2decefc67717734e2f89713d39a903df0c9bda4a957030a3d508e7", "breakouts_prereg.json": "7ad60b9201e3550ef2f4872de2825427cc1db9ef048c216e3f7d88f52aba1461",
               "run_breakouts.py": "b0b0e09aa87e83688e8c412bf01ab47a710812e8a33c39f087a699cfdef62a40"}

STUDIES = {
    "NQ_PDH_PDL_BREAK": {
        "sleeve": "prop (Topstep), journal only, not in the shadow book", "rule_id": "A1|t0=30|stop=open|exit=TR|on=0", "rule_sha256": "b3ee30d50fad73533aaedf069430d32385519045b5d90f711c53e7979b56ba97",
        "first": "2016-06-28", "last": "2026-07-24", "n": 1274, "mean_bp": 5.37, "sd_bp": 63.75, "mean_usd_per_mnq": 13.35, "t_weekly_clustered": 3.11, "haircut_score": 0.94, "holm_p": 0.066, "dsr": 0.686,
        "family": "NQ intraday rules (70 tests)", "family_variants": 70, "variants_in_rule_family": 24, "study_verdict": "KEEP TESTING",
        "halves_bp": [5.81, 4.94], "last2y_bp": 2.26, "latency30s_usd": 8.93, "latency60s_usd": 4.51, "stop_slip2_usd": 13.11, "worst_usd": 4.26, "placebo_p": 0.0, "placebo_same_side_p": 0.01, "trades_per_month": 10.63,
        "cost": "MNQ $1.22 round trip plus 1 tick each side (stop exits carry the slip in the fill)",
        "flags": ["best variant of 24 in its family, chosen after the fact", "Holm p 0.066 is above 0.05 (adjusted test not passed)", "deflated Sharpe 0.686 is below 0.90",
                  "same rule on ES -0.2 bp and on GC -0.8 bp, so the edge is specific to NQ", "front month data jumps at contract rolls; the study could not remove them"],
        "gate_passed": False, "survives_adjusted_test": False,
    },
    "GLD_DONCHIAN55": {
        "sleeve": "Alpaca ETF sleeve, shadow book", "rule_id": "B1|N=55|k=2", "rule_sha256": "da12a6cd62aa3c31a907e88ef8457df0ac439cc04f89ce8159b1562280c3de75",
        "first": "2005-06-24", "last": "2026-08-21", "n": 77, "mean_bp": 126.69, "sd_bp": 407.17, "mean_usd_per_mnq": None, "t_weekly_clustered": 2.748, "haircut_score": 0.915, "holm_p": 0.018, "dsr": 0.987,
        "family": "GLD daily and weekly rules (6 tests)", "family_variants": 6, "variants_in_rule_family": 4, "study_verdict": "PROMOTE",
        "halves_bp": [130.37, 123.11], "last2y_bp": 267.92, "placebo_p": 0.083, "in_market_share": 0.192, "buy_and_hold_bp_per_day": 3.905,
        "cost": "1 bp per side (the study); the shadow book adds 0.5 bp slippage per side",
        "flags": ["best of 6 variants in the GLD family, chosen after the fact", "a gold bull run sample: the last two years average +268 bp a trade, and buy and hold gold made 3.9 bp a day",
                  "only 77 trades in 21 years, placebo p 0.083 is close to the 0.10 limit", "the study's other three GLD variants and QQQ and SPY at the same rule were KILL"],
        "gate_passed": True, "survives_adjusted_test": True,
    },
}


def path() -> str: return os.path.join(journal.data_dir(), "registered_studies.json")


def write_file() -> str:
    """Write the frozen numbers where the evidence receipt reads them. Rewritten from the constants above, so it cannot drift."""
    p = path(); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({"source": "outputs/robust/breakouts.md", "study_files_sha256": STUDY_FILES, "note": "copied from the finished study, not recomputed", "studies": STUDIES}, open(p, "w"), indent=1)
    return p


def load() -> dict:
    try: return json.load(open(path()))["studies"]
    except Exception: return STUDIES


def flagged(name: str) -> bool:
    return name in STUDIES


def register() -> dict:
    """Frozen numbers file plus ladder entries. NQ_PDH_PDL_BREAK goes on as WATCH (prop, never above WATCH here, test_passed False: Holm not passed). GLD_DONCHIAN55 goes on as TESTED (test_passed True),
    so the shadow book picks it up. A rule already on the ladder keeps its stage."""
    from algo import ladder
    write_file(); res = {}; fresh = []
    for name, s in STUDIES.items():
        note = (f"breakouts.md 6 Oct 2026 {s['rule_id']} (sha256 {s['rule_sha256'][:16]}): n {s['n']}, mean {s['mean_bp']} bp per trade, haircut score {s['haircut_score']}, Holm p {s['holm_p']}, DSR {s['dsr']}, "
                f"study verdict {s['study_verdict']}. REPLAY_ONLY, flagged for review: " + "; ".join(s["flags"][:2]))
        L = ladder.load()["edges"]
        if name in L: res[name] = "already on the ladder"; continue
        res[name] = (ladder.register_watch(name, s["gate_passed"], s["mean_bp"], s["sd_bp"], note) if name == "NQ_PDH_PDL_BREAK" else ladder.register_tested(name, s["gate_passed"], s["mean_bp"], s["sd_bp"], note)); fresh.append((name, note))
    if fresh:                                                  # the ladder helpers word the note as an intraday lab or harness result; this one is a registered study
        L = ladder.load()
        for name, note in fresh: L["edges"][name]["notes"] = "registered study (replay only): " + note
        ladder.save(L)
    return res
