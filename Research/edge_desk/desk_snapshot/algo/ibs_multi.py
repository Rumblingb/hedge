"""IBS_MULTI: the desk's IBS_QQQ rule (RSI(2) below 10 and IBS below 0.25 at the close, exit when RSI(2) is above 50) applied unchanged to nine liquid US listed ETFs. Paper only, no orders, no broker, no keys.

Frozen spec in SPEC_TEXT (sha256 in SPEC_SHA256, in the genie registry meta and in the evidence receipt). Status PAPER, evidence NO_EVIDENCE until forward rows exist.
REFERENCE TEXT ONLY (cloud replication r21, 8 Oct 2026, the exact desk ibs_rsi2 rule, untuned, on 12 markets never used to find it, 2bp per side): 12 of 12 positive, pooled +0.45 percent per trade,
t 8.3 (3.8 clustered by month). That is a reference. It is NOT a desk replay and it is NOT evidence here.

Two timing conventions, kept apart on purpose:
  * the shadow book (algo/shadow_rules.py r_ibs_multi) follows the desk's IBS_QQQ convention: decided on the close of session D and filled at that close (the run_daily.py close leg, tif cls).
  * the forward intents here follow the genie's IBS_QQQ intent convention: the daily run happens after the close, so the intent for the signal on the close of D is written that evening and the
    entry is the NEXT OPEN (entry basis open). The exit is the standing rule: the close of the first session from the entry session on whose RSI(2) is above 50.
Forward capture, every evening after the close (python3 -m algo.living daily, step fwdrules), same store as algo/nq_orb15.py (algo/path_intents.py, hash chained):
  * INTENT per ETF with a signal, written before the entry (at least 5 minutes ahead), never edited.
  * settle() prices an intent only when its exit session has finished: one journal row, source intent, recorded_at = the intent's write time, entry_at = the planned open.
  * a signal whose next open has already passed (the desk did not run in time) writes nothing and is reported as MISSED: no row is ever built after the fact.
"""
from __future__ import annotations
import hashlib, json, math
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, path_intents as PI

RULE = "IBS_MULTI"
SYMBOLS = ["QQQ", "SPY", "IWM", "DIA", "EFA", "EWJ", "EWG", "EWU", "EEM"]
UTC, UK, NY = timezone.utc, ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
FROZEN_ON = date(2026, 10, 8)
RSI_IN, IBS_IN, RSI_OUT = 10.0, 0.25, 50.0
COST_SIDE_BP = 2.0
MAX_SHARE = 1.0 / len(SYMBOLS)
REF_VOL, VOL_DAYS = 0.01, 20

SPEC_TEXT = """IBS_MULTI frozen spec v1 (8 Oct 2026). Paper only. The desk's IBS_QQQ rule (algo/edges.py ibs_rsi2), unchanged, on nine US listed ETFs: QQQ SPY IWM DIA EFA EWJ EWG EWU EEM.
Per ETF, from its own auto adjusted daily bars: IBS = (close minus low) / (high minus low). RSI(2) = 100 minus 100 / (1 + U / D) where U and D are the exponentially weighted means (alpha 0.5, pandas default adjust) of the up and down closes.
Signal: at the close of session D, RSI(2) below 10 and IBS below 0.25, and no position in that ETF. Long only. One position per ETF.
Exit: the close of the first session after the entry on which RSI(2) is above 50 (the entry session counts), no stop, no time limit.
Size: each ETF gets an equal risk share of the sleeve, scaled by its 20 day volatility: share = (1/9) x min(1, 0.01 / vol20), vol20 = standard deviation of the last 20 daily returns. Never more than 1/9 of the sleeve in one ETF.
Costs: 2 bp per side (4 bp round trip).
Timing: shadow book decides on the close of D and fills at that close (the desk's IBS_QQQ convention). Forward intents: written the evening of D, entry at the next open, exit at the close of the exit session.
Kill and promotion rules: none are set here. The proof tracker (desk/PROOF.md) shows how many forward trades are needed and a kill flag after 30 trades.
"""
SPEC_SHA256 = hashlib.sha256(SPEC_TEXT.encode()).hexdigest()

REFERENCE = {"pooled_mean_pct": 0.45, "pooled_t": 8.3, "clustered_t": 3.8, "markets_positive": "12 of 12", "cost_side_bp": 2,
             "per_market_pct": {"SPY": 0.67, "IWM": 0.64, "DIA": 0.50, "EFA": 0.22, "EWJ": 0.61, "EWG": 0.25, "EWU": 0.39, "EEM": 0.84, "^GDAXI": 0.21, "^FTSE": 0.26, "^N225": 0.39, "^STOXX50E": 0.44},
             "source": "cloud replication r21, 8 Oct 2026, exact desk ibs_rsi2 rule, untuned, 12 markets never used to find it (REFERENCE text, not a desk replay, not evidence here)"}
