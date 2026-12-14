"""The edge scoreboard: which rules make money now, which are fading, which have disintegrated, which never worked.

Report only. Nothing here changes a live rule, a weight or a size, and nothing here can send an order.
Inputs (read only): algo/data/book_true_series.parquet (TRUE daily marks, unit notional, flat days are zero), algo/data/book_true.json (gate table, kept list),
algo/data/shadow/weights.json (sleeve fractions at the 0.29 scale), algo/data/edges_raw.parquet (extra raw series), algo/data/card_results/*.json,
the latest evidence receipt, the trade journals.  Output: desk/SCOREBOARD.md (<data dir>/SCOREBOARD.md under LIVING_DATA_DIR).

  python3 -m algo.scoreboard            write the report and print the summary
  python3 -m algo.scoreboard --json     print the verdict table as JSON

Verdicts (decided on the last 504 sessions, about 2 years, of each rule's own history):
  MAKING MONEY            last 2 years mean positive and Newey West t >= 1.65 (one sided 5 percent)
  FADING                  positive over the full history but the last 2 years are weak (t below 1.65) or a significant CUSUM decay with the last 2 years well under the full Sharpe
  DISINTEGRATED           was positive before (t of the history before the last 2 years at least 1), and the last 2 years mean is negative
  NEVER WORKED            full mean not positive, or no half of the history positive, or never convincingly positive (t below 1)
  TOO FEW TRADES TO TELL  fewer than 15 active days in the last 2 years (checked after the first NEVER WORKED test)
"""
from __future__ import annotations
import glob, json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

UK = ZoneInfo("Europe/London")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SESS = 252
WIN = 504                 # about 2 years of sessions
T_ONE_SIDED_5 = 1.65
CUSUM_CRIT = 1.36         # 5 percent critical value of the sup of a Brownian bridge
MIN_ACTIVE_2Y = 15
MIN_SPLIT = 100           # sessions needed on each side of a publication split

# Publication dates are approximate, used only for the before and after split (None: the idea is older than the data or has no clear paper).
PUB = {"TURN_OF_MONTH": (1988, "Lakonishok and Smidt 1988, Ariel 1987: predates the data, so the split is not possible"),
       "IBS_QQQ": (2010, "internal bar strength popularised about 2010"),
       "SPY_OVERNIGHT_DIP": (2008, "Connors and Alvarez 2008 short term reversal"), "IWM_OVERNIGHT_DIP": (2008, "Connors and Alvarez 2008 short term reversal"),
       "OVERNIGHT_QQQ": (2008, "Cooper, Cliff and Gulen 2008 return of the night"), "OVERNIGHT_SPY": (2008, "Cooper, Cliff and Gulen 2008 return of the night"),
       "bk_connors_rsi2": (2008, "Connors and Alvarez 2008"), "bk_connors_cumrsi": (2008, "Connors and Alvarez 2008"), "bk_connors_double7": (2008, "Connors and Alvarez 2008"),
       "bk_chan_pairs_ewa_ewc": (2006, "Gatev, Goetzmann and Rouwenhorst 2006 pairs trading"), "w41_overnight_tug_sector": (2019, "Lou, Polk and Skouras 2019 tug of war"),
       "NOISE_NQ": (2024, "Zarattini, Aziz and Barbon 2024 noise area intraday momentum"), "BTC_TREND": (2018, "Liu and Tsyvinski 2018 bitcoin momentum"),
       "SPY_NEG_GAMMA_5D": (2017, "dealer gamma research became public about 2017"), "GLD_DONCHIAN55": (None, "Donchian breakouts date from the 1950s and 1980s, older than the data"),
       "monday_rebound_qqq": (None, "weekend and Monday effects are older than the data"), "tlt_monthend_lastday": (None, "no single paper"),
       "ORB_LONG_1R_NQ": (None, "Crabel 1990 opening range breakout, older than the data"), "ES_QUIET_ORB_NQ": (None, "no single paper")}

RAW_EXTRA = {"ON_GLD": "overnight GLD", "ON_SLV": "overnight SLV"}   # raw edge series (edges_raw.parquet) in daily 1x notional returns, not true marks. NOISE_ES (R per day) and ODTE_QQQ ($ per structure) are not return series and are left out
CARD_FOR = {"EARNINGS_GAP_CONT": "g_earnings_gap_cont", "BTC_DROP10_BOUNCE": "g_btc_drop10_bounce", "VIX_JUMP_QQQ": "g_vix_jump_qqq", "FUT_TREND": "g_fut_trend", "SHORT_VOL_GATE": "g_short_vol_gate",
            "OPEX_WED": "g_opex_wed", "overnight_dip_spy": "overnight_dip_spy", "tom_spy": "tom_spy"}
