"""NOISE_STOP05: the published NQ noise area breakout (C30) and the post hoc lead H2 (C30 plus a 0.5 band width protective stop), run side by side on the same bars. Paper only, no orders, no broker, no keys.

POST_HOC_LEAD. The stop size was chosen after looking at holdout charts (12 Oct 2026, research in edge_desk_kb/noise_checks). Only FORWARD sessions from the freeze date count.
Frozen text in RULE_LINES (sha256 in SPEC_SHA256, in desk/prereg/NOISE_STOP05_v1.md and in the genie registry meta). Preregistration: desk/prereg/NOISE_STOP05_v1.md.

Forward capture, every evening after the close (python3 -m algo.living daily, step fwdrules), same pattern as algo/nq_orb15.py (algo/path_intents.py, hash chained):
  * INTENT for the next session, written before 09:25 ET of that session: a standing mechanical rule (the bands come from past bars only), earliest fill 10:00 ET.
  * after the session, its 1 minute bars (the desk feed, algo/intraday_lab.fetch_1m: LSE vault NQ.F with Yahoo filling holes, label kept) are replayed through simulate() twice, once as C30 and once as H2.
    One row per session goes to <data dir>/noise_stop05_journal.csv with BOTH outcomes, and every H2 trade is one journal row with source intent (the proof tracker reads those).
  * a session on or after the freeze date with NO prior intent (the desk did not run) is replayed at end of day and labelled RECONSTRUCTED: csv row only, never forward evidence, no journal row.
  * nothing before the freeze date is ever written. No backfill.
The engine is a line for line port of the research code (core.run_variant2): same band, same checks, same VWAP, same costs. The only differences: H2 stop fills carry one extra tick, and volume that is missing is counted as 1.
"""
from __future__ import annotations
import csv, hashlib, json, math, os, sys, warnings
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE, SYMBOL, LABEL = "NOISE_STOP05", "NQ=F", "POST_HOC_LEAD"
UTC, UK, ET = timezone.utc, ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
FROZEN_ON = date(2026, 10, 14)

RULE_LINES = [
    "* Instrument: NQ front month, one minute bars from the desk feed (LSE vault NQ.F, Yahoo only to fill holes), regular session 09:30 to 16:00 ET, MNQ economics ($2 a point, tick 0.25), one contract, one position at a time.",
    "* Band: for each minute of the session, the average of |close at that minute / session open - 1| over the previous 14 valid sessions. Upper band = max(open, yesterday's close) x (1 + that average), lower band = min(open, yesterday's close) x (1 - that average), with the average taken at the minute before the check.",
    "* Checks: every 30 minutes, 10:00 ET to 15:30 ET. The test uses the close of the minute before the check, and any order fills at the open of the check minute.",
    "* Entry (both versions): flat at a check and the close is above the upper band: long. Below the lower band: short. A position that was just closed at a check may enter again at that same check.",
    "* Exit (both versions): at a check, a long exits when the close is at or below the higher of the upper band and VWAP; a short exits when the close is at or above the lower of the lower band and VWAP. Everything still open is closed at the open of the 15:55 ET bar.",
    "* C30 is the published rule: the lines above and nothing else. It is the control.",
    "* H2 is the lead: the same entries and exits plus a protective stop. On every 1 minute close after the entry fill, if the close is 0.5 band widths or more against the entry fill (a band width is the band average at the entry check x the session open), exit at the open of the next bar, filled 1 tick worse than that open. After a stop a new entry is allowed at the next check, or at the same check when its test is met.",
    "* Skipped sessions: fewer than 300 one minute bars in the regular session, inside a quarterly roll window, or fewer than 14 earlier valid sessions. Costs: 1.11 points per round trip for both versions (0.61 commission plus 1 tick each side), and the extra stop tick for H2 only.",
]
SPEC_TEXT = "\n".join(RULE_LINES)
SPEC_SHA256 = hashlib.sha256(SPEC_TEXT.encode()).hexdigest()

