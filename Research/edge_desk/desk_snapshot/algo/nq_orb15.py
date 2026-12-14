"""NQ_ORB15_2R: 15 minute opening range breakout on NQ, traded as MNQ, target 2R. Paper only, prop journal, no orders, no broker, no keys.

Frozen spec in SPEC_TEXT (sha256 in SPEC_SHA256, in the genie registry meta and in the evidence receipt). Status PAPER, evidence NO_EVIDENCE until forward rows exist.
REPLAY REFERENCE TEXT ONLY (cloud study, Dukascopy NQ proxy, 2018 to Oct 2026): 2,161 trades, +0.047R net per trade, raw p 0.033, fails Holm across 60 tests.
That is a reference, it is NOT a desk replay and it is NOT evidence here. The desk has no replay of this rule.

Forward capture, every evening after the close (python3 -m algo.living daily, step fwdrules), same pattern as algo/nq_pdh.py:
  * INTENT for the next session, written before 09:25 ET of that session: a standing, mechanical order set (no levels yet, the range forms at 09:30 to 09:45 ET), earliest fill 09:46 ET.
  * after the session, its 1 minute bars (Yahoo NQ=F, about 8 days kept, DELAYED data: roughly 10 to 15 minutes behind live) are replayed through simulate(): one outcome line, and when a trade
    happened one journal row with source intent, recorded_at = the intent's write time, entry_at = the entry bar close. Yahoo bars arrive late, which does not matter for an after the close
    settlement, but every row says data = yahoo_delayed.
  * a session on or after the freeze date with NO prior intent (the desk did not run) is replayed at end of day and labelled RECONSTRUCTED (journal source reconstructed): never forward evidence.
"""
from __future__ import annotations
import hashlib, json, math
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE, SYMBOL = "NQ_ORB15_2R", "NQ=F"
UTC, UK, ET = timezone.utc, ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
FROZEN_ON = date(2026, 10, 8)

SPEC_TEXT = """NQ_ORB15_2R frozen spec v1 (8 Oct 2026). Paper only. NQ prices, traded as MNQ ($2 a point, tick 0.25).
Opening range: the first 15 minute RTH bar, 09:30 to 09:45 ET (high and low of the fifteen 1 minute bars that start 09:30 to 09:44). Fewer than 12 of those bars: no trade that day.
Entry: the first 1 minute bar whose CLOSE is above the range high (long) or below the range low (short), among bars that start 09:45 to 11:29 ET (so the signal closes by 11:30 ET). Enter at that close. One trade a day.
Stop: the opposite side of the range (range low for a long, range high for a short). A stop is filled one tick worse than the stop price (or at the bar open less one tick on a gap).
Target: 2R, where R is the distance in points from the entry fill to the stop fill (the stop distance plus the one tick of stop slippage). A target is a limit order filled at the target price.
If a bar touches both the stop and the target the stop is taken first. Flat at 15:55 ET: exit at the open of the 15:55 bar (the last close before it on an early close day), one tick worse.
Size: floor(300 / (R in points x 2)) MNQ, minimum 1. Entry slippage: one tick against.
Costs: 0.61 USD per side per MNQ plus the one tick slippage on entry, stop and flat exits (none on a target). The result is also written in R (net points over R points).
Kill and promotion rules: none are set here. The proof tracker (desk/PROOF.md) shows how many forward trades are needed and a kill flag after 30 trades.
"""
SPEC_SHA256 = hashlib.sha256(SPEC_TEXT.encode()).hexdigest()

PV, TICK, COMM_SIDE, RISK_USD = 2.0, 0.25, 0.61, 300.0
RANGE0, RANGE1, LAST_SIGNAL, FLAT_MIN, CLOSE_MIN, MIN_RANGE_BARS, TARGET_R = 570, 585, 690, 955, 960, 12, 2.0   # minutes after midnight ET
WRITE_BEFORE_ET = time(9, 25)
REFERENCE = {"n": 2161, "mean_r": 0.047, "raw_p": 0.033, "source": "cloud study, Dukascopy NQ proxy 2018 to Oct 2026, fails Holm across 60 tests (REPLAY reference text, not desk evidence)"}


# ------------------------------------------------------------------ data
DATA_SOURCE = {"label": "lse_vault_v1", "info": {}}   # set by fetch_minutes(); an injected fetch (tests) is always labelled yahoo_delayed


