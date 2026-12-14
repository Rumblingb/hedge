"""True daily marked series for every source on the ladder, and the whole book risk study on them. Research and shadow only: no orders, no keys.

Why this exists. The old book cache (algo/book_risk.py version 1) spread each card's FINAL trade return over its earlier holding days, so daily marks used results that were
not known yet (autocorrelation 0.75 to 0.87). Codex found it and the walk forward dial claim was withdrawn. Here every source is replayed causally from prices:
  * rule sources (15): algo/shadow_rules.py decisions up to the close (or the 00:00 UTC open for BTC), fills at the next tradable price with card costs and slippage,
    a constant notional of 1.0, and a mark to market of the open position at every close (algo/shadow_book.py unit_run). Entry date, exit date and the path between are real.
  * prop sources (3): NOISE_NQ (the lab's NOISE_BAND_NQ), ORB_LONG_1R_NQ and ES_QUIET_ORB_NQ from the intraday lab trades, in return on a 1x notional net of costs. They are flat by the close, so a
    trade's whole result belongs to its own session (no smearing). Days outside the futures data are missing, not zero.
Pre history days are missing, not flat. Aliases are the same source (tom_spy is TURN_OF_MONTH, overnight_dip_spy is SPY_OVERNIGHT_DIP).

  python3 -m algo.book_true            build (cached per last session and code), study, gate, write algo/data/book_true.json and desk/book_risk/book_true_YYYYMMDD.md
  python3 -m algo.book_true gate       print the gate table only

The gate (a causal replay must pass it to stay in the shadow book): net result positive in BOTH halves of the source's active history, and for a family of related
rules (the three Connors rules) the SPY adjusted alpha must pass a family corrected 5 percent test (Newey West, 20 lags). Codex's independent replays of the Connors
family (next open, 5bp) and of EWA/EWC (all cost cases failed) are recorded as the evidence for those demotions.
"""
from __future__ import annotations
import json, math, os, sys, hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UK = ZoneInfo("Europe/London")
PROP_SOURCES = ["NOISE_NQ", "ORB_LONG_1R_NQ", "ES_QUIET_ORB_NQ"]
PROP_LAB = {"NOISE_NQ": "NOISE_BAND_NQ"}
FAMILIES = {"connors": ["bk_connors_rsi2", "bk_connors_cumrsi", "bk_connors_double7"]}
CODEX_DEMOTE = {
    "bk_connors_rsi2": "Codex causal next open replay at 5bp: CAGR 3.04%, max drawdown 14.5%, lost in 2022, family corrected p about 0.22 (desk/CODEX-REPAIRS-20261002.md)",
    "bk_connors_cumrsi": "Codex causal next open replay at 5bp: CAGR 3.91%, lost in 2022, family corrected p about 0.0565 (desk/CODEX-REPAIRS-20261002.md)",
    "bk_connors_double7": "Codex causal next open replay at 5bp: CAGR 4.90%, max drawdown 21.5%, lost in 2022, family corrected p about 0.389 (desk/CODEX-REPAIRS-20261002.md)",
    "bk_chan_pairs_ewa_ewc": "Codex corrected EWA/EWC replay: CAGR 0.51% full sample and -0.57% in the later half, all four cost and borrow cases failed the positive in both halves gate (desk/CODEX-REPAIRS-20261002.md)",
}
MAX_GROSS = 1.5             # gross exposure limit of the genie plans and the shadow book, times equity (guard.py still allows 2x)
SCALE_CEILING = 0.29        # sizing.BOOK_SCALE_OF_HALF_KELLY, Codex's research ceiling. The corrected study can only lower it.


def data_dir() -> str: return journal.data_dir()


def out_dir() -> str:
    d = os.path.join(data_dir(), "book_risk") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "book_risk")
    os.makedirs(d, exist_ok=True); return d


