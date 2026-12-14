"""NQ_PDH_PDL_BREAK: frozen rule A1|t0=30|stop=open|exit=TR|on=0 from outputs/robust/breakouts_prereg.json (prop sleeve, journal only, NOT in the shadow book). Paper only, no orders.

The rule, copied from the prereg file (sha256 b3ee30d50fad73533aaedf069430d32385519045b5d90f711c53e7979b56ba97): Prior day high or low breakout in RTH. Level = prior good RTH session high/low (08:30 to 15:00 CT).
Signal = first 1m close beyond the level at or after t0 (here 09:00 CT) and before 14:30 CT; enter at the next bar open, one trade a day. Stop = RTH open. Exit 15:10 CT or a chandelier trail of 1 ATR(14, RTH
true range) from the highest high since entry (lowest low for a short), never below the stop (above it for a short). Filter off (on=0). A stop closer than 4 ticks to the entry skips the trade.
simulate() is a line for line port of run_breakouts.run_trade, first_beyond and sig_A1 (base scenario: no latency, 1 tick stop slip), so a forward row is priced exactly as the study priced its trades.
Costs: MNQ $1.22 round trip plus 1 tick each side ($0.61 a side in points of 2 dollars, a stop exit carries its slip in the fill).

Forward capture, every evening after the close (python3 -m algo.living daily, step fwdrules):
  * INTENT for the next session, written before 08:25 CT of that session (before the RTH open that sets the stop): the levels (prior good RTH high and low), the ATR, the side conditions, the stop rule, the trail,
    the flat time and the costs. When the prior session is not good, a roll zone, or the ATR is not available it says NO TRADE and why.
  * after the session finished, the session's 1 minute bars (Yahoo NQ=F, about 8 days kept) are replayed through simulate(); the result is one outcome line and, when a trade happened, one journal row
    with source intent, recorded_at = the intent's write time, entry_at = the entry bar. No signal, a stop too close or lost data are logged as such and never become rows.
  * ATR: the study used a mean of up to 14 RTH true ranges with at least 6 (algo/data/nq_rth_daily.csv accumulates the RTH sessions seen). Local 1 minute data for 25 Jul to 28 Sep 2026 does not exist, so
    until 14 sessions have accumulated the window is shorter than 14 (the intent records atr_sessions). That is a deviation from the frozen text and is labelled in every intent.
Registered REPLAY_ONLY: n 1274, +$13.35 per MNQ, haircut score 0.94, Holm p 0.066 (not passed at 0.05), flagged for review by multiple testing.
"""
from __future__ import annotations
import csv, json, os
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE, SYMBOL = "NQ_PDH_PDL_BREAK", "NQ=F"
PREREG_ID = "A1|t0=30|stop=open|exit=TR|on=0"
PREREG_SHA256 = "b3ee30d50fad73533aaedf069430d32385519045b5d90f711c53e7979b56ba97"
PREREG_FILE = "outputs/robust/breakouts_prereg.json"
DEFINITION = ("Prior day high or low breakout in RTH. Level = prior good RTH session high/low (08:30 to 15:00 CT). Signal = first 1m close beyond the level at or after t0 (08:30 or 09:00 CT) and before 14:30 CT; "
              "enter at the next bar open, one trade a day. Stop = RTH open, or midpoint of the prior day range, or 1 ATR(14, RTH true range). Exit 15:10 CT (T) or chandelier trail of 1 ATR from the highest high since "
              "entry, never below the stop (TR). Filter on: overnight session (17:00 to 08:30 CT) high and low stayed inside the prior RTH range.")
