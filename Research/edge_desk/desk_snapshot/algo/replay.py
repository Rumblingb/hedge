"""Walk forward replay: run the genie's own condition functions on each of the last 252 trading days, using only data up to that day,
and write the would trades (already priced) into the same journals with source=replay.

The genie conditions are called unchanged. ReplayCtx stands in for the live Ctx and cuts every price series at the replay day, so a
condition cannot see the future (tests/test_living.py checks this on a synthetic series). Results are priced afterwards from the full
history, exactly as the paper journal prices forward rows (close `h` sessions on, dips use the next open, after the ladder's cost).
Forward rows always win: a replay row is never written over a forward row, and a forward row replaces a replay row for the same day.
Not replayed: NOISE_NQ (own journal), ODTE_QQQ (options, dollars), MONDAY_PM_REBOUND (needs intraday bars).

Run: python3 -m algo.replay [--edges A,B] [--days 252]      (a few minutes for all edges: use nohup)
"""
from __future__ import annotations
import json, os, sys, time
from datetime import date, datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, harness, ladder, genie_edges as E

NY, UTC, UK = ZoneInfo("America/New_York"), ZoneInfo("UTC"), ZoneInfo("Europe/London")
REPLAY_EDGES = ["IBS_QQQ", "BTC_TREND", "SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP", "VIX_JUMP_QQQ", "BTC_DROP10_BOUNCE", "SHORT_VOL_GATE",
                "OPEX_WED", "TURN_OF_MONTH", "FUT_TREND", "MOM_12_1", "EARNINGS_GAP_CONT"]
OPEN_EXIT = ("SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP")        # close to next open


class ReplayCtx(E.Ctx):
    """The live Ctx with every data call cut at `asof` (the replay day, evaluated as if 18:00 New York time after that close)."""
    def __init__(self, asof: date, get, closes: pd.DataFrame | None = None):
        super().__init__(datetime(asof.year, asof.month, asof.day, 18, 0, tzinfo=NY).astimezone(UTC))
        self.asof, self._get, self._many = asof, get, closes

    def px(self, sym, period="1y", interval="1d"):
        if interval != "1d": raise ValueError("replay has daily data only")
        d = self._get(sym); d = d[d.index <= pd.Timestamp(self.asof)]
        if d.empty: raise ValueError(f"no data for {sym} by {self.asof}")
        return d

    def closes(self, tickers, period="2y"):
        c = self._many[[t for t in tickers if t in self._many.columns]]
        return c[c.index <= pd.Timestamp(self.asof)].dropna(how="all")


def universe_closes() -> pd.DataFrame:
    """Close prices of the 62 name universe plus SPY, cached 12 hours."""
    p = os.path.join(harness.cache_dir(), "universe_closes.parquet")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 12 * 3600: return pd.read_parquet(p)
    import yfinance as yf
    c = yf.download(list(E.EARN_UNIVERSE) + ["SPY"], period="5y", auto_adjust=True, progress=False)["Close"].dropna(how="all"); c.to_parquet(p); return c


def synthetic_state(asof: date, get) -> dict:
    """Just enough state for the conditions and the regime tags, from data up to asof."""
    ts = pd.Timestamp(asof); cut = lambda s: get(s).Close[get(s).index <= ts]
    vix, v3, ndx = cut("^VIX"), cut("^VIX3M"), cut("^NDX"); v = float(vix.iloc[-1]); ratio = float(v / v3.iloc[-1]) if len(v3) else 1.0
    bull = bool(len(ndx) > 200 and ndx.iloc[-1] > ndx.rolling(200).mean().iloc[-1])
    return {"as_of": str(asof), "vol": {"vix": round(v, 2), "vix_term_ratio": round(ratio, 3)}, "events_this_week": [],
            "buckets": {"vol_regime": "panic" if v >= 40 else "high" if v >= 25 else "normal" if v >= 15 else "calm", "trend_regime": "bull" if bull else "bear",
                        "rates_shock": False, "oil_shock": False, "vix_backwardation": ratio > 1.0}}


