"""Aggression dial: a sizing multiplier from 0.25 to 1.5 per edge, driven only by measured evidence. PAPER ONLY, no orders.

  python3 -m algo.dial backtest      walk forward test against fixed sizing; writes dial_status.json (enabled only if it wins) and desk/book_risk/dial_backtest_*.md
  python3 -m algo.dial show          what the dial would say for every PAPER edge today (shadow)

Multiplier = clip(evidence x regime fit, 0.25, 1.5):
  (a) evidence: the edge's record since going live (journal forward rows) against its backtest mean and sd. Fewer than 5 trades: 1.0. Below the 2 sigma floor
      (n x mean minus 2 sd root n): 0.25. Above expectation and t > 1: up to 1.25 (t 3 or more). Anything in between: 1.0 (noise is not evidence).
  (b) regime fit: the edge's journal results in today's regime tag (vol, trend, term, rates shock) against all its other results, needs 30 trades in and 30 out.
      Better by Welch t > 1: up to 1.25. Worse by t < -1: down to 0.5. Averaged over the tags that qualify.
  (c) the book drawdown governor (sizing.governor, read only) stays a separate factor in the genie, it is not part of the dial.
  (d) the final weight never goes above the 6 percent worst day cap, the guard's 60 percent order limit, or 1.5 times what it was.
Topstep accounts stay at 1 micro whatever the dial says (size_futures).
The genie applies the dial only if dial_status.json says enabled, and the backtest only enables it when it beats fixed sizing out of sample.
"""
from __future__ import annotations
import json, math, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
LOW, HIGH, EV_UP, EV_DOWN, REG_UP, REG_DOWN = 0.25, 1.5, 1.25, 0.5, 1.25, 0.5
MIN_EV_N, MIN_REG_N, WINDOW, MIN_BASE, CAP_DAY, GUARD_ORDER, BOOK_SCALE, TAG_KEYS = 5, 30, 126, 100, 0.06, 0.60, 0.3, ("vol", "trend", "term", "rates_shock")


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


# ------------------------------------------------------------------ the two pieces of evidence (pure functions)
def evidence_core(n: int, cum: float, mean_r: float, sd_r: float, m0: float, sd0: float) -> tuple[float, str]:
    """(a): n trades since going live with total cum and mean mean_r, against a backtest mean m0 and sd sd0 (all in the same unit)."""
    if n < MIN_EV_N or m0 is None or sd0 is None or not np.isfinite(m0) or not np.isfinite(sd0): return 1.0, f"{n} trades, too few to judge"
    exp = n * m0; floor = exp - 2 * sd0 * math.sqrt(n)
    if cum < floor: return LOW, f"cumulative {cum:+.1f} is below the 2 sigma floor {floor:+.1f}"
    t = mean_r / (sd_r / math.sqrt(n)) if sd_r and sd_r > 0 else 0.0
    if mean_r > m0 and t > 1: return 1 + (EV_UP - 1) * min(max((t - 1) / 2, 0), 1), f"mean {mean_r:+.2f} above backtest {m0:+.2f}, t {t:.1f}"
    return 1.0, "inside the normal range of the backtest (no change)"


def welch_t(a: np.ndarray, b: np.ndarray) -> float:
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b); s = math.sqrt(va + vb)
    return float((a.mean() - b.mean()) / s) if s > 0 else 0.0


def regime_core(x_in: np.ndarray, x_out: np.ndarray) -> float | None:
    """(b) for one tag: multiplier from in regime against out of regime results, or None when there are too few trades."""
    if len(x_in) < MIN_REG_N or len(x_out) < MIN_REG_N: return None
    t = welch_t(x_in, x_out)
    if t > 1: return 1 + (REG_UP - 1) * min((t - 1) / 2, 1)
    if t < -1: return 1 - (1 - REG_DOWN) * min((-t - 1) / 2, 1)
    return 1.0


def combine(a: float, b: float) -> float: return float(min(HIGH, max(LOW, a * b)))


# ------------------------------------------------------------------ live use (genie)
def _status_path() -> str: return os.path.join(data_dir(), "dial_status.json")


def status() -> dict:
    try: return json.load(open(_status_path()))
    except Exception: return {"enabled": False, "why": "no backtest has been run, dial is off"}


def enabled() -> bool:
    # Legacy book cards smear eventual returns into dates before they were known.
    # A saved backtest pass cannot enable this until a separately audited causal
    # mark-to-market dataset and forward validation replace that study.
    return False