PV, TICK, COMM_RT = 2.0, 0.25, 1.22          # MNQ: $2 a point, 0.25 tick, Topstep commission per round trip
RTH0, RTH1, FRAC = 930, 1320, 0.8            # minutes after 17:00 CT: 08:30 CT, 15:00 CT; a good session has at least 80 percent of its RTH minutes
T0 = RTH0 + 30                               # 09:00 CT
LAST_ENTRY, FLAT, STOP_MIN_TICKS = 1290, 1330, 4        # 14:30 CT last signal bar, 15:10 CT flat, stop closer than 4 ticks skips
SSLIP = 1                                    # ticks of stop slip, base scenario
CT, UK, UTC = ZoneInfo("America/Chicago"), ZoneInfo("Europe/London"), timezone.utc
WRITE_BEFORE_CT = time(8, 25)                # an intent is written before the RTH open that sets the stop
ATR_ROWS, ATR_MIN = 14, 6


def table_path() -> str: return os.path.join(journal.data_dir(), "nq_rth_daily.csv")
TABLE_COLS = ["date", "o", "h", "l", "c", "n", "good"]


# ------------------------------------------------------------------ the 1 minute bars as the study built them
def dense(df: pd.DataFrame) -> dict:
    """Port of run_breakouts.build for one frame of 1 minute bars (UTC index or ts column; Open High Low Close). Sessions run 17:00 CT to 16:00 CT, trading date = the date of the 16:00 CT close.
    Returns dates and arrays (sessions x 1440 minutes after 17:00 CT) with the study's forward fill of missing minutes."""
    d = df.copy(); d.columns = [str(c).lower() for c in d.columns]
    ts = pd.DatetimeIndex(pd.to_datetime(d["ts"], utc=True)) if "ts" in d.columns else pd.DatetimeIndex(d.index)
    ts = ts.tz_localize("UTC") if ts.tz is None else ts.tz_convert("UTC")
    ct = ts.tz_convert(CT).tz_localize(None) + pd.Timedelta(hours=7)
    td, gm, wd = ct.normalize(), np.asarray(ct.hour * 60 + ct.minute), np.asarray(ct.weekday)
    keep = (wd < 5) & (gm < 1380); td, gm = td[keep], gm[keep]
    vals = {k: np.asarray(d[k], float)[keep] for k in ("open", "high", "low", "close")}
    dates = np.sort(td.unique()); D = len(dates); di = np.searchsorted(dates, td.values); A = {}
    for k in ("open", "high", "low", "close"):
        a = np.full((D, 1440), np.nan); a[di, gm] = vals[k]; A[k] = a
    Cr = A["close"]; Cf = pd.Series(Cr.ravel()).ffill().to_numpy().reshape(D, 1440)
    Cp = np.concatenate([[np.nan], Cf.ravel()[:-1]]).reshape(D, 1440)
    return {"dates": pd.to_datetime(dates), "Of": np.where(np.isnan(A["open"]), Cp, A["open"]), "Hf": np.where(np.isnan(A["high"]), Cp, A["high"]), "Lf": np.where(np.isnan(A["low"]), Cp, A["low"]), "Cf": Cf, "fin": np.isfinite(Cr)}


def sessions_rows(X: dict) -> list:
    out = []
    for d in range(len(X["dates"])):
        n = int(X["fin"][d, RTH0:RTH1].sum())
        if n == 0: continue
        out.append({"date": str(X["dates"][d].date()), "o": float(X["Of"][d, RTH0]), "h": float(X["Hf"][d, RTH0:RTH1].max()), "l": float(X["Lf"][d, RTH0:RTH1].min()), "c": float(X["Cf"][d, RTH1 - 1]), "n": n, "good": int(n >= FRAC * (RTH1 - RTH0))})
    return out


def _third_friday(y, m):
    d = date(y, m, 1); return d + timedelta((4 - d.weekday()) % 7 + 14)


def in_roll_zone(d) -> bool:
    """Quarterly roll window, the study's list: 12 days before to 2 days after the third Friday of March, June, September, December."""
    d = pd.Timestamp(d).date()
    for y in (d.year - 1, d.year, d.year + 1):
        for m in (3, 6, 9, 12):
            f = _third_friday(y, m)
            if f - timedelta(days=12) <= d <= f + timedelta(days=2): return True
    return False


