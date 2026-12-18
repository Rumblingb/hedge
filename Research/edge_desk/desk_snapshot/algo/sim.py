"""Compounding simulator: what happens to a small account if we size the book with Kelly.

Method
- Joint block bootstrap of daily sleeve returns (20 day blocks) from 2004 onward. Edges that did
  not exist on a sampled day get a block drawn from their own history (their correlation with
  the rest is near zero, checked in algo/edges.py).
- Means are haircut (backtest, 50%, 30% of the backtest mean kept) by shifting each edge's
  returns down; vol and tails are kept.
- Tail stress for the 0DTE sleeve: crash days it never saw (a 3.9x premium loss, about once every
  750 days, as on 13 Mar 2020) are injected.
- Daily rebalance to target weights; optional drawdown governor; costs are already in the edges.

Run:  python3 -m algo.sim
"""
from __future__ import annotations
import os, json
import numpy as np, pandas as pd
from algo.log import step
from algo import sizing

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
# GLD and SLV overnight removed 27 Sep after audit (run_audit_overnight_metals.py): they are metal beta that only
# works in metal bull markets (GLD overnight lost 45% across gold down years vs 48% for holding).
EDGES = os.environ.get("SIM_EDGES", "NOISE_NQ,ODTE_QQQ,IBS_QQQ,BTC_TREND").split(",")
RNG = np.random.default_rng(7)
DAY_BUDGET = 0.06     # max loss of capital any one edge may cause on its worst plausible day


def load():
    s = pd.read_parquet(os.path.join(DATA, "edges.parquet"))
    r = pd.read_parquet(os.path.join(DATA, "edges_raw.parquet"))
    return s.loc["2004-11-19":], r


def odte_crash_units(scaled, raw):
    """A 13 Mar 2020 style loss (-$1,900 per structure before haircut) in sleeve units."""
    k = scaled["ODTE_QQQ"].std() / raw["ODTE_QQQ"].std()
    return -1900.0 * k