VERDICTS = ("MAKING MONEY", "FADING", "DISINTEGRATED", "TOO FEW TRADES TO TELL", "NEVER WORKED")


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def out_dir() -> str:
    from algo import journal
    return data_dir() if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk")


def _read(*parts):
    p = os.path.join(data_dir(), *parts)
    return p if os.path.exists(p) else os.path.join(ROOT, "algo", "data", *parts)


# ------------------------------------------------------------------ statistics
def nw_t(x: np.ndarray, lags: int = 10) -> float:
    """Newey West t statistic of the mean of x (Bartlett weights)."""
    x = np.asarray(x, float); n = len(x)
    if n < 20: return float("nan")
    e = x - x.mean(); g0 = float(e @ e) / n; s = g0
    for k in range(1, min(lags, n - 1) + 1):
        s += 2 * (1 - k / (lags + 1)) * float(e[k:] @ e[:-k]) / n
    if s <= 0: return float("nan")
    return float(x.mean() / np.sqrt(s / n))


def sharpe(x) -> float:
    x = np.asarray(x, float)
    if len(x) < 20 or x.std(ddof=1) == 0: return float("nan")
    return float(x.mean() / x.std(ddof=1) * np.sqrt(SESS))


def _lg(x) -> np.ndarray:
    return np.log1p(np.clip(np.asarray(x, float), -0.9999, None))


def max_dd(x) -> float:
    c = np.cumsum(_lg(x)); return float(np.expm1((c - np.maximum.accumulate(np.concatenate([[0.0], c]))[1:]).min()))


def cagr(x) -> float:
    x = np.asarray(x, float); n = len(x)
    if n == 0: return float("nan")
    e = float(_lg(x).sum()) * SESS / n
    return float(np.expm1(e)) if e < 700 else float("inf")


def cusum(x) -> dict:
    """CUSUM of the demeaned series scaled by sd times root n. stat is the maximum absolute value, the break is significant above 1.36 (5 percent).
    Positive peak: the early part is above the overall mean, so the edge DECAYED. Negative trough: the early part is below the mean, so the edge IMPROVED."""
    x = np.asarray(x, float); n = len(x)
    if n < 60 or x.std(ddof=1) == 0: return {"stat": float("nan"), "at": None, "direction": "n/a", "sig": False}
    s = np.cumsum(x - x.mean()) / (x.std(ddof=1) * np.sqrt(n)); k = int(np.argmax(np.abs(s)))
    return {"stat": float(abs(s[k])), "at": k, "direction": "decay" if s[k] > 0 else "improving", "sig": bool(abs(s[k]) > CUSUM_CRIT)}


def welch_split(x: pd.Series, year: int | None) -> dict:
    """Mean of the days from the publication year start versus before it, Welch t of the difference (after minus before)."""
    if year is None: return {"ok": False, "why": "no clear publication date"}
    cut = pd.Timestamp(year=year, month=1, day=1); a, b = x[x.index < cut].values, x[x.index >= cut].values
    if len(a) < MIN_SPLIT or len(b) < MIN_SPLIT: return {"ok": False, "why": "publication predates or is too close to the data", "n_before": len(a), "n_after": len(b)}
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return {"ok": True, "year": year, "n_before": len(a), "n_after": len(b), "sharpe_before": sharpe(a), "sharpe_after": sharpe(b),
            "mean_bp_before": 1e4 * float(a.mean()), "mean_bp_after": 1e4 * float(b.mean()), "t": float((b.mean() - a.mean()) / se) if se > 0 else float("nan")}


