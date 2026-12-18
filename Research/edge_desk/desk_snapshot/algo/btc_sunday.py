"""BTC_SUNDAY_REOPEN (WATCH). PAPER ONLY: no orders, no broker, no keys.

Rule: if BTC moved at least 0.5 percent from Friday 21:00 UK (CME close) to Sunday 23:00 UK (CME reopen), trade in the direction of that weekend
move at the Sunday 23:00 UK reopen, stop 1.5 percent from the entry, exit at 05:00 UK Monday. Research found +$27 per MBT on spot (P 0.96) but only
P 0.71 on real CME data, so this stays WATCH until forward rows say otherwise.

Prices are Yahoo BTC-USD hourly bars (spot, 24/7). Entry is the OPEN of the 23:00 UK bar, the stop is checked on the highs and lows of the bars from
23:00 to 04:00 (including the entry bar, stop first), the exit is the OPEN of the 05:00 UK Monday bar. Cost is 5bp a side (thin reopen, assumption).

  python3 -m algo.btc_sunday             journal the latest finished weekends (source paper, deduped) and print the backtest on the Yahoo hourly history
  python3 -m algo.btc_sunday backtest    backtest only (about 2 years of hourly bars, so a small sample)
"""
from __future__ import annotations
import json, math, os, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

UK, UTC = ZoneInfo("Europe/London"), ZoneInfo("UTC")
EDGE, SYMBOL = "BTC_SUNDAY_REOPEN", "BTC/USD"
MOVE_MIN, STOP_PCT, COST_BP_SIDE = 0.005, 0.015, 5.0


def _uk(d: date, h: int) -> pd.Timestamp:
    return pd.Timestamp(datetime(d.year, d.month, d.day, h, 0, tzinfo=UK)).tz_convert("UTC")


def _prep(h: pd.DataFrame) -> pd.DataFrame:
    h = h.copy(); h.columns = [c[0] if isinstance(c, tuple) else c for c in h.columns]
    idx = pd.DatetimeIndex(h.index); h.index = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    return h[~h.index.duplicated()].sort_index()


def weekend(h: pd.DataFrame, sunday: date) -> dict | None:
    """The trade for one weekend (dict) or a dict with trade False, or None when the bars are missing."""
    fri = sunday - timedelta(days=2); mon = sunday + timedelta(days=1)
    t0, t1, t2 = _uk(fri, 21), _uk(sunday, 23), _uk(mon, 5)
    if t0 not in h.index or t1 not in h.index or t2 not in h.index: return None
    o0, o1 = float(h.at[t0, "Open"]), float(h.at[t1, "Open"]); move = o1 / o0 - 1
    if not (math.isfinite(move)) or abs(move) < MOVE_MIN: return {"sunday": sunday, "move": move, "trade": False}
    side = 1 if move > 0 else -1; stop = o1 * (1 - side * STOP_PCT); w = h[(h.index >= t1) & (h.index < t2)]; exit_px, why = float(h.at[t2, "Open"]), "time"
    for ts, r in w.iterrows():
        if side > 0 and float(r["Low"]) <= stop: exit_px, why = min(stop, float(r["Open"])), "stop"; break
        if side < 0 and float(r["High"]) >= stop: exit_px, why = max(stop, float(r["Open"])), "stop"; break
    gross = side * (exit_px / o1 - 1) * 1e4
    return {"sunday": sunday, "monday": mon, "move": move, "trade": True, "side": side, "entry": o1, "exit": exit_px, "why": why, "gross_bp": gross,
            "result_bp": gross - 2 * COST_BP_SIDE, "cost_bp": 2 * COST_BP_SIDE}


def weekends(h: pd.DataFrame) -> list[dict]:
    h = _prep(h); out = []
    days = sorted({t.astimezone(UK).date() for t in h.index if t.astimezone(UK).weekday() == 6})
    for s in days:
        r = weekend(h, s)
        if r is not None: out.append(r)
    return out


