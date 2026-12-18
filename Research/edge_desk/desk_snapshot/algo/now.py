"""The NOW sheet: where the market is against the last days and what the opening did, in plain words. Read only.

Paper and information only. It sends no order, reads no broker and never creates ARMED. It is a sheet for a person to read
before a manual trade and for the paper rules to be checked against.

Data: the London Strategic Edge vault (live, about 12 seconds behind on 11 Oct 2026), 1 minute bars, key loaded from the
environment by /Users/brain/lse-edge/lse.py. QQQ carries the multi day context for NQ and SPY for ES, because the ETF bars are
complete and have no contract rolls; the vault's NQ.F and ES.F minute bars have holes on about half of recent sessions.
The readings quote desk/journal/2026-10-11-1600.md (run_wave_open.py). Nothing here is a proven edge.

Run: python3 -m algo.now            writes desk/NOW.md and prints it
"""
from __future__ import annotations
import os, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UTC, UK, NY = timezone.utc, ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
PAIRS = {"NQ": "QQQ", "ES": "SPY"}
CONTEXT_DAYS = (2, 5, 10, 21)
STEP = {"1m": timedelta(minutes=1), "1d": timedelta(days=1)}


def fetch_minutes(symbol: str, start: datetime, end: datetime, timeframe: str = "1m") -> pd.DataFrame:
    """Bars from the vault (1m by default, 1d for the volatility rank), UTC index, columns open high low close volume. Empty frame when nothing comes back."""
    sys.path.insert(0, "/Users/brain/lse-edge")
    import lse
    out, cur = [], start.strftime("%Y-%m-%dT%H:%M:%S")
    while True:
        rows = lse._get("candles", symbol=symbol, timeframe=timeframe, start=cur, end=end.strftime("%Y-%m-%dT%H:%M:%S"))
        if not isinstance(rows, list) or not rows: break
        out.extend(rows)
        if len(rows) < 5000: break
        cur = (pd.Timestamp(rows[-1]["ts"]) + STEP[timeframe]).strftime("%Y-%m-%dT%H:%M:%S")
    if not out: return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    d = pd.DataFrame(out); d["ts"] = pd.to_datetime(d["ts"], utc=True)
    return d.drop_duplicates("ts").set_index("ts").sort_index()[["open", "high", "low", "close", "volume"]]


def regular(d: pd.DataFrame) -> pd.DataFrame:
    """Keep the regular session, 09:30 to 16:00 New York, and add the session date and the minute of the session."""
    et = d.index.tz_convert(NY); m = et.hour * 60 + et.minute - 570; keep = (m >= 0) & (m < 390) & (et.dayofweek < 5)
    x = d[keep].copy(); x["date"] = et[keep].date; x["m"] = m[keep]
    return x


def zone(p: float) -> str:
    if p != p: return "unknown"
    return "LOW" if p < 1 / 3 else ("HIGH" if p > 2 / 3 else "MID")


def read(bars: pd.DataFrame, now: datetime, daily: pd.DataFrame | None = None) -> dict:
    """Everything the sheet says about one ETF, from its 1 minute bars (and daily bars for the one year volatility rank). Uses only bars that had closed by `now`."""
    r = regular(bars[bars.index + timedelta(minutes=1) <= now]); out: dict = {"ok": False}
    if r.empty: return out
    g = r.groupby("date"); D = pd.DataFrame({"o": g["open"].first(), "h": g["high"].max(), "l": g["low"].min(), "c": g["close"].last(), "n": g["m"].size()})
    today = now.astimezone(NY).date(); live = today in D.index
    hist = D[(D.index < today) & (D["n"] >= 370)]
    if len(hist) < 22: return out
    pc = hist["c"].shift(1); tr = (np.maximum(hist["h"], pc) - np.minimum(hist["l"], pc)) / pc
    out.update({"ok": True, "live": live, "last_bar_uk": bars.index.max().tz_convert(UK).strftime("%a %d %b %H:%M"), "prev_date": str(hist.index[-1]),
                "prev_high": float(hist["h"].iloc[-1]), "prev_low": float(hist["l"].iloc[-1]), "prev_close": float(hist["c"].iloc[-1]),
                "atr20_pct": float(tr.tail(20).mean() * 100), "prev_range_vs_atr": float(tr.iloc[-1] / tr.iloc[-21:-1].mean())})
    if daily is not None and len(daily):
        dd = daily[daily.index.tz_convert(NY).date < today]; dpc = dd["close"].shift(1); tr_y = (np.maximum(dd["high"], dpc) - np.minimum(dd["low"], dpc)) / dpc
    else: tr_y = tr
    a = tr_y.rolling(20).mean().dropna()
    out["vol_rank"] = float((a.iloc[-253:-1] < a.iloc[-1]).mean() * 100) if len(a) > 120 else float("nan")
    ref = D.loc[today, "o"] if live else out["prev_close"]; out["ref"] = float(ref); out["ref_is"] = "today's open" if live else "the last close (session not open yet)"
    out["zones"] = {n: zone((ref - hist["l"].tail(n).min()) / (hist["h"].tail(n).max() - hist["l"].tail(n).min())) for n in CONTEXT_DAYS}
    if live:
        t = r[r["date"] == today]; out["minutes_in"] = int(t["m"].max()) + 1; out["minutes_missing"] = int(out["minutes_in"] - len(t))
        for W in (15, 30):
            w = t[t["m"] < W]
            if out["minutes_in"] >= W and len(w):
                mv = float(w["close"].iloc[-1] / t["open"].iloc[0] - 1)
                past = [x for x in (float(v[v["m"] < W]["close"].iloc[-1] / v["open"].iloc[0] - 1) for _, v in r[r["date"].isin(hist.index[-20:])].groupby("date") if (v["m"] < W).any())]
                out[f"first{W}"] = {"move_pct": mv * 100, "dir": "UP" if mv > 0 else ("DOWN" if mv < 0 else "FLAT"), "strong": bool(past and abs(mv) >= np.mean(np.abs(past))),
                                    "high": float(w["high"].max()), "low": float(w["low"].min())}
    return out