RTH0, RTH1, FLAT = 570, 960, 955            # minutes after midnight ET: 09:30, 16:00, 15:55
CHECKS = tuple(range(600, 931, 30))         # 10:00 to 15:30
LOOKBACK, STOP_BW, MIN_BARS = 14, 0.5, 300
TICK, PV, COMM_RT_MICRO = 0.25, 2.0, 1.22
COST_PTS = COMM_RT_MICRO / 2.0 + 2 * TICK    # 1.11 points per round trip
WRITE_BEFORE_ET = time(9, 25)
MIN_TRADES, FINAL_TRADES, T_PASS = 60, 120, 1.65
TRADES_PER_WEEK = 4.6
REFERENCE = {"source": "research, edge_desk_kb/noise_checks/REPORT.md 12 Oct 2026 (holdout 2022 to Oct 2026, 1,142 H2 trades vs 1,012 C30, no extra stop tick): H2 +8.90 points a trade vs C30 +8.12, net a week 40.9 vs 33.1, max drawdown -1,074 vs -1,202",
             "mean_bp": 5.37, "sd_bp": 56.93, "n": 1142}
CSV_COLS = ["session", "label", "intent_id", "intent_written_at", "data", "c30_n", "c30_net_pts", "h2_n", "h2_net_pts", "diff_pts", "h2_stops", "c30_trades", "h2_trades", "logged_at"]


# ------------------------------------------------------------------ bars
def to_et(df: pd.DataFrame) -> pd.DataFrame:
    """Minute bars with a UTC index (or a ts column) to ET, columns open high low close volume. Missing volume counts as 1 so VWAP never divides by nothing."""
    d = df.copy(); d.columns = [str(c).lower() for c in d.columns]
    ix = pd.DatetimeIndex(pd.to_datetime(d["ts"], utc=True)) if "ts" in d.columns else pd.DatetimeIndex(d.index)
    ix = ix.tz_localize("UTC") if ix.tz is None else ix.tz_convert("UTC"); d.index = ix.tz_convert(ET)
    if "volume" not in d.columns: d["volume"] = np.nan
    d = d[~d.index.duplicated()].sort_index()[["open", "high", "low", "close", "volume"]].astype(float)
    d["volume"] = d["volume"].where(np.isfinite(d["volume"]), 1.0)
    return d.dropna(subset=["open", "high", "low", "close"])