# ------------------------------------------------------------------ the accumulated RTH table (levels and ATR)
def load_table() -> list:
    p = table_path()
    if not os.path.exists(p): return []
    return [{"date": r["date"], "o": float(r["o"]), "h": float(r["h"]), "l": float(r["l"]), "c": float(r["c"]), "n": int(r["n"]), "good": int(r["good"])} for r in csv.DictReader(open(p))]


def session_done(day: date, now: datetime) -> bool:
    """The regular session of that trading date is over and its 15:10 CT bar has printed (15:12 CT): the RTH row of the table and the whole rule, which is flat at 15:10 CT, are final."""
    t = datetime.combine(pd.Timestamp(day).date(), time(15, 12), CT)
    return now.astimezone(UTC) >= t.astimezone(UTC)


def update_table(X: dict, now: datetime) -> int:
    """Append finished RTH sessions not yet in the table (first write wins, a stored session is never rewritten)."""
    have = {r["date"] for r in load_table()}; new = [r for r in sessions_rows(X) if r["date"] not in have and session_done(date.fromisoformat(r["date"]), now)]
    if not new: return 0
    p = table_path(); fresh = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TABLE_COLS)
        if fresh: w.writeheader()
        for r in sorted(new, key=lambda r: r["date"]): w.writerow(r)
    return len(new)


def levels_for(D: date, rows: list | None = None) -> dict:
    """What is known before session D opens: the prior good RTH session's high and low, the ATR, and why there is no trade if there is none."""
    rows = sorted(rows if rows is not None else load_table(), key=lambda r: r["date"]); before = [r for r in rows if r["date"] < str(D)]
    out = {"session": str(D), "trade": False, "why": []}
    if not before: out["why"].append("no RTH session recorded before this one"); return out
    good = [r for r in before if r["good"]]
    if not good: out["why"].append("no good RTH session recorded"); return out
    p = good[-1]; out.update(prior_session=p["date"], prior_high=p["h"], prior_low=p["l"], prior_rth_open=p["o"])
    pc = [np.nan] + [r["c"] for r in before[:-1]]; tr = []
    for r, c0 in zip(before, pc):
        v = max(r["h"] - r["l"], abs(r["h"] - c0), abs(r["l"] - c0)) if np.isfinite(c0) else np.nan
        tr.append(v if (r["good"] and not in_roll_zone(r["date"]) and np.isfinite(v)) else np.nan)
    win = np.array(tr[-ATR_ROWS:], float); nv = int(np.isfinite(win).sum()); out["atr_sessions"] = nv; out["atr_window_rows"] = len(win)
    if nv >= ATR_MIN: out["atr"] = float(np.nanmean(win))
    else: out["why"].append(f"ATR needs at least {ATR_MIN} valid RTH true ranges, have {nv}")
    if in_roll_zone(D): out["why"].append("contract roll window")
    if in_roll_zone(p["date"]): out["why"].append("prior session inside the contract roll window")
    try:
        from algo import shadow_rules as R
        out["prior_is_previous_session"] = bool(R.next_session(pd.Timestamp(p["date"])) == pd.Timestamp(D).date())
    except Exception: out["prior_is_previous_session"] = None
    out["trade"] = not out["why"]; return out


# ------------------------------------------------------------------ the engine (port of run_trade, first_beyond, sig_A1)
def first_beyond(c: np.ndarray, a: int, b: int, up: float, dn: float):
    seg = c[a:b]; iu = int(np.argmax(seg > up)) if (seg > up).any() else 10 ** 9; idn = int(np.argmax(seg < dn)) if (seg < dn).any() else 10 ** 9; i = min(iu, idn)
    if i == 10 ** 9: return None
    return a + i, (1 if iu < idn else -1)


