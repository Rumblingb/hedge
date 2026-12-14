"""Daily return series for every edge in the book, on one calendar, in comparable units.

Each edge series is the daily P&L of one unit of that edge, then scaled to 10% annual volatility
(so Kelly weights read as "how many 10% vol sleeves"). Raw units are kept too.
Rules are fixed from BOOK.md; nothing is tuned here.

Run:  python3 -m algo.edges      (writes algo/data/edges.parquet and prints the table)
"""
from __future__ import annotations
import os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from algo.log import step

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data"); os.makedirs(DATA, exist_ok=True)
TARGET_VOL = 0.10


def _yf(sym, start="1999-01-01"):
    import yfinance as yf
    d = yf.download(sym, start=start, auto_adjust=True, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    d.index = pd.to_datetime(d.index).tz_localize(None)
    return d[["Open", "High", "Low", "Close"]].dropna()


def _rsi(x, n):
    d = x.diff(); up = d.clip(lower=0).ewm(alpha=1 / n).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


def noise_nq():
    t = pd.read_csv(os.path.join(ROOT, "outputs/robust/trades_mae.csv"), parse_dates=["date"])
    return t.groupby("date").R.sum().rename("NOISE_NQ"), "R per day (1R = planned stop)"


def noise_es():
    t = pd.read_csv(os.path.join(ROOT, "outputs/robust/es_trades_mae.csv"), parse_dates=["date"])
    return t.groupby("date").R.sum().rename("NOISE_ES"), "R per day"


def odte_qqq(haircut=11.0):
    """30 delta strangle at 15:00 ET, hedged. Haircut $11 for the after hours exercise option
    (settle $21 vs $10 if holders decide by 16:30 ET)."""
    t = pd.read_csv(os.path.join(ROOT, "outputs/robust/odte_clean.csv"), parse_dates=["date"]).drop_duplicates("date")
    return (t.set_index("date").pnl_hedged - haircut).rename("ODTE_QQQ"), "$ per structure, after $11 exercise haircut"


def ibs_rsi2(sym="QQQ", cost=0.0001):
    """Alvarez filter: RSI(2) < 10 and IBS < 0.25 at the close, buy the close, exit at the close when RSI(2) > 50."""
    d = _yf(sym); c = d.Close
    ibs = (c - d.Low) / (d.High - d.Low).replace(0, np.nan); r2 = _rsi(c, 2)
    ret = c.pct_change().fillna(0.0)
    pos = np.zeros(len(d)); inpos = False
    for i in range(1, len(d)):
        if inpos and r2.iloc[i - 1] > 50: inpos = False
        elif not inpos and r2.iloc[i - 1] < 10 and ibs.iloc[i - 1] < 0.25: inpos = True
        pos[i] = 1.0 if inpos else 0.0
    pos = pd.Series(pos, d.index)
    turn = pos.diff().abs().fillna(0)
    return (pos * ret - turn * cost).rename(f"IBS_{sym}"), "daily return, 1x notional"


def overnight(sym, cost=0.0001):
    """Buy the close, sell the next open, every day."""
    d = _yf(sym, "2004-01-01")
    r = d.Open / d.Close.shift(1) - 1 - 2 * cost
    return r.dropna().rename(f"ON_{sym}"), "daily close to open return, 1x notional"


def btc_trend(n=100, cost=0.001):
    d = _yf("BTC-USD", "2014-09-01"); c = d.Close
    pos = (c > c.rolling(n).mean()).astype(float).shift(1).fillna(0)
    r = pos * c.pct_change().fillna(0) - pos.diff().abs().fillna(0) * cost
    return r.rename("BTC_TREND"), "daily return, 1x notional"


def build():
    out, units = {}, {}
    with step("edges.build") as s:
        for f in (noise_nq, noise_es, odte_qqq, lambda: ibs_rsi2("QQQ"), lambda: overnight("GLD"),
                  lambda: overnight("SLV"), btc_trend):
            ser, u = f(); out[ser.name] = ser; units[ser.name] = u
        spy = _yf("SPY"); out["SPY_HOLD"] = spy.Close.pct_change().rename("SPY_HOLD"); units["SPY_HOLD"] = "benchmark"
        # business day calendar; crypto weekend returns are folded into Monday
        cal = pd.bdate_range("1999-01-04", max(v.index.max() for v in out.values()))
        raw = {}
        for k, v in out.items():
            v = v.sort_index()
            if k == "BTC_TREND":
                v = (1 + v).groupby(cal[cal.searchsorted(v.index).clip(0, len(cal) - 1)]).prod() - 1
            raw[k] = v.reindex(cal)
        raw = pd.DataFrame(raw)
        # each edge lives only between its first and last observation; zero on no trade days inside
        for k in raw:
            v = out[k]; lo, hi = v.index.min(), v.index.max()
            raw.loc[(raw.index >= lo) & (raw.index <= hi), k] = raw.loc[(raw.index >= lo) & (raw.index <= hi), k].fillna(0.0)
        scaled = raw.copy()
        for k in raw:
            vol = raw[k].std() * np.sqrt(252)
            scaled[k] = raw[k] / vol * TARGET_VOL
        raw.to_parquet(os.path.join(DATA, "edges_raw.parquet")); scaled.to_parquet(os.path.join(DATA, "edges.parquet"))
        pd.Series(units).to_json(os.path.join(DATA, "edges_units.json"))
        s["edges"] = list(raw.columns); s["rows"] = len(raw)
    return raw, scaled


def stats(scaled):
    rows = []
    for k in scaled:
        v = scaled[k].dropna()
        if len(v) < 100: continue
        h = len(v) // 2; a, b = v.iloc[:h], v.iloc[h:]
        sr = lambda x: x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else np.nan
        dd = ((1 + v).cumprod() / (1 + v).cumprod().cummax() - 1).min()
        rows.append({"edge": k, "start": v.index[0].date(), "end": v.index[-1].date(), "years": round(len(v) / 252, 1),
                     "active days %": round(100 * (v != 0).mean(), 1), "Sharpe": round(sr(v), 2),
                     "Sharpe 1st half": round(sr(a), 2), "Sharpe 2nd half": round(sr(b), 2),
                     "t": round(v.mean() / v.std() * np.sqrt(len(v)), 2), "worst day (sd)": round(v.min() / v.std(), 1),
                     "maxDD at 10% vol": f"{100*dd:.0f}%"})
    return pd.DataFrame(rows).set_index("edge")


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    raw, scaled = build()
    st = stats(scaled); print(st.to_string()); st.to_csv(os.path.join(DATA, "edge_stats.csv"))
    common = scaled.dropna()
    print(f"\ncorrelation on common days {common.index[0].date()} to {common.index[-1].date()} ({len(common)} days)")
    print(common.corr().round(2).to_string())