def fetch_yahoo(symbol: str = SYMBOL) -> pd.DataFrame:
    """Yahoo 1 minute bars for the last 8 days, UTC index. Yahoo runs 10 to 15 minutes behind live."""
    import yfinance as yf
    m = yf.download(symbol, period="8d", interval="1m", auto_adjust=False, progress=False)
    m.columns = [c[0] if isinstance(c, tuple) else c for c in m.columns]
    return m[["Open", "High", "Low", "Close"]].dropna()


def fetch_minutes(symbol: str = SYMBOL) -> pd.DataFrame:
    """Data version lse_vault_v1 (11 Oct 2026): vault 1 minute bars for the last 8 days, holes filled from Yahoo, Yahoo alone if the vault fails (algo/lse_feed.py).
    The label of what was really used is kept in DATA_SOURCE and written on every outcome. Tests replace this function."""
    from algo import lse_feed
    df, label, info = lse_feed.minutes(symbol, 8, lambda: fetch_yahoo(symbol)); DATA_SOURCE.update(label=label, info=info)
    return df[["Open", "High", "Low", "Close"]].dropna()


def _data(fetch) -> str:
    return "yahoo_delayed" if fetch else DATA_SOURCE["label"]


def to_et(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy(); d.columns = [str(c).lower() for c in d.columns]
    ix = pd.DatetimeIndex(d.index); ix = ix.tz_localize("UTC") if ix.tz is None else ix.tz_convert("UTC")
    d.index = ix.tz_convert(ET); d = d[~d.index.duplicated()].sort_index()
    return d[["open", "high", "low", "close"]].astype(float).dropna()


def session_frame(et: pd.DataFrame, D) -> pd.DataFrame:
    D = pd.Timestamp(D).date(); mins = et.index.hour * 60 + et.index.minute
    return et[(np.asarray([x.date() for x in et.index]) == D) & (mins >= RANGE0) & (mins < CLOSE_MIN)]


def session_done(day, now: datetime) -> bool:
    """The regular session of that date is over (16:05 ET), so its bars are final."""
    t = datetime.combine(pd.Timestamp(day).date(), time(16, 5), ET)
    return now.astimezone(UTC) >= t.astimezone(UTC)


# ------------------------------------------------------------------ the engine
def simulate(day: pd.DataFrame, risk_usd: float = RISK_USD) -> dict:
    """One session of 1 minute bars (ET index, open high low close). Returns a status and, for a trade, every number."""
    if day is None or not len(day): return {"status": "no_data"}
    mins = np.asarray(day.index.hour * 60 + day.index.minute)
    rng = day[(mins >= RANGE0) & (mins < RANGE1)]
    if len(rng) < MIN_RANGE_BARS: return {"status": "not_good_session", "note": f"only {len(rng)} of 15 opening range bars printed"}
    hi, lo = float(rng["high"].max()), float(rng["low"].min())
    sig_ix = np.nonzero((mins >= RANGE1) & (mins < LAST_SIGNAL))[0]; side, k = 0, None
    for i in sig_ix:
        c = float(day["close"].iloc[i])
        if c > hi: side, k = 1, i; break
        if c < lo: side, k = -1, i; break
    base = {"range_high": hi, "range_low": lo}
    if k is None: return {"status": "no_signal", **base}
    sig_ts = day.index[k]; entry = float(day["close"].iloc[k]) + side * TICK            # one tick against
    stop = lo if side > 0 else hi; r_pts = abs(entry - stop) + TICK; target = entry + side * TARGET_R * r_pts
    if not (r_pts > TICK): return {"status": "skipped_bad_stop", **base}
    size = max(1, int(math.floor(risk_usd / (r_pts * PV))))
    exit_px, exit_ts, how = None, None, None
    for j in range(k + 1, len(day)):
        if mins[j] >= FLAT_MIN: break
        o, h, l = (float(day[c].iloc[j]) for c in ("open", "high", "low"))
        stop_hit = (l <= stop) if side > 0 else (h >= stop); tgt_hit = (h >= target) if side > 0 else (l <= target)
        if stop_hit:
            exit_px = (min(o, stop) - TICK) if side > 0 else (max(o, stop) + TICK); exit_ts, how = day.index[j], "stop"; break
        if tgt_hit: exit_px, exit_ts, how = target, day.index[j], "target"; break
    if how is None:
        flat = [j for j in range(k + 1, len(day)) if mins[j] == FLAT_MIN]
        if flat: px, ts = float(day["open"].iloc[flat[0]]), day.index[flat[0]]
        else:
            before = [j for j in range(k + 1, len(day)) if mins[j] < FLAT_MIN]
            if not before: return {"status": "no_bars_after_entry", **base}
            px, ts = float(day["close"].iloc[before[-1]]), day.index[before[-1]] + timedelta(minutes=1)
        exit_px, exit_ts, how = px - side * TICK, ts, "flat"
    gross = side * (exit_px - entry); comm_pts = 2 * COMM_SIDE / PV; net = gross - comm_pts
    # costs shown to the journal: commission in points plus the slip ticks already inside the fills (entry tick, and the exit tick unless a target)
    cost_pts = comm_pts + TICK + (0.0 if how == "target" else TICK)
    ent_ts = sig_ts + timedelta(minutes=1)                                                # the signal bar closes one minute after it starts
    return {"status": "traded", "side": side, "signal_bar": str(sig_ts), "entry_at_et": ent_ts, "exit_at_et": exit_ts, "entry": entry, "stop": stop, "target": target, "r_pts": r_pts, "size": size,
            "exit": float(exit_px), "how": how, "gross_pts": gross, "net_pts": net, "net_r": net / r_pts, "cost_pts": cost_pts, "net_usd_per_mnq": round(net * PV, 2), "net_usd_sized": round(net * PV * size, 2),
            "bp": round(net / entry * 1e4, 3), **base}


# ------------------------------------------------------------------ sessions
def next_session(now: datetime) -> date:
    """The first NYSE session whose intent can still be written before 09:25 ET."""
    from algo import shadow_rules as R
    n = now.astimezone(ET); d = n.date()
    while not (R.is_session(d) and n < datetime.combine(d, WRITE_BEFORE_ET, ET)): d += timedelta(days=1)
    return d


def _now(now):
    now = now or datetime.now(UTC); return now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)