def notes(x: dict) -> list:
    """Plain readings. Each one quotes a tested result and says how strong it is."""
    n = []; z = x["zones"]; f15 = x.get("first15")
    if x.get("vol_rank", 0) >= 67: n.append("Volatility is HIGH. Following the opening move had no edge in high volatility (about +0.01R).")
    if x.get("prev_range_vs_atr", 0) >= 1.5: n.append("Yesterday was a big day. Following the open after a big day lost in both test halves. Do not chase the open.")
    low = [k for k in (2, 5) if z.get(k) == "LOW"]
    if low and f15:
        if f15["dir"] == "UP": n.append(f"WAVE LEAD ACTIVE (unproven): the open is in the low third of the last {' and '.join(map(str, low))} days and the first 15 minutes closed up. "
                                         "In the tests this was held long to 20:55 UK with NO tight stop: about +15bp on NQ, +6 to +11bp on ES. A stop at the 15 minute low removed the profit. Same effect as IBS; do not double up.")
        else: n.append("The open is at a multi day low but the first 15 minutes closed down. In the tests this case made about zero.")
    elif low: n.append(f"The reference price is in the low third of the last {' and '.join(map(str, low))} days. Wait for the first 15 minutes: the wave lead needs them to close up.")
    if not n: n.append("No tested reading applies. The first window alone says almost nothing about the rest of the day (rank correlation 0.04 to 0.12).")
    return n


def sheet(now: datetime | None = None, fetch=fetch_minutes) -> str:
    now = now or datetime.now(UTC); L = [f"# NOW sheet, {now.astimezone(UK).strftime('%a %d %b %Y %H:%M')} UK", "",
                                             "Paper and information only. Nothing here sends an order. No reading below is a proven edge.", ""]
    for fut, etf in PAIRS.items():
        try: x = read(fetch(etf, now - timedelta(days=75), now + timedelta(minutes=1)), now, fetch(etf, now - timedelta(days=420), now, "1d"))
        except Exception as e: L += [f"## {fut} (read through {etf})", "", f"* DATA FAILED: {type(e).__name__}. No reading.", ""]; continue
        L += [f"## {fut} (read through {etf})", ""]
        if not x["ok"]: L += ["* Not enough data for a reading.", ""]; continue
        L += [f"* Last bar {x['last_bar_uk']} UK. Session {'OPEN, ' + str(x['minutes_in']) + ' minutes in, ' + str(x['minutes_missing']) + ' missing' if x['live'] else 'not open'}.",
              f"* {etf} last session ({x['prev_date']}): high {x['prev_high']:.2f}, low {x['prev_low']:.2f}, close {x['prev_close']:.2f}. Its range was {x['prev_range_vs_atr']:.1f} times normal.",
              f"* Normal daily range {x['atr20_pct']:.2f}%. Volatility rank " + (f"{x['vol_rank']:.0f} of 100 against the last year." if x["vol_rank"] == x["vol_rank"] else "unknown (not enough daily history)."),
              f"* Where {x['ref_is']} ({x['ref']:.2f}) sits in the range of the last 2, 5, 10, 21 days: " + ", ".join(f"{k}d {v}" for k, v in x["zones"].items()) + "."]
        for W in (15, 30):
            f = x.get(f"first{W}")
            if f: L.append(f"* First {W} minutes: {f['dir']} {f['move_pct']:+.2f}% ({'strong' if f['strong'] else 'weak'} against the last 20 days), range {f['low']:.2f} to {f['high']:.2f}.")
        L += [""] + [f"* {s}" for s in notes(x)] + [""]
    L += ["Source: London Strategic Edge vault 1 minute bars. Tests behind the readings: desk/journal/2026-10-11-1600.md."]
    return "\n".join(L) + "\n"


def main() -> None:
    s = sheet(); open(os.path.join(ROOT, "desk", "NOW.md"), "w").write(s); print(s)


if __name__ == "__main__":
    main()
