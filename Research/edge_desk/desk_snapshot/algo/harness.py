"""Test card harness: runs a TEST CARD with our protocol (desk/PROTOCOL.md), automatically, and prints one plain English verdict.

A card is algo/cards/<id>.py with
  META    dict: id, hypothesis, instruments (yfinance symbols), start ("YYYY-MM-DD"), cost_bp_per_side, horizon_days,
          cluster ("week" or "month"), beta_adjust (bool), placebo ("random_dates" or "same_weekday"),
          optional: edge (genie registry name this card tests), timing ("close_to_close" default, "close_to_open" for overnight rules,
          or "open_to_close" for same day rules: entry at the open, placebo priced open to close of the same day)
  trades(data) -> DataFrame with columns entry_date, symbol, side ("long"/"short" or +1/-1), ret, and optionally w (position weight, default 1)
          ret is the gross return of the position over the trade, decimal, ALREADY signed for side (a winning short is positive).
          With w, the contribution of a trade is w x (ret - cost) and the placebo keeps each trade's own w (used for vol targeted books).
          data maps each symbol to a daily OHLCV DataFrame (auto adjusted) starting about 400 days before META start, plus SPY always.
The harness then: applies costs (2 x cost per trade), subtracts beta x SPY return if asked, computes n, mean bp, t clustered by week or month,
both halves, a placebo (same number of entries at random dates, same symbols and sides, held horizon_days, close to close or close to open;
"same_weekday" keeps each entry's weekday), and the HAIRCUT SCORE: the normal CDF of half the clustered t (a heuristic, not a calibrated probability, see algo/multitest.py).
GATE: haircut score >= 0.85, both halves mean > 0, placebo p <= 0.10 (share of placebo runs at or above our mean), and n >= 20 (my addition, tiny samples prove nothing).
Every run appends to <data>/tests_ledger.csv (so the number of ideas tried is counted) and writes <data>/card_results/<id>.json, which also carries the family wise count, the Holm adjusted p and the deflated Sharpe (algo/multitest.py; the gate itself is unchanged).
Pass: the edge is registered in the ladder as TESTED with its backtest mean and sd (after costs, before beta adjustment, the journal's unit).
Fail: a line is appended to desk/DEAD-ENDS.md (and an existing ladder edge gets test_passed False).
Run: python3 -m algo.harness <id>     or     python3 -m algo.harness --all
"""
from __future__ import annotations
import csv, importlib.util, json, math, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, ladder, multitest

UK = ZoneInfo("Europe/London")
GATE_P, MIN_N, PLACEBO_MAX_P, HAIRCUT, TRIALS = 0.85, 20, 0.10, 0.5, 2000
LEDGER_COLS = ["run_uk", "id", "edge", "n", "mean_bp", "t_clustered", "p_haircut", "placebo_p", "half1_bp", "half2_bp", "gate_pass", "reasons"]