# Desk data cross check (a throw away script on the cached Yahoo bars, 1993 to 7 Oct 2026, 2 bp a side, NOT the harness and NOT ingested): 2,288 trades on the nine ETFs, 5.9 trades a month over the last
# ten years, signal close to exit close +62.1 bp per trade (sd 254), next open to exit close +47.2 bp per trade (sd 243), since Oct 2016 +34.2 bp (sd 235) on the next open fill.
TRADES_PER_MONTH, SD_BP_ESTIMATE = 5.9, 243.0


# ------------------------------------------------------------------ rule pieces (shared with the shadow rule)
def share(vol20) -> float:
    """Equal risk share of the sleeve: (1/9) x min(1, 0.01 / vol20). 0 when the volatility is not known (no trade without it)."""
    try: v = float(vol20)
    except (TypeError, ValueError): return 0.0
    if not math.isfinite(v): return 0.0
    return MAX_SHARE if v <= REF_VOL else MAX_SHARE * REF_VOL / v


def rsi2(c: pd.Series) -> pd.Series:
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5).mean()
    return 100 - 100 / (1 + up / dn)


def indicators(d: pd.DataFrame) -> pd.DataFrame:
    """Daily bars (Open High Low Close, date index) to r2, ibs and vol20, all causal."""
    c = d["Close"]; rng = (d["High"] - d["Low"]).replace(0, np.nan)
    return pd.DataFrame({"r2": rsi2(c), "ibs": (c - d["Low"]) / rng, "vol20": c.pct_change().rolling(VOL_DAYS).std()}, index=d.index)


# ------------------------------------------------------------------ data
def fetch_daily(symbol: str) -> pd.DataFrame:
    """Daily bars, auto adjusted, two years, date index. Tests replace this function."""
    import yfinance as yf
    d = yf.download(symbol, period="2y", auto_adjust=True, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d[["Open", "High", "Low", "Close"]].dropna()


def _clean(d: pd.DataFrame) -> pd.DataFrame:
    d = d[["Open", "High", "Low", "Close"]].astype(float).copy(); ix = pd.DatetimeIndex(d.index)
    d.index = (ix.tz_localize(None) if ix.tz is not None else ix).normalize()
    return d[~d.index.duplicated()].sort_index().dropna()


def _now(now):
    now = now or datetime.now(UTC); return now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)


def _frames(fetch) -> tuple:
    out, bad = {}, []
    for s in SYMBOLS:
        try: out[s] = _clean((fetch or fetch_daily)(s))
        except Exception as e: bad.append(f"{s} {type(e).__name__}")
    return out, bad


# ------------------------------------------------------------------ the evening intents
def _open_intents() -> list:
    done = {o["intent_id"] for o in PI.outcomes(RULE)}
    return [i for i in PI.load(RULE) if i["intent_id"] not in done and i.get("decision") != "no_trade"]


def evening(now: datetime | None = None, fetch=None, frames=None) -> dict:
    """Write an intent for every ETF whose close of the last finished session is a signal and that has no open intent. Entry: the open of the next session, which must still be at least 5 minutes away."""
    from algo import shadow_rules as R
    now = _now(now); out = {"written": 0, "refused": [], "missed": [], "signals": [], "note": ""}
    D = pd.Timestamp(journal.last_complete("SPY", now)); E = pd.Timestamp(R.next_session(D)); at = datetime.combine(E.date(), time(9, 30), NY).astimezone(UTC)
    if D.date() < FROZEN_ON: out["note"] = f"before the freeze date {FROZEN_ON}"; return out
    fr, bad = frames if frames is not None else _frames(fetch)
    notes = ["no data: " + ", ".join(bad)] if bad else []
    held = {i["symbol"] for i in _open_intents()}; rows = []
    for s in SYMBOLS:
        d = fr.get(s)
        if d is None: continue
        if D not in d.index: notes.append(f"{s} has no bar for {D.date()}"); continue
        ind = indicators(d.loc[:D]).iloc[-1]
        if not (ind.r2 < RSI_IN and ind.ibs < IBS_IN): continue
        if s in held: continue                                   # the desk rule holds one position per ETF: a signal while an intent is open is not a new trade
        w = share(ind.vol20); out["signals"].append(s)
        if w <= 0: notes.append(f"{s} signal without a 20 day volatility, no trade"); continue
        if at - now < PI.LEAD: out["missed"].append(s); continue
        rows.append({"intent_id": f"{RULE}|{E.date()}|{s}", "rule": RULE, "rule_sha256": SPEC_SHA256, "written_at": now.isoformat(timespec="seconds"), "symbol": s, "side": "long", "planned_session": str(E.date()),
                     "earliest_fill_at": at.isoformat(timespec="seconds"), "fill_basis": "open of the session after the signal close", "decision": "trade", "why_no_trade": [], "reference_date": str(D.date()),
                     "reference_close": round(float(d.loc[D, "Close"]), 4), "r2": round(float(ind.r2), 2), "ibs": round(float(ind.ibs), 3), "vol20": round(float(ind.vol20), 5), "share": round(w, 5),
                     "exit_rule": "close of the first session from the entry session on with RSI(2) above 50, no stop, no time limit", "cost_side_bp": COST_SIDE_BP, "data": "yahoo_daily"})
    if rows:
        r = PI.write(RULE, rows, now); out["written"] = r["written"]; out["refused"] = r["refused"]
    out["note"] = (f"signals on the {D.date()} close: {', '.join(out['signals']) or 'none'}; entry at the {E.date()} open" + (f"; MISSED (next open too close or past) {', '.join(out['missed'])}" if out["missed"] else "")
                   + ("; " + "; ".join(notes) if notes else ""))
    return out