def rule_stats(x: pd.Series, pub_year: int | None = None) -> dict:
    """Everything the scoreboard needs for one daily series of unit notional returns (flat days are zero)."""
    x = x.dropna().astype(float); nz = np.flatnonzero(x.values != 0)
    if len(nz): x = x.iloc[nz[0]:]                       # a rule's life starts at its first active day, earlier zeros are not history
    n = len(x); v = x.values; h = n // 2
    roll = x.rolling(WIN).apply(lambda w: sharpe(w), raw=True) if n >= WIN else pd.Series(dtype=float)
    last = x.iloc[-WIN:] if n >= WIN else x
    pre = x.iloc[:-WIN] if n > WIN else x.iloc[:0]
    st = {"first": str(x.index[0].date()), "last": str(x.index[-1].date()), "n": n, "active": int((v != 0).sum()), "cagr": cagr(v), "total": float(np.expm1(_lg(v).sum())) if _lg(v).sum() < 700 else float("inf"), "mean_ann": float(v.mean() * SESS), "sharpe": sharpe(v),
          "max_dd": max_dd(v), "worst_day": float(v.min()), "worst_day_at": str(x.idxmin().date()), "t_full": nw_t(v),
          "sharpe_h1": sharpe(v[:h]), "sharpe_h2": sharpe(v[h:]), "mean_bp_h1": 1e4 * float(v[:h].mean()), "mean_bp_h2": 1e4 * float(v[h:].mean()),
          "sharpe_pre2y": sharpe(pre.values) if len(pre) else float("nan"), "mean_bp_pre2y": 1e4 * float(pre.mean()) if len(pre) else float("nan"), "t_pre2y": nw_t(pre.values) if len(pre) else float("nan"),
          "sharpe_2y": sharpe(last.values), "mean_bp_2y": 1e4 * float(last.mean()), "t_2y": nw_t(last.values), "active_2y": int((last.values != 0).sum()), "ret_2y": float(np.expm1(_lg(last.values).sum())), "dd_2y": max_dd(last.values),
          "roll_latest": float(roll.dropna().iloc[-1]) if len(roll.dropna()) else float("nan"), "roll_min": float(roll.min()) if len(roll.dropna()) else float("nan"), "roll_max": float(roll.max()) if len(roll.dropna()) else float("nan"),
          "cusum": cusum(v), "pub": welch_split(x, pub_year)}
    c = st["cusum"]; st["cusum_date"] = str(x.index[c["at"]].date()) if c["at"] is not None else None
    return st


def verdict(st: dict) -> tuple[str, str]:
    """(verdict, one line reason). Pure function of rule_stats output, so it can be tested on synthetic series."""
    if st["mean_ann"] <= 0 or (st["mean_bp_h1"] <= 0 and st["mean_bp_h2"] <= 0):
        return "NEVER WORKED", "full period mean is not positive" if st["mean_ann"] <= 0 else "neither half of the history is positive"
    if st["active_2y"] < MIN_ACTIVE_2Y:
        return "TOO FEW TRADES TO TELL", f"only {st['active_2y']} active days in the last 2 years"
    t_pre = st.get("t_pre2y"); t_pre = st["t_full"] if t_pre is None or np.isnan(t_pre) else t_pre
    if st["mean_bp_2y"] < 0:
        if t_pre >= 1.0: return "DISINTEGRATED", f"positive before (t {t_pre:.1f}), last 2 years {st['mean_bp_2y']:+.1f} bp a day (t {st['t_2y']:.1f})"
        return "NEVER WORKED", "never convincingly positive before the last 2 years"
    c = st["cusum"]
    if st["t_2y"] >= T_ONE_SIDED_5:
        return "MAKING MONEY", f"last 2 years {st['mean_bp_2y']:+.1f} bp a day, t {st['t_2y']:.1f}, Sharpe {st['sharpe_2y']:.2f}" + (" (CUSUM says it decayed from an earlier peak)" if c["sig"] and c["direction"] == "decay" else "")
    if not (st["t_full"] >= 1.0):
        return "NEVER WORKED", f"full history t {st['t_full']:.1f} is not distinguishable from zero"
    if c["sig"] and c["direction"] == "decay" and st["sharpe_2y"] < 0.5 * st["sharpe"]:
        return "FADING", f"significant CUSUM decay around {st.get('cusum_date')}, last 2 years Sharpe {st['sharpe_2y']:.2f} against {st['sharpe']:.2f} overall"
    return "FADING", f"positive overall but the last 2 years are weak: {st['mean_bp_2y']:+.1f} bp a day, t {st['t_2y']:.1f} (needs 1.65), Sharpe {st['sharpe_2y']:.2f}"