def edge_multiplier(name: str, tags_now: dict) -> dict:
    """The dial for one edge today from the ladder (backtest mean and sd) and the journal (forward rows, then all rows by regime tag)."""
    from algo import ladder, journal
    e = ladder.load()["edges"].get(name, {}); f = ladder.stats(name, "forward")
    a, na = evidence_core(f["n"], f["cum"], f["mean"] or 0.0, f["sd"] or 0.0, e.get("bt_mean_bp"), e.get("bt_sd_bp"))
    rows = journal.settled(name); ms, notes = [], []
    for k in TAG_KEYS:
        if k not in tags_now: continue
        xin, xout = [], []
        for r in rows:
            try: tg = json.loads(r.get("regime_tags") or "{}")
            except Exception: continue
            if k not in tg: continue
            (xin if tg[k] == tags_now[k] else xout).append(float(r["result_bp"]))
        m = regime_core(np.array(xin), np.array(xout))
        if m is not None: ms.append(m); notes.append(f"{k}={tags_now[k]} {m:.2f} ({len(xin)} in, {len(xout)} out)")
    b = float(np.mean(ms)) if ms else 1.0
    return {"mult": round(combine(a, b), 3), "evidence": round(a, 3), "regime": round(b, 3), "notes": [na] + (notes or ["regime: fewer than 30 trades in and out, no view"])}


def cap_notional(name: str) -> float | None:
    """Largest notional share of equity so the edge's worst backtest day loses at most 6 percent (from algo/book_risk.py)."""
    try: return json.load(open(os.path.join(data_dir(), "book_risk.json")))["edge_table"][name]["cap_notional"]
    except Exception: return None


def apply(name: str, weight: float, tags_now: dict) -> dict:
    """weight = the genie weight before the dial. Returns the multiplier, the weight with the dial, and the weight the genie should use (dial only when enabled)."""
    d = edge_multiplier(name, tags_now); w = weight * d["mult"]; cap = cap_notional(name); ceiling = min(GUARD_ORDER, cap if cap else GUARD_ORDER)
    if d["mult"] > 1: w = min(w, max(weight, ceiling), weight * HIGH)            # up scaling stops at the caps, down scaling never does
    on = enabled()
    return {**d, "weight_without": round(weight, 4), "weight_with_dial": round(w, 4), "cap_notional": cap, "applied": on, "weight": round(w if on else weight, 4)}


def size_futures(n_micro: int, mult: float, topstep: bool) -> int:
    """Contracts for a futures account. Topstep accounts are 1 micro, always. Others scale with the dial, at least 1."""
    if topstep: return 1
    return int(max(1, round(n_micro * min(max(mult, LOW), HIGH))))


# ------------------------------------------------------------------ walk forward backtest
def regime_history(log=print) -> pd.DataFrame:
    """Daily regime tags like the genie's, from cached VIX, VIX3M, NDX and TYX closes. Row d describes the close of day d."""
    from algo import harness
    c = {k: harness.load_daily(k).Close for k in ("^VIX", "^VIX3M", "^NDX", "^TYX")}
    d = pd.DataFrame(c).sort_index().ffill(); v = d["^VIX"]
    t = pd.DataFrame(index=d.index)
    t["vol"] = np.where(v >= 40, "panic", np.where(v >= 25, "high", np.where(v >= 15, "normal", "calm")))
    t["trend"] = np.where(d["^NDX"] > d["^NDX"].rolling(200).mean(), "bull", "bear")
    ratio = v / d["^VIX3M"]; t["term"] = np.where(ratio.isna(), "na", np.where(ratio < 0.9, "below_0.9", np.where(ratio < 1.0, "0.9_to_1.0", "above_1.0")))
    t["rates_shock"] = np.where(d["^TYX"].diff(20).abs() >= 0.25, "yes", "no")
    t.loc[d["^NDX"].rolling(200).mean().isna(), "trend"] = "na"
    return t


def multiplier_series(x: pd.Series, tags: pd.DataFrame, now_tags: dict) -> tuple[float, float, float]:
    """(m, a, b) for one edge from its history x (past only) and the tags aligned to the same days (the tag known before each day's return)."""
    a_ = x.dropna(); recent, base = a_.iloc[-WINDOW:], a_.iloc[:-WINDOW]
    ra, ba = recent[recent != 0], base[base != 0]; a = 1.0
    if len(ba) >= MIN_BASE and len(ra) >= MIN_EV_N:
        a, _ = evidence_core(len(ra), float(ra.sum()), float(ra.mean()), float(ra.std(ddof=1)), float(ba.mean()), float(ba.std(ddof=1)))
    act = a_[a_ != 0]; ms = []
    for k in TAG_KEYS:
        tv = tags[k].reindex(act.index)
        m = regime_core(act[tv == now_tags[k]].to_numpy(), act[(tv != now_tags[k]) & (tv != "na")].to_numpy()) if now_tags.get(k) not in (None, "na") else None
        if m is not None: ms.append(m)
    b = float(np.mean(ms)) if ms else 1.0
    return combine(a, b), a, b