def run_trade(X: dict, d: int, k: int, side: int, S: float, trail: float, sslip: int = SSLIP, comm_pts: float = COMM_RT / PV) -> tuple | None:
    """Entry at the open of bar k, resting stop at S (fills one tick worse, a gap fills at the worse open), chandelier trail, time exit at the open of 15:10 CT. Port of run_breakouts.run_trade with no latency."""
    O, H, L = X["Of"][d], X["Hf"][d], X["Lf"][d]
    if k >= FLAT - 1: return None
    ef = O[k]; Hs, Ls = H[k:FLAT], L[k:FLAT]; n = FLAT - k
    if side > 0:
        cm = np.maximum.accumulate(Hs); pm = np.empty(n); pm[0] = ef; pm[1:] = np.maximum(cm[:-1], ef); Tl = np.maximum(S, pm - trail); hit = Ls <= Tl
    else:
        cm = np.minimum.accumulate(Ls); pm = np.empty(n); pm[0] = ef; pm[1:] = np.minimum(cm[:-1], ef); Tl = np.minimum(S, pm + trail); hit = Hs >= Tl
    stopped = bool(hit.any())
    if stopped:
        i = int(hit.argmax()); lev = Tl[i]; ref = ef if i == 0 else O[k + i]
        fill = min(ref, lev - sslip * TICK) if side > 0 else max(ref, lev + sslip * TICK); xk = k + i; cost = comm_pts + TICK
    else:
        fill = O[FLAT]; xk = FLAT; cost = comm_pts + 2 * TICK
    gross = side * (fill - ef)
    return gross, gross - cost, float(ef), float(fill), int(xk), stopped, float(cost)


def simulate(X: dict, d: int, PH: float, PL: float, atr: float) -> dict:
    """One session. The frozen rule applied to the session's minute bars with the levels and ATR written in the intent. Returns the status and, for a trade, the entry and exit."""
    if not np.isfinite(atr) or not (PH > PL): return {"status": "no_trade_planned"}
    if int(X["fin"][d, RTH0:RTH1].sum()) < FRAC * (RTH1 - RTH0): return {"status": "not_good_session", "note": "fewer than 80 percent of the RTH minutes printed: the study skips such days"}
    r = first_beyond(X["Cf"][d], T0, LAST_ENTRY, PH, PL)
    if r is None: return {"status": "no_signal"}
    i, side = r; k = i + 1; S = float(X["Of"][d, RTH0]); e0 = float(X["Of"][d, k])
    if not np.isfinite(S) or side * (e0 - S) < STOP_MIN_TICKS * TICK - 1e-9: return {"status": "skipped_stop_too_close", "side": side, "stop": S, "entry": e0}
    t = run_trade(X, d, k, side, S, atr)
    if t is None: return {"status": "no_trade_planned"}
    gross, net, ef, fill, xk, stopped, cost = t
    return {"status": "traded", "side": side, "signal_bar": i, "entry_bar": k, "exit_bar": xk, "stop": S, "entry": ef, "exit": fill, "stopped": stopped, "gross_pts": gross, "net_pts": net, "cost_pts": cost,
            "net_usd_per_mnq": round(net * PV, 2), "bp": round(net / ef * 1e4, 3)}


def _bar_time(D: pd.Timestamp, gm: int) -> datetime:
    """The UTC time of minute gm after 17:00 CT of the session whose trading date is D (the minute index is the study's clock: CT plus 7 hours)."""
    return (datetime.combine(D.date(), time(0), tzinfo=None) + timedelta(minutes=int(gm)) - timedelta(hours=7)).replace(tzinfo=CT).astimezone(UTC)


# ------------------------------------------------------------------ data
DATA_SOURCE = {"label": "lse_vault_v1", "info": {}}   # set by fetch_minutes(); an injected fetch (tests) is always labelled yahoo_delayed


def fetch_yahoo(symbol: str = SYMBOL) -> pd.DataFrame:
    """Yahoo 1 minute bars for the last 8 days (all that Yahoo keeps), UTC index."""
    import yfinance as yf
    m = yf.download(symbol, period="8d", interval="1m", auto_adjust=False, progress=False)
    m.columns = [c[0] if isinstance(c, tuple) else c for c in m.columns]
    return m[["Open", "High", "Low", "Close"]].dropna()