# ------------------------------------------------------------------ data
def load_series() -> pd.DataFrame:
    df = pd.read_parquet(_read("book_true_series.parquet")); df.index = pd.to_datetime(df.index); return df.sort_index()


def load_raw_extra() -> pd.DataFrame:
    p = _read("edges_raw.parquet")
    if not os.path.exists(p): return pd.DataFrame()
    df = pd.read_parquet(p); df.index = pd.to_datetime(df.index); return df.sort_index()


def spy_hold(index) -> pd.Series | None:
    """Buy and hold SPY close to close, from the price cache, for the benchmark line."""
    p = _read("cache", "SPY.parquet")
    if not os.path.exists(p): return None
    c = pd.read_parquet(p)["Close"]; c.index = pd.to_datetime(c.index); r = c.pct_change().dropna()
    return r.reindex(index).dropna()


def book_json() -> dict:
    p = _read("book_true.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def shadow_weights() -> dict:
    p = _read("shadow", "weights.json")
    return {k: float(v["frac"]) for k, v in json.load(open(p))["edges"].items()} if os.path.exists(p) else {}


def card_results() -> dict:
    out = {}
    for f in glob.glob(os.path.join(_read("card_results") if os.path.isdir(_read("card_results")) else os.path.join(ROOT, "algo", "data", "card_results"), "*.json")):
        try: out[os.path.basename(f)[:-5]] = json.load(open(f))
        except Exception: pass
    return out


def latest_receipt():
    try:
        from algo import evidence
        return evidence.latest_receipt()
    except Exception: return None


def journal_recent(rule: str) -> dict | None:
    """Trade level result of the last 12 months from the journal (replay, reconstructed and forward rows), for rules with no true daily marks."""
    p = os.path.join(data_dir(), "journal", f"{rule}.csv"); p = p if os.path.exists(p) else os.path.join(ROOT, "algo", "data", "journal", f"{rule}.csv")
    if not os.path.exists(p): return None
    d = pd.read_csv(p); d = d[pd.to_numeric(d["result_bp"], errors="coerce").notna()].copy()
    if d.empty: return None
    d["date"] = pd.to_datetime(d["date"]); d["result_bp"] = d["result_bp"].astype(float); cut = d["date"].max() - pd.Timedelta(days=365); r = d[d["date"] >= cut]["result_bp"]
    if len(r) < 3: return {"n": int(len(r)), "mean_bp": float(r.mean()) if len(r) else None, "hit": None, "t": None, "first": str(d["date"].min().date())}
    return {"n": int(len(r)), "mean_bp": float(r.mean()), "hit": float((r > 0).mean()), "t": float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))) if r.std(ddof=1) > 0 else None, "first": str(d[d["date"] >= cut]["date"].min().date())}