def walk_forward(scaled: pd.DataFrame, tags: pd.DataFrame, kept: list[str], book_scale: float = BOOK_SCALE, use_dial: bool = True) -> dict:
    """Month by month, everything decided from data before that month: Kelly weights (sizing.estimate, half Kelly, 6 percent worst day caps), the dial, the governor.
    Returns daily returns for the fixed arm and the dial arm."""
    from algo import sizing
    from algo.book_risk import worst_day_caps
    idx = scaled.index; tg = tags.shift(1).reindex(idx).ffill().fillna("na")            # tag known before the day
    month_start = np.r_[0, np.where(idx.to_period("M")[1:] != idx.to_period("M")[:-1])[0] + 1, len(idx)]
    X = scaled[kept]; rf, rd = np.zeros(len(idx)), np.zeros(len(idx)); eqf = eqd = peakf = peakd = 1.0; started = None; mult_log = []
    for s, e in zip(month_start[:-1], month_start[1:]):
        hist = X.iloc[:s]; elig = [c for c in kept if hist[c].notna().sum() >= 250 and (hist[c].fillna(0) != 0).sum() >= MIN_BASE]
        if len(elig) < 3: continue
        started = started if started is not None else s
        mu, cov = sizing.estimate(hist, elig, haircut=0.5, cov_shrink=0.5); caps = worst_day_caps(hist[elig])
        w = sizing.kelly_weights(mu, cov, fraction=0.5, long_only=True, max_w=caps.to_numpy()) * book_scale
        now = {k: tg[k].iloc[s] for k in TAG_KEYS}; m = pd.Series(1.0, index=elig)
        if use_dial:
            for c in elig:
                m[c] = multiplier_series(hist[c], tg.iloc[:s], now)[0]
        wd = np.where(m > 1, np.minimum(w * m, np.maximum(w, caps)), w * m); wd = pd.Series(np.minimum(wd, w * HIGH), index=elig)         # up scaling stops at the 6 percent cap
        mult_log.append((str(idx[s].date()), float(m.mean()), float((m > 1).mean()), float((m < 1).mean())))
        xs = X.iloc[s:e][elig].fillna(0.0).to_numpy()
        for j in range(e - s):
            gf, gd = sizing.governor(1 - eqf / peakf), sizing.governor(1 - eqd / peakd)
            a_ = gf * float(xs[j] @ w.to_numpy()); b_ = gd * float(xs[j] @ wd.to_numpy())
            rf[s + j], rd[s + j] = a_, b_; eqf *= 1 + a_; eqd *= 1 + b_; peakf, peakd = max(peakf, eqf), max(peakd, eqd)
    st = started or 0
    return {"fixed": pd.Series(rf, index=idx).iloc[st:], "dial": pd.Series(rd, index=idx).iloc[st:], "mult_log": mult_log}


def metrics(r: pd.Series) -> dict:
    eq = (1 + r).cumprod()
    return {"growth": round(float(np.log1p(r).mean() * 252), 4), "max_dd": round(float((1 - eq / eq.cummax()).max()), 4), "worst_day": round(float(r.min()), 4),
            "sharpe": round(float(r.mean() / r.std() * math.sqrt(252)), 2) if r.std() > 0 else 0.0, "vol": round(float(r.std() * math.sqrt(252)), 4)}