# ------------------------------------------------------------------ the evening intent
def evening(now: datetime | None = None, fetch=None) -> dict:
    now = _now(now); out = {"written": 0, "refused": [], "note": ""}
    D = next_session(now); ear = datetime.combine(D, time(9, 46), ET).astimezone(UTC)
    row = {"intent_id": f"{RULE}|{D}", "rule": RULE, "rule_sha256": SPEC_SHA256, "written_at": now.isoformat(timespec="seconds"), "symbol": SYMBOL, "planned_session": str(D),
           "earliest_fill_at": ear.isoformat(timespec="seconds"), "fill_basis": "close of the first 1m bar that closes beyond the 09:30 to 09:45 ET range, bars starting 09:45 to 11:29 ET", "decision": "trade",
           "why_no_trade": [], "side_conditions": "long above the range high, short below the range low, first one wins, one trade a day", "stop_rule": "opposite side of the range, filled one tick worse",
           "target": "2R limit, R = entry fill to stop fill", "flat_at": "open of the 15:55 ET bar", "size_rule": "floor(300 / (R points x 2)) MNQ, minimum 1", "costs": "0.61 USD a side per MNQ plus 1 tick on entry, stop and flat exits",
           "contract": "MNQ", "data": "yahoo_delayed" if fetch else "lse_vault_v1",
           "data_note": "Yahoo NQ=F 1m bars run about 10 to 15 minutes behind live; the session is replayed after the close, so the delay changes nothing in the result" if fetch else
                        "planned source: LSE vault NQ.F 1m bars, holes filled from Yahoo NQ=F, Yahoo alone if the vault fails; the outcome line records what was used; replayed after the close"}
    r = PI.write(RULE, [row], now); out["written"] = r["written"]; out["refused"] = r["refused"]
    out["note"] = f"standing intent for {D} (range 09:30 to 09:45 ET, earliest fill 09:46 ET)" + (" already written" if r["duplicate"] else "")
    return out


# ------------------------------------------------------------------ settle
def _tags(s: dict, extra: dict) -> str:
    return json.dumps({"net_r": round(s["net_r"], 4), "r_pts": round(s["r_pts"], 3), "size": s["size"], "net_usd_per_mnq": s["net_usd_per_mnq"], "net_usd_sized": s["net_usd_sized"], "exit": s["how"], "data": "yahoo_delayed", **extra})


