"""Offline risk diagnostic for direct daily sources. Research only, no orders or keys.

Legacy caches that spread terminal trade outcomes over earlier days are rejected.
Card and intraday sources need an explicit causal daily marks, quantities, coverage
and exit-date replay contract before inclusion. Missing observations remain missing.
Half Kelly weights and retrospective scales are diagnostics, never loss guarantees
or return forecasts. Unsupported sources prevent whole-book risk readiness.
"""
from __future__ import annotations
import hashlib, json, math, os, shutil, sys, time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
SERIES_SCHEMA = 2
SERIES_METHOD = "direct_daily_returns_only"
SLEEVE_VOL, CAP_DAY, HALF_KELLY, DUP_CORR, HAIRCUT, FRESH_H = 0.10, 0.06, 0.5, 0.80, 0.5, 12
STRESS = {"2008 (Sep to Dec)": ("2008-09-01", "2008-12-31"), "2008 (full year)": ("2008-01-01", "2008-12-31"), "2020 March": ("2020-02-19", "2020-04-07"),
          "2022 (full year)": ("2022-01-01", "2022-12-31"), "Feb 2018 (Volmageddon)": ("2018-01-26", "2018-02-09")}


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def out_dir() -> str:
    from algo import journal
    d = os.path.join(journal.data_dir(), "book_risk") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "book_risk")
    os.makedirs(d, exist_ok=True); return d


def book_edges() -> list[str]:
    from algo import ladder
    return [n for n, e in ladder.load()["edges"].items() if ladder.stage_of(n) in ("PAPER", "TESTED")]


# ------------------------------------------------------------------ series
def card_for(edge: str):
    """The harness card behind an edge: id equals the edge, or META edge equals it. None when there is none."""
    from algo import harness
    for cid in harness.all_card_ids():
        try: m = harness.load_card(cid)
        except Exception: continue
        if m.META.get("edge", m.META["id"]) == edge or m.META["id"] == edge: return m
    return None


def card_daily(m) -> pd.Series:
    """Reject terminal trade summaries: they cannot establish a causal daily risk path.

    A supported replay must supply actual daily marks, quantities, entry/exit dates,
    costs and coverage. Final trade returns must never be spread over earlier dates.
    """
    raise ValueError("unsupported daily risk source: card has terminal trade outcomes, not causal daily marks and actual exits")


def lab_daily(edge: str, cache: dict) -> pd.Series | None:
    """Daily return series (fraction of notional) from the intraday lab for an edge id like ORB_LONG_1R_NQ or OVERNIGHT_SPY."""
    from algo import intraday_lab as L
    for st in L.lineup():
        for inst in st.instruments:
            if L.edge_id(st, inst) != edge: continue
            if inst in ("SPY", "QQQ"):
                tr, data = L.run_overnight_etf(inst); px = L.price_trades(tr, data)
                px["date"] = data.dates[np.minimum(px.d.to_numpy(int) + 1, data.D - 1)]       # credited on the day the open arrives
            else:
                if inst not in cache: cache[inst] = L.load_futures(inst)
                data = cache[inst]; px = L.price_trades(st.run(data), data)
            return px.groupby("date")["bp"].sum() / 1e4
    return None


def raw_daily(name: str) -> pd.Series | None:
    try: return pd.read_parquet(os.path.join(data_dir(), "edges_raw.parquet"), columns=[name])[name]
    except Exception: return None


