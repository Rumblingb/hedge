"""GLD_DONCHIAN55: frozen rule B1|N=55|k=2 from outputs/robust/breakouts_prereg.json (Alpaca sleeve, shadow book, intents written before entry). Paper and shadow only, no orders.

The rule, copied from the prereg file (sha256 da12a6cd62aa3c31a907e88ef8457df0ac439cc04f89ce8159b1562280c3de75): Donchian N (here 55) breakout on daily full session bars, enter at the next open when the
close is above the highest high of the previous N days, chandelier exit k x ATR14 (here k = 2) below the highest high since entry on a daily close, exit at the next open. Long only, GLD, 1 bp a side.
engine() is a line for line port of run_breakouts.engine_donchian (the study), so the shadow book, the intents and the study agree on every trade.

Forward capture, every evening after the close (python3 -m algo.living daily, step fwdrules):
  * flat and the last complete close is above the 55 day high: an ENTRY intent for the next session's open, written before that open
  * long and the last complete close is below the chandelier level: an EXIT intent for the next session's open
  * the intent is priced only after that open exists. An entry plus its exit make one journal row, source intent, recorded_at = the entry intent's write time.
  * a signal found too late (the next open already passed or is within 5 minutes) is logged as MISSED and never becomes forward evidence
  * a position that was already open before capture started has no entry intent: its exit is logged but never counted as forward
Costs 1 bp per side as in the study. Registered REPLAY_ONLY: n 77, +127 bp, Holm p 0.018, best of 6 variants, a gold bull run sample.
"""
from __future__ import annotations
import json, math, os
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE, SYMBOL = "GLD_DONCHIAN55", "GLD"
N, K, ATR_N = 55, 2.0, 14
COST_BP_SIDE = 1.0
PREREG_ID = "B1|N=55|k=2"
PREREG_SHA256 = "da12a6cd62aa3c31a907e88ef8457df0ac439cc04f89ce8159b1562280c3de75"
PREREG_FILE = "outputs/robust/breakouts_prereg.json"
DEFINITION = ("Donchian N (20 or 55) breakout on daily full session bars, enter next open when the close is above the highest high of the previous N days (futures also short on the lowest low), "
              "chandelier exit k x ATR14 (k = 2 or 3) below the highest high since entry on a daily close, exit at the next open.")
NY, UK, UTC = ZoneInfo("America/New_York"), ZoneInfo("Europe/London"), timezone.utc


def arrays(df: pd.DataFrame) -> dict:
    """Open, high, low, close as float arrays plus the date index (columns may be any case)."""
    d = df.copy(); d.columns = [str(c).lower() for c in d.columns]; d = d[["open", "high", "low", "close"]].dropna(); d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    d = d[~d.index.duplicated()].sort_index()
    return {"o": d.open.to_numpy(float), "h": d.high.to_numpy(float), "l": d.low.to_numpy(float), "c": d.close.to_numpy(float), "idx": d.index}


def indicators(A: dict, n_hi: int = N) -> dict:
    h, l, c = pd.Series(A["h"]), pd.Series(A["l"]), pd.Series(A["c"])
    hh = h.rolling(n_hi).max().shift(1).to_numpy(float); pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    return {"hh": hh, "atr": tr.rolling(ATR_N).mean().to_numpy(float)}


def engine(A: dict, n_hi: int = N, k: float = K) -> dict:
    """Port of run_breakouts.engine_donchian. Returns trades [(entry_open_index, exit_open_index or None)], the state at the last bar and the pending signal for the next open."""
    o, h, c = A["o"], A["h"], A["c"]; ind = indicators(A, n_hi); hh, atr = ind["hh"], ind["atr"]; n = len(c)
    trades, pos, i, ext, e = [], 0, max(n_hi, 15), 0.0, 0
    while i < n - 1:
        if pos == 0:
            if c[i] > hh[i]: pos = 1
            if pos != 0: e = i + 1; ext = o[e]; i = e; continue
            i += 1
        else:
            ext = max(ext, h[i]); lvl = ext - k * atr[i]
            if c[i] < lvl: trades.append((e, i + 1)); pos = 0
            i += 1
    L = n - 1; st = {"pos": pos, "entry_idx": e if pos else None, "pending_entry": False, "pending_exit": False, "level": None, "ext": None, "hh": float(hh[L]) if n else None, "atr": float(atr[L]) if n else None}
    if n and L >= max(n_hi, 15):
        if pos == 0: st["pending_entry"] = bool(c[L] > hh[L])
        else:
            ext = max(ext, h[L]); lvl = ext - k * atr[L]; st["ext"], st["level"] = float(ext), float(lvl); st["pending_exit"] = bool(c[L] < lvl)
    if pos: trades.append((e, None))
    return {"trades": trades, "state": st}


