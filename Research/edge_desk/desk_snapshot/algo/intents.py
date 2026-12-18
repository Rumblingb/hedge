"""Honest prospective capture: the genie writes an INTENT before the entry, the journal settles only intents as forward evidence. Paper only, no orders, no broker, no keys.

  An intent is one line in <data dir>/intents/YYYYMMDD.jsonl (the UK date it was written), appended once and never edited:
    intent_id, rule, rule_version (hash of genie_edges.py), written_at (timezone aware), symbol, side, planned_entry_at (timezone aware, in the FUTURE of written_at),
    entry_basis ("open"), reference_price and reference_date (the last completed close the rule looked at), stop (none: the rules have no stop, the exit is by time),
    exit (time exit: the close of the h th session counting the entry session as the first), horizon_days, cost_bp, stage, decision, weight, tags.
  settle() prices an intent only AFTER its entry session opened and its exit session closed: entry price is the open of the entry session, exit price the close of the exit session,
  result is the signed return in bp minus the round trip cost. The journal row has source "intent", recorded_at = written_at, entry_at = planned_entry_at and the intent_id, which is
  what journal.is_forward checks. A row built from history after the fact is source "reconstructed" (or "replay") and never counts as forward evidence or toward small live.
  Writing refuses an intent whose planned entry is not at least LEAD after the write, so no row can be backdated into forward evidence.

  python3 -m algo.intents status      counts of written, waiting and settled intents
  python3 -m algo.intents settle      price every intent whose entry and exit sessions are finished
"""
from __future__ import annotations
import hashlib, json, os, sys
from datetime import datetime, time, timedelta, timezone, date
from zoneinfo import ZoneInfo
import pandas as pd
from algo import journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NY, UK, UTC = ZoneInfo("America/New_York"), ZoneInfo("Europe/London"), timezone.utc
LEAD = timedelta(minutes=5)


def dir_() -> str:
    d = os.path.join(journal.data_dir(), "intents"); os.makedirs(d, exist_ok=True); return d


def rule_version() -> str:
    try:
        with open(os.path.join(ROOT, "algo", "genie_edges.py"), "rb") as f: return hashlib.sha256(f.read()).hexdigest()[:12]
    except OSError: return "unknown"


def _is_session(d: date) -> bool:
    from algo import shadow_rules as R
    return R.is_session(d)


def planned_entry_at(symbol: str, now: datetime) -> datetime:
    """The next tradable open strictly more than LEAD after `now`: 09:30 ET on the next NYSE session, or the next 00:00 UTC for crypto. Timezone aware."""
    now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    if journal.is_crypto(symbol):
        t = datetime.combine(now.date(), time(0), UTC)
        while t <= now + LEAD: t += timedelta(days=1)
        return t
    d = now.astimezone(NY).date(); t = datetime.combine(d, time(9, 30), NY)
    while t.astimezone(UTC) <= now + LEAD or not _is_session(t.date()): t = datetime.combine(t.date() + timedelta(days=1), time(9, 30), NY)
    return t


def exit_session(symbol: str, entry_day: date, horizon: int) -> date:
    """The session whose close is the exit: the entry session counts as the first, so horizon 1 exits at the close of the entry day."""
    n = max(int(horizon), 1) - 1
    if journal.is_crypto(symbol): return entry_day + timedelta(days=n)
    from algo import shadow_rules as R
    d = entry_day
    for _ in range(n): d = R.next_session(d)
    return d


def intent_id(rule: str, symbol: str, side: str, entry_day) -> str:
    return f"{rule}|{entry_day}|{symbol}|{side}"


def make(rule, symbol, side, ref_price, ref_date, horizon, cost_bp, now, tags=None, stage=None, decision=None, weight=None, state_as_of=None) -> dict:
    now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC); at = planned_entry_at(symbol, now)
    entry_day = at.astimezone(UTC if journal.is_crypto(symbol) else NY).date(); x = exit_session(symbol, entry_day, horizon)
    return {"intent_id": intent_id(rule, symbol, side, entry_day), "rule": rule, "rule_version": rule_version(), "written_at": now.isoformat(timespec="seconds"), "symbol": symbol, "side": side,
            "planned_entry_at": at.isoformat(timespec="seconds"), "entry_basis": "open", "reference_price": float(ref_price), "reference_date": str(ref_date), "stop": None,
            "stop_note": "the rule has no stop; the exit is by time", "exit": {"type": "time", "sessions": max(int(horizon), 1), "basis": "close", "planned_exit_date": str(x)},
            "horizon_days": int(horizon), "cost_bp": cost_bp, "stage": stage, "decision": decision, "weight": weight, "state_as_of": state_as_of, "tags": tags or {}}