def build_series(edges: list[str], refresh: bool = False, log=print) -> tuple[pd.DataFrame, dict]:
    """Offline direct daily series only. Missing observations remain missing.

    Version 1 caches used future terminal outcomes and are rejected and preserved.
    This reduced source set is a diagnostic, never a full book risk guarantee.
    """
    p = os.path.join(data_dir(), "book_series.parquet"); meta_p = p + ".json"
    raw_p = os.path.join(data_dir(), "edges_raw.parquet")
    digest = hashlib.sha256(Path(raw_p).read_bytes()).hexdigest() if os.path.exists(raw_p) else None
    if os.path.exists(p) and os.path.exists(meta_p):
        try:
            with open(meta_p) as f: meta = json.load(f)
        except (ValueError, OSError): meta = {}
        valid = (meta.get("schema_version") == SERIES_SCHEMA and meta.get("method") == SERIES_METHOD
                 and meta.get("source_sha256") == digest and sorted(meta.get("edges", [])) == sorted(edges))
        if valid and not refresh and time.time() - os.path.getmtime(p) < FRESH_H * 3600:
            return pd.read_parquet(p), meta["sources"]
        if meta.get("schema_version") != SERIES_SCHEMA or meta.get("method") != SERIES_METHOD:
            suffix = ".legacy-" + hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]
            for source in (p, meta_p):
                if not os.path.exists(source + suffix): shutil.copy2(source, source + suffix)
    cols, src = {}, {}
    for e in edges:
        s = raw_daily(e) if e in ("NOISE_NQ", "IBS_QQQ", "BTC_TREND") else None
        if s is None or not len(s):
            src[e] = "no supported offline daily series: actual daily marks, position quantities and exits required"
            log(f"  skip {e}: {src[e]}"); continue
        s = s.copy(); s.index = pd.to_datetime(s.index)
        if s.index.tz is not None: s.index = s.index.tz_localize(None)
        if s.index.has_duplicates or not s.index.is_monotonic_increasing:
            raise ValueError(f"invalid daily index for {e}")
        if not np.isfinite(s.dropna().to_numpy(dtype=float)).all(): raise ValueError(f"nonfinite daily returns for {e}")
        cols[e] = s; src[e] = "edges_raw.parquet: direct daily returns, research diagnostic"
    if not cols: raise ValueError("no supported offline daily series; full book risk unavailable")
    # Preserve the original observation calendar and missing observations. No holiday
    # or source gap is converted into a verified flat position.
    df = pd.DataFrame(cols).sort_index()
    df.to_parquet(p)
    with open(meta_p, "w") as f:
        json.dump({"schema_version": SERIES_SCHEMA, "method": SERIES_METHOD, "source_sha256": digest,
                   "edges": edges, "sources": src, "built_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M")}, f, indent=1)
    return df, src


# ------------------------------------------------------------------ the study
def scale_to_sleeves(raw: pd.DataFrame) -> pd.DataFrame:
    """10 percent annual vol sleeves (std over the edge's own life, zeros included)."""
    sd = raw.std() * math.sqrt(252); return raw * (SLEEVE_VOL / sd.replace(0, np.nan))


def worst_day_caps(scaled: pd.DataFrame) -> pd.Series:
    """Largest sleeve weight such that the edge's single worst day loses no more than CAP_DAY of equity."""
    w = -scaled.min(); return (CAP_DAY / w.where(w > 0)).fillna(np.inf)


def dedupe(scaled: pd.DataFrame) -> tuple[list[str], list[tuple]]:
    """Keep the higher Sharpe edge of every pair correlated above DUP_CORR. Returns (kept, [(dropped, kept, corr)])."""
    c = scaled.corr(min_periods=250); sh = scaled.mean() / scaled.std(); keep, dropped = list(scaled.columns), []
    for a in sorted(scaled.columns, key=lambda k: -(sh[k] if np.isfinite(sh[k]) else -9)):
        if a not in keep: continue
        for b in [x for x in keep if x != a]:
            if np.isfinite(c.loc[a, b]) and c.loc[a, b] > DUP_CORR: keep.remove(b); dropped.append((b, a, round(float(c.loc[a, b]), 2)))
    return keep, dropped


def half_kelly(scaled: pd.DataFrame, edges: list[str], caps: pd.Series):
    """Half Kelly sleeve weights with the 6 percent worst day cap, plus the (mu, cov) used."""
    from algo import sizing
    mu, cov = sizing.estimate(scaled, edges, haircut=HAIRCUT, cov_shrink=0.5)
    w = sizing.kelly_weights(mu, cov, fraction=HALF_KELLY, long_only=True, max_w=caps[edges].to_numpy())
    return w, mu, cov