# ------------------------------------------------------------------ settle
def settle(now: datetime | None = None, fetch=None, frames=None) -> dict:
    """Price an intent once its exit session has finished: entry at the open of the planned session, exit at the close of the first session from there with RSI(2) above 50. Missing data leaves it waiting."""
    now = _now(now); res = {"priced": 0, "trades": 0, "waiting": 0}; todo = _open_intents()
    if not todo: return res
    last = pd.Timestamp(journal.last_complete("SPY", now)); fr, bad = frames if frames is not None else _frames(fetch); stamp = now.isoformat(timespec="seconds")
    for it in todo:
        s, E = it["symbol"], pd.Timestamp(it["planned_session"])
        d = fr.get(s)
        if d is None or E > last or E not in d.index: res["waiting"] += 1; continue
        ind = indicators(d); ix = ind.index; k0 = ix.get_loc(E); hit = None
        for k in range(k0, len(ix)):
            if ix[k] > last: break
            if ind.r2.iloc[k] > RSI_OUT: hit = k; break
        if hit is None: res["waiting"] += 1; continue
        X = ix[hit]; ent, ext = float(d.loc[E, "Open"]), float(d.loc[X, "Close"])
        if not (ent > 0 and ext > 0): res["waiting"] += 1; continue
        w, at = datetime.fromisoformat(it["written_at"]), datetime.fromisoformat(it["earliest_fill_at"]); bp = round((ext / ent - 1) * 1e4 - 2 * COST_SIDE_BP, 2)
        rec = {"intent_id": it["intent_id"], "logged_at": stamp, "data": "yahoo_daily", "entry_session": str(E.date()), "exit_session": str(X.date()), "entry": ent, "exit": ext, "result_bp": bp}; res["priced"] += 1
        if w >= at: rec.update(status="entry_before_intent", note="the entry is not after the intent write time: not counted"); PI.add_outcome(RULE, rec); continue
        tags = {"share": it.get("share"), "vol20": it.get("vol20"), "r2": it.get("r2"), "ibs": it.get("ibs"), "signal_date": it.get("reference_date")}
        ok = journal.record_intent_result(RULE, {"edge": RULE, "date": str(E.date()), "symbol": s, "side": "long", "entry_price": round(ent, 4), "horizon_days": int(hit - k0 + 1), "cost_bp": 2 * COST_SIDE_BP,
                                                 "regime_tags": json.dumps(tags), "exit_date": str(X.date()), "exit_price": round(ext, 4), "result_bp": bp, "source": "intent", "recorded_at": it["written_at"],
                                                 "entry_at": it["earliest_fill_at"], "intent_id": it["intent_id"]})
        rec.update(status="settled", journal_row=bool(ok)); res["trades"] += int(ok); PI.add_outcome(RULE, rec)
    return res


def run(now: datetime | None = None, fetch=None) -> dict:
    """The living daily step: settle finished trades first, then write tonight's intents. One download per ETF shared by both."""
    fr = _frames(fetch); st = settle(now, frames=fr); ev = evening(now, frames=fr); ok, n = PI.verify_chain(RULE)
    return {"settle": st, "evening": ev, "chain_ok": ok, "intents": n}