def fetch_minutes(symbol: str = SYMBOL) -> pd.DataFrame:
    """Data version lse_vault_v1 (11 Oct 2026): vault 1 minute bars for the last 8 days, holes filled from Yahoo, Yahoo alone if the vault fails (algo/lse_feed.py).
    The label of what was really used is kept in DATA_SOURCE and written on every priced outcome. Tests replace this function."""
    from algo import lse_feed
    df, label, info = lse_feed.minutes(symbol, 8, lambda: fetch_yahoo(symbol)); DATA_SOURCE.update(label=label, info=info)
    return df[["Open", "High", "Low", "Close"]].dropna()


def _data(fetch) -> str:
    return "yahoo_delayed" if fetch else DATA_SOURCE["label"]


def next_session(now: datetime) -> date:
    """The first NYSE session whose intent can still be written before 08:25 CT."""
    from algo import shadow_rules as R
    n = now.astimezone(CT); d = n.date()
    while not (R.is_session(d) and n < datetime.combine(d, WRITE_BEFORE_CT, CT)): d += timedelta(days=1)
    return d


def prev_session(d: date) -> date:
    from algo import shadow_rules as R
    d = pd.Timestamp(d).date() - timedelta(days=1)
    while not R.is_session(d): d -= timedelta(days=1)
    return d


# ------------------------------------------------------------------ the evening intent
def evening(now: datetime | None = None, fetch=None) -> dict:
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC); out = {"written": 0, "table_added": 0, "note": ""}
    try:
        X = dense(fetch(SYMBOL) if fetch else fetch_minutes()); out["table_added"] = update_table(X, now)
    except Exception as e: out["note"] = f"no minute data ({type(e).__name__}: {str(e)[:60]}); the table was not updated"
    D = next_session(now); prior = prev_session(D)
    if not session_done(prior, now): out["note"] = f"intent for {D} waits: the {prior} regular session is not over yet (its high and low are the levels)"; return out
    if str(prior) not in {r["date"] for r in load_table()}: out["note"] = f"no intent for {D}: the {prior} RTH session is not in the table (no minute data for it), so the prior day levels are unknown"; return out
    lv = levels_for(D); ear = datetime.combine(D, time(9, 1), CT).astimezone(UTC)
    row = {"intent_id": f"{RULE}|{D}", "rule": RULE, "rule_id": PREREG_ID, "rule_sha256": PREREG_SHA256, "written_at": now.isoformat(timespec="seconds"), "symbol": SYMBOL, "planned_session": str(D),
           "earliest_fill_at": ear.isoformat(timespec="seconds"), "fill_basis": "next 1m bar open after the first 1m close beyond the level", "decision": "trade" if lv["trade"] else "no_trade", "why_no_trade": lv["why"],
           "prior_session": lv.get("prior_session"), "prior_is_previous_session": lv.get("prior_is_previous_session"), "level_high": lv.get("prior_high"), "level_low": lv.get("prior_low"), "atr": lv.get("atr"), "atr_sessions": lv.get("atr_sessions"), "atr_window_rows": lv.get("atr_window_rows"),
           "atr_note": "ATR(14) of RTH true range: the window is shorter than 14 sessions until enough sessions accumulate (no local 1m data for 25 Jul to 28 Sep 2026); the study needed at least 6",
           "side_conditions": "long if the first 1m close at or after 09:00 CT (before 14:30 CT) is above level_high, short if below level_low, whichever comes first; one trade a day",
           "entry": "open of the next 1m bar", "stop_rule": "open of the 08:30 CT bar of that session (long below, short above); skip if closer than 4 ticks to the entry", "trail": "chandelier 1 ATR from the highest high (short: lowest low) since entry, never below the stop",
           "flat_at": "15:10 CT (open of the 15:10 bar)", "costs": "MNQ $1.22 round trip plus 1 tick each side", "contract": "MNQ (1 micro, no sizing here)"}
    r = PI.write(RULE, [row], now); out["written"] = r["written"]; out["refused"] = r["refused"]
    out["note"] = out["note"] or (f"intent for {D}: {'levels ' + format(lv['prior_low'], '.2f') + ' to ' + format(lv['prior_high'], '.2f') + ', ATR ' + format(lv['atr'], '.1f') if lv['trade'] else 'NO TRADE (' + '; '.join(lv['why']) + ')'}")
    return out