# ------------------------------------------------------------------ the table
def build(now: datetime | None = None) -> dict:
    now = now or datetime.now(UK)
    df = load_series(); bj = book_json(); gate = bj.get("gate", {}); kept = list((bj.get("shadow_universe") or {}).get("kept") or []); rows = {}
    for col in df.columns:
        x = df[col].dropna()
        if len(x) < MIN_SPLIT: continue
        yr = PUB.get(col, (None, ""))[0]; st = rule_stats(x, yr); v, why = verdict(st)
        g = gate.get(col, {}); st.update(verdict=v, why=why, kind="true daily marks", in_book=col in kept, alpha_t=g.get("alpha_t"), gate_pass=g.get("pass"), gate_reasons=g.get("reasons") or [], pub_note=PUB.get(col, (None, ""))[1])
        rows[col] = st
    raw = load_raw_extra()
    for col in RAW_EXTRA:
        if col in raw.columns and col not in rows:
            st = rule_stats(raw[col], None); v, why = verdict(st); st.update(verdict=v, why=why, kind="raw edge series, not true marks", in_book=False, alpha_t=None, gate_pass=None, gate_reasons=[], pub_note="")
            rows[col] = st
    bench = None; spy = spy_hold(df.index)
    if spy is not None and len(spy): bench = rule_stats(spy, None)
    w = shadow_weights(); mm = [k for k, r in rows.items() if r["verdict"] == "MAKING MONEY" and r["in_book"] and k in w]
    book = {"all_kept": simulate(df, {k: w[k] for k in kept if k in w}), "making_money": simulate(df, {k: w[k] for k in mm}), "weights": {k: w[k] for k in mm}, "kept_weights": {k: w[k] for k in kept if k in w}, "spy": bench}
    cards = card_results(); rec = latest_receipt(); fwd = {}
    if rec:
        for k, r in rec["rules"].items():
            ty = r.get("types", {}); intent = ty.get("intent", {}); fwd[k] = {"stage": r.get("stage"), "status": r.get("status"), "forward_settled": r.get("forward_settled", 0), "forward_mean_bp": r.get("forward_mean_bp"), "forward_t": r.get("forward_t"),
                                                                                 "intents_waiting": r.get("intents_waiting", 0), "intent_settled": intent.get("settled", 0), "intent_mean_bp": intent.get("mean_bp"), "intent_cum_bp": intent.get("cum_bp"), "intent_first": intent.get("first"), "intent_last": intent.get("last")}
    nodaily = sorted(set(fwd) - set(rows) - set(PUB))
    other = {}
    for k in nodaily:
        c = cards.get(CARD_FOR.get(k, k)); j = journal_recent(k)
        other[k] = {"card": ({a: c.get(a) for a in ("n", "mean_net_bp", "t_clustered", "half1_bp", "half2_bp", "gate_pass", "first", "last")} if c else None), "journal_12m": j, "stage": fwd[k]["stage"], "status": fwd[k]["status"], "hist": (rec["rules"][k].get("historical") or {})}
    dead_cards = {k: {a: c.get(a) for a in ("n", "mean_net_bp", "t_clustered", "half1_bp", "half2_bp", "gate_pass", "first", "last")} for k, c in cards.items() if not c.get("gate_pass") and k not in rows}
    return {"generated_uk": now.strftime("%Y-%m-%d %H:%M"), "asof": str(df.index[-1].date()), "rows": rows, "book": book, "bench": bench, "forward": fwd, "other": other, "dead_cards": dead_cards, "kept": kept, "n_sessions": len(df)}


def simulate(df: pd.DataFrame, weights: dict) -> dict | None:
    """Daily book return = sum of sleeve fraction x that rule's true unit mark (the shadow book weights at the 0.29 scale). No drawdown governor, no rebalancing, a pure re-weighting of the marks."""
    ks = [k for k in weights if k in df.columns]
    if not ks: return None
    r = sum(weights[k] * df[k].fillna(0.0) for k in ks); start = df[ks].dropna(how="all").index[0]; nzr = np.flatnonzero(r.values != 0); start = r.index[nzr[0]] if len(nzr) else start; r = r[r.index >= start]
    last = r.iloc[-WIN:]
    return {"keys": ks, "gross": float(sum(weights[k] for k in ks)), "first": str(r.index[0].date()), "n": len(r), "cagr": cagr(r.values), "total": float(np.expm1(_lg(r.values).sum())), "sharpe": sharpe(r.values), "max_dd": max_dd(r.values), "worst_day": float(r.min()), "worst_day_at": str(r.idxmin().date()),
            "sharpe_2y": sharpe(last.values), "cagr_2y": cagr(last.values), "ret_2y": float(np.expm1(_lg(last.values).sum())), "dd_2y": max_dd(last.values), "worst_day_2y": float(last.min()), "series": r}


# ------------------------------------------------------------------ the report
def _p(x, d=1): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.{d}f}%"
def _f(x, d=2): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{d}f}"
def _x(x): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else ("huge" if x == float("inf") else (f"x{1 + x:.1f}" if x > 9 else f"{100 * x:.0f}%"))
def _bp(x): return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.1f}"