def cards_dir(): return os.environ.get("HARNESS_CARDS_DIR") or os.path.join(journal.ROOT, "algo", "cards")
def cache_dir(): d = os.path.join(journal.data_dir(), "cache"); os.makedirs(d, exist_ok=True); return d
def ledger_path(): return os.path.join(journal.data_dir(), "tests_ledger.csv")
def out_dir(): d = os.path.join(journal.data_dir(), "card_results"); os.makedirs(d, exist_ok=True); return d
def dead_ends_path():
    return os.environ.get("DEAD_ENDS_PATH") or (os.path.join(journal.data_dir(), "DEAD-ENDS.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(journal.ROOT, "desk", "DEAD-ENDS.md"))


def load_daily(sym: str) -> pd.DataFrame:
    """Daily OHLCV (auto adjusted), cached as parquet in <data>/cache for 12 hours. Falls back to a stale cache if the download fails."""
    p = os.path.join(cache_dir(), sym.replace("^", "_").replace("=", "_").replace("/", "_") + ".parquet")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 12 * 3600: return pd.read_parquet(p)
    try:
        import yfinance as yf
        d = yf.download(sym, period="max", auto_adjust=True, progress=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
        d = d.dropna(); d = d[~d.index.duplicated()]
        if d.empty: raise ValueError(f"no data for {sym}")
        d.to_parquet(p); return d
    except Exception:
        if os.path.exists(p): return pd.read_parquet(p)
        raise


def load_card(cid: str):
    p = os.path.join(cards_dir(), f"{cid}.py")
    spec = importlib.util.spec_from_file_location(f"card_{cid}", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    need = ("id", "hypothesis", "instruments", "start", "cost_bp_per_side", "horizon_days", "cluster", "beta_adjust", "placebo")
    miss = [k for k in need if k not in m.META]
    if miss: raise ValueError(f"META missing {miss}")
    return m


def all_card_ids() -> list[str]:
    d = cards_dir()
    return sorted(f[:-3] for f in os.listdir(d) if f.endswith(".py") and not f.startswith("_") and f[:-3].upper() != "TEMPLATE") if os.path.isdir(d) else []


def _ncdf(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def clustered_t(x: np.ndarray, keys) -> tuple[float, float]:
    """(t, se) of the mean with standard errors clustered by key (week or month of entry)."""
    n, m = len(x), x.mean(); g = pd.Series(x - m).groupby(np.asarray(keys)).sum()
    if len(g) < 2: return float("nan"), float("nan")
    se = math.sqrt(float((g ** 2).sum())) / n
    return (m / se if se > 0 else float("nan")), se


def _bench(spy: pd.DataFrame, pos: np.ndarray, h: int, timing: str) -> np.ndarray:
    """SPY return over the same holding window for entries at SPY positions pos (nan when beyond the data)."""
    c, o = spy.Close.values, spy.Open.values; out = np.full(len(pos), np.nan)
    for k, i in enumerate(pos):
        if timing == "close_to_open" and i + 1 < len(c): out[k] = o[i + 1] / c[i] - 1
        elif timing == "open_to_close": out[k] = c[i] / o[i] - 1
        elif timing == "close_to_close" and i + h < len(c): out[k] = c[i + h] / c[i] - 1
    return out


def _beta(sym: str, data: dict) -> float:
    if sym == "SPY": return 1.0
    r = pd.concat([data[sym].Close.pct_change(), data["SPY"].Close.pct_change()], axis=1, sort=True).dropna()
    return float(r.cov().iloc[0, 1] / r.iloc[:, 1].var()) if len(r) > 60 else 1.0


def _pool(sym, side, data, M, cost, beta):
    """All possible placebo results (decimal, signed for side, after cost and the same beta adjustment) for entering sym on any date after start."""
    d = data[sym]; h, timing = int(M["horizon_days"]), M.get("timing", "close_to_close")
    c, o = d.Close.values, d.Open.values
    n = len(c) - (1 if timing == "close_to_open" else 0 if timing == "open_to_close" else h)
    if n <= 0: return pd.Series(dtype=float)
    r = (o[1:n + 1] / c[:n] - 1) if timing == "close_to_open" else (c / o - 1) if timing == "open_to_close" else (c[h:h + n] / c[:n] - 1)
    idx = d.index[:n]; x = pd.Series(side * r - cost, index=idx)
    if M["beta_adjust"]:
        pos = data["SPY"].index.searchsorted(idx); pos = np.minimum(pos, len(data["SPY"]) - 1)
        x = x - side * beta * _bench(data["SPY"], pos, h, timing)
    return x[x.index >= pd.Timestamp(M["start"])].dropna()


def evaluate_card(M: dict, tr: pd.DataFrame, data: dict, seed: int = 12345) -> dict:
    """The statistics and the gate for one card's trades. Pure function of its inputs, used by run_card and by the tests."""
    cost = 2 * float(M["cost_bp_per_side"]) / 1e4; h = int(M["horizon_days"]); timing = M.get("timing", "close_to_close")
    tr = tr.copy(); tr["entry_date"] = pd.to_datetime(tr["entry_date"]); tr = tr[tr.entry_date >= pd.Timestamp(M["start"])].sort_values("entry_date")
    tr["s"] = tr.side.map(lambda v: 1 if str(v).lower() in ("long", "1", "buy") else -1)
    n = len(tr)
    if n < 2: return {"n": n, "gate_pass": False, "reasons": [f"only {n} trades"], "mean_bp": float("nan")}
    w = tr["w"].astype(float).values if "w" in tr else np.ones(n)
    unit = tr.ret.astype(float).values - cost; net = w * unit; x = net.copy()
    betas = {s: _beta(s, data) for s in tr.symbol.unique()}
    if M["beta_adjust"]:
        spy = data["SPY"]; pos = np.minimum(spy.index.searchsorted(tr.entry_date.values), len(spy) - 1)
        adj = _bench(spy, pos, h, timing); x = net - w * tr.s.values * tr.symbol.map(betas).values * np.nan_to_num(adj)
    keys = tr.entry_date.dt.to_period("W" if M["cluster"] == "week" else "M").astype(str).values
    t, se = clustered_t(x, keys); mean = float(x.mean())
    p_hair = _ncdf(HAIRCUT * mean / se) if se and se > 0 else 0.5
    half = n // 2; h1, h2 = float(x[:half].mean()), float(x[half:].mean())
    rng = np.random.default_rng(seed); tot = np.zeros(TRIALS); groups = tr.assign(wd=tr.entry_date.dt.dayofweek).groupby(
        ["symbol", "s"] + (["wd"] if M["placebo"] == "same_weekday" else []))
    for key, g in groups:
        pool = _pool(key[0], key[1], data, M, cost, betas[key[0]])
        if M["placebo"] == "same_weekday": pool = pool[pool.index.dayofweek == key[2]]
        if len(pool) < 5: continue
        wg = g["w"].astype(float).values if "w" in g else np.ones(len(g))
        tot += (rng.choice(pool.values, size=(len(g), TRIALS)) * wg[:, None]).sum(axis=0)
    placebo = tot / n; pp = float((placebo >= mean).mean())
    reasons = []
    if n < MIN_N: reasons.append(f"only {n} trades (need {MIN_N})")
    if p_hair < GATE_P: reasons.append(f"haircut score {p_hair:.2f} below {GATE_P}")
    if not (h1 > 0 and h2 > 0): reasons.append(f"halves {h1 * 1e4:+.1f} and {h2 * 1e4:+.1f} bp are not both positive")
    if pp > PLACEBO_MAX_P: reasons.append(f"placebo p {pp:.2f} above {PLACEBO_MAX_P}, random entries do about as well")
    return {"n": n, "mean_bp": round(mean * 1e4, 2), "sd_bp": round(float(x.std(ddof=1)) * 1e4, 2), "mean_net_bp": round(float(unit.mean()) * 1e4, 2),
            "sd_net_bp": round(float(unit.std(ddof=1)) * 1e4, 2), "t_clustered": round(t, 2), "p_haircut": round(p_hair, 3), "half1_bp": round(h1 * 1e4, 2),
            "half2_bp": round(h2 * 1e4, 2), "placebo_p": round(pp, 3), "placebo_mean_bp": round(float(placebo.mean()) * 1e4, 2), "gate_pass": not reasons,
            "reasons": reasons, "first": str(tr.entry_date.iloc[0].date()), "last": str(tr.entry_date.iloc[-1].date())}


def verdict(M: dict, r: dict, ladder_note: str, tried: int) -> str:
    name = M.get("edge", M["id"])
    head = (f"{'PASS' if r['gate_pass'] else 'FAIL'} {M['id']}: {M['hypothesis']} n {r['n']}, mean {r['mean_bp']:+.1f} bp after {M['cost_bp_per_side']} bp per side"
            f"{' and beta adjustment' if M['beta_adjust'] else ''}, t {r['t_clustered']} (clustered by {M['cluster']}), halves {r['half1_bp']:+.1f} and {r['half2_bp']:+.1f} bp, "
            f"haircut score {r['p_haircut']} (a heuristic from the t statistic, not a probability), beats {100 * (1 - r['placebo_p']):.0f}% of placebo runs.") if r["n"] >= 2 else f"FAIL {M['id']}: only {r['n']} trades."
    tail = f" Gate passed, {name}: {ladder_note}." if r["gate_pass"] else f" Failed: {'; '.join(r['reasons'])}."
    warn = f" Ideas tried so far: {tried}" + (" (more than 10, treat the haircut score as optimistic)." if tried > 10 else ".")
    return head + tail + warn + multitest.sentence(r)


def _ledger_add(cid, edge, r):
    p = ledger_path(); new = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(LEDGER_COLS)
        w.writerow([datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"), cid, edge, r.get("n"), r.get("mean_bp"), r.get("t_clustered"), r.get("p_haircut"), r.get("placebo_p"),
                    r.get("half1_bp"), r.get("half2_bp"), r.get("gate_pass"), "; ".join(r.get("reasons", []))])


def ideas_tried() -> int:
    p = ledger_path()
    return len({row["id"] for row in csv.DictReader(open(p))}) if os.path.exists(p) else 0


def _dead_end(M, r):
    p, today = dead_ends_path(), datetime.now(UK).strftime("%Y-%m-%d"); tag = f"(harness) {M['id']}:"
    if os.path.exists(p) and any(tag in ln and ln.startswith(f"- {today}") for ln in open(p)): return
    line = (f"- {today} {tag} {M['hypothesis']} n {r['n']}, mean {r.get('mean_bp', float('nan')):+.1f} bp after costs, t {r.get('t_clustered')}, "
            f"haircut score {r.get('p_haircut')}, placebo p {r.get('placebo_p')}. Failed the harness gate: {'; '.join(r['reasons'])}.")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a") as f: f.write("\n" + line + "\n")


def run_card(cid: str) -> dict:
    m = load_card(cid); M = m.META
    try:
        syms = list(dict.fromkeys(list(M["instruments"]) + ["SPY"])); start = pd.Timestamp(M["start"]) - pd.Timedelta(days=400)
        data = {s: load_daily(s) for s in syms}; data = {s: d[d.index >= start] for s, d in data.items()}
        tr = m.trades(data)
        if not {"entry_date", "symbol", "side", "ret"} <= set(tr.columns): raise ValueError("trades() must return entry_date, symbol, side, ret")
        r = evaluate_card(M, tr, data)
    except Exception as e:
        r = {"n": 0, "gate_pass": False, "reasons": [f"card error {type(e).__name__}: {str(e)[:100]}"], "mean_bp": float("nan"), "error": True}
    edge = M.get("edge", M["id"]); note = ""
    if r["gate_pass"]: note = ladder.register_tested(edge, True, r["mean_net_bp"], r["sd_net_bp"], f"{M['id']}, n {r['n']}, haircut score {r['p_haircut']}, placebo p {r['placebo_p']}")
    elif not r.get("error"):                      # a card error says nothing about the edge, so it changes nothing
        _dead_end(M, r); ladder.register_tested(edge, False, 0, 0, "")
    _ledger_add(M["id"], edge, r)
    r.update(multitest.annotate(M["id"], edge))
    text = verdict(M, r, note, ideas_tried()); r.update(id=M["id"], edge=edge, run_uk=datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"), verdict=text, meta=M)
    json.dump(r, open(os.path.join(out_dir(), f"{M['id']}.json"), "w"), indent=1, default=str)
    print(text); return r


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ids = all_card_ids() if "--all" in argv else [a for a in argv if not a.startswith("--")]
    if not ids: raise SystemExit("usage: python3 -m algo.harness <card id> | --all   (cards live in algo/cards/)")
    res = [run_card(i) for i in ids]
    print(f"{sum(1 for r in res if r['gate_pass'])} of {len(res)} cards passed the gate.")
    return 1 if any(r.get("error") for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
