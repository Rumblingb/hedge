"""Market state vector: the "physical state" of the market today, from free data.

Each item has a value and a bucket. State is CONTEXT ONLY for sizing until a test shows a state
bucket changes an edge's results out of sample (desk/PROTOCOL.md). Tested so far: VIX regime and
ES agreement as filters on the noise trade did not help.

Run: python3 -m algo.state      (prints and writes algo/data/state_YYYYMMDD.json)
"""
from __future__ import annotations
import json, os, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo.log import step

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
UK, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")


def _closes(syms, period="2y"):
    import yfinance as yf
    d = yf.download(syms, period=period, auto_adjust=True, progress=False)["Close"]
    return d.ffill()


def calendar_week():
    """High impact US events this week from the ForexFactory weekly feed, in UK time."""
    req = urllib.request.Request("https://nfs.faireconomy.media/ff_calendar_thisweek.json", headers={"User-Agent": "EdgeDesk"})
    ev = json.loads(urllib.request.urlopen(req, timeout=10).read())
    out = []
    for e in ev:
        if e.get("country") == "USD" and e.get("impact") == "High":
            t = pd.Timestamp(e["date"]).tz_convert(UK)
            out.append({"at": t.isoformat(), "uk": t.strftime("%a %d %b %H:%M"), "event": e["title"], "forecast": e.get("forecast"), "previous": e.get("previous")})
    return out


def build():
    with step("state.build") as S:
        c = _closes(["^VIX", "^VIX3M", "^NDX", "^GSPC", "^TYX", "^TNX", "CL=F", "DX-Y.NYB", "GC=F", "BTC-USD"])
        last = c.iloc[-1]
        def pct_rank(s, n=252): s = s.dropna().iloc[-n:]; return float((s < s.iloc[-1]).mean())
        ndx, spx = c["^NDX"].dropna(), c["^GSPC"].dropna()
        st = {
            "as_of": str(c.index[-1].date()),
            "vol": {"vix": round(last["^VIX"], 2), "vix_1y_pct_rank": round(pct_rank(c["^VIX"]), 2),
                    "vix_term_ratio": round(last["^VIX"] / last["^VIX3M"], 3),
                    "ndx_20d_realised": round(float(np.log(ndx).diff().iloc[-20:].std() * np.sqrt(252)), 3)},
            "trend": {"ndx_vs_200d": round(float(ndx.iloc[-1] / ndx.rolling(200).mean().iloc[-1] - 1), 4),
                      "ndx_off_high": round(float(ndx.iloc[-1] / ndx.max() - 1), 4),
                      "spx_vs_200d": round(float(spx.iloc[-1] / spx.rolling(200).mean().iloc[-1] - 1), 4)},
            "rates": {"us30y": round(last["^TYX"], 3), "us30y_20d_change_bp": round(float(100 * c["^TYX"].diff(20).iloc[-1]), 1),
                      "us30y_at_1y_high": bool(c["^TYX"].iloc[-1] >= c["^TYX"].iloc[-252:].max() - 1e-9), "us10y": round(last["^TNX"], 3)},
            "macro": {"wti": round(last["CL=F"], 2), "wti_20d_pct": round(float(100 * c["CL=F"].pct_change(20).iloc[-1]), 1),
                      "dxy_20d_pct": round(float(100 * c["DX-Y.NYB"].pct_change(20).iloc[-1]), 2),
                      "gold_20d_pct": round(float(100 * c["GC=F"].pct_change(20).iloc[-1]), 1),
                      "btc_vs_100d": round(float(c["BTC-USD"].iloc[-1] / c["BTC-USD"].rolling(100).mean().iloc[-1] - 1), 3)},
        }
        v = st["vol"]["vix"]
        st["buckets"] = {
            "vol_regime": "panic" if v >= 40 else "high" if v >= 25 else "normal" if v >= 15 else "calm",
            "trend_regime": "bull" if st["trend"]["ndx_vs_200d"] > 0 else "bear",
            "rates_shock": abs(st["rates"]["us30y_20d_change_bp"]) >= 25,
            "oil_shock": abs(st["macro"]["wti_20d_pct"]) >= 15,
            "vix_backwardation": st["vol"]["vix_term_ratio"] > 1.0,
        }
        st["playbook_flags"] = {"VIX_above_40_panic_buy": v >= 40,
                                "stretched_high_watch": st["trend"]["ndx_off_high"] > -0.01 and st["trend"]["ndx_vs_200d"] > 0.10}
        try:
            st["events_this_week"] = calendar_week()
        except Exception as e:
            st["events_this_week"] = f"calendar unavailable: {e}"
        st = json.loads(json.dumps(st, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
        json.dump(st, open(os.path.join(DATA, f"state_{datetime.now(UK):%Y%m%d}.json"), "w"), indent=1)
        S["as_of"] = st["as_of"]
    return st


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
