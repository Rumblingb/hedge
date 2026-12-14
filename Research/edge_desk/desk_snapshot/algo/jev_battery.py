"""Jev battery: a SHADOW ONLY judgment layer and calibration harness. Read only. It places no order and calls no broker.

Jev (TypeSafe System One) answers small typed questions about a compact state. Design rule:
  code computes the state  ->  Jev answers atomic questions  ->  code applies policy and hard limits.
Jev never decides to trade. Nothing here is wired into the blackbox. With no TYPESAFE_API_KEY every call returns None and
nothing is faked. The model name is pinned (PIN_MODEL) and every answer is logged with the version, latency and state hash.

Run:  python3 -m algo.jev_battery battery                      print the battery and its sha256
      python3 -m algo.jev_battery calibrate                    write desk/JEV_CALIBRATION.md
      python3 -m algo.jev_battery replay --start 2026-09-01 --end 2026-09-30 --max 200
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, hashlib, json, math, os, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JEV_DIR = os.path.join(ROOT, "algo", "data", "jev")
DECISIONS = "decisions.jsonl"
CALIBRATION_MD = os.path.join(ROOT, "desk", "JEV_CALIBRATION.md")
UTC, UK, NY = timezone.utc, ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
MINUTE = timedelta(minutes=1)

PIN_MODEL = os.environ.get("JEV_MODEL", "jev-latest")   # pinned name; the resolved version the API reports is logged beside it
DEADLINE_S = 0.5            # hard deadline for a live ask: late means HOLD
MIN_SETUP_SCORE = 2.0       # policy: abstain below this setup_quality score
MIN_CONF = 0.60             # policy: abstain unless Jev's probability for the rule's own side is above this
MAX_EXHAUSTION = 0.75       # policy: abstain when exhaustion is this high
COST_PER_M_TOKENS = 0.042   # dollars per million input tokens (TypeSafe's published rate)
REPLAY_SLOTS = [(h, m) for h in range(10, 16) for m in (0, 30) if (h, m) <= (15, 0)]   # 10:00 to 15:00 ET every 30 minutes
SYMBOLS = {"NQ": "NQ=F", "ES": "ES=F"}

# ---------------------------------------------------------------------------------------------------------------- battery
BATTERY = {
    "version": "jev_battery_v1",
    "questions": [
        {"id": "regime", "kind": "choice", "options": ["trending", "mean_reverting", "high_vol", "quiet"],
         "text": "Given this state, which regime is this index future in right now?"},
        {"id": "direction_60m", "kind": "choice", "options": ["up", "down", "neutral"],
         "text": "Over the next 60 minutes, will price finish clearly up, clearly down, or roughly flat (within a quarter of a normal hourly move)?"},
        {"id": "continuation_quality", "kind": "noul",
         "text": "Probability that the move of the last 30 minutes continues over the next 60 minutes."},
        {"id": "exhaustion", "kind": "noul",
         "text": "Probability that the recent move is exhausted and about to reverse or stall."},
        {"id": "setup_quality", "kind": "score", "min": 0, "max": 3,
         "legend": {"0": "no edge, avoid", "1": "weak, noisy", "2": "decent, clear picture", "3": "strong, rare, clean alignment"},
         "text": "Rate the quality of a trend following setup in this state, 0 to 3."},
    ],
}


def _canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def battery_hash() -> str:
    """sha256 of the canonical battery. Every logged decision carries it, so calibration is tied to the exact questions."""
    return hashlib.sha256(_canon(BATTERY).encode()).hexdigest()


def state_hash(state: dict) -> str:
    return hashlib.sha256(_canon(state).encode()).hexdigest()


# ------------------------------------------------------------------------------------------------------------------ state
def _regular(d: pd.DataFrame) -> pd.DataFrame:
    """Regular session rows (09:30 to 16:00 New York, weekdays) with the session date and the minute of the session."""
    et = d.index.tz_convert(NY); m = et.hour * 60 + et.minute - 570; keep = (m >= 0) & (m < 390) & (et.dayofweek < 5)
    x = d[keep].copy(); x["date"] = et[keep].date; x["m"] = m[keep]
    return x


def _closed(bars: pd.DataFrame, ts: datetime) -> pd.DataFrame:
    """Only bars whose minute had finished by ts (a bar stamped t closes at t + 1 minute). This is the no lookahead rule."""
    return bars[bars.index + MINUTE <= ts]


def _ret_bp(b: pd.DataFrame, ts: datetime, n: int):
    """Return over the last n minutes in basis points, from closed bars only. None when the history is not there."""
    if b.empty or b.index[0] > ts - (n + 1) * MINUTE: return None
    c0 = b["Close"].asof(ts - (n + 1) * MINUTE); c1 = float(b["Close"].iloc[-1])
    return None if c0 != c0 or c0 <= 0 else (c1 / float(c0) - 1) * 1e4


def _atr5(b: pd.DataFrame, ts: datetime):
    """Mean true range of the last 14 five minute bars, in price points. None when there is not enough."""
    w = b[b.index >= ts - timedelta(minutes=100)]
    if len(w) < 30: return None
    g = w.resample("5min").agg({"High": "max", "Low": "min", "Close": "last"}).dropna()
    if len(g) < 8: return None
    pc = g["Close"].shift(1); tr = np.maximum(g["High"], pc) - np.minimum(g["Low"], pc)
    a = float(tr.dropna().tail(14).mean())
    return a if a == a and a > 0 else None


def state_snapshot(instrument: str, ts: datetime, bars: pd.DataFrame, other_bars: pd.DataFrame | None = None, releases=None) -> dict | None:
    """Compact JSON-able state for one instrument at ts, from bars that had closed by ts. Deterministic. None when it cannot be built.

    bars, other_bars: 1 minute frames, UTC index, columns Open High Low Close Volume (algo.lse_feed format).
    other_bars: the other index future, for the NQ against ES divergence. releases: optional list of scheduled US release datetimes
    (the desk has no calendar, so this field is omitted unless the caller passes one).
    """
    ts = ts.astimezone(UTC); b = _closed(bars, ts)
    if len(b) < 130: return None
    et_today = ts.astimezone(NY).date(); r = _regular(b); t = r[r["date"] == et_today]
    prior = sorted(d for d in set(r["date"]) if d < et_today)
    if t.empty or not prior: return None
    pd_bars = r[r["date"] == prior[-1]]; atr = _atr5(b, ts)
    if atr is None: return None
    last = float(b["Close"].iloc[-1])
    tp = (t["High"] + t["Low"] + t["Close"]) / 3; vol = t["Volume"].fillna(0.0)
    vwap = float((tp * vol).sum() / vol.sum()) if vol.sum() > 0 else float(tp.mean())
    orw = t[t["m"] < 15]; orh, orl = float(orw["High"].max()), float(orw["Low"].min())
    lr = np.log(b["Close"].astype(float)).diff().dropna() * 1e4
    vs, vl = float(lr.tail(15).std()), float(lr.tail(120).std())
    o = lambda x: None if x is None else round(float(x), 1)
    s = {"inst": instrument, "t": ts.strftime("%Y-%m-%dT%H:%MZ"), "tod_min": int(t["m"].max()) + 1,
         "r5": o(_ret_bp(b, ts, 5)), "r15": o(_ret_bp(b, ts, 15)), "r30": o(_ret_bp(b, ts, 30)), "r60": o(_ret_bp(b, ts, 60)),
         "r_open": o((last / float(t["Open"].iloc[0]) - 1) * 1e4),
         "vwap_atr": round((last - vwap) / atr, 2),
         "or_pos": round((last - orl) / (orh - orl), 2) if orh > orl else 0.5,
         "vol_s": round(vs, 2), "vol_l": round(vl, 2), "vol_ratio": round(vs / vl, 2) if vl > 0 else None,
         "pdh_atr": round((last - float(pd_bars["High"].max())) / atr, 2), "pdl_atr": round((last - float(pd_bars["Low"].min())) / atr, 2),
         "atr_bp": round(atr / last * 1e4, 1)}
    if other_bars is not None:
        ob = _closed(other_bars, ts); r_other = _ret_bp(ob, ts, 30) if len(ob) else None; r_own = _ret_bp(b, ts, 30)
        if r_other is not None and r_own is not None: s["div30_bp"] = round(r_own - r_other, 1)   # own 30 minute return minus the other index's
    if releases:
        ahead = sorted((x.astimezone(UTC) - ts).total_seconds() / 60 for x in releases if 0 <= (x.astimezone(UTC) - ts).total_seconds() < 86400)
        if ahead: s["mins_to_rel"] = int(ahead[0])
    return s


# --------------------------------------------------------------------------------------------------------------------- ask
def _log(rec: dict) -> None:
    try:
        from algo.log import write
        write(rec)
    except Exception: pass


def _append(rec: dict) -> None:
    os.makedirs(JEV_DIR, exist_ok=True)
    with open(os.path.join(JEV_DIR, DECISIONS), "a") as f: f.write(json.dumps(rec, default=str) + "\n")


def decision_id(state: dict) -> str:
    return hashlib.sha256((state_hash(state) + battery_hash()).encode()).hexdigest()[:20]


def _sdk_questions(sdk) -> dict:
    """Battery as typesafe_sdk question objects. Constructor signatures are tried in turn; raises if none fit (then ask() holds)."""
    out = {}
    for q in BATTERY["questions"]:
        if q["kind"] == "choice": tries = [lambda q=q: sdk.Choice(q["text"], options=q["options"]), lambda q=q: sdk.Choice(question=q["text"], options=q["options"]), lambda q=q: sdk.Choice(q["text"], q["options"])]
        elif q["kind"] == "noul": tries = [lambda q=q: sdk.Noul(q["text"]), lambda q=q: sdk.Noul(question=q["text"])]
        else: tries = [lambda q=q: sdk.Score(q["text"], rubric=q["legend"]), lambda q=q: sdk.Score(question=q["text"], rubric=q["legend"]), lambda q=q: sdk.Score(q["text"], q["legend"])]
        for f in tries:
            try: out[q["id"]] = f(); break
            except TypeError: continue
        else: raise RuntimeError(f"cannot build SDK question {q['id']}")
    return out


def _plain(v):
    if hasattr(v, "model_dump"): return v.model_dump()
    if hasattr(v, "__dict__") and not isinstance(v, dict): return dict(vars(v))
    return v


def _num(v):
    v = _plain(v)
    if isinstance(v, dict):
        for k in ("value", "p", "probability", "score", "noul"):
            if k in v: return _num(v[k])
        return None
    try: return float(v)
    except (TypeError, ValueError): return None


def normalise(raw) -> dict:
    """Answers in one shape whatever the SDK object looks like: choice -> {label, probs}, noul -> {p}, score -> {score}."""
    raw = _plain(raw)
    if isinstance(raw, dict) and isinstance(_plain(raw.get("answers")), dict): raw = _plain(raw["answers"])
    out = {}
    for q in BATTERY["questions"]:
        v = _plain(raw.get(q["id"])) if isinstance(raw, dict) else None
        if v is None: continue
        if q["kind"] == "choice":
            probs = None
            if isinstance(v, dict):
                pr = _plain(v.get("probabilities", v.get("probs", v.get("distribution"))))
                probs = pr if isinstance(pr, dict) else ({k: x for k, x in v.items() if k in q["options"]} or None)
            if probs: probs = {k: float(probs[k]) for k in q["options"] if k in probs}
            label = (v.get("choice") or v.get("label") or v.get("answer")) if isinstance(v, dict) else (v if isinstance(v, str) else None)
            if not label and probs: label = max(probs, key=probs.get)
            if label in q["options"]: out[q["id"]] = {"label": label, "probs": probs}
        elif q["kind"] == "noul":
            x = _num(v)
            if x is not None and 0 <= x <= 1: out[q["id"]] = {"p": x}
        else:
            x = _num(v)
            if x is not None and q["min"] <= x <= q["max"]: out[q["id"]] = {"score": x}
    return out


def ask(state: dict, client=None, deadline_s: float = DEADLINE_S, mode: str = "shadow") -> dict | None:
    """One read only judgment call. None when there is no key (nothing faked). Otherwise a decision record, also appended to
    algo/data/jev/decisions.jsonl. A late or failed call returns a record with hold=True and no answers.
    `client` is for tests; in normal use the SDK client is built here."""
    if not os.environ.get("TYPESAFE_API_KEY"):
        _log({"step": "jev.ask", "decision": "none", "reason": "no key"}); return None
    sdk = None
    try: import typesafe_sdk as sdk
    except ImportError: pass
    if client is None:
        if sdk is None: _log({"step": "jev.ask", "decision": "none", "reason": "typesafe-sdk not installed"}); return None
        client = sdk.TypeSafeClient()
    rec = {"id": decision_id(state), "mode": mode, "inst": state.get("inst"), "ts": state.get("t"), "logged_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "state_hash": state_hash(state), "battery_hash": battery_hash(), "battery_version": BATTERY["version"], "model_pinned": PIN_MODEL,
           "state": state, "hold": True, "answers": None, "latency_ms": None, "model_reported": None, "reason": None}
    t0 = time.perf_counter(); ex = cf.ThreadPoolExecutor(max_workers=1)
    try:
        qs = _sdk_questions(sdk) if sdk is not None else {q["id"]: q for q in BATTERY["questions"]}
        resp = ex.submit(lambda: client.system_one(state=state, questions=qs)).result(timeout=deadline_s)
        rec["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        rp = _plain(resp); rec["model_reported"] = (rp.get("model") or rp.get("model_version")) if isinstance(rp, dict) else getattr(resp, "model", None)
        ans = normalise(resp)
        if len(ans) == len(BATTERY["questions"]): rec["answers"], rec["hold"] = ans, False
        else: rec["reason"] = "incomplete answers"
    except cf.TimeoutError:
        rec["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1); rec["reason"] = "late"
    except Exception as e:
        rec["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1); rec["reason"] = f"error {type(e).__name__}"
    finally: ex.shutdown(wait=False)
    _append(rec); return rec


# ------------------------------------------------------------------------------------------------------------------ policy
def policy(answers: dict | None, combined_score: float, limits: dict) -> dict:
    """Pure code. Shadow only: returns a recommendation, never an order.

    combined_score: the rule's own signed score; its sign is the side. limits: {"rule_size", "max_size" (optional), "halt" (optional)}.
    Abstain unless setup_quality is at least MIN_SETUP_SCORE and Jev's probability for the rule's side is above MIN_CONF.
    Size is never raised above the rule's own size, and hard limits always win.
    """
    lim = limits or {}
    try: rule = float(lim.get("rule_size", 0)); cap = float(lim.get("max_size", rule))
    except (TypeError, ValueError): rule, cap = 0.0, 0.0
    if not (rule == rule and cap == cap) or rule < 0 or cap < 0: rule = cap = 0.0
    size_cap = min(rule, cap); why = []
    side = "up" if combined_score and combined_score > 0 else ("down" if combined_score and combined_score < 0 else None)
    if lim.get("halt"): why.append("hard limit: halt")
    if size_cap <= 0: why.append("hard limit: no size allowed")
    if side is None: why.append("rule has no side")
    if not answers: why.append("no Jev answers (HOLD)")
    else:
        sq = (answers.get("setup_quality") or {}).get("score"); dr = answers.get("direction_60m") or {}
        conf = (dr.get("probs") or {}).get(side) if side else None
        ex = (answers.get("exhaustion") or {}).get("p")
        if sq is None or sq < MIN_SETUP_SCORE: why.append(f"setup_quality {sq} below {MIN_SETUP_SCORE}")
        if conf is None or conf <= MIN_CONF: why.append(f"confidence {conf} not above {MIN_CONF}")
        if ex is not None and ex >= MAX_EXHAUSTION: why.append(f"exhaustion {ex:.2f} at or above {MAX_EXHAUSTION}")
    ok = not why
    return {"mode": "shadow", "action": "ALLOW" if ok else "ABSTAIN", "side": side if ok else None,
            "size": min(size_cap, rule) if ok else 0.0, "reasons": why or ["all checks passed"]}


# ----------------------------------------------------------------------------------------------------------- calibration
def outcome_bp(bars: pd.DataFrame, ts: datetime):
    """Realised forward 60 minute return in bp from ts, using the bars. None when the bars do not cover the window."""
    ts = ts.astimezone(UTC); b0 = bars[bars.index <= ts - MINUTE]; b1 = bars[bars.index <= ts + 59 * MINUTE]
    if b0.empty or b1.empty or b0.index[-1] < ts - 6 * MINUTE or b1.index[-1] < ts + 54 * MINUTE: return None
    return (float(b1["Close"].iloc[-1]) / float(b0["Close"].iloc[-1]) - 1) * 1e4


def brier_multi(probs: list, labels: list, classes: list) -> float:
    """Mean over samples of the sum over classes of (p - outcome) squared. 0 is perfect; 2 is the worst."""
    return float(np.mean([sum((p.get(c, 0.0) - (1.0 if c == y else 0.0)) ** 2 for c in classes) for p, y in zip(probs, labels)]))


def log_loss_multi(probs: list, labels: list, eps: float = 1e-6) -> float:
    return float(np.mean([-math.log(max(p.get(y, 0.0), eps)) for p, y in zip(probs, labels)]))


def reliability(conf: list, correct: list, bins: int = 10) -> list:
    """Rows of (low, high, n, mean confidence, hit rate) for the buckets that hold samples."""
    conf, correct = np.asarray(conf, float), np.asarray(correct, float); rows = []
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins; m = (conf >= lo) & ((conf < hi) if i < bins - 1 else (conf <= hi))
        if m.any(): rows.append((lo, hi, int(m.sum()), float(conf[m].mean()), float(correct[m].mean())))
    return rows


def ece(conf: list, correct: list, bins: int = 10) -> float:
    """Expected calibration error: sample weighted gap between stated confidence and hit rate."""
    n = len(conf)
    return float(sum(r[2] * abs(r[3] - r[4]) for r in reliability(conf, correct, bins)) / n) if n else float("nan")


def load_decisions(path: str | None = None) -> list:
    p = path or os.path.join(JEV_DIR, DECISIONS)
    if not os.path.exists(p): return []
    out = {}
    for line in open(p):
        try: r = json.loads(line)
        except ValueError: continue
        if r.get("answers") and r.get("state"): out[r["id"]] = r      # one row per id; held (late or failed) calls carry no answers
    return list(out.values())


def evaluate(decisions: list, bars_by_inst: dict) -> dict:
    """Join answers to realised 60 minute outcomes and compute the numbers. Pure given its inputs."""
    classes = BATTERY["questions"][1]["options"]; probs, labels, cont_p, cont_y, rows = [], [], [], [], []; missing = 0
    for d in decisions:
        s = d["state"]; bars = bars_by_inst.get(d["inst"]); ts = datetime.strptime(s["t"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
        fwd = outcome_bp(bars, ts) if bars is not None else None
        if fwd is None or not s.get("atr_bp"): missing += 1; continue
        risk = s["atr_bp"] * math.sqrt(12); thr = 0.25 * risk; y = "up" if fwd > thr else ("down" if fwd < -thr else "neutral")
        dr = (d["answers"].get("direction_60m") or {}).get("probs")
        if dr: probs.append(dr); labels.append(y)
        r30 = s.get("r30"); cq = (d["answers"].get("continuation_quality") or {}).get("p")
        if cq is not None and r30: cont_p.append(cq); cont_y.append(1.0 if fwd * r30 > 0 else 0.0)
        side = "up" if r30 and r30 > 0 else ("down" if r30 else None)
        if side:
            sq = (d["answers"].get("setup_quality") or {}).get("score"); pside = (dr or {}).get(side)
            rows.append({"R": (1 if side == "up" else -1) * fwd / risk, "gated": bool(sq is not None and sq >= MIN_SETUP_SCORE and pside is not None and pside > MIN_CONF)})
    res = {"n_decisions": len(decisions), "n_joined": len(labels), "n_no_outcome": missing}
    if labels:
        top = [max(p, key=p.get) for p in probs]; conf = [max(p.values()) for p in probs]; hit = [1.0 if t == y else 0.0 for t, y in zip(top, labels)]
        res.update({"brier": brier_multi(probs, labels, classes), "brier_naive": brier_multi([{c: 1 / len(classes) for c in classes}] * len(labels), labels, classes),
                    "log_loss": log_loss_multi(probs, labels), "log_loss_naive": math.log(len(classes)), "ece": ece(conf, hit), "reliability": reliability(conf, hit),
                    "accuracy": float(np.mean(hit)), "class_counts": {c: labels.count(c) for c in classes}})
    if cont_p: res["continuation_brier"] = float(np.mean([(p - y) ** 2 for p, y in zip(cont_p, cont_y)]))
    if rows:
        allr = [r["R"] for r in rows]; g = [r["R"] for r in rows if r["gated"]]
        res["baseline"] = {"n": len(allr), "avg_R": float(np.mean(allr)), "n_gated": len(g), "avg_R_gated": float(np.mean(g)) if g else None}
    return res


def _fmt(x, f=".3f"): return "n/a" if x is None or x != x else format(x, f)


def render(res: dict, models: list, battery_sha: str) -> str:
    now = datetime.now(UK).strftime("%a %d %b %Y %H:%M"); L = [f"# Jev calibration, {now} UK", "", "Shadow only. Jev answers are logged and scored here. Nothing is traded on them.", ""]
    if not res or not res.get("n_decisions"):
        L += ["No Jev decisions yet: key missing.", "", "There is no TYPESAFE_API_KEY on this Mac, so no answers have been logged. Once the key is set, run the replay command to score history, then this page fills in.",
              "", f"Battery {BATTERY['version']}, sha256 {battery_sha[:16]}."]
        return "\n".join(L) + "\n"
    L += [f"* Battery {BATTERY['version']}, sha256 {battery_sha[:16]}. Model pinned as {PIN_MODEL}; versions seen: {', '.join(models) or 'not reported'}.",
          f"* Decisions with answers: {res['n_decisions']}. Joined to a 60 minute outcome: {res['n_joined']}. No outcome available: {res['n_no_outcome']}.", ""]
    if res.get("n_joined"):
        L += ["## Direction question (up, down, neutral)", "",
              f"* Brier score {_fmt(res['brier'])} (a guess of one third each scores {_fmt(res['brier_naive'])}; lower is better).",
              f"* Log loss {_fmt(res['log_loss'])} (the one third guess scores {_fmt(res['log_loss_naive'])}).",
              f"* Expected calibration error {_fmt(res['ece'])} (0 is perfect). Top answer correct {_fmt(res['accuracy'] * 100, '.1f')} percent.",
              f"* Realised classes: {res['class_counts']}. Neutral means within a quarter of a normal hourly move.", "",
              "| confidence bucket | n | mean confidence | hit rate |", "|---|---|---|---|"]
        L += [f"| {lo:.1f} to {hi:.1f} | {n} | {mc:.3f} | {hr:.3f} |" for lo, hi, n, mc, hr in res["reliability"]]
        if "continuation_brier" in res: L += ["", f"Continuation quality Brier score {_fmt(res['continuation_brier'])} (0.25 is a coin flip guess of 0.5)."]
    b = res.get("baseline")
    if b:
        L += ["", "## Does gating on confidence help a baseline signal?", "",
              "Baseline signal: trade the direction of the last 30 minutes for 60 minutes. One R is a normal hourly move (5 minute ATR scaled to an hour). "
              f"Gate: setup_quality at least {MIN_SETUP_SCORE:g} and Jev's chance for that side above {MIN_CONF:g}.", "",
              f"* All baseline signals: {b['n']}, average R {_fmt(b['avg_R'], '+.3f')}.",
              f"* Gated signals: {b['n_gated']}, average R {_fmt(b['avg_R_gated'], '+.3f')}."]
        if b["n_gated"] < 30: L += ["* Verdict: too few gated signals to judge (need 30 or more). Do not act on this yet."]
        else: L += [f"* Verdict: gating {'improved' if b['avg_R_gated'] > b['avg_R'] else 'did not improve'} average R by {_fmt(b['avg_R_gated'] - b['avg_R'], '+.3f')}. Sample noise is large; check the reliability table first."]
    return "\n".join(L) + "\n"


def _default_loader(insts: set, start: datetime, end: datetime) -> dict:
    out = {}
    for i in insts:
        try:
            from algo import lse_feed
            def no_yahoo(): raise RuntimeError("vault only")
            out[i] = lse_feed.minutes(SYMBOLS[i], max(2, (datetime.now(UTC) - start).days + 2), no_yahoo)[0]
        except Exception as e: _log({"step": "jev.calibrate", "bars_failed": i, "err": type(e).__name__})
    return out


def calibrate(decisions_path: str | None = None, bars_by_inst: dict | None = None, out_path: str | None = None, loader=_default_loader) -> dict:
    """Read decisions.jsonl, join realised outcomes, write desk/JEV_CALIBRATION.md. Returns the numbers."""
    ds = load_decisions(decisions_path); res: dict = {}; models: list = []
    if ds:
        models = sorted({str(d.get("model_reported") or d.get("model_pinned")) for d in ds})
        if bars_by_inst is None:
            ts = [datetime.strptime(d["state"]["t"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC) for d in ds]
            bars_by_inst = loader({d["inst"] for d in ds}, min(ts) - timedelta(days=1), max(ts) + timedelta(hours=2))
        res = evaluate(ds, bars_by_inst)
    page = render(res, models, battery_hash()); p = out_path or CALIBRATION_MD
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(page)
    return res


# ---------------------------------------------------------------------------------------------------------------- replay
def replay_states(start: str, end: str, bars_by_inst: dict, max_n: int) -> list:
    """Historical states at the replay slots for NQ and ES, in time order, at most max_n."""
    out = []; d = datetime.strptime(start, "%Y-%m-%d").date(); last = datetime.strptime(end, "%Y-%m-%d").date()
    while d <= last and len(out) < max_n:
        if d.weekday() < 5:
            for h, m in REPLAY_SLOTS:
                ts = datetime(d.year, d.month, d.day, h, m, tzinfo=NY).astimezone(UTC)
                for inst in ("NQ", "ES"):
                    if len(out) >= max_n or inst not in bars_by_inst: continue
                    other = bars_by_inst.get("ES" if inst == "NQ" else "NQ")
                    s = state_snapshot(inst, ts, bars_by_inst[inst], other)
                    if s: out.append(s)
        d += timedelta(days=1)
    return out


def estimate_cost(states: list) -> tuple:
    q = len(_canon(BATTERY["questions"])) / 3.5; tokens = int(sum(len(_canon(s)) / 3.5 + q for s in states))
    return tokens, tokens / 1e6 * COST_PER_M_TOKENS


def replay(start: str, end: str, max_n: int, fetch=None, asker=ask, sleep=time.sleep, rate_s: float = 0.25) -> dict:
    """Build historical states; print the cost estimate; ask Jev only if a key exists. Safe to rerun: answered ids are skipped."""
    if fetch is None:
        from algo import lse_feed
        def fetch(inst, days):
            def no_yahoo(): raise RuntimeError("vault only")
            return lse_feed.minutes(SYMBOLS[inst], days, no_yahoo)[0]
    days = (datetime.now(UTC).date() - datetime.strptime(start, "%Y-%m-%d").date()).days + 6
    bars = {i: fetch(i, days) for i in ("NQ", "ES")}
    states = replay_states(start, end, bars, max_n); tokens, cost = estimate_cost(states)
    have_key = bool(os.environ.get("TYPESAFE_API_KEY"))
    print(f"replay {start} to {end}: {len(states)} states, about {tokens} input tokens, estimated cost ${cost:.4f} at ${COST_PER_M_TOKENS}/M tokens")
    done = {d["id"] for d in load_decisions()}; asked = 0
    if not have_key: print("no TYPESAFE_API_KEY: states built, nothing asked (shadow, no fake answers)")
    else:
        for s in states:
            if decision_id(s) in done: continue
            r = asker(s, deadline_s=3.0, mode="replay"); asked += 1; sleep(rate_s)
            if r is None: break
    return {"states": len(states), "asked": asked, "tokens": tokens, "cost_usd": cost, "key": have_key}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="algo.jev_battery"); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("battery"); sub.add_parser("calibrate")
    rp = sub.add_parser("replay"); rp.add_argument("--start", required=True); rp.add_argument("--end", required=True); rp.add_argument("--max", type=int, default=100)
    a = ap.parse_args(argv)
    if a.cmd == "battery": print(json.dumps(BATTERY, indent=1)); print("sha256", battery_hash())
    elif a.cmd == "calibrate": calibrate(); print(open(CALIBRATION_MD).read())
    else: replay(a.start, a.end, a.max)


if __name__ == "__main__":
    main()