def rule_keys() -> list:
    """Shadow rule keys of every non prop ladder edge at PAPER or TESTED, aliases counted once, demoted rules INCLUDED (the study covers them, the book does not)."""
    from algo import ladder, shadow_rules as R
    seen, out = set(), []
    for n, e in ladder.load()["edges"].items():
        if ladder.stage_of(n) not in ("PAPER", "TESTED") or n in R.PROP or n.endswith("_NQ") or n.endswith("_ES") or n.startswith("NOISE"): continue
        k = R.ALIAS.get(n, n)
        if k in R.RULES and k not in seen: seen.add(k); out.append(k)
    return sorted(out)


def _code_hash() -> str:
    h = hashlib.sha256()
    for f in ("algo/shadow_rules.py", "algo/shadow_book.py", "algo/book_true.py"): h.update(open(os.path.join(ROOT, f), "rb").read())
    return h.hexdigest()[:16]


def prop_series(sess: pd.DatetimeIndex, cache: dict) -> dict:
    """Daily returns (fraction of 1x notional) per prop source over the SPY session calendar inside the futures data span; outside the span the days are missing."""
    from algo import book_risk
    out = {}
    for e in PROP_SOURCES:
        s = book_risk.lab_daily(PROP_LAB.get(e, e), cache)          # the lab series is in return on a 1x notional net of costs; the desk's NOISE_NQ daily file is in a leveraged unit (corr 0.85 with it)
        if s is None or not len(s): continue
        s = s.copy(); s.index = pd.to_datetime(s.index).normalize(); s = s.groupby(level=0).sum(); lo, hi = s.index.min(), s.index.max()
        cal = sess[(sess >= lo) & (sess <= hi)]; x = s.reindex(cal).fillna(0.0)
        if not np.isfinite(x.to_numpy(float)).all(): raise ValueError(f"nonfinite returns for {e}")
        out[e] = x
    return out


def build(feeds=None, log=print, refresh=False, now=None):
    """-> (DataFrame of daily returns per source, meta, trades). Cached on the last session and the code hash."""
    from algo import shadow_book as SB
    p, mp, tp = (os.path.join(data_dir(), n) for n in ("book_true_series.parquet", "book_true_series.json", "book_true_trades.json"))
    keys = rule_keys(); feeds = feeds or SB.Feeds(); P = SB.load_panel(feeds, keys, log)
    from algo import journal                                        # only FINISHED sessions count: a morning run must not replay today's unfinished daily bar
    done = pd.Timestamp(journal.last_complete("SPY", now)); sess = [t for t in P.sessions("SPY") if t <= done]; asof = str(sess[-1].date())
    meta_old = json.load(open(mp)) if os.path.exists(mp) else {}
    if not refresh and meta_old.get("asof") == asof and meta_old.get("code") == _code_hash() and meta_old.get("keys") == keys and os.path.exists(p) and os.path.exists(tp):
        return pd.read_parquet(p), meta_old, json.load(open(tp))
    log(f"  replaying {len(keys)} rule sources causally through {asof}")
    U, trades = SB.unit_run(P, keys, SB.gamma_fn_from_table(), upto=asof)
    df = U.copy(); df.index = pd.to_datetime(df.index); src = {k: "shadow_rules causal replay, constant notional 1.0, daily marks" for k in keys}
    for e, x in prop_series(pd.DatetimeIndex(sess), {}).items():
        df[e] = x.reindex(df.index) if len(x) else np.nan; src[e] = "intraday lab trades, flat by the close, own session only"
    df = df.sort_index(); ntr = {k: sum(1 for t in trades if t["rule"] == k) for k in keys}
    ts = [{k: (str(v) if k in ("entry_date", "exit_date") else v) for k, v in t.items() if k in ("rule", "entry_date", "exit_date", "symbol", "side")} for t in trades]
    meta = {"asof": asof, "code": _code_hash(), "keys": keys, "sources": src, "n_trades": ntr, "built_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M"), "method": "true_daily_marks_v1",
            "first": {c: str(df[c].first_valid_index().date()) for c in df.columns if df[c].first_valid_index() is not None}}
    df.to_parquet(p); json.dump(meta, open(mp, "w"), indent=1); json.dump(ts, open(tp, "w"))
    return df, meta, ts