def summary_lines(o: dict) -> list:
    rows = o["rows"]
    inbook = {v: [k for k, r in rows.items() if r["verdict"] == v and r["in_book"]] for v in VERDICTS}; demoted = [k for k, r in rows.items() if not r["in_book"] and r["kind"] == "true daily marks"]
    L = [f"As of {o['asof']}, judged on the last 2 years of true daily marks of each rule (unit notional, costs included as the book marks them).", ""]
    mm = inbook["MAKING MONEY"]
    L.append("* Making money now (last 2 years positive and statistically significant): " + (", ".join(f"{k} (Sharpe {_f(rows[k]['sharpe_2y'])}, {_bp(rows[k]['mean_bp_2y'])} bp a day" + (f"; alpha t against SPY only {_f(rows[k]['alpha_t'], 1)}, so mostly market exposure" if rows[k].get("alpha_t") is not None and rows[k]["alpha_t"] < T_ONE_SIDED_5 else "") + ")" for k in mm) or "none") + ".")
    L.append("* Fading (positive overall, last 2 years weak): " + (", ".join(f"{k} ({_bp(rows[k]['mean_bp_2y'])} bp a day, t {_f(rows[k]['t_2y'], 1)})" for k in inbook["FADING"]) or "none") + ".")
    L.append("* Disintegrated (was positive, now negative): " + (", ".join(f"{k} ({_bp(rows[k]['mean_bp_2y'])} bp a day)" for k in inbook["DISINTEGRATED"]) or "none among the rules still in the book") + ".")
    L.append("* Too few trades to tell: " + (", ".join(inbook["TOO FEW TRADES TO TELL"]) or "none") + ".")
    dd = [k for k in demoted if rows[k]["verdict"] in ("DISINTEGRATED", "NEVER WORKED")]
    L.append("* Already demoted out of the book, for contrast: " + (", ".join(f"{k} ({rows[k]['verdict']})" for k in demoted) or "none") + ".")
    b = o["book"]; m = b["making_money"]; a = b["all_kept"]
    if m:
        L += ["", f"The book if only the MAKING MONEY rules are kept ({', '.join(m['keys'])}), true marks, shadow weights at the 0.29 scale, history from {m['first']}:",
              f"* Full period: growth {_p(m['cagr'])} a year, Sharpe {_f(m['sharpe'])}, max drawdown {_p(m['max_dd'])}, worst day {_p(m['worst_day'])} ({m['worst_day_at']}). Last 2 years: {_p(m['ret_2y'])} total, drawdown {_p(m['dd_2y'])}, worst day {_p(m['worst_day_2y'])}."]
    if a:
        L.append(f"* For comparison the full kept book ({len(a['keys'])} rules): growth {_p(a['cagr'])} a year, Sharpe {_f(a['sharpe'])}, max drawdown {_p(a['max_dd'])}, worst day {_p(a['worst_day'])}; last 2 years {_p(a['ret_2y'])} total, drawdown {_p(a['dd_2y'])}.")
    if b.get("spy"): s = b["spy"]; L.append(f"* Buy and hold SPY over the same sessions: growth {_p(s['cagr'])} a year, Sharpe {_f(s['sharpe'])}, max drawdown {_p(s['max_dd'])}, worst day {_p(s['worst_day'])}; last 2 years {_p(s['ret_2y'])}.")
    L += ["", "How to read this: 2 years of daily marks is a short window, so a rule with few trades can look weak or strong by luck. The verdict is a flag for review, never an instruction to resize. Nothing in the live rules or sizes was changed by this report."]
    return L


