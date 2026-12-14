"""Append only intent store for rules whose entry or exit depends on the path (NQ_PDH_PDL_BREAK, GLD_DONCHIAN55). Paper only, no orders, no broker, no keys.

The plain time exit intents of algo/intents.py cannot describe these rules, so they have their own store, with the same honesty rules:
  * an intent is one line in <data dir>/intents_path/<RULE>.jsonl, written BEFORE the earliest possible fill, never edited, a repeated intent_id is refused
  * each line carries prev = sha256 of the previous raw line, so a changed or removed line breaks the chain (verify_chain)
  * a line whose earliest fill is not at least LEAD after written_at is refused: nothing can be backdated into forward evidence
  * the result of an intent goes to <RULE>.outcomes.jsonl (also append only, one line per intent_id); a priced round trip becomes a journal row with source "intent"
Never touches the broker, the guard or ARMED.
"""
from __future__ import annotations
import hashlib, json, os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from algo import journal

UTC, UK = timezone.utc, ZoneInfo("Europe/London")
LEAD = timedelta(minutes=5)


def dir_() -> str:
    d = os.path.join(journal.data_dir(), "intents_path"); os.makedirs(d, exist_ok=True); return d


def _p(rule: str, kind: str = "intents") -> str:
    return os.path.join(dir_(), f"{rule}.jsonl" if kind == "intents" else f"{rule}.outcomes.jsonl")


def _lines(p: str) -> list:
    if not os.path.exists(p): return []
    return [l for l in open(p).read().splitlines() if l.strip()]


def _sha(s: str) -> str: return hashlib.sha256(s.encode()).hexdigest()


def load(rule: str) -> list:
    out = []
    for l in _lines(_p(rule)):
        try: out.append(json.loads(l))
        except ValueError: continue
    return out


def outcomes(rule: str) -> list:
    out = []
    for l in _lines(_p(rule, "outcomes")):
        try: out.append(json.loads(l))
        except ValueError: continue
    return out


def verify_chain(rule: str) -> tuple:
    """(True, n) when every line's prev matches the sha256 of the raw line before it, else (False, first bad line number)."""
    prev = ""
    for k, l in enumerate(_lines(_p(rule)), 1):
        try: d = json.loads(l)
        except ValueError: return False, k
        if d.get("prev", "") != prev: return False, k
        prev = _sha(l)
    return True, len(_lines(_p(rule)))


def write(rule: str, rows: list, now: datetime | None = None) -> dict:
    """Append new intents. Each row needs intent_id, written_at and earliest_fill_at (timezone aware). First write wins, a later identical intent_id is a duplicate."""
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    have = {r["intent_id"] for r in load(rule)}; res = {"written": 0, "duplicate": 0, "refused": []}
    ls = _lines(_p(rule)); prev = _sha(ls[-1]) if ls else ""
    with open(_p(rule), "a") as f:
        for r in rows:
            if r["intent_id"] in have: res["duplicate"] += 1; continue
            try:
                w, e = datetime.fromisoformat(r["written_at"]), datetime.fromisoformat(r["earliest_fill_at"])
                if w.tzinfo is None or e.tzinfo is None or e - w < LEAD or w > now + timedelta(seconds=5): raise ValueError("earliest fill must be timezone aware and at least 5 minutes after the write, written_at not in the future")
            except (KeyError, ValueError) as ex:
                res["refused"].append(f"{r.get('intent_id')}: {ex}"); continue
            line = json.dumps(dict(r, prev=prev), default=str, sort_keys=True); f.write(line + "\n"); prev = _sha(line); have.add(r["intent_id"]); res["written"] += 1
    return res


def add_outcome(rule: str, rec: dict) -> bool:
    """Append one outcome for an intent. Once per intent_id."""
    if any(o.get("intent_id") == rec["intent_id"] for o in outcomes(rule)): return False
    with open(_p(rule, "outcomes"), "a") as f: f.write(json.dumps(rec, default=str, sort_keys=True) + "\n")
    return True


def waiting(rule: str | None = None) -> list:
    """Intents with no outcome yet (still to be priced), for the evidence receipt's open exposure."""
    rules = [rule] if rule else sorted({f.split(".")[0] for f in os.listdir(dir_()) if f.endswith(".jsonl") and ".outcomes" not in f})
    out = []
    for r in rules:
        done = {o["intent_id"] for o in outcomes(r)}
        out += [i for i in load(r) if i["intent_id"] not in done and i.get("decision") != "no_trade"]
    return out