def engine_sets(A: dict) -> tuple:
    """(entries, exits): the row indices whose OPEN is an entry or an exit. Causal: every decision uses rows before that open only, so cutting the data after T cannot change anything up to T."""
    tr = engine(A)["trades"]
    return {e for e, _ in tr}, {x for _, x in tr if x is not None}


# ------------------------------------------------------------------ data
def fetch_daily(symbol: str = SYMBOL) -> pd.DataFrame:
    """Whole Yahoo daily history (auto adjusted), as the study used. Tests replace this function."""
    import yfinance as yf
    d = yf.download(symbol, period="max", interval="1d", progress=False, auto_adjust=True)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d[["Open", "High", "Low", "Close"]].dropna()


def _finished(df: pd.DataFrame, now: datetime) -> pd.DataFrame:
    last = pd.Timestamp(journal.last_complete(SYMBOL, now)); d = df.copy(); d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    return d[d.index <= last]


def _next_open(L: pd.Timestamp) -> datetime:
    from algo import shadow_rules as R
    d = R.next_session(L); return datetime.combine(d, time(9, 30), NY)


# ------------------------------------------------------------------ evening intents
def evening(now: datetime | None = None, fetch=None) -> dict:
    """Write the entry or exit intent for the next open when the last complete close gave a signal. Returns what was done."""
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    df = _finished(fetch(SYMBOL) if fetch else fetch_daily(), now); out = {"signal": None, "written": 0, "missed": None, "note": ""}
    if len(df) < N + 20: out["note"] = f"only {len(df)} daily bars, no decision"; return out
    A = arrays(df); R_ = engine(A); st = R_["state"]; L = A["idx"][-1]; at = _next_open(L)
    kind = "entry" if st["pending_entry"] else "exit" if st["pending_exit"] else None
    if kind is None: out["note"] = f"no signal at the {L.date()} close ({'long' if st['pos'] else 'flat'})"; return out
    out["signal"] = kind
    if at - now < PI.LEAD:
        out["missed"] = f"{kind} signal at the {L.date()} close found too late (next open {at.astimezone(UK):%a %d %b %H:%M} UK already passed or under 5 minutes away): not forward evidence"
        PI.add_outcome(RULE, {"intent_id": f"{RULE}|{kind}|{at.date()}", "status": "missed", "note": out["missed"], "logged_at": now.isoformat(timespec="seconds")}); return out
    ref = float(A["c"][-1])
    row = {"intent_id": f"{RULE}|{kind}|{at.date()}", "rule": RULE, "kind": kind, "rule_id": PREREG_ID, "rule_sha256": PREREG_SHA256, "written_at": now.isoformat(timespec="seconds"), "symbol": SYMBOL, "side": "long",
           "earliest_fill_at": at.isoformat(timespec="seconds"), "fill_basis": "open", "planned_session": str(at.date()), "reference_date": str(L.date()), "reference_close": ref, "donchian_high_55": st["hh"], "atr14": st["atr"],
           "chandelier_level": st["level"], "highest_high_since_entry": st["ext"], "k_atr": K, "cost_bp_per_side": COST_BP_SIDE, "decision": "trade",
           "note": ("close above the highest high of the previous 55 days: buy the next open" if kind == "entry" else "close below the 2 ATR chandelier level: sell the next open")}
    r = PI.write(RULE, [row], now); out["written"] = r["written"]; out["note"] = f"{kind} intent for {at.date()}: close {ref:.2f} at the {L.date()}"
    return out


