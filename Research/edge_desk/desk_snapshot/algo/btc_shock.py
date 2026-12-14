"""BTC_SHOCK_FOLLOW_24H: follow a 3 sigma hourly BTC move for 24 hours. Status WATCH, label POST_HOC_LEAD. Forward only. Paper only, no orders, no broker, no keys.

POST_HOC_LEAD means exactly this: the cloud study (Binance, 2021 to Sep 2026, +0.25 percent net per trade, positive every year, last 2 years +0.19 percent) looked at the data, and the SIGN
(follow, not fade) was chosen after seeing it. It is a lead to be tested forward, not a tested edge. This desk claims NO replay and NO backtest for it. Nothing in this file prices history.

Forward capture, every evening (python3 -m algo.living daily, step fwdrules). A daily step cannot write a separate intent for every hourly signal, so it writes a STANDING WINDOW INTENT: the frozen
rule is applied mechanically to hourly bars whose entry open lies in a 24 hour window that starts after the intent was written (the first signal bar starts after the write time too).
Windows tile day after day. After a window and any trade in it have finished, Yahoo hourly bars are replayed through signals() for that window only: one outcome line, and when a trade happened
one journal row with source intent. A day the desk did not run leaves a gap in which no entry is allowed (never filled in afterwards). One position at a time across windows.
"""
from __future__ import annotations
import hashlib, json, math
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE, SYMBOL = "BTC_SHOCK_FOLLOW_24H", "BTC-USD"
LABEL = "POST_HOC_LEAD"
UTC, UK = timezone.utc, ZoneInfo("Europe/London")
SIGMA_BARS, K_SIGMA, HOLD_H, COST_SIDE = 720, 3.0, 24, 0.0006

SPEC_TEXT = """BTC_SHOCK_FOLLOW_24H frozen spec v1 (8 Oct 2026). Label POST_HOC_LEAD: the sign (follow, not fade) was chosen after seeing cloud data. Forward only, paper only.
Data: BTC-USD hourly bars (yfinance). Return of a completed hourly bar = ln(close / previous close).
sigma = the sample standard deviation (n minus 1) of the 720 hourly log returns that END just before the current bar (the current bar is excluded). All 720 must exist.
Signal: when an hourly bar completes, if its return is above +3 sigma go long, if below -3 sigma go short. Enter at the open of the next hourly bar.
Hold 24 hours: exit at the open of the bar that starts exactly 24 hours after the entry bar. One position at a time: a signal while a position is open is ignored.
Costs: 0.06 percent per side (0.12 percent round trip), result = side x (exit / entry - 1) - 0.0012.
Cloud reference, NOT desk evidence: Binance 2021 to Sep 2026, +0.25 percent net per trade, positive every year, last 2 years +0.19 percent, sign chosen after seeing the data.
"""
SPEC_SHA256 = hashlib.sha256(SPEC_TEXT.encode()).hexdigest()


# ------------------------------------------------------------------ data
def fetch_hourly(symbol: str = SYMBOL) -> pd.DataFrame:
    """Yahoo hourly bars for the last 60 days (about 1440 bars), UTC index. Tests replace this function."""
    import yfinance as yf
    d = yf.download(symbol, period="60d", interval="1h", auto_adjust=False, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d[["Open", "High", "Low", "Close"]].dropna()


def prep(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy(); d.columns = [str(c).lower() for c in d.columns]
    ix = pd.DatetimeIndex(d.index); ix = ix.tz_localize("UTC") if ix.tz is None else ix.tz_convert("UTC")
    d.index = ix.floor("h"); d = d[~d.index.duplicated()].sort_index()
    return d[["open", "close"]].astype(float).dropna()


def _now(now):
    now = now or datetime.now(UTC); return now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)


# ------------------------------------------------------------------ the frozen rule
def signals(df: pd.DataFrame, now: datetime | None = None) -> pd.DataFrame:
    """One row per hourly bar that fired: bar (the signal bar start), side, ret, sigma, entry_at (= bar + 1h). Only completed bars (bar + 1h <= now) can fire."""
    d = prep(df); full = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="h")) if len(d) else d
    c = full["close"]; r = np.log(c / c.shift(1))
    sigma = r.shift(1).rolling(SIGMA_BARS, min_periods=SIGMA_BARS).std(ddof=1)             # the 720 returns before the current bar, current bar excluded
    side = pd.Series(0, index=full.index); side[r > K_SIGMA * sigma] = 1; side[r < -K_SIGMA * sigma] = -1
    out = pd.DataFrame({"side": side, "ret": r, "sigma": sigma}); out = out[out["side"] != 0].copy()
    out["entry_at"] = out.index + pd.Timedelta(hours=1)
    if now is not None: out = out[out["entry_at"] <= pd.Timestamp(_now(now))]
    out.index.name = "bar"; return out