def max_dd(r: pd.Series) -> float:
    r = pd.Series(r, dtype=float)
    if r.empty: raise ValueError("drawdown requires observed returns")
    if not np.isfinite(r).all(): raise ValueError("drawdown requires finite observed returns")
    if (r < -1).any(): raise ValueError("return below -100 percent requires explicit bankruptcy handling")
    eq = (1 + r).cumprod(); return float((1 - eq / eq.cummax().clip(lower=1.0)).max())


def worst(port: pd.Series, contrib: pd.DataFrame, k: int = 10) -> list[dict]:
    out = []
    for d, v in port.nsmallest(k).items():
        c = contrib.loc[d].sort_values().head(3); out.append({"date": str(pd.Timestamp(d).date()), "pnl_pct": round(100 * float(v), 2),
                                                               "causes": {e: round(100 * float(x), 2) for e, x in c.items() if x < 0}})
    return out


def study(scaled: pd.DataFrame, kept: list[str], w: pd.Series, mu: pd.Series, cov: pd.DataFrame) -> dict:
    from algo import sizing
    x = scaled[kept].dropna()
    if x.empty: raise ValueError("no complete common history; book risk unavailable")
    contrib = x * w[kept]; port = contrib.sum(axis=1)
    if (port <= -1).any(): raise ValueError("portfolio bankruptcy invalidates growth and scale calibration")
    wk_c = contrib.resample("W-FRI").sum()  # additive attribution only
    wk = port.resample("W-FRI").apply(lambda r: float((1 + r).prod() - 1))
    out = {"days": int(len(port)), "excluded_incomplete_days": int(len(scaled) - len(x)), "scope": "complete overlapping observations of supported daily sources only", "first": str(port.index[0].date()), "last": str(port.index[-1].date()), "weights": {e: round(float(w[e]), 3) for e in kept},
           "book_vol_ann": round(float(port.std() * math.sqrt(252)), 4), "book_sharpe": round(float(port.mean() / port.std() * math.sqrt(252)), 2),
           "cagr_in_sample": round(float(np.exp(np.log1p(port).mean() * 252) - 1), 4), "max_dd": round(max_dd(port), 4), "worst_day": round(float(port.min()), 4),
           "expected_growth_haircut": round(float(sizing.growth(mu, cov, w[kept].to_numpy())), 4),
           "worst_days": worst(port, contrib, 10), "worst_weeks": worst(wk, wk_c, 10),
           "all_worst_days_at_once": round(float(sum(w[e] * scaled[e].min() for e in kept)), 4)}
    st = {}
    for name, (a, b) in STRESS.items():
        r, c = port[a:b], contrib[a:b]
        if not len(r): st[name] = {"covered": 0}; continue
        have = [e for e in kept if scaled[e][a:b].notna().any()]; cum = c.sum().sort_values()
        st[name] = {"covered_edges": len(have), "of": len(kept), "return_pct": round(100 * float((1 + r).prod() - 1), 2), "worst_day_pct": round(100 * float(r.min()), 2),
                    "max_dd_pct": round(100 * max_dd(r), 2), "missing": [e for e in kept if e not in have], "worst_edges": {e: round(100 * float(v), 2) for e, v in cum.head(3).items() if v < 0},
                    "best_edges": {e: round(100 * float(v), 2) for e, v in cum.tail(2).items() if v > 0}}
    out["stress"] = st
    k_day = min(1.0, CAP_DAY / abs(float(port.min()))); lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if max_dd(port * mid) > 0.25: hi = mid
        else: lo = mid
    k_dd = lo
    out["scaled_book"] = {name: {"scale": round(k, 3), "vol_ann": round(float(port.std() * k * math.sqrt(252)), 4), "max_dd": round(max_dd(port * k), 4), "worst_day": round(float(port.min() * k), 4),
                                 "cagr_in_sample": round(float(np.exp(np.log1p(port * k).mean() * 252) - 1), 4), "expected_growth_haircut": round(float(sizing.growth(mu, cov, k * w[kept].to_numpy())), 4)}
                          for name, k in (("historical worst day calibration at 6 percent", k_day), ("historical drawdown calibration at 25 percent", k_dd))}
    return out