def build_days(et: pd.DataFrame) -> dict:
    """date -> arrays for every session with at least MIN_BARS regular session bars (09:30 to 15:59 ET)."""
    mins = np.asarray(et.index.hour * 60 + et.index.minute); r = et[(mins >= RTH0) & (mins < RTH1) & (np.asarray(et.index.dayofweek) < 5)]; days = {}
    for d, g in r.groupby(np.asarray([x.date() for x in r.index]), sort=True):
        if len(g) < MIN_BARS: continue
        a = {k: g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")}
        a["mod"] = np.asarray(g.index.hour * 60 + g.index.minute, dtype=int); a["ts"] = list(g.index); days[d] = a
    return days


def absmove(a: dict) -> np.ndarray:
    """|close / session open - 1| for every minute 09:30 to 15:59, closes carried forward over empty minutes (as the research code)."""
    s = pd.Series(a["close"], index=a["mod"]).reindex(np.arange(RTH0, RTH1)).ffill().to_numpy()
    return np.abs(s / a["open"][0] - 1.0)


def band_average(days: dict, dates: list, j: int) -> np.ndarray:
    """The 14 session average of absmove for session number j, from the 14 sessions BEFORE it only."""
    M = np.vstack([absmove(days[d]) for d in dates[j - LOOKBACK:j]])
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore"); return np.nanmean(M, axis=0)


# ------------------------------------------------------------------ the engine
def simulate(a: dict, sig: np.ndarray, pc: float, stop_bw: float | None = None) -> list:
    """One session. stop_bw None is C30, 0.5 is H2. Returns a list of trades (dicts). Line for line the research run_variant2."""
    o = float(a["open"][0]); up_b, dn_b = max(o, pc), min(o, pc); md, op, cl = a["mod"], a["open"], a["close"]
    tp = (a["high"] + a["low"] + cl) / 3; vol = a["volume"]; vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1)
    idx = {int(m): i for i, m in enumerate(md)}; out = []; st = dict(pos=0, entry=0.0, e_mod=0, bw=0.0, ie=0, scan=0)

    def rec(px, why, xm, ix):
        side = st["pos"]; gross = side * (px - st["entry"])
        out.append({"side": side, "entry": float(st["entry"]), "exit": float(px), "reason": why, "entry_at": st["ts_in"].isoformat(timespec="seconds"), "exit_at": a["ts"][ix].isoformat(timespec="seconds"),
                    "entry_min": int(st["e_mod"]), "exit_min": int(xm), "band_width": round(float(st["bw"]), 4), "gross_pts": round(float(gross), 4), "net_pts": round(float(gross - COST_PTS), 4)})
        st["pos"] = 0
    for c in list(CHECKS) + [FLAT]:
        ip, io = idx.get(c - 1), idx.get(c)
        if ip is None or io is None: continue
        if stop_bw is not None and st["pos"]:
            for k in range(st["scan"], ip + 1):
                if st["pos"] * (cl[k] - st["entry"]) <= -stop_bw * st["bw"]:
                    rec(op[k + 1] - st["pos"] * TICK, "stop", md[k + 1], k + 1); break          # next bar's open, one tick worse
            st["scan"] = ip + 1
        px, s_ = cl[ip], sig[c - 1 - RTH0]; U, L_ = up_b * (1 + s_), dn_b * (1 - s_); fill = op[io]
        if c == FLAT:
            if st["pos"]: rec(fill, "time", c, io)
            break
        if st["pos"] > 0 and px <= max(U, vw[ip]): rec(fill, "trail", c, io)
        elif st["pos"] < 0 and px >= min(L_, vw[ip]): rec(fill, "trail", c, io)
        if st["pos"] == 0 and (px > U or px < L_):
            st.update(pos=1 if px > U else -1, entry=float(fill), e_mod=c, bw=s_ * o, ie=io, scan=io, ts_in=a["ts"][io])
    return out


def session(days: dict, D, roll=frozenset()) -> dict:
    """Both versions for session D from `days`. Status: traded, no_trade, no_data, roll_window, insufficient_history, no_band."""
    D = pd.Timestamp(D).date(); dates = sorted(days)
    if D not in days: return {"status": "no_data"}
    if D in roll: return {"status": "roll_window"}
    j = dates.index(D)
    if j < LOOKBACK: return {"status": "insufficient_history", "note": f"{j} earlier valid sessions, need {LOOKBACK}"}
    sig = band_average(days, dates, j); pc = float(days[dates[j - 1]]["close"][-1])
    if not np.isfinite(pc) or not np.isfinite(sig[CHECKS[0] - 1 - RTH0]): return {"status": "no_band"}
    c30, h2 = simulate(days[D], sig, pc, None), simulate(days[D], sig, pc, STOP_BW)
    return {"status": "traded" if (c30 or h2) else "no_trade", "c30": c30, "h2": h2, "c30_net": round(sum(t["net_pts"] for t in c30), 4), "h2_net": round(sum(t["net_pts"] for t in h2), 4)}


# ------------------------------------------------------------------ data
def fetch_minutes() -> pd.DataFrame:
    """The desk's intraday paper feed (data version lse_vault_v1): vault NQ.F bars, holes filled from Yahoo, Yahoo alone if the vault fails. The label of what was used is in intraday_lab.DATA_SOURCE."""
    from algo import intraday_lab as IL
    return IL.fetch_1m("NQ")