# ------------------------------------------------------------------ statistics
def nw_alpha(y: np.ndarray, x: np.ndarray, lags: int = 20) -> tuple[float, float]:
    """OLS of y on [1, x] with Newey West (Bartlett) errors. Returns (alpha per day, t of alpha)."""
    n = len(y)
    if n < 100: return float("nan"), float("nan")
    X = np.column_stack([np.ones(n), x]); XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b; Xe = X * e[:, None]; S = Xe.T @ Xe
    for k in range(1, min(lags, n - 1) + 1):
        G = Xe[k:].T @ Xe[:-k]; S += (1 - k / (lags + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi; return float(b[0]), float(b[0] / math.sqrt(V[0, 0]))


def _p_two(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2))) if t == t else float("nan")


def gate_table(df: pd.DataFrame, spy_ret: pd.Series) -> dict:
    """Per source: halves, alpha against SPY, family corrected p, and the pass or fail with plain reasons."""
    out = {}; fam_of = {k: f for f, ks in FAMILIES.items() for k in ks}
    for c in df.columns:
        x = df[c].dropna(); act = x[x != 0]
        if len(act) < 60: out[c] = {"pass": False, "reasons": ["fewer than 60 active days"], "n_active": int(len(act))}; continue
        mid = act.index[len(act) // 2]; h1, h2 = x[x.index < mid], x[x.index >= mid]; r = spy_ret.reindex(x.index).fillna(0.0).to_numpy(float)
        a, t = nw_alpha(x.to_numpy(float), r); a2, t2 = nw_alpha(h2.to_numpy(float), r[len(h1):]) if len(h2) > 100 else (float("nan"), float("nan"))
        rec = {"n_active": int(len(act)), "first": str(x.index[0].date()), "mean_bp_active": round(1e4 * float(act.mean()), 2), "sum_h1_pct": round(100 * float(h1.sum()), 1), "sum_h2_pct": round(100 * float(h2.sum()), 1),
               "alpha_bp_day": round(1e4 * a, 3), "alpha_t": round(t, 2), "alpha_t_second_half": round(t2, 2), "p_two_sided": round(_p_two(t), 4)}
        fam = fam_of.get(c); rec["family"] = fam
        if fam: rec["p_family_corrected"] = round(min(1.0, _p_two(t) * len(FAMILIES[fam])), 4)
        why = []
        if not (h1.sum() > 0 and h2.sum() > 0): why.append("net result is not positive in both halves of its history")
        if fam and not (rec["p_family_corrected"] < 0.05 and t > 0): why.append(f"family corrected alpha p {rec['p_family_corrected']} is not below 0.05")
        if c in CODEX_DEMOTE: why.append("Codex independent causal replay failed: " + CODEX_DEMOTE[c])
        rec["pass"] = not why; rec["reasons"] = why; out[c] = rec
    return out


def spy_returns() -> pd.Series:
    from algo import shadow_book as SB
    d = SB.Feeds().daily("SPY"); c = d["Close"]; c.index = pd.to_datetime(c.index).tz_localize(None) if pd.to_datetime(c.index).tz is not None else pd.to_datetime(c.index); return c.pct_change()


def study_set(x: pd.DataFrame, label: str) -> dict:
    """book_risk's own study functions on a complete common window of marked series."""
    from algo import book_risk as B, sizing
    x = x.dropna(); scaled = B.scale_to_sleeves(x); caps = B.worst_day_caps(scaled); kept, dropped = B.dedupe(scaled)
    w, mu, cov = B.half_kelly(scaled, kept, caps); res = B.study(scaled, kept, w, mu, cov); corr = scaled.corr(); pairs = []
    cols = list(scaled.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            if np.isfinite(corr.loc[a, b]): pairs.append((a, b, round(float(corr.loc[a, b]), 4)))
    pairs.sort(key=lambda t: -abs(t[2]))
    port = (scaled[kept] * w[kept]).sum(axis=1); at = {}
    for k in (SCALE_CEILING,):
        pk = port * k; eq = (1 + pk).cumprod()
        at = {"scale": k, "worst_day": round(float(pk.min()), 4), "max_dd": round(B.max_dd(pk), 4), "vol_ann": round(float(pk.std() * math.sqrt(252)), 4), "cagr_in_sample": round(float(np.exp(np.log1p(pk).mean() * 252) - 1), 4),
              "worst_week_compounded": round(float(pk.resample("W-FRI").apply(lambda r: float((1 + r).prod() - 1)).min()), 4)}
    pk = port * SCALE_CEILING; wk = pk.resample("W-FRI").apply(lambda r: float((1 + r).prod() - 1)); stress = {}
    for nme, (a0, b0) in B.STRESS.items():
        r = pk[a0:b0]
        stress[nme] = {"return_pct": round(100 * float((1 + r).prod() - 1), 2), "worst_day_pct": round(100 * float(r.min()), 2), "max_dd_pct": round(100 * B.max_dd(r), 2), "covered_edges": len(kept), "of": len(kept)} if len(r) else {"covered_edges": 0, "of": len(kept)}
    at["worst_days"] = [{"date": str(d.date()), "pnl_pct": round(100 * float(v), 2)} for d, v in pk.nsmallest(5).items()]; at["worst_weeks"] = [{"date": str(d.date()), "pnl_pct": round(100 * float(v), 2)} for d, v in wk.nsmallest(5).items()]; at["stress"] = stress
    sb = res["scaled_book"]; k_day = sb["historical worst day calibration at 6 percent"]["scale"]; k_dd = sb["historical drawdown calibration at 25 percent"]["scale"]
    ac = {c: round(float(scaled[c].autocorr(1)), 3) for c in cols}
    return {"label": label, "worst_day_unit": {c: round(float(x[c].min()), 5) for c in cols}, "sources": cols, "days": res["days"], "first": res["first"], "last": res["last"], "kept": kept, "duplicates": [list(t) for t in dropped], "weights_sleeves": res["weights"],
            "pairs_top": pairs[:10], "n_pairs": len(pairs), "n_negative_pairs": sum(1 for _, _, c in pairs if c < 0), "min_corr": min((c for _, _, c in pairs), default=None), "max_corr": max((c for _, _, c in pairs), default=None),
            "median_abs_corr": round(float(np.median([abs(c) for _, _, c in pairs])), 3) if pairs else None, "autocorr_lag1_max": max(ac.values()), "autocorr_lag1": ac,
            "at_half_kelly_x1": {k: res[k] for k in ("book_vol_ann", "book_sharpe", "cagr_in_sample", "max_dd", "worst_day")}, "worst_days": res["worst_days"][:5], "worst_weeks_compounded": res["worst_weeks"][:5],
            "stress": res["stress"], "scale_for_worst_day_6pct": k_day, "scale_for_drawdown_25pct": k_dd, "new_book_scale": round(min(k_day, k_dd), 3), "at_ceiling": at}


def run(feeds=None, log=print, refresh=False, apply_demotions=True) -> dict:
    from algo import shadow_book as SB
    df, meta, trades = build(feeds, log, refresh); gates = gate_table(df, spy_returns())
    demoted = []
    if apply_demotions:
        for k, g in gates.items():
            if not g["pass"] and k in SB.R.RULES and k not in PROP_SOURCES:
                if SB.demote(k, "corrected causal replay fails the gate: " + "; ".join(g["reasons"])[:300], f"algo/data/book_true.json gate table, series through {meta['asof']}"): demoted.append(k)
    dem = set(SB.load_demotions()); rules = [c for c in df.columns if c in meta["keys"] and c not in dem]
    full = study_set(df, "all 18 sources on their common history, before demotions"); shadow = study_set(df[rules], "rule sources left in the shadow book after demotions") if len(rules) >= 2 else dict(full, label="fewer than two rule sources are left in the shadow book, so the full study applies")
    recommended = round(min(SCALE_CEILING, full["new_book_scale"], shadow["new_book_scale"]), 3)
    out = {"generated_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M"), "asof": meta["asof"], "method": meta["method"], "n_sources": int(df.shape[1]), "sources": meta["sources"], "n_trades": meta["n_trades"],
           "gate": gates, "demoted_now": demoted, "demoted_all": sorted(SB.load_demotions()), "full": full, "shadow_universe": shadow, "scale": {"ceiling": SCALE_CEILING, "new_book_scale_full": full["new_book_scale"], "new_book_scale_shadow": shadow["new_book_scale"], "recommended": recommended,
           "note": "retrospective calibration on the marked history, not a loss bound; the recommended scale can only lower Codex's 0.29 research ceiling"}}
    with open(os.path.join(data_dir(), "book_true.json"), "w") as f: json.dump(out, f, indent=1, default=str)
    p = write_report(out); log(f"book_true: {df.shape[1]} sources, asof {meta['asof']}, new book scale {recommended}, demoted now {demoted or 'none'}; report {p}"); out["report"] = p; return out


def cap_status() -> dict:
    """What the genie and the shadow book apply: {'recommended': scale, 'mult': recommended / 0.29 capped at 1, 'asof', 'ok'}. Fails safe: a missing or unreadable file means mult 1.0 (the 0.29 ceiling still applies)."""
    try:
        with open(os.path.join(data_dir(), "book_true.json")) as f: o = json.load(f)
        rec = float(o["scale"]["recommended"])
        if not (0 < rec <= SCALE_CEILING) or not math.isfinite(rec): raise ValueError("bad scale")
        return {"ok": True, "recommended": rec, "mult": min(1.0, rec / SCALE_CEILING), "asof": o["asof"], "note": f"corrected book scale {rec:.3f} (ceiling {SCALE_CEILING}) from true daily marks through {o['asof']}"}
    except Exception as e:
        return {"ok": False, "recommended": SCALE_CEILING, "mult": 1.0, "asof": None, "note": f"corrected book scale unavailable ({type(e).__name__}); the {SCALE_CEILING} ceiling applies"}


def edge_cap(rule_key: str) -> float | None:
    """Largest fraction of equity for one edge so its own worst marked day costs at most 6 percent, from the true series (None when unknown)."""
    try:
        with open(os.path.join(data_dir(), "book_true.json")) as f: o = json.load(f)
        w = o["full"].get("worst_day_unit", {}).get(rule_key) or o["shadow_universe"].get("worst_day_unit", {}).get(rule_key)
        return 0.06 / abs(w) if w else None
    except Exception: return None


# ------------------------------------------------------------------ report
def write_report(o: dict) -> str:
    pc = lambda v: f"{100 * v:.2f}%"; F, S = o["full"], o["shadow_universe"]; sc = o["scale"]
    L = [f"# Book risk on true daily marks, as of {o['asof']} (generated {o['generated_uk']} UK)", "",
         "Research and shadow only. This replaces the numbers in the older book_risk reports, which spread each trade's final result over its earlier holding days (see the header note on those files). "
         "Every series below is a causal replay with real entry and exit dates and a mark to market at each close, net of costs. A smaller drawdown here does not justify more exposure.", "",
         f"{o['n_sources']} sources: {', '.join(o['sources'])}.", "", "## Correlations (daily returns, 10 percent vol sleeves)", "",
         f"* All sources, common history {F['first']} to {F['last']} ({F['days']} days): {F['n_pairs']} pairs, {F['n_negative_pairs']} below zero, lowest {F['min_corr']}, highest {F['max_corr']}, median absolute {F['median_abs_corr']}. Highest day to day autocorrelation of any source: {F['autocorr_lag1_max']} (the old cache had 0.75 to 0.87).",
         f"* Rule sources only, common history {S['first']} to {S['last']} ({S['days']} days): {S['n_pairs']} pairs, {S['n_negative_pairs']} below zero, lowest {S['min_corr']}, highest {S['max_corr']}.", "",
         "| source A | source B | correlation |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in F["pairs_top"][:8]]
    for lab, X in (("All sources", F), ("Rule sources left in the shadow book after demotions", S)):
        a, k = X["at_half_kelly_x1"], X["at_ceiling"]
        L += ["", f"## {lab}: {X['first']} to {X['last']}, {X['days']} days", "",
              f"* Half Kelly sleeves with the 6 percent per edge worst day cap, before any book scale: vol {pc(a['book_vol_ann'])}, Sharpe {a['book_sharpe']}, in sample growth {pc(a['cagr_in_sample'])} a year, max drawdown {pc(a['max_dd'])}, worst day {pc(a['worst_day'])}.",
              f"* At the 0.29 ceiling: vol {pc(k['vol_ann'])}, in sample growth {pc(k['cagr_in_sample'])} a year, max drawdown {pc(k['max_dd'])}, worst day {pc(k['worst_day'])}, worst compounded week {pc(k['worst_week_compounded'])}.",
              f"* Largest scale that keeps the worst day under 6 percent: {X['scale_for_worst_day_6pct']}. Largest scale that keeps the max drawdown under 25 percent: {X['scale_for_drawdown_25pct']}. New book scale (the smaller): {X['new_book_scale']}.",
              "* Counted once: " + ("; ".join(f"{b} is a copy of {a} ({c})" for b, a, c in X["duplicates"]) or "none") + ".", "",
              "| worst days at 0.29 | book % | | worst weeks at 0.29 (compounded) | book % |", "|---|---|---|---|---|"]
        for d, w in zip(k["worst_days"], k["worst_weeks"]): L.append(f"| {d['date']} | {d['pnl_pct']} | | {w['date']} | {w['pnl_pct']} |")
        L += ["", "Stress cases at the 0.29 ceiling:", "", "| stress case | book return % | worst day % | max drawdown % | edges with data |", "|---|---|---|---|---|"]
        for nme, v in k["stress"].items(): L.append(f"| {nme} | {v.get('return_pct', 'n/a')} | {v.get('worst_day_pct', 'n/a')} | {v.get('max_dd_pct', 'n/a')} | {v.get('covered_edges', 0)} |")
    L += ["", "## New book scale", "",
          f"Recommended: {sc['recommended']} (the smallest of the two studies and Codex's {sc['ceiling']} research ceiling). {sc['note']}. The genie and the shadow book apply it as a multiplier of {min(1.0, sc['recommended'] / sc['ceiling']):.3f} on top of the 0.29 sizing, with the drawdown governor.", "",
          "## Gate on the corrected series", "", "| source | active days | mean bp per active day | sum % half 1 | sum % half 2 | alpha t vs SPY | second half alpha t | result |", "|---|---|---|---|---|---|---|---|"]
    for k, g in o["gate"].items():
        L.append(f"| {k} | {g['n_active']} | {g.get('mean_bp_active', '')} | {g.get('sum_h1_pct', '')} | {g.get('sum_h2_pct', '')} | {g.get('alpha_t', '')} | {g.get('alpha_t_second_half', '')} | " + ("passes" if g["pass"] else "FAILS: " + "; ".join(g["reasons"])[:200]) + " |")
    L += ["", f"Demoted to WATCH at weight 0 in the shadow book: {', '.join(o['demoted_all']) or 'none'} (log: algo/data/shadow/demotions.csv). This does not change the ladder file or any human control.", "",
          "Limits: daily bars and a close or open fill model, no intraday path, adjusted prices from Yahoo, costs are card costs plus slippage. These are retrospective numbers on the same history the rules were found on."]
    p = os.path.join(out_dir(), f"book_true_{datetime.now(UK):%Y%m%d}.md")
    with open(p, "w") as f: f.write("\n".join(L) + "\n")
    return p


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if a and a[0] == "gate":
        df, meta, _ = build(); g = gate_table(df, spy_returns())
        for k, v in g.items(): print(f"{k:28s} {'pass' if v['pass'] else 'FAIL'}  h1 {v.get('sum_h1_pct')} h2 {v.get('sum_h2_pct')} t {v.get('alpha_t')}  {'; '.join(v['reasons'])[:140]}")
        return 0
    run(refresh="--refresh" in a); return 0


if __name__ == "__main__":
    sys.exit(main())
