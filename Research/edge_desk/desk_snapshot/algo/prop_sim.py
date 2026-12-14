"""Topstep 50K account survival with about $1,000 of room left (Rajiv's two accounts, 27 Sep 2026).

Model (stated so it can be checked against the real rules):
- Maximum loss limit trails the highest end of day balance by $2,000. Balance today is $1,000 above
  the limit (the "1k drawdown" left). Intraday: if the worst point of a trade (MAE) takes the balance
  through the limit, the account is lost. No cap on trailing (conservative).
- Trades: NQ noise area trades from 2024-07 to 2026-07 (recent price level, so point sizes are
  realistic), traded on MNQ at $2 a point. net_pts already includes about 1.1 points of cost.
- Days are resampled whole (multi trade days kept together), 60 trading days ahead.
- Optional personal daily stop: stop trading for the day once down this many dollars.

Run: python3 -m algo.prop_sim
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
from algo.log import step

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RNG = np.random.default_rng(11)
PT = 2.0          # MNQ dollars per point


def days(start="2024-07-01"):
    t = pd.read_csv(os.path.join(ROOT, "outputs/robust/trades_mae.csv"), parse_dates=["date"])
    t = t[t.date >= start]
    all_days = pd.bdate_range(t.date.min(), t.date.max())
    g = {d: list(zip(x.net_pts, x.mae_pts)) for d, x in t.groupby("date")}
    return [g.get(d, []) for d in all_days], t


def simulate(day_list, contracts, room=1000.0, mll=2000.0, horizon=60, n=20000, daily_stop=None, targets=(1000, 2000, 3000)):
    idx = RNG.integers(0, len(day_list), size=(n, horizon))
    res = {"breach": 0, **{f"hit+{k}": 0 for k in targets}}
    finals = np.zeros(n)
    for p in range(n):
        bal = 0.0; peak = room; floor = bal - room + 0.0  # balance relative to today
        floor = -room; peak_eod = floor + mll
        hit = {k: False for k in targets}; dead = False
        for d in idx[p]:
            day_pnl = 0.0
            for net, mae in day_list[d]:
                if daily_stop is not None and day_pnl <= -daily_stop: break
                worst = bal - mae * PT * contracts
                if worst <= floor: dead = True; bal = floor; break
                pnl = net * PT * contracts
                bal += pnl; day_pnl += pnl
                if bal <= floor: dead = True; bal = floor; break
            if dead: break
            for k in targets:
                if bal >= k: hit[k] = True
            peak_eod = max(peak_eod, bal)
            floor = max(floor, peak_eod - mll)
        res["breach"] += dead
        for k in targets: res[f"hit+{k}"] += hit[k] and True
        finals[p] = bal
    out = {k: 100 * v / n for k, v in res.items()}
    out["median P&L $"] = float(np.median(finals)); out["mean P&L $"] = float(finals.mean())
    return out


def main():
    dl, t = days()
    rp = t.risk_pts.describe()
    print(f"sample {t.date.min().date()} to {t.date.max().date()}: {len(t)} trades on {sum(1 for d in dl if d)} of {len(dl)} days")
    print(f"1R stop size in NQ points: median {rp['50%']:.0f}, p90 {t.risk_pts.quantile(.9):.0f} -> on 1 MNQ that is ${2*rp['50%']:.0f} median risk per trade")
    print(f"mean net per trade {t.net_pts.mean():.1f} pts, mean MAE {t.mae_pts.mean():.1f} pts, worst MAE {t.mae_pts.max():.0f} pts\n")
    rows = []
    with step("prop_sim.main") as s:
        for c in (1, 2, 3):
            for stop in (None, 400):
                r = simulate(dl, c, daily_stop=stop); r.update({"MNQ contracts": c, "daily stop $": stop or "none"}); rows.append(r)
        s["rows"] = len(rows)
    out = pd.DataFrame(rows)[["MNQ contracts", "daily stop $", "breach", "hit+1000", "hit+2000", "hit+3000", "median P&L $", "mean P&L $"]]
    out.columns = ["MNQ contracts", "daily stop $", "P(lose account) %", "P(+$1k first) %", "P(+$2k) %", "P(+$3k) %", "median P&L $", "mean P&L $"]
    out.to_csv(os.path.join(ROOT, "outputs/robust/prop_sim_1k.csv"), index=False)
    print("Next 60 trading days, noise area rule only, $1,000 of room:")
    print(out.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