def _data(fetch) -> str:
    if fetch: return "yahoo_delayed"
    try:
        from algo import intraday_lab as IL
        return IL.DATA_SOURCE.get("NQ", "yahoo_delayed")
    except Exception: return "yahoo_delayed"


def _roll() -> set:
    try:
        from algo import intraday_lab as IL
        return IL.roll_days()
    except Exception: return set()


def session_done(day, now: datetime) -> bool:
    return now.astimezone(UTC) >= datetime.combine(pd.Timestamp(day).date(), time(16, 5), ET).astimezone(UTC)


def next_session(now: datetime) -> date:
    from algo import shadow_rules as R
    n = now.astimezone(ET); d = n.date()
    while not (R.is_session(d) and n < datetime.combine(d, WRITE_BEFORE_ET, ET)): d += timedelta(days=1)
    return d


def _now(now):
    now = now or datetime.now(UTC); return now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)


# ------------------------------------------------------------------ the csv journal
def csv_path() -> str: return os.path.join(journal.data_dir(), "noise_stop05_journal.csv")


def csv_rows() -> list:
    p = csv_path()
    if not os.path.exists(p): return []
    with open(p, newline="") as f: return list(csv.DictReader(f))


def csv_add(row: dict) -> bool:
    """Append one session row. One row per session, first write wins."""
    if any(r["session"] == row["session"] for r in csv_rows()): return False
    p = csv_path(); new = not os.path.exists(p) or os.path.getsize(p) == 0
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS)
        if new: w.writeheader()
        w.writerow({k: row.get(k, "") for k in CSV_COLS})
    return True


def _csv_row(D, s: dict, label: str, iid: str, written: str, data: str, stamp: str) -> dict:
    c30, h2 = s.get("c30", []), s.get("h2", [])
    return {"session": str(D), "label": label, "intent_id": iid, "intent_written_at": written, "data": data, "c30_n": len(c30), "c30_net_pts": s.get("c30_net", 0.0), "h2_n": len(h2), "h2_net_pts": s.get("h2_net", 0.0),
            "diff_pts": round(s.get("h2_net", 0.0) - s.get("c30_net", 0.0), 4), "h2_stops": sum(t["reason"] == "stop" for t in h2), "c30_trades": json.dumps(c30), "h2_trades": json.dumps(h2), "logged_at": stamp}


# ------------------------------------------------------------------ the evening intent
def evening(now: datetime | None = None, fetch=None) -> dict:
    now = _now(now); out = {"written": 0, "refused": [], "note": ""}
    D = next_session(now); ear = datetime.combine(D, time(10, 0), ET).astimezone(UTC)
    row = {"intent_id": f"{RULE}|{D}", "rule": RULE, "rule_sha256": SPEC_SHA256, "label": LABEL, "written_at": now.isoformat(timespec="seconds"), "symbol": SYMBOL, "planned_session": str(D),
           "earliest_fill_at": ear.isoformat(timespec="seconds"), "decision": "trade", "why_no_trade": [], "fill_basis": "open of the check minute (10:00 ET to 15:30 ET every 30 minutes), test on the close of the minute before",
           "side_conditions": "long above the upper band, short below the lower band, bands from the previous 14 sessions only", "stop_rule": "H2 only: 1 minute close 0.5 band widths against the entry fill, exit next open one tick worse",
           "flat_at": "open of the 15:55 ET bar", "costs": "1.11 points per round trip, plus 1 tick on H2 stop fills", "data": _data(fetch),
           "data_note": "planned source: desk feed (LSE vault NQ.F 1m bars, holes filled from Yahoo NQ=F); the session is replayed after the close with both versions, C30 and H2"}
    r = PI.write(RULE, [row], now); out["written"] = r["written"]; out["refused"] = r["refused"]
    out["note"] = f"standing intent for {D} (earliest fill 10:00 ET), C30 and H2 shadow" + (" already written" if r["duplicate"] else ""); return out