def bootstrap_paths(X: pd.DataFrame, n_paths, n_days, block=20):
    """Returns array (n_paths, n_days, n_edges). NaN cells are filled from the edge's own history."""
    vals = X.values; T, E = vals.shape
    own = [np.where(~np.isnan(vals[:, j]))[0] for j in range(E)]
    n_blocks = int(np.ceil(n_days / block))
    starts = RNG.integers(0, T - block, size=(n_paths, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_paths, -1)[:, :n_days]
    out = vals[idx]                                            # (P, D, E)
    for j in range(E):
        m = np.isnan(out[:, :, j])
        if m.any():
            o = own[j]; ob = RNG.integers(0, len(o) - block, size=(n_paths, n_blocks))
            oi = (ob[:, :, None] + np.arange(block)[None, None, :]).reshape(n_paths, -1)[:, :n_days]
            fill = vals[o[oi], j]
            out[:, :, j] = np.where(m, fill, out[:, :, j])
    return out


def run_paths(R, w, use_governor=False):
    """R (P, D, E) daily sleeve returns, w (E,) weights. Returns equity (P, D+1)."""
    P, D, E = R.shape
    eq = np.ones((P, D + 1)); peak = np.ones(P)
    for t in range(D):
        mult = 1.0
        if use_governor:
            dd = 1 - eq[:, t] / peak
            mult = np.array([sizing.governor(x) for x in dd]) if P <= 2000 else np.clip(1 - np.clip(dd - 0.10, 0, None) / 0.25 * 0.75, 0.25, 1)
        pr = (R[:, t, :] * w[None, :]).sum(1) * mult
        eq[:, t + 1] = eq[:, t] * np.maximum(1 + pr, 0.0)
        peak = np.maximum(peak, eq[:, t + 1])
    return eq


def summarise(eq, years):
    end = eq[:, -1]
    cagr = np.where(end > 0, end ** (1 / years) - 1, -1.0)
    dd = (eq / np.maximum.accumulate(eq, axis=1) - 1).min(1)
    return {"median CAGR %": 100 * np.median(cagr), "p10 CAGR %": 100 * np.percentile(cagr, 10),
            "p90 CAGR %": 100 * np.percentile(cagr, 90), "P(lose money) %": 100 * (end < 1).mean(),
            "P(DD>20%) %": 100 * (dd < -0.2).mean(), "P(DD>35%) %": 100 * (dd < -0.35).mean(),
            "P(DD>50%) %": 100 * (dd < -0.5).mean(), "P(ruin: <30% left) %": 100 * (eq.min(1) < 0.3).mean(),
            "median maxDD %": 100 * np.median(dd)}


def main(n_paths=4000, years=(1, 5)):
    scaled, raw = load()
    X = scaled[EDGES].copy()
    crash = odte_crash_units(scaled, raw)
    rows, weights_out = [], {}
    with step("sim.main", n_paths=n_paths) as S:
        for hc_name, hc in (("backtest", 1.0), ("50% haircut", 0.5), ("30% of backtest", 0.3)):
            mu, cov = sizing.estimate(X, EDGES, haircut=hc)
            full = sizing.kelly_weights(mu, cov, fraction=1.0)
            weights_out[hc_name] = full.round(3).to_dict()
            # shift each edge's returns so its mean equals the haircut mean
            Xs = X - X.mean() * (1 - hc)
            for yrs in years:
                D = 252 * yrs
                R = bootstrap_paths(Xs, n_paths, D)
                # inject 0DTE crash days
                j = EDGES.index("ODTE_QQQ")
                hits = RNG.random((n_paths, D)) < 1 / 750
                R[:, :, j] = np.where(hits, crash, R[:, :, j])
                # stress cap: no edge may lose more than DAY_BUDGET of capital on its worst plausible day
                worst = X.min().copy(); worst["ODTE_QQQ"] = min(worst["ODTE_QQQ"], crash)
                cap = (DAY_BUDGET / worst.abs()).values
                for frac in (0.25, 0.5, 1.0, 2.0):
                    for mode in ("naive", "stress capped", "capped+governor"):
                        w = full.values * frac
                        if mode != "naive": w = np.minimum(w, cap)
                        eq = run_paths(R, w, use_governor=(mode == "capped+governor"))
                        r = {"means kept": hc_name, "years": yrs, "Kelly fraction": frac, "sizing": mode,
                             "exp growth %/yr (formula)": 100 * sizing.growth(mu, cov, w),
                             "gross sleeves": round(w.sum(), 2)}
                        r.update(summarise(eq, yrs)); rows.append(r)
                weights_out[f"{hc_name} cap"] = dict(zip(EDGES, np.round(cap, 2)))
        out = pd.DataFrame(rows)
        out.to_csv(os.path.join(ROOT, "outputs/robust/kelly_sim.csv"), index=False)
        json.dump(weights_out, open(os.path.join(DATA, "kelly_weights.json"), "w"), indent=1)
        S["rows"] = len(out)
    return out, weights_out, X


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    out, wts, X = main()
    print("Full Kelly weights (in 10% vol sleeves):")
    print(pd.DataFrame(wts).round(2).to_string())
    mu, cov = sizing.estimate(X, EDGES, haircut=1.0)
    w = sizing.kelly_weights(mu, cov, 1.0)
    port_sr = (w @ mu) / np.sqrt(w @ cov @ w) * np.sqrt(252)
    print(f"\nPortfolio Sharpe of the Kelly mix on backtest means: {port_sr:.2f} (halve for a sober guess)")
    cols = ["means kept", "years", "Kelly fraction", "sizing", "gross sleeves", "exp growth %/yr (formula)", "median CAGR %",
            "p10 CAGR %", "p90 CAGR %", "P(lose money) %", "P(DD>20%) %", "P(DD>35%) %", "P(DD>50%) %", "P(ruin: <30% left) %", "median maxDD %"]
    print(out[cols].round(1).to_string(index=False))