def _series(sym, field, get, uni):
    if sym in E.EARN_UNIVERSE and sym in uni.columns and field == "Close": return uni[sym].dropna()      # SPY and QQQ use their own cached history
    return get(journal.yahoo(sym))[field]


def price_and_record(edge, spec, legs, tags, get, uni) -> int:
    """Price each leg from the full history and write it as a replay row. Legs without a known exit yet are skipped."""
    bt, n = spec["bt"], 0
    for sym, side, px, d in legs:
        try:
            i = _series(sym, "Close", get, uni).index.get_loc(pd.Timestamp(d))
            if edge in OPEN_EXIT:
                o, c = _series(sym, "Open", get, uni), _series(sym, "Close", get, uni); j = i + 1
                if j >= len(o): continue
                ex_d, ex_p = o.index[j], float(o.iloc[j])
            else:
                c = _series(sym, "Close", get, uni); j = i + int(bt["h"])
                if j >= len(c): continue
                ex_d, ex_p = c.index[j], float(c.iloc[j])
            res = (ex_p / float(px) - 1) * 1e4 * (1 if side == "long" else -1) - float(bt["cost_bp"])
            n += journal.record_settled(edge, d, sym, side, px, bt["h"], bt["cost_bp"], tags, ex_d.date(), ex_p, res, source="replay")
        except Exception: continue
    return n


def run_day(asof: date, edges, get, uni, write=True):
    """Evaluate the edges as of `asof` using data up to asof only. Returns {edge: [(symbol, side, price, date), ...]} and writes replay rows."""
    from algo import genie
    cx = ReplayCtx(asof, get, uni); st = synthetic_state(asof, get); tags = journal.regime_tags(st); out = {}
    for name in edges:
        spec = E.REGISTRY[name]
        try: r = spec["cond"](st, cx); fire, side, reason = r[:3]; x = r[3] if len(r) > 3 else {}
        except Exception: continue
        if not fire or side not in ("long", "short", "book") or x.get("record") is False or not spec.get("bt"): continue
        try: legs = genie._would_trades({"name": name, "extra": x, "side": side}, cx)
        except Exception: continue
        out[name] = legs
        if write: price_and_record(name, spec, legs, tags, get, uni)
    return out


def run(edges=None, days=252):
    edges = edges or REPLAY_EDGES; cache: dict = {}
    get = lambda s: cache.setdefault(s, harness.load_daily(s))
    uni = universe_closes(); spy = get("SPY"); last = journal.last_complete("SPY")
    dates = [d.date() for d in spy.index[spy.index <= pd.Timestamp(last)][-days:]]
    t0 = time.time(); before = {e: len(journal.load(e)) for e in edges}
    for k, d in enumerate(dates):
        run_day(d, edges, get, uni)
        if time.time() - t0 > 3000: break
    rep = {"generated_uk": datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"), "days": len(dates), "first": str(dates[0]), "last": str(dates[-1]), "edges": {}}
    print(f"REPLAY {len(dates)} sessions {dates[0]} to {dates[-1]}, data up to each day only, {time.time() - t0:.0f}s")
    for e in edges:
        s = ladder.stats(e, "replay"); rep["edges"][e] = s
        print(f"  {e:19s} replay rows {s['n']:4d}  mean {s['mean'] if s['mean'] is not None else 'n/a':>7} bp  total {s['cum']:+8.0f} bp")
    json.dump(rep, open(os.path.join(journal.data_dir(), f"replay_report_{datetime.now(UK):%Y%m%d}.json"), "w"), indent=1)
    return rep


if __name__ == "__main__":
    a = sys.argv[1:]; ed = a[a.index("--edges") + 1].split(",") if "--edges" in a else None
    run(ed, int(a[a.index("--days") + 1]) if "--days" in a else 252)