def run(refresh: bool = False, log=print) -> dict:
    t0 = time.time(); edges = book_edges(); log(f"[{time.time() - t0:.0f}s] {len(edges)} edges at PAPER or TESTED on the ladder")
    raw, src = build_series(edges, refresh, log); have = [e for e in raw.columns]
    scaled = scale_to_sleeves(raw); caps = worst_day_caps(scaled); kept, dropped = dedupe(scaled)
    w, mu, cov = half_kelly(scaled, kept, caps); res = study(scaled, kept, w, mu, cov)
    corr = scaled.corr(min_periods=250); pairs = []
    for i, a in enumerate(have):
        for b in have[i + 1:]:
            if np.isfinite(corr.loc[a, b]): pairs.append((a, b, float(corr.loc[a, b])))
    pairs.sort(key=lambda t: -abs(t[2]))
    sh = (scaled.mean() / scaled.std() * math.sqrt(252)).round(2)
    edge_tab = {e: {"source": src[e], "first": str(raw[e].first_valid_index().date()), "active_days": int((raw[e].fillna(0) != 0).sum()), "sharpe": float(sh[e]), "worst_day_sleeve_pct": round(100 * float(scaled[e].min()), 2),
                    "cap_sleeve": round(float(caps[e]), 2) if np.isfinite(caps[e]) else None, "worst_day_1x": round(float(raw[e].min()), 5),
                    "cap_notional": round(float(CAP_DAY / -raw[e].min()), 3) if raw[e].min() < 0 else None, "half_kelly_sleeve": round(float(w.get(e, 0.0)), 3) if e in kept else 0.0,
                    "duplicate_of": next((a for b, a, _ in dropped if b == e), None)} for e in have}
    out = {"generated_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M"), "edges_on_ladder": edges, "without_series": {e: src[e] for e in edges if e not in have},
           "kept": kept, "duplicates": dropped, "edge_table": edge_tab, "correlation_pairs": pairs, "negative_correlation_count": sum(c < 0 for _, _, c in pairs), "series_schema": SERIES_SCHEMA, "risk_readiness": "incomplete_research_diagnostic", "operational_sizing_ready": False, "study": res}
    with open(os.path.join(data_dir(), "book_risk.json"), "w") as f: json.dump(out, f, indent=1, default=str)
    scaled.to_parquet(os.path.join(data_dir(), "book_daily.parquet"))
    p = write_report(out, corr); log(f"[{time.time() - t0:.0f}s] report {p}"); return out