def trades(df: pd.DataFrame, start, end, busy_until=None, now: datetime | None = None) -> list:
    """The trades the frozen rule takes with entry opens in [start, end), one at a time, none before busy_until. A trade whose exit bar is not in the data yet comes back with exit_at set and result None."""
    d = prep(df); sig = signals(df, now); out, free = [], pd.Timestamp(busy_until) if busy_until is not None else None
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    for bar, s in sig.iterrows():
        e = s["entry_at"]
        if e < start or e >= end or (free is not None and e < free) or e not in d.index: continue
        x = e + pd.Timedelta(hours=HOLD_H); ep = float(d.loc[e, "open"]); xp = float(d.loc[x, "open"]) if x in d.index else None
        res = None if xp is None else int(s["side"]) * (xp / ep - 1.0) - 2 * COST_SIDE
        out.append({"signal_bar": bar, "side": int(s["side"]), "ret": float(s["ret"]), "sigma": float(s["sigma"]), "entry_at": e, "exit_at": x, "entry": ep, "exit": xp, "result": res,
                    "bp": None if res is None else round(res * 1e4, 2)}); free = x
    return out


# ------------------------------------------------------------------ the standing window intent
def evening(now: datetime | None = None) -> dict:
    now = _now(now); out = {"written": 0, "refused": [], "note": ""}
    first_bar = pd.Timestamp(now + timedelta(minutes=5)).ceil("h"); start = first_bar + pd.Timedelta(hours=1); end = start + pd.Timedelta(hours=HOLD_H)
    iid = f"{RULE}|{start:%Y%m%dT%H}Z"
    row = {"intent_id": iid, "rule": RULE, "rule_sha256": SPEC_SHA256, "label": LABEL, "written_at": now.isoformat(timespec="seconds"), "symbol": SYMBOL, "decision": "trade",
           "window_start": start.isoformat(), "window_end": end.isoformat(), "earliest_fill_at": start.isoformat(), "planned_session": f"{start:%Y-%m-%d}",
           "fill_basis": "open of the hourly bar after a completed hourly bar whose return is beyond 3 sigma (720 bar sigma, current bar excluded); entry opens in [window_start, window_end)",
           "side_conditions": "long above +3 sigma, short below -3 sigma, one position at a time", "exit": "open of the bar 24 hours after the entry bar", "costs": "0.06 percent per side",
           "note": "POST_HOC_LEAD: the sign was chosen after seeing data. Forward only, no replay claimed."}
    r = PI.write(RULE, [row], now); out["written"] = r["written"]; out["refused"] = r["refused"]
    out["note"] = f"standing window {start:%a %d %b %H:%M}Z to {end:%a %d %b %H:%M}Z" + (" already written" if r["duplicate"] else "")
    return out


def _entry_day(e: pd.Timestamp) -> str:
    """The journal's date for a crypto entry: the UTC date, except that an entry at exactly 00:00 UTC belongs to the previous day (journal.is_forward)."""
    d = e.date()
    return str(d - timedelta(days=1)) if e.time() == time(0) else str(d)


