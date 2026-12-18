"""Recompute real per trade backtest mean and sd (bp, after the ladder's own costs) for the edges whose floors were estimates.
Daily yfinance data, full history. Writes algo/data/bt_stats.json; genie_edges.BT and the ladder read it in preference to the estimates.
Per trade means one journal row: the same unit the paper journal (algo/journal.py) settles, so floors compare like with like.

  python3 -m algo.bt_stats        (about 30 to 40 seconds; run with nohup if your shell limits commands to 60s)
Not computed: MONDAY_PM_REBOUND (needs intraday bars, estimate kept), ODTE_QQQ (dollars, odte_desk), NOISE_NQ, IBS_QQQ, BTC_TREND (edges_raw.parquet).
EARNINGS_GAP_CONT keeps the research figure for the mean and an assumed sd, labelled as such.
"""
from __future__ import annotations
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import genie_edges as E

OUT = os.environ.get("BT_STATS") or os.path.join(E.DATA, "bt_stats.json")
UK = ZoneInfo("Europe/London")
FUT = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "GC=F", "6E=F", "6J=F"]
_cache: dict = {}


def dl(sym):
    if sym not in _cache:
        import yfinance as yf
        d = yf.download(sym, period="max", auto_adjust=True, progress=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
        _cache[sym] = d.dropna()
    return _cache[sym]


def cost(name): return float(E.BT[name][1])


def summ(x: pd.Series, name: str, rule: str, **extra) -> dict:
    x = x.dropna(); return {"n": int(len(x)), "mean_bp": round(float(x.mean()), 2), "sd_bp": round(float(x.std(ddof=1)), 2),
                            "first": str(x.index[0].date()), "last": str(x.index[-1].date()), "cost_bp": cost(name), "rule": rule,
                            "source": f"computed from yfinance daily {x.index[0].year} to {x.index[-1].year}", **extra}


def dip(sym):
    d = dl(sym); c = d.Close; ok = (c.pct_change() < -0.005) & (c.shift(1) > c.rolling(200).mean().shift(1))
    r = (d.Open.shift(-1) / c - 1)[ok] * 1e4 - cost(f"{sym}_OVERNIGHT_DIP")
    return summ(r, f"{sym}_OVERNIGHT_DIP", f"{sym} down more than 0.5% on the day and prior close above 200d SMA; buy close, sell next open")


def next_day(sig: pd.Series, px: pd.Series, name: str, rule: str):
    df = pd.concat([sig.rename("s"), px.rename("p")], axis=1).dropna()
    r = (df.p.shift(-1) / df.p - 1)[df.s.astype(bool)] * 1e4 - cost(name)
    return summ(r, name, rule)


def vix_jump():
    return next_day(dl("^VIX").Close.pct_change() >= 0.20, dl("QQQ").Close, "VIX_JUMP_QQQ", "VIX up 20% or more in a day, long QQQ next day (close to close)")


def btc_drop():
    c = dl("BTC-USD").Close
    return next_day(c.pct_change() <= -0.10, c, "BTC_DROP10_BOUNCE", "BTC down 10% or more in a day (UTC), long next day (close to close)")


def short_vol():
    ratio = (dl("^VIX").Close / dl("^VIX3M").Close).dropna()
    return next_day(ratio < 1.0, dl("SVXY").Close, "SHORT_VOL_GATE", "hold SVXY next day while VIX/VIX3M < 1.00 (one row per day)")


def opex_wed():
    c = dl("SPY").Close; rows = {}
    for p in pd.period_range(c.index[0], c.index[-1], freq="M"):
        first = p.to_timestamp(); fri = first + pd.Timedelta(days=(4 - first.weekday()) % 7 + 14); wed = fri - pd.Timedelta(days=2)
        if wed in c.index and c.index.get_loc(wed) > 0: rows[wed] = (c[wed] / c.iloc[c.index.get_loc(wed) - 1] - 1) * 1e4 - cost("OPEX_WED")
    return summ(pd.Series(rows), "OPEX_WED", "SPY, Tuesday close to the close of the Wednesday two days before the monthly third Friday")


def turn_of_month():
    c = dl("SPY").Close; sma = c.rolling(200).mean(); rows = {}
    last = c.groupby(c.index.to_period("M")).tail(1).index
    for d in last:
        i = c.index.get_loc(d)
        if i + 3 < len(c) and c.iloc[i] > sma.iloc[i]: rows[d] = (c.iloc[i + 3] / c.iloc[i] - 1) * 1e4 - cost("TURN_OF_MONTH")
    return summ(pd.Series(rows), "TURN_OF_MONTH", "SPY above 200d at the last close of the month, exit at the close of trading day 3")


def fut_trend():
    legs, port = [], {}
    for s in FUT:
        c = dl(s).Close; c = c[c > 0]
        sig = np.sign(c.shift(21) / c.shift(252) - 1); vol = c.pct_change().ewm(span=60).std() * np.sqrt(252)
        w = (sig * (0.10 / vol / 8).clip(upper=3.0))
        wk = c.resample("W-FRI").last().dropna(); ret = (wk.shift(-1) / wk - 1)
        sg, ww = sig.resample("W-FRI").last().reindex(wk.index), w.resample("W-FRI").last().reindex(wk.index)
        d = pd.DataFrame({"r": ret, "s": sg, "w": ww}).dropna(); d = d[d.s != 0]
        legs.append((d.s * d.r * 1e4 - cost("FUT_TREND")).rename(s)); port[s] = (d.w * d.r * 1e4 - d.w.abs() * cost("FUT_TREND")).rename(s)
    leg = pd.concat(legs).sort_index(); pc = pd.concat(port, axis=1, sort=True); pf = pc.sum(axis=1, min_count=1)
    pf = pf[pc.notna().sum(axis=1) >= 6]                                      # weeks with at least 6 of 8 markets
    out = summ(leg, "FUT_TREND", "8 futures, weekly Friday close to Friday close, signed by 12 minus 1 month trend; one row per leg per week")
    p = pf.dropna(); out["portfolio_weekly"] = {"n": int(len(p)), "mean_bp": round(float(p.mean()), 2), "sd_bp": round(float(p.std(ddof=1)), 2),
                                                "note": "vol targeted book, 10% / vol / 8 per market, cost on |weight|; for reference, the ladder uses the per leg figures"}
    return out


def main():
    res, errors = {}, []
    for name, fn in (("SPY_OVERNIGHT_DIP", lambda: dip("SPY")), ("IWM_OVERNIGHT_DIP", lambda: dip("IWM")), ("VIX_JUMP_QQQ", vix_jump),
                     ("BTC_DROP10_BOUNCE", btc_drop), ("SHORT_VOL_GATE", short_vol), ("OPEX_WED", opex_wed), ("TURN_OF_MONTH", turn_of_month), ("FUT_TREND", fut_trend)):
        try: res[name] = fn(); print(f"{name:20s} n {res[name]['n']:5d}  mean {res[name]['mean_bp']:+8.2f} bp  sd {res[name]['sd_bp']:8.2f} bp  {res[name]['first']} to {res[name]['last']}", flush=True)
        except Exception as e: errors.append(f"{name}: {type(e).__name__}: {str(e)[:80]}"); print("FAILED", errors[-1], flush=True)
    res["EARNINGS_GAP_CONT"] = {"n": None, "mean_bp": 72.0, "sd_bp": 900.0, "cost_bp": cost("EARNINGS_GAP_CONT"), "first": None, "last": None,
                                "rule": "research figure (Round 10, 5,300 events 2004 to 2026, after cost); days 2 to 10",
                                "source": "research mean 72bp, sd 900bp ASSUMED for a 9 day single stock hold (not computed)"}
    json.dump({"computed_at": datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"), "not_computed": ["MONDAY_PM_REBOUND", "ODTE_QQQ", "NOISE_NQ", "IBS_QQQ", "BTC_TREND"],
               "errors": errors, "edges": res}, open(OUT, "w"), indent=1)
    print("wrote", OUT); return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
