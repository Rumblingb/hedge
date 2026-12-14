"""Check interval study of the Zarattini noise area breakout on NQ.
Reuses mf/legends.py rth_days and _prep and copies noise_area() line for line,
changing ONLY the list of check minutes. Research only, no orders.
"""
import sys, os, warnings
warnings.filterwarnings("ignore")
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import numpy as np, pandas as pd
from mf import replicate as R, legends as L

OUT = "/Users/brain/data/research/edge_desk_kb/noise_checks"
RTH0, RTH1, FLAT = L.RTH0, L.RTH1, L.FLAT
COST = R.COST_PTS            # 0.61 + 0.5 = 1.11 points per round turn
VARIANTS = {
    "C30": np.arange(600, 931, 30),        # published: 10:00 .. 15:30
    "C30_off": np.arange(615, 946, 30),    # control: same grid shifted to :15/:45
    "C15": np.arange(600, 931, 15),
    "C10": np.arange(600, 931, 10),
    "C5": np.arange(600, 931, 5),
}


def load_nq(with_ext=True):
    f = pd.read_parquet("cache/lse/NQ.F_1m_full.parquet")
    if with_ext:
        f = pd.concat([f, pd.read_parquet("cache/lse/NQ.F_1m_ext.parquet")], ignore_index=True)
    d = f
    d.columns = [c.lower() for c in d.columns]
    d["ts"] = pd.to_datetime(d["ts"], utc=True)
    d = d.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    et = d["ts"].dt.tz_convert(R.NY)
    d["et_date"] = et.dt.date
    d["mod"] = et.dt.hour * 60 + et.dt.minute
    return d


def prepare(with_ext=True):
    nq = load_nq(with_ext)
    days, daily = L.rth_days(nq)
    skip = R.roll_window_days(range(2016, 2027))
    dates = list(days.keys())
    grid = np.arange(RTH0, RTH1)
    M = np.vstack([np.abs(pd.Series(days[d]["close"], index=days[d]["mod"]).reindex(grid).ffill().to_numpy()
                          / days[d]["open"][0] - 1.0) for d in dates])
    x = L._prep(daily)
    return days, daily, skip, dates, M, x


def run_variant(days, dates, M, x, skip, checks, lookback=14):
    """Line for line copy of legends.noise_area; only `checks` differs. Adds diagnostics."""
    out, dayinfo = [], {}
    for j, d in enumerate(dates):
        if j < lookback or d in skip or d not in x.index:
            continue
        sig = np.nanmean(M[j - lookback:j], axis=0)
        a = days[d]
        o = a["open"][0]; pc = x.loc[d, "pc"]
        if not np.isfinite(pc):
            continue
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl = a["mod"], a["open"], a["close"]
        tp = (a["high"] + a["low"] + cl) / 3
        vw = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
        idx = {m: i for i, m in enumerate(md)}
        dayinfo[d] = dict(date=d, o=o, pc=pc, c=cl[-1], sig_end=sig[-1], sig_open=sig[30])
        pos, entry, e_mod, risk, ie, epx, evw = 0, 0.0, 0, 0.0, 0, 0.0, 0.0

        def rec(side, px, why, c, io):
            out.append(dict(date=d, side=side, entry=entry, exit=px, reason=why, e_mod=e_mod, x_mod=int(c),
                            ie=ie, ix=io, bw=risk, pnl_pts=side * (px - entry) - COST,
                            gross_pts=side * (px - entry), epx=epx, evw=evw))
        for c in list(checks) + [FLAT]:
            ip = idx.get(c - 1); io = idx.get(c)
            if ip is None or io is None:
                continue
            px, s_ = cl[ip], sig[c - 1 - RTH0]
            U, L_ = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            if c == FLAT:
                if pos:
                    rec(pos, fill, "time", c, io)
                break
            if pos > 0 and px <= max(U, vw[ip]):
                rec(1, fill, "trail", c, io); pos = 0
            elif pos < 0 and px >= min(L_, vw[ip]):
                rec(-1, fill, "trail", c, io); pos = 0
            if pos == 0:
                if px > U:
                    pos, entry, e_mod, risk, ie, epx, evw = 1, fill, c, s_ * o, io, px, vw[ip]
                elif px < L_:
                    pos, entry, e_mod, risk, ie, epx, evw = -1, fill, c, s_ * o, io, px, vw[ip]
    return pd.DataFrame(out), pd.DataFrame(dayinfo).T


def mfe_mae(t, days):
    """MFE and MAE in points from the fill to the exit fill, on 1 minute bars."""
    mfe, mae = [], []
    for r in t.itertuples():
        a = days[r.date]
        hi, lo = a["high"][r.ie:r.ix], a["low"][r.ie:r.ix]
        if len(hi) == 0:
            mfe.append(0.0); mae.append(0.0); continue
        if r.side > 0:
            mfe.append(max(hi.max() - r.entry, 0)); mae.append(max(r.entry - lo.min(), 0))
        else:
            mfe.append(max(r.entry - lo.min(), 0)); mae.append(max(hi.max() - r.entry, 0))
    return np.array(mfe), np.array(mae)


def posthoc(t, days, trail_bw=None, target_bw=None):
    """POST HOC exit ideas. Walk the 1 minute bars of each trade. A trailing stop
    sits trail_bw band widths from the best price so far (checked against the best
    of earlier bars; a stop fill is one tick worse, gap fills at the open). A fixed
    target sits target_bw band widths from the entry (never fills in the entry
    minute). If neither triggers, the original exit stands. No re entry after an
    early exit."""
    res = []
    for r in t.itertuples():
        a = days[r.date]
        s, e, bw = r.side, r.entry, r.bw
        best = e
        px_out = r.exit
        for k in range(r.ie, r.ix):
            h, l, o_ = a["high"][k], a["low"][k], a["open"][k]
            if trail_bw is not None:
                st = best - s * trail_bw * bw
                if s > 0 and l <= st:
                    px_out = min(st, o_) - R.TICK; break
                if s < 0 and h >= st:
                    px_out = max(st, o_) + R.TICK; break
            if target_bw is not None and k > r.ie:
                tg = e + s * target_bw * bw
                if s > 0 and h >= tg:
                    px_out = max(tg, o_); break
                if s < 0 and l <= tg:
                    px_out = min(tg, o_); break
            best = max(best, h) if s > 0 else min(best, l)
        res.append(s * (px_out - e) - COST)
    return np.array(res)


def maxdd(p):
    c = np.cumsum(p)
    return float((c - np.maximum.accumulate(np.concatenate([[0], c]))[1:]).min()) if len(c) else 0.0


def signflip(gross, cost=COST, n=2000, seed=11):
    g = np.asarray(gross); act = (g - cost).mean()
    rng = np.random.default_rng(seed)
    sim = np.empty(n)
    for i in range(0, n, 250):
        eps = rng.choice([-1.0, 1.0], size=(min(250, n - i), len(g)))
        sim[i:i + 250] = (eps * g).mean(axis=1) - cost
    return float((sim >= act).mean()), float(np.mean(sim)), float(np.std(sim))