# ------------------------------------------------------------------ settle
def _journal_h2(s: dict, D, iid: str, written: str, data: str, c30_net: float) -> int:
    n = 0
    for k, t in enumerate(s["h2"], 1):
        ent = datetime.fromisoformat(t["entry_at"]).astimezone(UTC)
        if datetime.fromisoformat(written) >= ent: continue                          # the entry is not after the intent write time: not counted
        stop = t["reason"] == "stop"; cost = (COST_PTS + (TICK if stop else 0.0)) / t["entry"] * 1e4
        tags = {"unit": "bp", "label": LABEL, "version": "H2", "net_pts": t["net_pts"], "exit": t["reason"], "band_width": t["band_width"], "c30_day_net_pts": c30_net, "data": data}
        n += bool(journal.record_intent_result(RULE, {"edge": RULE, "date": str(D), "symbol": SYMBOL, "side": "long" if t["side"] > 0 else "short", "entry_price": round(t["entry"], 4), "horizon_days": 1,
                                                       "cost_bp": round(cost, 3), "regime_tags": json.dumps(tags), "exit_date": str(D), "exit_price": round(t["exit"], 4), "result_bp": round(t["net_pts"] / t["entry"] * 1e4, 3),
                                                       "source": "intent", "recorded_at": written, "entry_at": ent.isoformat(timespec="seconds"), "intent_id": f"{iid}|t{k}"}))
    return n