def render(o: dict, timing_note: str = "") -> str:
    rows = o["rows"]; order = {v: i for i, v in enumerate(VERDICTS)}
    L = ["# Edge scoreboard", "", f"Generated {o['generated_uk']} UK by python3 -m algo.scoreboard (rebuilt by the weekly blackbox phase). Report only. No rule, weight or size is changed here.", "", "## Plain English summary", ""] + summary_lines(o)
    L += ["", "Entry and exit timing for the MAKING MONEY rules (frozen alternatives, 70 percent to choose, 30 percent to confirm, report only): desk/TIMING_REVIEW.md." + (" " + timing_note if timing_note else "")]
    tbl_head = ["| Rule | Verdict | Return a year | Total | Sharpe | Max DD | Worst day | Rolling 2y Sharpe now (min) | Last 2y bp/day, t | Why |", "|---|---|---|---|---|---|---|---|---|---|"]
    def line(k, r):
        why = r["why"] + ("" if r["kind"] == "true daily marks" else f" [{r['kind']}]") + ("" if r["in_book"] or not r.get("gate_reasons") else " [out of the book because: " + "; ".join(r["gate_reasons"])[:230] + "]")
        return f"| {k}{'' if r['in_book'] else ' (not in book)'} | {r['verdict']} | {_p(r['cagr'])} | {_x(r['total'])} | {_f(r['sharpe'])} | {_p(r['max_dd'])} | {_p(r['worst_day'])} | {_f(r['roll_latest'])} ({_f(r['roll_min'])}) | {_bp(r['mean_bp_2y'])}, {_f(r['t_2y'], 1)} | {why} |"
    L += ["", "## Scoreboard: rules in the book (true daily marks, unit notional, flat days are zero)", ""] + tbl_head
    for k, r in sorted(rows.items(), key=lambda kv: (order[kv[1]["verdict"]], -(kv[1]["sharpe_2y"] if not np.isnan(kv[1]["sharpe_2y"]) else -9))):
        if r["in_book"]: L.append(line(k, r))
    L += ["", "## Dead and demoted rules, and other series, for contrast", ""] + tbl_head
    for k, r in sorted(rows.items(), key=lambda kv: (order[kv[1]["verdict"]], kv[0])):
        if not r["in_book"]: L.append(line(k, r))
    b = o["bench"]
    if b: L.append(f"| SPY buy and hold (benchmark) | n/a | {_p(b['cagr'])} | {_x(b['total'])} | {_f(b['sharpe'])} | {_p(b['max_dd'])} | {_p(b['worst_day'])} | {_f(b['roll_latest'])} ({_f(b['roll_min'])}) | {_bp(b['mean_bp_2y'])}, {_f(b['t_2y'], 1)} | benchmark |")
    L += ["", "## First half, second half, last 2 years, and break tests", "",
          "Halves split each rule's own history at the middle session. CUSUM: maximum of the scaled cumulative sum of demeaned returns, significant above 1.36; decay means the early part was above average. Publication split: Sharpe before and after the publication year (dates approximate), Welch t of the change in mean.", "",
          "| Rule | First | Sharpe 1st half | Sharpe 2nd half | Sharpe before last 2y | Sharpe last 2y | CUSUM (location, kind) | Publication split | Gate alpha t vs SPY |", "|---|---|---|---|---|---|---|---|---|"]
    for k, r in sorted(rows.items(), key=lambda kv: (order[kv[1]["verdict"]], kv[0])):
        c = r["cusum"]; pb = r["pub"]
        ps = (f"{pb['year']}: {_f(pb['sharpe_before'])} to {_f(pb['sharpe_after'])}, t {_f(pb['t'], 1)}" if pb.get("ok") else f"not tested ({pb.get('why')})")
        L.append(f"| {k} | {r['first']} | {_f(r['sharpe_h1'])} | {_f(r['sharpe_h2'])} | {_f(r['sharpe_pre2y'])} | {_f(r['sharpe_2y'])} | {_f(c['stat'])} {'SIG ' if c['sig'] else ''}({r.get('cusum_date')}, {c['direction']}) | {ps} | {_f(r['alpha_t'], 1)} |")
    notes = [f"* {k}: {r['pub_note']}" for k, r in rows.items() if r.get("pub_note")]
    if notes: L += ["", "Publication notes (approximate):"] + notes
    L += ["", "## Book simulations (true marks, shadow weights at the 0.29 scale, no drawdown governor)", "", "| Book | Rules | From | Growth a year | Sharpe | Max DD | Worst day | Last 2y total | Last 2y DD | Last 2y worst day |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab, m in (("Only MAKING MONEY rules", o["book"]["making_money"]), ("All kept rules", o["book"]["all_kept"])):
        if m: L.append(f"| {lab} | {', '.join(m['keys'])} | {m['first']} | {_p(m['cagr'])} | {_f(m['sharpe'])} | {_p(m['max_dd'])} | {_p(m['worst_day'])} ({m['worst_day_at']}) | {_p(m['ret_2y'])} | {_p(m['dd_2y'])} | {_p(m['worst_day_2y'])} |")
    if b: L.append(f"| SPY buy and hold | SPY | same sessions | {_p(b['cagr'])} | {_f(b['sharpe'])} | {_p(b['max_dd'])} | {_p(b['worst_day'])} | {_p(b['ret_2y'])} | {_p(b['dd_2y'])} | n/a |")
    L += ["", "Sleeve fractions used (shadow book weights.json): " + ", ".join(f"{k} {v:.3f}" for k, v in o["book"]["kept_weights"].items())]
    L += ["", "## Registry rules with no true daily marks (card result and last 12 months of journal rows)", "",
          "These cannot get a rolling 2 year Sharpe or a break test because no daily mark series exists for them. Trade level numbers only; the journal rows are replay, reconstructed and forward mixed (see desk/EVIDENCE.md).", "",
          "| Rule | Stage, status | Card n | Card net bp | Card t | Card half 1 bp | Card half 2 bp | Journal last 12m: n, mean bp, hit | Read |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(o["other"].items()):
        c = v["card"] or {}; j = v["journal_12m"] or {}
        read = "no card result" if not c else ("NEVER WORKED on the card (net not positive)" if (c.get("mean_net_bp") or 0) <= 0 else ("both halves positive" if (c.get("half1_bp") or 0) > 0 and (c.get("half2_bp") or 0) > 0 else "a half is negative, treat as unproven"))
        hist = v.get("hist") or {}
        if not c and hist.get("mean_bp") is not None: read = f"registry replay {hist.get('mean_bp')} bp, no card"
        L.append(f"| {k} | {v['stage']} {v['status']} | {c.get('n', 'n/a')} | {_f(c.get('mean_net_bp'), 1)} | {_f(c.get('t_clustered'), 1)} | {_f(c.get('half1_bp'), 1)} | {_f(c.get('half2_bp'), 1)} | " + (f"{j.get('n')}, {_f(j.get('mean_bp'), 1)}, {_p(j.get('hit'), 0)}" if j else "n/a") + f" | {read} |")
    L += ["", "## Dead ends from the card harness, for contrast (failed the card gate)", "", "| Card | n | Net bp | t | Half 1 bp | Half 2 bp |", "|---|---|---|---|---|---|"]
    for k, c in sorted(o["dead_cards"].items()): L.append(f"| {k} | {c.get('n')} | {_f(c.get('mean_net_bp'), 1)} | {_f(c.get('t_clustered'), 1)} | {_f(c.get('half1_bp'), 1)} | {_f(c.get('half2_bp'), 1)} |")
    L += ["", "Note: the card results use close fills of the card definitions, the true marks use the causal replay (decide at the close, fill at the next open where the rule says so), so a card can look better than the true marks. The true marks decide the verdicts above.", "",
          "## Forward intent results (kept separate, never mixed with replay)", "", "| Rule | Stage, status | Forward settled | Forward mean bp | Forward t | Intent rows settled | Intent mean bp | Intents waiting |", "|---|---|---|---|---|---|---|---|"]
    n_any = 0
    for k, f in sorted(o["forward"].items()):
        if f["forward_settled"] or f["intent_settled"] or f["intents_waiting"]:
            n_any += 1; L.append(f"| {k} | {f['stage']} {f['status']} | {f['forward_settled']} | {_f(f['forward_mean_bp'], 1)} | {_f(f['forward_t'], 1)} | {f['intent_settled']} | {_f(f['intent_mean_bp'], 1)} | {f['intents_waiting']} |")
    if not n_any: L.append("| none yet | | | | | | | |")
    L += ["", "Forward results are still tiny (a handful of settled rows at most): they prove the plumbing, not the edge. No verdict above uses them."]
    return "\n".join(L) + "\n"


def write(now: datetime | None = None, timing_note: str = "") -> str:
    o = build(now); d = out_dir(); os.makedirs(d, exist_ok=True); p = os.path.join(d, "SCOREBOARD.md")
    open(p, "w").write(render(o, timing_note)); return p


def headline(o: dict | None = None) -> str:
    o = o or build(); rows = o["rows"]; g = lambda v: sorted(k for k, r in rows.items() if r["verdict"] == v and r["in_book"])
    m = o["book"]["making_money"]
    s = f"making money {len(g('MAKING MONEY'))} ({', '.join(g('MAKING MONEY')) or 'none'}), fading {len(g('FADING'))}, disintegrated {len(g('DISINTEGRATED'))}, too few trades {len(g('TOO FEW TRADES TO TELL'))}, never worked {len(g('NEVER WORKED'))}"
    if m: s += f"; book of money makers only: growth {_p(m['cagr'])} a year, max drawdown {_p(m['max_dd'])}, worst day {_p(m['worst_day'])}"
    return s


def main(argv=None) -> int:
    a = argv if argv is not None else sys.argv[1:]; o = build()
    if "--json" in a:
        print(json.dumps({k: {x: y for x, y in r.items() if x in ("verdict", "why", "sharpe", "sharpe_2y", "mean_bp_2y", "t_2y", "cagr", "max_dd", "worst_day", "roll_latest")} for k, r in o["rows"].items()}, indent=1, default=str)); return 0
    p = write(); print(f"wrote {p}"); print(headline(o)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
