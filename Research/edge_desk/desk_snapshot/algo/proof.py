"""The proof tracker: for every PAPER or WATCH edge, how much honest forward evidence exists and how many more trades it would take to reach t = 2. Report only. Writes desk/PROOF.md.

Forward means journal rows that pass journal.is_forward (an intent or paper row captured before the entry). Replay and reconstructed rows are never counted as forward here.
  n_needed = (2 x sd / mean)^2, with mean = the backtest reference mean and sd = the forward sd once there are 20 forward trades, else the backtest sd (the reference mean is assumed to be the truth).
  Expected trades per month: the registry figure when one is given, else the journal's own rate over the last 365 days (any source), else unknown.
  Kill flag: at least 30 forward trades and the forward mean is below zero by more than one standard error (mean + se < 0).
  Ensemble: every PAPER edge's forward trades, each divided by that edge's sd (equal risk weights), summed by entry day, averaged over the PAPER edges that have forward trades, zero on days with no trade.
Run:  python3 -m algo.proof        run_safe() never raises; the status file is read by algo/health.py.
"""
from __future__ import annotations
import json, math, os, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, ladder

UK = ZoneInfo("Europe/London")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_SD_N, KILL_N, T_TARGET = 20, 30, 2.0


def out_dir() -> str:
    return journal.data_dir() if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk")


def _tags(r: dict) -> dict:
    try: return json.loads(r.get("regime_tags") or "{}")
    except (TypeError, ValueError): return {}


def _num(v):
    try:
        x = float(v); return x if math.isfinite(x) else None
    except (TypeError, ValueError): return None


def reference(edge: str, L: dict) -> dict:
    """Backtest reference mean and sd in the unit of the edge's forward rows ('bp' per trade or 'R' per trade). The ladder is read first, then the registry meta."""
    try:
        from algo import genie_edges as E
        meta = (E.REGISTRY.get(edge) or {}).get("bt") or {}
        label = (E.REGISTRY.get(edge) or {}).get("label")
    except Exception: meta, label = {}, None
    unit = meta.get("unit", "bp") if isinstance(meta, dict) else "bp"; le = L.get(edge, {})
    if unit == "R": mean, sd = _num(meta.get("mean_r")), _num(meta.get("sd_r"))
    else:
        first = lambda *v: next((x for x in (_num(a) for a in v) if x is not None), None)
        mean = first(le.get("bt_mean_bp"), meta.get("mean_bp"), meta.get("ref_mean_bp")); sd = first(le.get("bt_sd_bp"), meta.get("sd_bp"), meta.get("ref_sd_bp"))
    return {"unit": unit, "mean": mean, "sd": sd, "sd_source": meta.get("sd_source", "backtest sd"), "tpm": _num(meta.get("trades_per_month")), "label": label}


def forward_values(edge: str, unit: str) -> list:
    """[(entry date, value)] for the edge's forward rows only. Unit R reads net_r from the row's tags."""
    out = []
    for r in journal.settled(edge):
        if not journal.is_forward(r): continue
        v = _num(_tags(r).get("net_r")) if unit == "R" else _num(r.get("result_bp"))
        if v is not None: out.append((str(r["date"]), v))
    return out


def journal_rate(edge: str, today: date) -> float | None:
    """Trades per month over the last 365 days, from every journal row (any source). None when there are fewer than 2."""
    ds = []
    for r in journal.load(edge):
        try: d = pd.Timestamp(r["date"]).date()
        except Exception: continue
        if today - timedelta(days=365) <= d <= today: ds.append(d)
    if len(ds) < 2: return None
    span = max(30, (today - min(ds)).days); return len(ds) / (span / 30.44)


def analyse(edge: str, stage: str, L: dict, today: date) -> dict:
    ref = reference(edge, L); vals = forward_values(edge, ref["unit"]); x = np.array([v for _, v in vals], float); n = len(x)
    mean = float(x.mean()) if n else None; sd_f = float(x.std(ddof=1)) if n >= 2 else None; se = (sd_f / math.sqrt(n)) if sd_f is not None else None
    use_fwd = n >= MIN_SD_N and sd_f; sd = sd_f if use_fwd else ref["sd"]; sd_src = "forward sd" if use_fwd else ref["sd_source"]
    n_need = math.ceil(round((T_TARGET * sd / ref["mean"]) ** 2, 6)) if (ref["mean"] and ref["mean"] > 0 and sd and sd > 0) else None
    remaining = None if n_need is None else max(0, n_need - n)
    tpm, tpm_src = (ref["tpm"], "registry") if ref["tpm"] else (journal_rate(edge, today), "journal rate, last 365 days")
    if not tpm: tpm_src = None
    proj = None
    if remaining is not None and tpm:
        proj = "reached" if remaining == 0 else str(today + timedelta(days=remaining / tpm * 30.44)) if remaining / tpm / 12 < 80 else "more than 80 years"
    kill = bool(n >= KILL_N and mean is not None and se is not None and mean + se < 0)
    return {"edge": edge, "stage": stage, "label": ref["label"], "unit": ref["unit"], "n": n, "fwd_mean": mean, "fwd_se": se, "fwd_sd": sd_f, "ref_mean": ref["mean"], "sd_used": sd, "sd_source": sd_src,
            "n_needed": n_need, "remaining": remaining, "tpm": tpm, "tpm_source": tpm_src, "projected": proj, "kill": kill, "values": vals}