def load() -> list:
    out = []
    for f in sorted(os.listdir(dir_())):
        if not f.endswith(".jsonl"): continue
        with open(os.path.join(dir_(), f)) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try: out.append(json.loads(line))
                    except ValueError: continue
    return out


def write(rows: list, now: datetime | None = None) -> dict:
    """Append new intents (first write wins: a later identical intent_id is a duplicate and changes nothing). Refuses an entry that is not in the future of the write."""
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    have = {r["intent_id"] for r in load()}; res = {"written": 0, "duplicate": 0, "refused": [], "file": None}
    p = os.path.join(dir_(), f"{now.astimezone(UK):%Y%m%d}.jsonl"); res["file"] = p
    with open(p, "a") as f:
        for r in rows:
            if r["intent_id"] in have: res["duplicate"] += 1; continue
            try:
                w, e = datetime.fromisoformat(r["written_at"]), datetime.fromisoformat(r["planned_entry_at"])
                if w.tzinfo is None or e.tzinfo is None or e - w < LEAD or w > now + timedelta(seconds=5): raise ValueError("planned entry must be timezone aware and at least 5 minutes after the write, written_at not in the future")
            except (KeyError, ValueError) as ex:
                res["refused"].append(f"{r.get('intent_id')}: {ex}"); continue
            f.write(json.dumps(r, default=str) + "\n"); have.add(r["intent_id"]); res["written"] += 1
    return res


def counts() -> dict:
    rows = load(); done = set()
    for edge in journal.all_edges():
        for r in journal.load(edge):
            if r.get("intent_id"): done.add(r["intent_id"])
    return {"intents": len(rows), "settled": sum(1 for r in rows if r["intent_id"] in done), "waiting": sum(1 for r in rows if r["intent_id"] not in done)}


def settle(now: datetime | None = None, fetch=None) -> dict:
    """Price intents whose entry session opened and exit session closed. Missing bars leave the intent waiting (fail closed). Never prices an intent early, never reads a bar the intent could not have waited for."""
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    fetch = fetch or journal.fetch_bars; out = {"settled": 0, "waiting": 0, "failed": []}; cache: dict = {}
    done = {r["intent_id"] for e in journal.all_edges() for r in journal.load(e) if r.get("intent_id")}
    for it in load():
        if it["intent_id"] in done: continue
        try:
            sym, h = it["symbol"], int(it["horizon_days"]); at = datetime.fromisoformat(it["planned_entry_at"]); crypto = journal.is_crypto(sym)
            E = at.astimezone(UTC if crypto else NY).date(); X = date.fromisoformat(it["exit"]["planned_exit_date"])
            if now < at or X > journal.last_complete(sym, now): out["waiting"] += 1; continue
            if sym not in cache: cache[sym] = fetch(sym)
            d = cache[sym].copy(); d.index = [pd.Timestamp(i).date() for i in d.index]
            if E not in d.index or X not in d.index: out["waiting"] += 1; continue
            ent, ext = float(d.loc[E, "Open"]), float(d.loc[X, "Close"]); sd = 1 if it["side"] == "long" else -1
            if not (ent > 0 and ext > 0): raise ValueError("bad price")
            ret = sd * (ext / ent - 1) * 1e4 - float(it["cost_bp"])
            row_date = E - timedelta(days=1) if crypto else E          # journal.is_forward: a crypto row is dated by the signal day, the entry is the next 00:00 UTC
            ok = journal.record_intent_result(it["rule"], {"edge": it["rule"], "date": str(row_date), "symbol": sym, "side": it["side"], "entry_price": round(ent, 4), "horizon_days": h, "cost_bp": it["cost_bp"],
                                                           "regime_tags": json.dumps(it.get("tags") or {}), "exit_date": str(X), "exit_price": round(ext, 4), "result_bp": round(ret, 2), "source": "intent",
                                                           "recorded_at": it["written_at"], "entry_at": it["planned_entry_at"], "intent_id": it["intent_id"]})
            out["settled"] += int(ok)
        except Exception as e:
            out["failed"].append(f"{it.get('intent_id')}: {type(e).__name__}: {str(e)[:60]}"); out["waiting"] += 1
    return out


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if a and a[0] == "settle": print(settle()); return 0
    print(counts()); return 0


if __name__ == "__main__":
    sys.exit(main())
