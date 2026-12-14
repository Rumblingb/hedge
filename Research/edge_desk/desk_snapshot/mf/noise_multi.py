"""Noise area rule (Zarattini, Aziz, Barbon 2024) for any market and session.
Same logic as legends.noise_area, with the session clock as a parameter.

Sessions fixed before testing:
  ES, NQ   09:30 to 16:00 ET, checks 10:00 to 15:30, flat 15:55
  GC, SI   08:20 to 13:30 ET (COMEX day session), checks 08:50 to 13:00, flat 13:25
Roll days: a front month switch shows as an overnight gap. Days whose gap from
the prior session close exceeds 2x the 10 day average range are skipped, along
with the next day [interp]; real gaps that large are very rare.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

SESS = {"ES": (570, 960, list(range(600, 931, 30)), 955, 0.25),
        "NQ": (570, 960, list(range(600, 931, 30)), 955, 0.25),
        "GC": (500, 810, list(range(530, 781, 30)), 805, 0.10),
        "SI": (500, 810, list(range(530, 781, 30)), 805, 0.005)}
# cost per round turn in points: micro commission + one tick each side
COST = {"ES": 1.22 / 5 + 2 * 0.25, "NQ": 1.22 / 2 + 2 * 0.25,
        "GC": 1.92 / 10 + 2 * 0.10, "SI": 1.92 / 1000 + 2 * 0.005}
MICRO_PT = {"ES": 5.0, "NQ": 2.0, "GC": 10.0, "SI": 1000.0}   # USD per point, micro


def load(path):
    d = pd.read_parquet(path)
    d.columns = [c.lower() for c in d.columns]
    d["ts"] = pd.to_datetime(d["ts"], utc=True)
    d = d.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    et = d["ts"].dt.tz_convert("America/New_York")
    d["et_date"] = et.dt.date
    d["mod"] = et.dt.hour * 60 + et.dt.minute
    return d


def session_days(d, s0, s1):
    r = d[(d["mod"] >= s0) & (d["mod"] < s1)]
    days, rows = {}, []
    need = int((s1 - s0) * 0.75)
    for k, g in r.groupby("et_date", sort=True):
        if len(g) < need:
            continue
        a = {c: g[c].to_numpy(float) for c in ("open", "high", "low", "close", "volume")}
        a["mod"] = g["mod"].to_numpy(int)
        days[k] = a
        rows.append((k, a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]))
    x = pd.DataFrame(rows, columns=["date", "o", "h", "l", "c"]).set_index("date")
    x["rng"] = x.h - x.l
    x["arng10"] = x.rng.rolling(10).mean().shift(1)
    x["pc"] = x.c.shift(1)
    gap = (x.o - x.pc).abs() > 2 * x.arng10
    x["skip"] = gap | gap.shift(1, fill_value=False)
    return days, x


def run(sym, d, lookback=14):
    s0, s1, checks, flat, tick = SESS[sym]
    days, x = session_days(d, s0, s1)
    grid = np.arange(s0, s1)
    dates = list(days.keys())
    M = np.vstack([np.abs(pd.Series(days[k]["close"], index=days[k]["mod"]).reindex(grid).ffill()
                          .to_numpy() / days[k]["open"][0] - 1.0) for k in dates])
    out = []
    for j, k in enumerate(dates):
        if j < lookback or x.loc[k, "skip"] or not np.isfinite(x.loc[k, "pc"]):
            continue
        sig = np.nanmean(M[j - lookback:j], axis=0)
        a = days[k]; o = a["open"][0]; pc = x.loc[k, "pc"]
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl = a["mod"], a["open"], a["close"]
        tp = (a["high"] + a["low"] + cl) / 3
        vol = np.nan_to_num(a["volume"])
        vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1e-9)
        idx = {m: i for i, m in enumerate(md)}
        pos, entry, e_mod, risk = 0, 0.0, 0, 0.0

        def rec(side, px, why):
            out.append({"date": k, "sym": sym, "side": side, "entry": entry, "exit": px,
                        "gross_pts": side * (px - entry), "pnl_pts": side * (px - entry) - COST[sym],
                        "risk_pts": max(risk, 4 * tick), "mod": e_mod, "reason": why})
        for c in checks + [flat]:
            ip, io = idx.get(c - 1), idx.get(c)
            if ip is None or io is None:
                continue
            px, s_ = cl[ip], sig[c - 1 - s0]
            U, L = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            if c == flat:
                if pos:
                    rec(pos, fill, "time")
                break
            if pos > 0 and px <= max(U, vw[ip]):
                rec(1, fill, "trail"); pos = 0
            elif pos < 0 and px >= min(L, vw[ip]):
                rec(-1, fill, "trail"); pos = 0
            if pos == 0:
                if px > U:
                    pos, entry, e_mod, risk = 1, fill, c, s_ * o
                elif px < L:
                    pos, entry, e_mod, risk = -1, fill, c, s_ * o
    return pd.DataFrame(out), x