def write_report(o: dict, corr: pd.DataFrame, path: str | None = None) -> str:
    s = o["study"]; L = [f"# Book risk, {o['generated_uk']} UK", "",
         f"{len(o['edges_on_ladder'])} edges are at PAPER or TESTED on the ladder; {len(o['edge_table'])} have a daily series, {len(o['kept'])} are in the book after counting near duplicates once. "
         f"Series are scaled to 10 percent vol sleeves. Weights are half Kelly (means cut 50 percent, covariance shrunk half way), long only, with a retrospective per edge weight constraint calibrated to "
         f"{int(CAP_DAY * 100)} percent loss on its single observed worst backtest day. Future losses are unbounded by this calibration. Paper and research only.", ""]
    if o["without_series"]: L += ["Without a series (left out): " + "; ".join(f"{k} ({v})" for k, v in o["without_series"].items()) + ".", ""]
    if o["duplicates"]: L += ["Counted once (correlation above 0.8): " + "; ".join(f"{b} is a copy of {a} ({c})" for b, a, c in o["duplicates"]) + ".", ""]
    L += ["## Supported sources at half Kelly, research diagnostic", "", f"{s['first']} to {s['last']}, {s['days']} days. Vol {100 * s['book_vol_ann']:.1f} percent a year, Sharpe {s['book_sharpe']}, in sample growth {100 * s['cagr_in_sample']:.1f} percent a year, "
          f"max drawdown {100 * s['max_dd']:.1f} percent, worst day {100 * s['worst_day']:.2f} percent. Model log-growth approximation with retrospective 50 percent haircut means: {100 * s['expected_growth_haircut']:.1f} percent a year (log). "
          f"If every supported edge had its worst day at once: {100 * s['all_worst_days_at_once']:.1f} percent.", "",
          "| edge | source | active days | Sharpe | worst day (sleeve %) | historical weight constraint (sleeves) | half Kelly (sleeves) |", "|---|---|---|---|---|---|---|"]
    for e, t in o["edge_table"].items():
        L.append(f"| {e} | {t['source']} | {t['active_days']} | {t['sharpe']} | {t['worst_day_sleeve_pct']} | {t['cap_sleeve']} | {t['half_kelly_sleeve']}" + (f" (copy of {t['duplicate_of']})" if t["duplicate_of"] else "") + " |")
    L += ["", "## Strongest correlations (observed daily returns, verified flat days included)", "", "| edge A | edge B | correlation |", "|---|---|---|"] + [f"| {a} | {b} | {c:.4f} |" for a, b, c in o["correlation_pairs"][:12]]
    neg = sorted(o["correlation_pairs"], key=lambda t: t[2])[:4]; L += ["", "Most negative: " + "; ".join(f"{a} and {b} {c:.4f}" for a, b, c in neg) + "."]
    L += ["", "Per edge historical limits do not bound future losses. These retrospective scale calibrations are diagnostics, not loss guarantees:", "", "| rule | scale of the half Kelly weights | vol % | max drawdown % | worst day % | in sample growth % a year | model log growth % (haircut, not forecast) |", "|---|---|---|---|---|---|---|"]
    L += [f"| {k} | {v['scale']} | {100 * v['vol_ann']:.1f} | {100 * v['max_dd']:.1f} | {100 * v['worst_day']:.2f} | {100 * v['cagr_in_sample']:.1f} | {100 * v['expected_growth_haircut']:.1f} |" for k, v in s["scaled_book"].items()]
    L += ["", "## Worst 10 days of the book", "", "| date | book % | worst causes (edge, % of book) |", "|---|---|---|"] + [f"| {d['date']} | {d['pnl_pct']} | {', '.join(f'{k} {v}' for k, v in d['causes'].items())} |" for d in s["worst_days"]]
    L += ["", "## Worst 10 compounded weeks (Friday to Friday)", "", "| week ending | compounded book % | additive contribution attribution, not compounded account P&L |", "|---|---|---|"] + [f"| {d['date']} | {d['pnl_pct']} | {', '.join(f'{k} {v}' for k, v in d['causes'].items())} |" for d in s["worst_weeks"]]
    L += ["", "## Stress cases", "", "| case | edges with data | book return % | worst day % | max drawdown % | worst edges (% of book) |", "|---|---|---|---|---|---|"]
    for k, v in s["stress"].items():
        L.append(f"| {k} | " + (f"{v['covered_edges']} of {v['of']} | {v['return_pct']} | {v['worst_day_pct']} | {v['max_dd_pct']} | {', '.join(f'{a} {b}' for a, b in v['worst_edges'].items()) or 'none lost'} |" if "return_pct" in v else "none | no history | | | |"))
    L += ["", "Only complete overlapping daily observations are used. Missing sources, synthetic terminal outcome allocations and incomplete days are excluded. This is not whole book risk, a validated forward test or a return forecast. The 6 percent and 25 percent levels describe historical calibration only.", ""]
    p = path or os.path.join(out_dir(), f"book_risk_{datetime.now(UK):%Y%m%d}.md")
    with open(p, "w") as f: f.write("\n".join(L))
    return p


if __name__ == "__main__":
    run("--refresh" in sys.argv)