def settle(now: datetime | None = None, fetch=None) -> dict:
    now = _now(now); res = {"priced": 0, "no_trade": 0, "trades": 0, "reconstructed": 0, "lost": 0, "waiting": 0}
    outs = {o["intent_id"] for o in PI.outcomes(RULE)}; intents = PI.load(RULE); have = {i["planned_session"] for i in intents}
    todo = [i for i in intents if i["intent_id"] not in outs and i["decision"] == "trade" and session_done(i["planned_session"], now)]
    try: et = to_et(fetch(SYMBOL) if fetch else fetch_minutes())
    except Exception as e:
        res["waiting"] = len(todo); res["note"] = f"no minute data ({type(e).__name__})"; return res
    days = build_days(et); data = _data(fetch); roll = _roll(); stamp = now.isoformat(timespec="seconds"); present = {x.date() for x in et.index}
    for it in todo:
        D = pd.Timestamp(it["planned_session"]).date()
        if D not in present: PI.add_outcome(RULE, {"intent_id": it["intent_id"], "status": "data_unavailable", "note": "the feed no longer holds that session's 1 minute bars: not priced, not evidence", "logged_at": stamp}); res["lost"] += 1; continue
        s = session(days, D, roll); res["priced"] += 1
        rec = {"intent_id": it["intent_id"], "logged_at": stamp, "label": LABEL, "data": data, "status": s["status"], **{k: s[k] for k in ("c30_net", "h2_net") if k in s}, **({"note": s["note"]} if "note" in s else {})}
        if s["status"] in ("traded", "no_trade"):
            csv_add(_csv_row(D, s, "FORWARD", it["intent_id"], it["written_at"], data, stamp))
            if s["status"] == "traded": res["trades"] += _journal_h2(s, D, it["intent_id"], it["written_at"], data, s["c30_net"])
            else: res["no_trade"] += 1
        PI.add_outcome(RULE, rec)
    from algo import shadow_rules as R
    for D in sorted(days):                                                      # sessions the desk did not plan for: replayed at end of day, never forward
        iid = f"{RULE}|{D}|reconstructed"
        if D < FROZEN_ON or str(D) in have or iid in outs or not R.is_session(D) or not session_done(D, now): continue
        s = session(days, D, roll)
        if s["status"] not in ("traded", "no_trade"): continue
        csv_add(_csv_row(D, s, "RECONSTRUCTED", iid, "", data, stamp))
        if PI.add_outcome(RULE, {"intent_id": iid, "logged_at": stamp, "label": "RECONSTRUCTED", "note": "no intent was written before this session: replayed at end of day, never forward evidence", "data": data, "status": s["status"],
                                 "c30_net": s["c30_net"], "h2_net": s["h2_net"]}): res["reconstructed"] += 1
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: settle finished sessions first (they need their intents written before), then write the next intent. `fetch` is only for tests (an injected fetch is labelled yahoo_delayed)."""
    st = settle(now, fetch); ev = evening(now, fetch); ok, n = PI.verify_chain(RULE)      # only settle needs bars; the intent is a standing rule
    return {"settle": st, "evening": ev, "chain_ok": ok, "intents": n}


# ------------------------------------------------------------------ the verdict of the preregistration
def _trades(r: dict, key: str) -> list:
    try: return json.loads(r.get(key) or "[]")
    except ValueError: return []


def judge(rows: list | None = None, upto: int | None = None) -> dict:
    """Paired forward comparison from the csv journal, FORWARD rows only (RECONSTRUCTED rows are ignored). The unit of pairing is the session: only sessions where C30 or H2 traded count, each gives
    diff = H2 net points minus C30 net points that day. upto: count sessions in time order until H2 has at least that many trades (the look at 60, the final look at 120).
    Verdict: COLLECTING below 60 H2 trades; KILL when H2's mean per trade is below C30's or below zero; PASS when also paired t >= 1.65 and H2's mean is above zero; otherwise INCONCLUSIVE (continue to 120)."""
    rows = sorted([r for r in (csv_rows() if rows is None else rows) if r.get("label") == "FORWARD"], key=lambda r: r["session"]); use, nh = [], 0
    for r in rows:
        if int(r["c30_n"]) + int(r["h2_n"]) == 0: continue
        use.append(r); nh += int(r["h2_n"])
        if upto is not None and nh >= upto: break
    h2 = [t["net_pts"] for r in use for t in _trades(r, "h2_trades")]; c30 = [t["net_pts"] for r in use for t in _trades(r, "c30_trades")]
    d = np.array([float(r["h2_net_pts"]) - float(r["c30_net_pts"]) for r in use], float); n = len(d)
    t = None
    if n >= 2 and d.std(ddof=1) > 0: t = float(d.mean() / (d.std(ddof=1) / math.sqrt(n)))
    m_h, m_c = (float(np.mean(h2)) if h2 else None), (float(np.mean(c30)) if c30 else None)
    if len(h2) < MIN_TRADES: v = "COLLECTING"
    elif m_h < m_c or m_h < 0: v = "KILL"
    elif t is not None and t >= T_PASS and m_h > 0: v = "PASS"
    else: v = "INCONCLUSIVE" if len(h2) < FINAL_TRADES else "NOT_CONFIRMED"
    return {"verdict": v, "sessions": n, "h2_trades": len(h2), "c30_trades": len(c30), "h2_mean": m_h, "c30_mean": m_c, "paired_t": t, "mean_daily_diff": float(d.mean()) if n else None,
            "h2_stops": sum(1 for r in use for x in _trades(r, "h2_trades") if x["reason"] == "stop")}


def report() -> str:
    j = judge(); f = lambda x, p="{:+.2f}": "n/a" if x is None else p.format(x)
    return (f"NOISE_STOP05 forward, {j['sessions']} paired sessions, H2 {j['h2_trades']} trades (mean {f(j['h2_mean'])} pts, {j['h2_stops']} stops), C30 {j['c30_trades']} trades (mean {f(j['c30_mean'])} pts), "
            f"paired t {f(j['paired_t'])}, verdict {j['verdict']} (judged at {MIN_TRADES} H2 trades, final at {FINAL_TRADES})")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in ("run", "report"): raise SystemExit("usage: python3 -m algo.noise_stop05 run | report")
    if argv[0] == "report": print(report()); return 0
    r = run(); print(f"NOISE_STOP05: {r['evening']['note']}; settled {r['settle']}; chain {'ok' if r['chain_ok'] else 'BROKEN'}"); return 0


if __name__ == "__main__":
    sys.exit(main())