def settle(now: datetime | None = None, fetch=None) -> dict:
    now = _now(now); res = {"priced": 0, "no_signal": 0, "trades": 0, "lost": 0, "waiting": 0}
    outs = {o["intent_id"]: o for o in PI.outcomes(RULE)}; intents = sorted(PI.load(RULE), key=lambda i: i["window_start"])
    todo = [i for i in intents if i["intent_id"] not in outs]
    if not todo: return res
    try: df = fetch(SYMBOL) if fetch else fetch_hourly()
    except Exception as e: res["waiting"] = len(todo); res["note"] = f"no hourly data ({type(e).__name__})"; return res
    d = prep(df); stamp = now.isoformat(timespec="seconds"); busy = None
    for o in outs.values():
        if o.get("exit_at"): busy = max(filter(None, [busy, pd.Timestamp(o["exit_at"])]))
    covered = None
    for it in intents:
        ws, we = pd.Timestamp(it["window_start"]), pd.Timestamp(it["window_end"])
        if it["intent_id"] in outs:
            covered = max(filter(None, [covered, we])); continue
        if pd.Timestamp(now) < we + pd.Timedelta(minutes=5): res["waiting"] += 1; break
        lo = ws if covered is None else max(ws, covered)                       # overlapping windows: the earlier intent owns the overlap
        need_hist = lo - pd.Timedelta(hours=SIGMA_BARS + 2)
        if not len(d) or d.index[0] > need_hist or d.index[-1] < we - pd.Timedelta(hours=1):
            PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "data_unavailable", "note": "the hourly bars needed for this window are no longer held: not priced, not evidence", "logged_at": stamp}); res["lost"] += 1
            covered = max(filter(None, [covered, we])); continue
        tr = trades(df, lo, we, busy, now)
        if tr and tr[0]["result"] is None and pd.Timestamp(now) < tr[0]["exit_at"] + pd.Timedelta(minutes=5): res["waiting"] += 1; break       # the trade is still open
        covered = max(filter(None, [covered, we])); res["priced"] += 1
        if not tr or tr[0]["result"] is None:
            if tr: PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "data_unavailable", "note": "the exit bar is missing from the data", "logged_at": stamp, "entry_at": str(tr[0]["entry_at"]), "exit_at": str(tr[0]["exit_at"])}); res["lost"] += 1; busy = tr[0]["exit_at"]
            else: PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "no_signal", "logged_at": stamp}); res["no_signal"] += 1
            continue
        t = tr[0]; busy = t["exit_at"]; w = datetime.fromisoformat(it["written_at"]); rec = {"intent_id": it["intent_id"], "status": "traded", "logged_at": stamp, "label": LABEL, "side": t["side"], "entry_at": str(t["entry_at"]),
                                                                                              "exit_at": str(t["exit_at"]), "entry": t["entry"], "exit": t["exit"], "ret": t["ret"], "sigma": t["sigma"], "bp": t["bp"]}
        if w >= t["entry_at"].to_pydatetime(): rec.update(status="entry_before_intent", note="not counted"); PI.add_outcome(RULE, rec); continue
        ok = journal.record_intent_result(RULE, {"edge": RULE, "date": _entry_day(t["entry_at"]), "symbol": SYMBOL, "side": "long" if t["side"] > 0 else "short", "entry_price": round(t["entry"], 4), "horizon_days": 1,
                                                 "cost_bp": round(2 * COST_SIDE * 1e4, 2), "regime_tags": json.dumps({"label": LABEL, "shock_ret": round(t["ret"], 5), "sigma": round(t["sigma"], 6), "window": it["intent_id"]}),
                                                 "exit_date": str(t["exit_at"].date()), "exit_price": round(t["exit"], 4), "result_bp": t["bp"], "source": "intent", "recorded_at": it["written_at"],
                                                 "entry_at": t["entry_at"].isoformat(), "intent_id": it["intent_id"]})
        rec["journal_row"] = bool(ok); res["trades"] += int(ok); PI.add_outcome(RULE, rec)
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: settle finished windows first, then write the next window. One download."""
    df = None
    def once(sym):
        nonlocal df
        if df is None: df = fetch(sym) if fetch else fetch_hourly(sym)
        return df
    st = settle(now, once); ev = evening(now); ok, n = PI.verify_chain(RULE)
    return {"settle": st, "evening": ev, "chain_ok": ok, "intents": n}