# ------------------------------------------------------------------ settle
def settle(now: datetime | None = None, fetch=None) -> dict:
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    res = {"priced": 0, "no_signal": 0, "trades": 0, "lost": 0, "waiting": 0}; outs = {o["intent_id"] for o in PI.outcomes(RULE)}
    todo = [i for i in PI.load(RULE) if i["intent_id"] not in outs and i["decision"] == "trade"]
    todo = [i for i in todo if session_done(date.fromisoformat(i["planned_session"]), now)]
    if not todo: return res
    try: X = dense(fetch(SYMBOL) if fetch else fetch_minutes())
    except Exception as e: res["waiting"] = len(todo); res["note"] = f"no minute data ({type(e).__name__})"; return res
    update_table(X, now); stamp = now.isoformat(timespec="seconds")
    for it in todo:
        D = pd.Timestamp(it["planned_session"]); w = datetime.fromisoformat(it["written_at"])
        idx = np.nonzero(X["dates"] == D)[0]
        if not len(idx) or int(X["fin"][idx[0], RTH0:RTH1].sum()) == 0:
            PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "data_unavailable", "note": "Yahoo no longer holds that session's 1 minute bars: not priced, not evidence", "logged_at": stamp}); res["lost"] += 1; continue
        s = simulate(X, int(idx[0]), float(it["level_high"]), float(it["level_low"]), float(it["atr"])); rec = {"intent_id": it["intent_id"], "logged_at": stamp, "data": _data(fetch), **{k: v for k, v in s.items()}}
        res["priced"] += 1
        if s["status"] == "traded":
            et = _bar_time(D, s["entry_bar"]); xt = _bar_time(D, s["exit_bar"])
            if w >= et: rec.update(status="entry_before_intent", note="the entry bar is not after the intent write time: not counted"); PI.add_outcome(RULE, rec); continue
            ok = journal.record_intent_result(RULE, {"edge": RULE, "date": it["planned_session"], "symbol": SYMBOL, "side": "long" if s["side"] > 0 else "short", "entry_price": round(s["entry"], 4), "horizon_days": 1,
                                                     "cost_bp": round(s["cost_pts"] / s["entry"] * 1e4, 3), "regime_tags": json.dumps({"net_usd_per_mnq": s["net_usd_per_mnq"], "exit": "stop or trail" if s["stopped"] else "15:10 CT", "atr": it["atr"], "data": _data(fetch)}),
                                                     "exit_date": it["planned_session"], "exit_price": round(s["exit"], 4), "result_bp": s["bp"], "source": "intent", "recorded_at": it["written_at"], "entry_at": et.isoformat(timespec="seconds"), "intent_id": it["intent_id"]})
            rec.update(entry_at=et.isoformat(timespec="seconds"), exit_at=xt.isoformat(timespec="seconds"), journal_row=bool(ok)); res["trades"] += int(ok)
        else: res["no_signal"] += 1
        PI.add_outcome(RULE, rec)
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: settle finished sessions first (they need the intents written before), then write the next intent. One download shared by both."""
    df = None
    def once(sym):
        nonlocal df
        if df is None: df = fetch(sym) if fetch else fetch_minutes(sym)
        return df
    st = settle(now, once); ev = evening(now, once); ok, n = PI.verify_chain(RULE)
    return {"settle": st, "evening": ev, "chain_ok": ok, "intents": n}