# ------------------------------------------------------------------ settle
def settle(now: datetime | None = None, fetch=None) -> dict:
    """Price entry intents at the open of their session, then close round trips with their exit intent. A journal row needs BOTH intents written before their own fills."""
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    ints = PI.load(RULE); res = {"entries_filled": 0, "round_trips": 0, "waiting": 0, "not_counted": []}
    if not ints: return res
    outs = {o["intent_id"]: o for o in PI.outcomes(RULE)}; df = fetch(SYMBOL) if fetch else fetch_daily(); df = df.copy(); df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    stamp = now.isoformat(timespec="seconds")

    def open_px(it):
        """The open of the intent's session, only once that open has happened (never earlier) and the bar exists."""
        d = pd.Timestamp(it["planned_session"])
        if now < datetime.fromisoformat(it["earliest_fill_at"]) or d not in df.index: return None
        v = float(df.loc[d, "Open"]); return v if v > 0 else None

    for it in ints:
        if it["kind"] != "entry" or it["intent_id"] in outs: continue
        px = open_px(it)
        if px is None: res["waiting"] += 1; continue
        outs[it["intent_id"]] = {"intent_id": it["intent_id"], "status": "entry_filled", "session": it["planned_session"], "entry_open": round(px, 4), "logged_at": stamp}
        PI.add_outcome(RULE, outs[it["intent_id"]]); res["entries_filled"] += 1
    closed = {o.get("entry_intent_id") for o in outs.values() if o.get("status") == "round_trip"}
    open_entries = [i for i in ints if i["kind"] == "entry" and outs.get(i["intent_id"], {}).get("status") == "entry_filled" and i["intent_id"] not in closed]
    for it in ints:
        if it["kind"] != "exit" or it["intent_id"] in outs: continue
        px = open_px(it)
        if px is None: res["waiting"] += 1; continue
        mine = [e for e in open_entries if e["planned_session"] < it["planned_session"]]
        if not mine:
            PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "exit_without_forward_entry", "session": it["planned_session"], "exit_open": round(px, 4), "logged_at": stamp,
                                  "note": "the position was opened before capture started (or its entry was missed): this exit is not forward evidence"})
            res["not_counted"].append(it["intent_id"]); continue
        en = mine[-1]; ep = float(outs[en["intent_id"]]["entry_open"]); ret = (px / ep - 1) * 1e4 - 2 * COST_BP_SIDE
        E, X = date.fromisoformat(en["planned_session"]), date.fromisoformat(it["planned_session"])
        ok = journal.record_intent_result(RULE, {"edge": RULE, "date": str(E), "symbol": SYMBOL, "side": "long", "entry_price": round(ep, 4), "horizon_days": int(np.busday_count(E, X)), "cost_bp": 2 * COST_BP_SIDE,
                                                 "regime_tags": json.dumps({"exit_intent_id": it["intent_id"], "exit_written_at": it["written_at"]}), "exit_date": str(X), "exit_price": round(px, 4),
                                                 "result_bp": round(ret, 2), "source": "intent", "recorded_at": en["written_at"], "entry_at": en["earliest_fill_at"], "intent_id": en["intent_id"]})
        PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "round_trip", "entry_intent_id": en["intent_id"], "session": it["planned_session"], "exit_open": round(px, 4), "result_bp": round(ret, 2), "journal_row": bool(ok), "logged_at": stamp})
        outs[it["intent_id"]] = {"status": "round_trip"}; open_entries = [e for e in open_entries if e["intent_id"] != en["intent_id"]]; res["round_trips"] += int(ok)
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: write tonight's intent, then price what can be priced. One download shared by both."""
    df = None
    def once(sym):
        nonlocal df
        if df is None: df = fetch(sym) if fetch else fetch_daily(sym)
        return df
    ev = evening(now, once); st = settle(now, once); ok, n = PI.verify_chain(RULE)
    return {"evening": ev, "settle": st, "chain_ok": ok, "intents": n}