def ensemble(rows: list) -> dict:
    """Pooled forward t across the PAPER edges, equal risk weights. See the module text."""
    use = [r for r in rows if r["stage"] == "PAPER" and r["n"] >= 1 and r["sd_used"] and r["sd_used"] > 0]
    if not use: return {"edges": 0, "note": "no forward trades on any PAPER edge yet"}
    daily: dict = {}
    for r in use:
        for d, v in r["values"]: daily[d] = daily.get(d, 0.0) + v / r["sd_used"]
    lo, hi = pd.Timestamp(min(daily)), pd.Timestamp(max(daily)); days = {str(d.date()) for d in pd.bdate_range(lo, hi)} | set(daily)
    ser = np.array([daily.get(d, 0.0) / len(use) for d in sorted(days)]); D = len(ser)
    if D < 2: return {"edges": len(use), "days": D, "note": "fewer than 2 forward days"}
    m, sd = float(ser.mean()), float(ser.std(ddof=1)); t = m / (sd / math.sqrt(D)) if sd > 0 else None
    need = math.ceil(round((T_TARGET * sd / m) ** 2, 6)) if (m > 0 and sd > 0) else None
    return {"edges": len(use), "names": [r["edge"] for r in use], "days": D, "mean": m, "sd": sd, "t": t, "days_needed": need, "days_left": None if need is None else max(0, need - D),
            "note": "daily sum of each edge's trade results divided by that edge's sd, averaged over the edges, zero on days without a trade; weekdays plus any day with a trade"}


def build(now: datetime | None = None) -> dict:
    now = now or datetime.now(UK); today = now.astimezone(UK).date(); L = ladder.load()["edges"]; rows = []
    for name, e in L.items():
        if e.get("stage") in ("PAPER", "WATCH"):
            try: rows.append(analyse(name, e["stage"], L, today))
            except Exception as ex: rows.append({"edge": name, "stage": e["stage"], "error": f"{type(ex).__name__}: {str(ex)[:80]}", "n": 0, "kill": False, "values": [], "sd_used": None})
    return {"generated_uk": now.astimezone(UK).strftime("%Y-%m-%d %H:%M"), "rows": rows, "ensemble": ensemble([r for r in rows if "error" not in r])}