def backtest(h: pd.DataFrame) -> dict:
    tr = [w for w in weekends(h) if w["trade"]]; x = np.array([w["result_bp"] for w in tr])
    if len(x) < 2: return {"weekends": len(weekends(h)), "n": len(x), "mean_bp": None, "sd_bp": None}
    se = x.std(ddof=1) / math.sqrt(len(x))
    return {"weekends": len(weekends(h)), "n": int(len(x)), "mean_bp": round(float(x.mean()), 2), "sd_bp": round(float(x.std(ddof=1)), 2), "t": round(float(x.mean() / se), 2),
            "win": round(float((x > 0).mean()), 3), "stops": int(sum(w["why"] == "stop" for w in tr)), "first": str(tr[0]["sunday"]), "last": str(tr[-1]["sunday"])}


def weekend_state(h: pd.DataFrame, now_uk: datetime) -> dict:
    """For the genie: the latest weekend whose reopen has passed. phase live = between Sunday 23:00 and Monday 05:00 UK (the trade would be on now)."""
    h = _prep(h); now = pd.Timestamp(now_uk).tz_convert("UTC"); d = now_uk.astimezone(UK).date()
    while True:
        s = d - timedelta(days=(d.weekday() - 6) % 7)             # the Sunday on or before d
        if _uk(s, 23) <= now: break
        d = s - timedelta(days=1)
    t1, t2 = _uk(s, 23), _uk(s + timedelta(days=1), 5)
    r = weekend_partial(h, s)
    return {**r, "sunday": s, "phase": "live" if t1 <= now < t2 else "done"}


def weekend_partial(h, sunday) -> dict:
    fri = sunday - timedelta(days=2); t0, t1 = _uk(fri, 21), _uk(sunday, 23)
    if t0 not in h.index or t1 not in h.index: return {"move": None, "trade": False, "side": 0}
    move = float(h.at[t1, "Open"]) / float(h.at[t0, "Open"]) - 1; tr = abs(move) >= MOVE_MIN
    return {"move": move, "trade": bool(tr), "side": (1 if move > 0 else -1) if tr else 0, "entry": float(h.at[t1, "Open"])}


def fetch_hourly(period: str = "730d") -> pd.DataFrame:
    """Yahoo BTC-USD hourly bars. Tests replace this function."""
    import yfinance as yf
    d = yf.download("BTC-USD", period=period, interval="1h", auto_adjust=False, progress=False)
    if d is None or not len(d): raise ValueError("no Yahoo hourly BTC data")
    return _prep(d)


def paper(now: datetime | None = None, fetch=None, keep: int = 2) -> dict:
    """Journal the latest `keep` finished weekends (source paper). Rerunning changes nothing (deduped on edge, date, symbol)."""
    from algo import journal
    now = now or datetime.now(UK); h = _prep(fetch() if fetch else fetch_hourly("60d"))
    t_now = pd.Timestamp(now).tz_convert("UTC"); rows = 0; seen = []
    fin = [x for x in weekends(h) if "monday" not in x or _uk(x["monday"], 5) <= t_now]      # finished weekends only (no trade ones carry no monday)
    for w in [x for x in fin[-keep:] if x.get("trade")]:
        seen.append(str(w["sunday"]))
        rows += bool(journal.record_settled(EDGE, str(w["sunday"]), SYMBOL, "long" if w["side"] > 0 else "short", w["entry"], 0, w["cost_bp"],
                                            {"weekend_move_pct": round(100 * w["move"], 2), "exit": w["why"]}, str(w["monday"]), w["exit"], w["result_bp"], source="paper"))
    return {"rows": rows, "weekends": seen}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    h = fetch_hourly("730d"); bt = backtest(h); print("backtest on Yahoo hourly:", json.dumps(bt))
    if argv[:1] == ["backtest"]: return 0
    r = paper(fetch=lambda: h); print(f"{EDGE} paper journal: {r['rows']} new rows, weekends {', '.join(r['weekends']) or 'none with a trade'}"); return 0


if __name__ == "__main__":
    sys.exit(main())