def _row(s: dict, D) -> dict:
    return {"edge": RULE, "date": str(D), "symbol": SYMBOL, "side": "long" if s["side"] > 0 else "short", "entry_price": round(s["entry"], 4), "horizon_days": 1,
            "cost_bp": round(s["cost_pts"] / s["entry"] * 1e4, 3), "exit_date": str(D), "exit_price": round(s["exit"], 4), "result_bp": s["bp"]}


def settle(now: datetime | None = None, fetch=None) -> dict:
    now = _now(now); res = {"priced": 0, "no_signal": 0, "trades": 0, "reconstructed": 0, "lost": 0, "waiting": 0}
    outs = {o["intent_id"] for o in PI.outcomes(RULE)}; intents = PI.load(RULE); have = {i["planned_session"] for i in intents}
    todo = [i for i in intents if i["intent_id"] not in outs and i["decision"] == "trade" and session_done(i["planned_session"], now)]
    try:
        et = to_et(fetch(SYMBOL) if fetch else fetch_minutes())
    except Exception as e:
        res["waiting"] = len(todo); res["note"] = f"no minute data ({type(e).__name__})"; return res
    stamp = now.isoformat(timespec="seconds")
    for it in todo:
        D = it["planned_session"]; day = session_frame(et, D)
        if not len(day): PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "data_unavailable", "note": "Yahoo no longer holds that session's 1 minute bars: not priced, not evidence", "logged_at": stamp}); res["lost"] += 1; continue
        s = simulate(day); rec = {"intent_id": it["intent_id"], "logged_at": stamp, "data": _data(fetch), **{k: (str(v) if isinstance(v, pd.Timestamp) else v) for k, v in s.items()}}; res["priced"] += 1
        if s["status"] == "traded":
            w = datetime.fromisoformat(it["written_at"]); ent = s["entry_at_et"].astimezone(UTC)
            if w >= ent: rec.update(status="entry_before_intent", note="the entry is not after the intent write time: not counted"); PI.add_outcome(RULE, rec); continue
            ok = journal.record_intent_result(RULE, {**_row(s, D), "regime_tags": _tags(s, {"data": _data(fetch)}), "source": "intent", "recorded_at": it["written_at"], "entry_at": ent.isoformat(timespec="seconds"), "intent_id": it["intent_id"]})
            rec.update(journal_row=bool(ok)); res["trades"] += int(ok)
        elif s["status"] == "no_signal": res["no_signal"] += 1
        PI.add_outcome(RULE, rec)
    # sessions the desk did not plan for: replayed at end of day, labelled reconstructed, never forward
    for D in sorted({x.date() for x in et.index}):
        from algo import shadow_rules as R
        iid = f"{RULE}|{D}|reconstructed"
        if D < FROZEN_ON or str(D) in have or iid in outs or not R.is_session(D) or not session_done(D, now): continue
        day = session_frame(et, D)
        if len(day) < 300: continue
        s = simulate(day); rec = {"intent_id": iid, "logged_at": stamp, "label": "RECONSTRUCTED", "note": "no intent was written before this session: replayed at end of day, never forward evidence", "data": _data(fetch),
                                  **{k: (str(v) if isinstance(v, pd.Timestamp) else v) for k, v in s.items()}}
        if s["status"] == "traded":
            ok = journal.record_settled(RULE, D, SYMBOL, "long" if s["side"] > 0 else "short", s["entry"], 1, _row(s, D)["cost_bp"], json.loads(_tags(s, {"label": "RECONSTRUCTED", "data": _data(fetch)})), D, s["exit"], s["bp"], source="reconstructed")
            rec["journal_row"] = bool(ok)
        if PI.add_outcome(RULE, rec): res["reconstructed"] += 1
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: settle finished sessions first (they need their intents written before), then write the next intent. One download shared by both."""
    df = None
    def once(sym):
        nonlocal df
        if df is None: df = fetch(sym) if fetch else fetch_minutes(sym)
        return df
    st = settle(now, once); ev = evening(now, once); ok, n = PI.verify_chain(RULE)
    return {"settle": st, "evening": ev, "chain_ok": ok, "intents": n}