def render(o: dict) -> str:
    rows = sorted(o["rows"], key=lambda r: (r["stage"] != "PAPER", -(r["n"] or 0), r["edge"])); kills = [r["edge"] for r in rows if r.get("kill")]
    with_fwd = [r for r in rows if r["n"]]; E = o["ensemble"]
    L = ["# Proof tracker", "", f"Generated {o['generated_uk']} UK. Forward evidence only: a forward trade is one whose decision was written before the entry. Replay and reconstructed rows are never counted. Report only, nothing here sizes or sends anything.", "",
         f"Headline: {len(rows)} PAPER or WATCH edges, {len(with_fwd)} with at least one forward trade, {sum(r['n'] for r in rows)} forward trades in all, {len(kills)} kill flag(s)" + (f" ({', '.join(kills)})" if kills else "") + ".", ""]
    L += ["| edge | stage | fwd n | fwd mean per trade (se) | backtest mean | sd used | trades for t = 2 | still to come | trades a month | projected date | flag |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "error" in r: L.append(f"| {r['edge']} | {r['stage']} | 0 | ERROR {r['error']} | | | | | | | CHECK |"); continue
        u = r["unit"]; flag = "KILL" if r["kill"] else ("POST_HOC_LEAD" if r["label"] else "")
        fm = "none yet" if r["fwd_mean"] is None else f"{r['fwd_mean']:+.2f} {u}" + (f" ({r['fwd_se']:.2f})" if r["fwd_se"] is not None else "")
        rm = "none" if r["ref_mean"] is None else f"{r['ref_mean']:+.3f} {u}"; sd = "n/a" if r["sd_used"] is None else f"{r['sd_used']:.2f} {u} ({'forward' if r['sd_source'] == 'forward sd' else 'reference'})"
        nn = "n/a (no positive reference mean)" if r["n_needed"] is None else f"{r['n_needed']:,}"; rem = "n/a" if r["remaining"] is None else f"{r['remaining']:,}"
        tp = "unknown" if not r["tpm"] else f"{r['tpm']:.1f}"; L.append(f"| {r['edge']} | {r['stage']} | {r['n']} | {fm} | {rm} | {sd} | {nn} | {rem} | {tp} | {r['projected'] or 'unknown'} | {flag} |")
    L += ["", "## Ensemble of the PAPER edges", ""]
    if not E.get("days"): L.append(f"* {E['note']}.")
    else:
        L += [f"* {E['edges']} PAPER edges with forward trades ({', '.join(E['names'])}), {E['days']} forward days, equal risk weights.",
              f"* Pooled forward t = {'n/a' if E['t'] is None else format(E['t'], '.2f')}, mean {E['mean']:+.4f} risk units a day, sd {E['sd']:.4f}.",
              "* Days needed to reach t = 2 if the true mean equals the observed one: " + ("n/a, the observed mean is not positive" if E["days_needed"] is None else f"{E['days_needed']:,} days, {E['days_left']:,} still to come") + "."]
    L += ["", "## How to read this", "",
          "* Trades for t = 2 is (2 x sd / mean) squared, taking the backtest mean as the truth. A smaller true mean needs many more trades, so these counts are a floor.",
          "* The sd is the backtest sd until an edge has 20 forward trades, then the forward sd. Where the backtest sd was not measured the table says so in the registry (an estimate, marked ESTIMATE there).",
          "* Trades a month comes from the registry where it is given, otherwise from the journal's own pace over the last 365 days (replay rows included, so it is a guess for a fresh rule).",
          "* KILL means 30 or more forward trades with a forward mean below zero by more than one standard error. It is a flag for a person to look at, nothing is switched off automatically.",
          "* POST_HOC_LEAD means the direction was chosen after seeing data. It is a lead to test forward, not a tested edge.", ""]
    return "\n".join(L)


def write(now: datetime | None = None) -> str:
    o = build(now); d = out_dir(); os.makedirs(d, exist_ok=True); p = os.path.join(d, "PROOF.md"); open(p, "w").write(render(o) + "\n"); return p


def headline(o: dict) -> str:
    rows, E = o["rows"], o["ensemble"]; k = [r["edge"] for r in rows if r.get("kill")]
    s = f"{len(rows)} edges, {sum(1 for r in rows if r['n'])} with forward trades, {sum(r['n'] for r in rows)} forward trades"
    return s + (f", KILL FLAG {', '.join(k)}" if k else ", no kill flags") + (f"; ensemble t {E['t']:.2f} over {E['days']} days" if E.get("t") is not None else "; ensemble not started")


def status_path() -> str:
    return os.path.join(journal.data_dir(), "proof_status.json")


def run_safe(now: datetime | None = None) -> dict:
    """Write PROOF.md and the status file. Never raises: a failure is returned, logged in the status file and read by algo/health.py (fail loudly, never crash the run)."""
    res = {"ok": False, "run_uk": (now or datetime.now(UK)).strftime("%Y-%m-%d %H:%M")}
    try:
        o = build(now); d = out_dir(); os.makedirs(d, exist_ok=True); p = os.path.join(d, "PROOF.md"); open(p, "w").write(render(o) + "\n")
        bad = [r["edge"] for r in o["rows"] if "error" in r]; res.update(ok=not bad, path=p, headline=headline(o), error=("analysis failed for " + ", ".join(bad)) if bad else "")
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        res.update(error=f"{type(e).__name__}: {str(e)[:120]}")
    try: json.dump(res, open(status_path(), "w"), indent=1)
    except Exception: pass
    return res


def summary_line(res: dict) -> str:
    return f"PROOF.md: {res['headline']}" if res.get("ok") else f"PROOF ERROR ({res.get('error', 'unknown')})"


def health_problems() -> list:
    """Problems for algo/health.py: the last proof run failed. Empty when it never ran (a fresh sandbox) or when it is fine."""
    try: s = json.load(open(status_path()))
    except Exception: return []
    return [] if s.get("ok") else [f"proof tracker did not complete ({s.get('error', 'unknown')}); desk/PROOF.md may be stale"]


if __name__ == "__main__":
    r = run_safe(); print(summary_line(r)); raise SystemExit(0 if r.get("ok") else 1)