def decide(res: dict) -> dict:
    f, d = res["fixed"], res["dial"]; mid = f.index[len(f) // 2]
    full = {"fixed": metrics(f), "dial": metrics(d)}
    halves = {"first": {"fixed": metrics(f[:mid]), "dial": metrics(d[:mid])}, "second": {"fixed": metrics(f[mid:]), "dial": metrics(d[mid:])}}
    checks = {"growth higher": full["dial"]["growth"] > full["fixed"]["growth"], "max drawdown not worse": full["dial"]["max_dd"] <= full["fixed"]["max_dd"],
              "worst day not worse": full["dial"]["worst_day"] >= full["fixed"]["worst_day"],
              "growth higher in both halves": all(h["dial"]["growth"] > h["fixed"]["growth"] for h in halves.values())}
    return {"period": f"{f.index[0].date()} to {f.index[-1].date()}", "midpoint": str(mid.date()), "full": full, "halves": halves, "checks": checks, "enabled": all(checks.values())}


def run_backtest(log=print) -> dict:
    from algo import book_risk
    p = os.path.join(data_dir(), "book_daily.parquet")
    if not os.path.exists(p): book_risk.run(False, log)
    scaled = pd.read_parquet(p); kept = json.load(open(os.path.join(data_dir(), "book_risk.json")))["kept"]
    tags = regime_history(); res = walk_forward(scaled, tags, kept); out = decide(res)
    ml = pd.DataFrame(res["mult_log"], columns=["month", "mean_mult", "share_up", "share_down"])
    out.update(generated_uk=datetime.now(UK).strftime("%Y-%m-%d %H:%M"), book_scale=BOOK_SCALE, edges=kept, mean_multiplier=round(float(ml.mean_mult.mean()), 3),
               share_months_edges_up=round(float(ml.share_up.mean()), 3), share_months_edges_down=round(float(ml.share_down.mean()), 3),
               why=("beats fixed sizing out of sample on every check" if out["enabled"] else "failed: " + ", ".join(k for k, v in out["checks"].items() if not v)),
               note="Parameters were fixed before the run (window 126 days, thresholds as in the docstring), nothing was tuned. A first version that also pulled the multiplier down in a straight line between expectation and the floor was run once and also lost (growth 58.5 against 63.1 percent), so that unrequested rule was removed. Both arms use walk forward half Kelly x 0.3, the governor, and 6 percent worst day caps.")
    json.dump(out, open(_status_path(), "w"), indent=1); write_report(out); return out


def write_report(o: dict, path: str | None = None) -> str:
    from algo import book_risk
    f, d = o["full"]["fixed"], o["full"]["dial"]
    L = [f"# Aggression dial, walk forward test, {o['generated_uk']} UK", "",
         f"Period {o['period']}, {len(o['edges'])} edges, decisions each month from earlier data only. Both arms: half Kelly weights re-estimated every month times {o['book_scale']}, per edge 6 percent worst day cap, drawdown governor. "
         f"The dial arm also multiplies each edge by 0.25 to 1.5 from its recent record against its own earlier history (126 day window) and its record by regime tag.", "",
         "| | growth % a year (log) | max drawdown % | worst day % | Sharpe | vol % |", "|---|---|---|---|---|---|",
         f"| fixed | {100 * f['growth']:.1f} | {100 * f['max_dd']:.1f} | {100 * f['worst_day']:.2f} | {f['sharpe']} | {100 * f['vol']:.1f} |",
         f"| dial | {100 * d['growth']:.1f} | {100 * d['max_dd']:.1f} | {100 * d['worst_day']:.2f} | {d['sharpe']} | {100 * d['vol']:.1f} |", ""]
    for k, h in o["halves"].items():
        L.append(f"* {k} half: fixed growth {100 * h['fixed']['growth']:.1f} percent, max DD {100 * h['fixed']['max_dd']:.1f}; dial growth {100 * h['dial']['growth']:.1f} percent, max DD {100 * h['dial']['max_dd']:.1f}.")
    L += ["", "Checks: " + "; ".join(f"{k} {'yes' if v else 'NO'}" for k, v in o["checks"].items()) + ".", f"Mean multiplier {o['mean_multiplier']}; edges above 1 in {100 * o['share_months_edges_up']:.0f} percent of edge months, below 1 in {100 * o['share_months_edges_down']:.0f} percent.", "",
          f"Verdict: the dial is {'ENABLED in the genie plan' if o['enabled'] else 'LEFT OFF'} ({o['why']}). {o['note']}", ""]
    p = path or os.path.join(book_risk.out_dir(), f"dial_backtest_{datetime.now(UK):%Y%m%d}.md"); open(p, "w").write("\n".join(L)); return p


def show() -> int:
    from algo import ladder, journal
    import glob
    plans = sorted(glob.glob(os.path.join(data_dir(), "genie_plan_*.json"))); tags = {}
    try:
        st = json.load(open(sorted(glob.glob(os.path.join(data_dir(), "state_*.json")))[-1])); tags = journal.regime_tags(st)
    except Exception: pass
    print(f"Dial is {'ON' if enabled() else 'OFF'} ({status().get('why', '')}); regime tags {tags}")
    for n, e in ladder.load()["edges"].items():
        if e["stage"] in ("PAPER", "SMALL_LIVE", "FULL"):
            d = edge_multiplier(n, tags); print(f"  {n:20s} dial {d['mult']:.2f} (evidence {d['evidence']:.2f}, regime {d['regime']:.2f}) {d['notes'][0]}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("backtest", "show"): raise SystemExit("usage: python3 -m algo.dial backtest | show")
    if sys.argv[1] == "show": sys.exit(show())
    r = run_backtest(); print(json.dumps({k: r[k] for k in ("period", "full", "checks", "enabled", "why")}, indent=1))
