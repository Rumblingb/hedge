"""Noise area breakout with optional protective stop, any market, any bar size. Research only, no orders.
BASE path is the published rule (same logic as mf/legends.noise_area and noise_checks/core.run_variant)."""
import sys, os, warnings
warnings.filterwarnings("ignore")
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, ROOT); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
import numpy as np, pandas as pd


def load(paths):
    d = pd.concat([pd.read_parquet(p) for p in paths], ignore_index=True)
    d.columns = [c.lower() for c in d.columns]
    d["ts"] = pd.to_datetime(d["ts"], utc=True)
    d = d.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    et = d["ts"].dt.tz_convert("America/New_York")
    d["et_date"] = et.dt.date; d["mod"] = et.dt.hour * 60 + et.dt.minute
    return d[et.dt.dayofweek < 5]


def session_days(d, s0, s1, bar=1):
    """Days dict plus pc (prior session close) and skip set. Roll or split days: overnight gap above 2x the 10 day average
    range, that day and the next are skipped (the rule from mf/noise_multi.py)."""
    r = d[(d["mod"] >= s0) & (d["mod"] < s1)]; days, rows = {}, []; need = int((s1 - s0) / bar * 0.75)
    for k, g in r.groupby("et_date", sort=True):
        if len(g) < need: continue
        a = {c: g[c].to_numpy(float) for c in ("open", "high", "low", "close", "volume")}; a["mod"] = g["mod"].to_numpy(int); days[k] = a
        rows.append((k, a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]))
    x = pd.DataFrame(rows, columns=["date", "o", "h", "l", "c"]).set_index("date")
    x["rng"] = x.h - x.l; x["pc"] = x.c.shift(1); gap = (x.o - x.pc).abs() > 2 * x.rng.rolling(10).mean().shift(1)
    skip = set(x.index[(gap | gap.shift(1, fill_value=False)).values])
    return days, x["pc"].to_dict(), skip


def noise_matrix(days, s0, s1, bar=1):
    grid = np.arange(s0, s1, bar); dates = list(days.keys())
    M = np.vstack([np.abs(pd.Series(days[k]["close"], index=days[k]["mod"]).reindex(grid).ffill().to_numpy() / days[k]["open"][0] - 1.0) for k in dates])
    return dates, M


def run(days, dates, M, pc, skip, s0, checks, flat, bar=1, stop_k=None, mode="touch", slip=0.0, lookback=14):
    """One row per trade: date, side, entry, exit, reason, bw, gross (price units, before costs).
    stop_k: protective stop that many band widths from the entry. mode 'touch' = resting stop order (fill at the level, or the
    open if the bar gaps through); 'close' = bar close beyond the level, fill at the next bar's open. slip is taken off stop fills."""
    out = []; cs = list(checks) + [flat]
    for j, d in enumerate(dates):
        p = pc.get(d, np.nan)
        if j < lookback or d in skip or not np.isfinite(p): continue
        sig = np.nanmean(M[j - lookback:j], axis=0); a = days[d]; o = a["open"][0]
        up_b, dn_b = max(o, p), min(o, p); md, op, cl, hi, lo = a["mod"], a["open"], a["close"], a["high"], a["low"]
        vol = np.nan_to_num(a["volume"]); tp = (hi + lo + cl) / 3; vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1e-9)   # the engines differ only when total volume so far is under 1
        idx = {m: i for i, m in enumerate(md)}; pos, entry, bw, e_mod = 0, 0.0, 0.0, 0
        def rec(side, px, why, c): out.append((d, side, entry, px, why, bw, side * (px - entry), e_mod, int(c)))
        for n, c in enumerate(cs):
            ip, io = idx.get(c - bar), idx.get(c)
            if ip is None or io is None: continue
            px, s_ = cl[ip], sig[(c - bar - s0) // bar]; U, L = up_b * (1 + s_), dn_b * (1 - s_); fill = op[io]
            if c == flat:
                if pos: rec(pos, fill, "time", c)
                break
            if pos > 0 and px <= max(U, vw[ip]): rec(1, fill, "trail", c); pos = 0
            elif pos < 0 and px >= min(L, vw[ip]): rec(-1, fill, "trail", c); pos = 0
            if pos == 0:
                if px > U: pos, entry, bw, e_mod = 1, fill, s_ * o, c
                elif px < L: pos, entry, bw, e_mod = -1, fill, s_ * o, c
            if pos and stop_k is not None:
                nxt = next((idx[m] for m in cs[n + 1:] if m in idx), len(md)); st = entry - pos * stop_k * bw
                for i in range(io, nxt):
                    if mode == "touch":
                        if pos > 0 and lo[i] <= st: rec(1, min(st, op[i]) - slip, "stop", md[i]); pos = 0; break
                        if pos < 0 and hi[i] >= st: rec(-1, max(st, op[i]) + slip, "stop", md[i]); pos = 0; break
                    else:
                        if (pos > 0 and cl[i] <= st) or (pos < 0 and cl[i] >= st):
                            f = op[i + 1] if i + 1 < len(md) else cl[i]; rec(pos, f - pos * slip, "stop", md[i]); pos = 0; break
    return pd.DataFrame(out, columns=["date", "side", "entry", "exit", "reason", "bw", "gross", "e_mod", "x_mod"])


def daily(t, all_dates, cost):
    """Net P&L per day in price units over every session date (zero when no trade)."""
    s = (t["gross"] - cost).groupby(t["date"]).sum() if len(t) else pd.Series(dtype=float)
    return s.reindex(all_dates, fill_value=0.0)


def week_boot(x, n=4000, seed=5):
    """Mean of a daily series with a 95% range from resampling whole weeks."""
    x = pd.Series(x.values, index=pd.to_datetime(list(x.index))); g = x.groupby([x.index.isocalendar().year.values, x.index.isocalendar().week.values]).agg(["sum", "count"])
    rng = np.random.default_rng(seed); i = rng.integers(0, len(g), (n, len(g))); m = g["sum"].values[i].sum(1) / g["count"].values[i].sum(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def signflip(gross, cost, n=4000, seed=11):
    g = np.asarray(gross, float); act = (g - cost).mean(); rng = np.random.default_rng(seed); hits = 0
    for i in range(0, n, 500): hits += int((((rng.choice([-1.0, 1.0], size=(500, len(g))) * g).mean(1) - np.mean(cost)) >= act).sum())
    return (hits + 1) / (n + 1)


def maxdd(p):
    c = np.cumsum(np.asarray(p, float)); return float((c - np.maximum.accumulate(np.concatenate([[0], c]))[1:]).min()) if len(c) else 0.0
