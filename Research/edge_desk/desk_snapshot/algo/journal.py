"""One generic PAPER journal for every edge the genie evaluates. It records would trades and prices them later.
No orders, no broker, no keys. Files: <data dir>/journal/<EDGE>.csv, one row per edge, date and symbol.

  record(...)  append a would trade (deduped on edge + date + symbol)
  settle()     price matured rows with yfinance closes: exit at the close `horizon_days` sessions after the entry date,
               result_bp = signed return in bp minus the round trip cost. Missing data leaves the row open (fail closed).
  import_external()  edges journalled elsewhere are READ, not duplicated: NOISE_NQ from live/journal.csv,
               SPY and IWM overnight dip from algo/data/dip_journal.csv (settled by overnight_dip.py).
Env: LIVING_DATA_DIR redirects all living algo data (tests use it). LIVE_JOURNAL and DIP_JOURNAL redirect the two external sources.
"""
from __future__ import annotations
import csv, json, math, os
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NY = ZoneInfo("America/New_York")
COLS = ["edge", "date", "symbol", "side", "entry_price", "horizon_days", "cost_bp", "regime_tags", "exit_date", "exit_price", "result_bp", "source", "recorded_at", "entry_at", "intent_id"]
# source: "intent" (an intent written by the genie BEFORE the entry, priced afterwards, algo/intents.py: the forward evidence), "paper" or "live" (only forward when recorded_at and entry_at prove it was
# captured before the entry), "replay" (walk forward replay of history, algo/replay.py), "reconstructed" (built from history after the fact, never forward evidence, never counts toward small live).
EXTERNAL = ("NOISE_NQ", "SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP")     # priced by their own journals, only imported here


def data_dir() -> str:
    return os.environ.get("LIVING_DATA_DIR") or os.path.join(ROOT, "algo", "data")


def path(edge: str) -> str:
    d = os.path.join(data_dir(), "journal"); os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{edge}.csv")


def all_edges() -> list[str]:
    d = os.path.join(data_dir(), "journal")
    return sorted(f[:-4] for f in os.listdir(d) if f.endswith(".csv")) if os.path.isdir(d) else []


def load(edge: str) -> list[dict]:
    p = path(edge)
    rows = list(csv.DictReader(open(p))) if os.path.exists(p) else []
    for r in rows: r["source"] = r.get("source") or "unverified"      # legacy source label retained; missing capture provenance cannot count as forward
    return rows


def is_forward(r: dict) -> bool:
    """Forward evidence needs an explicit source and a decision captured before entry.
    Legacy and after-the-fact rows remain research observations, never promotion evidence.
    This is a provenance gate, not proof of broker fills or execution quality.
    """
    if r.get("source") not in ("paper", "live", "intent"): return False
    if r.get("source") == "intent" and not r.get("intent_id"): return False
    try:
        recorded = datetime.fromisoformat(r["recorded_at"])
        entry = datetime.fromisoformat(r["entry_at"])
        if recorded.tzinfo is None or entry.tzinfo is None: return False
        now = datetime.now(timezone.utc)
        if recorded > entry or recorded > now or entry > now: return False
        session_entry = entry.astimezone(timezone.utc if is_crypto(r["symbol"]) else NY)
        entry_day = session_entry.date()
        if is_crypto(r["symbol"]) and session_entry.timetz().replace(tzinfo=None) == time(0):
            entry_day -= pd.Timedelta(days=1)
        if str(entry_day) != str(r["date"]): return False
        if r.get("exit_date") and (r["exit_date"] < r["date"] or r["exit_date"] > str(now.astimezone(timezone.utc if is_crypto(r["symbol"]) else NY).date())): return False
        return True
    except (KeyError, TypeError, ValueError):
        return False


def _save(edge: str, rows: list[dict]):
    p = path(edge); tmp = p + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    os.replace(tmp, p)


def settled(edge: str) -> list[dict]:
    return [r for r in load(edge) if r.get("result_bp") not in (None, "")]


def regime_tags(state: dict) -> dict:
    """Vol regime, trend regime, rates shock and the VIX/VIX3M bucket, from the genie state."""
    b, ratio = state["buckets"], state["vol"]["vix_term_ratio"]
    return {"vol": b["vol_regime"], "trend": b["trend_regime"], "rates_shock": "yes" if b["rates_shock"] else "no",
            "term": "below_0.9" if ratio < 0.9 else "0.9_to_1.0" if ratio < 1.0 else "above_1.0"}


def gamma_tag(date) -> str:
    """'neg', 'pos' or 'na': QQQ dealer gamma proxy at the last close strictly BEFORE the row date (known before any entry on that date). See algo/gamma.py."""
    try:
        from algo import gamma
        return gamma.tag(str(date)[:10])
    except Exception:
        return "na"


def with_gamma(tags, date) -> dict:
    t = dict(tags or {}); t.setdefault("gamma", gamma_tag(date)); return t


def tag_gamma_all() -> dict:
    """One time backfill: add the gamma tag to every journal row that lacks one (metadata only, results and provenance are untouched)."""
    out = {"rows": 0, "tagged": 0}
    for edge in all_edges():
        rows, changed = load(edge), False
        for r in rows:
            out["rows"] += 1
            try: t = json.loads(r.get("regime_tags") or "{}")
            except ValueError: t = {}
            if "gamma" not in t: t["gamma"] = gamma_tag(r["date"]); r["regime_tags"] = json.dumps(t); changed = True; out["tagged"] += 1
        if changed: _save(edge, rows)
    return out


def record(edge, date, symbol, side, entry_price, horizon_days, cost_bp, regime_tags=None, source="paper", entry_at=None) -> bool:
    """Append a would trade. Returns False (and writes nothing) for a duplicate or a bad price.
    A forward row replaces a replay row for the same edge, date and symbol (the forward one is the real observation).
    Every row carries a gamma tag (QQQ gamma at the prior close)."""
    regime_tags = with_gamma(regime_tags, date)
    try: px = float(entry_price)
    except (TypeError, ValueError): return False
    if not math.isfinite(px) or px <= 0 or side not in ("long", "short"): return False
    captured = datetime.now(timezone.utc)
    if entry_at is None:
        if source in ("paper", "live"): source = "reconstructed"      # no planned entry was captured first: an after the fact would trade, never forward evidence
        # A completed-close observation captured later fails is_forward by design.
        d = datetime.fromisoformat(str(date)).date()
        entry_at = (datetime.combine(d + pd.Timedelta(days=1), time(0), timezone.utc)
                    if is_crypto(symbol) else datetime.combine(d, time(16), NY)).isoformat()
    row = {"recorded_at": captured.isoformat(), "entry_at": str(entry_at), "edge": edge, "date": str(date), "symbol": symbol, "side": side, "entry_price": round(px, 4), "horizon_days": int(horizon_days),
           "cost_bp": cost_bp, "regime_tags": json.dumps(regime_tags or {}), "exit_date": "", "exit_price": "", "result_bp": "", "source": source}
    rows = load(edge)
    for i, r in enumerate(rows):
        if r["date"] == row["date"] and r["symbol"] == symbol and r["source"] != "intent":
            if r["source"] in ("replay", "reconstructed") and source not in ("replay", "reconstructed"): rows[i] = row; _save(edge, rows); return True
            return False
    _save(edge, rows + [row]); return True


def record_settled(edge, date, symbol, side, entry_price, horizon_days, cost_bp, regime_tags, exit_date, exit_price, result_bp, source="replay") -> bool:
    """Append an already priced row (replay). Never overwrites an existing row."""
    regime_tags = with_gamma(regime_tags, date); rows = load(edge)
    if source in ("paper", "live"): source = "reconstructed"        # an already priced row was built after the fact: it can never be forward evidence
    if any(r["date"] == str(date) and r["symbol"] == symbol and r["source"] != "intent" for r in rows): return False
    rows.append({"edge": edge, "date": str(date), "symbol": symbol, "side": side, "entry_price": round(float(entry_price), 4), "horizon_days": int(horizon_days),
                 "cost_bp": cost_bp, "regime_tags": json.dumps(regime_tags or {}), "exit_date": str(exit_date), "exit_price": round(float(exit_price), 4),
                 "result_bp": round(float(result_bp), 2), "source": source})
    _save(edge, rows); return True


def _upsert(edge: str, row: dict) -> bool:
    rows = load(edge)
    for i, r in enumerate(rows):
        if r["date"] == row["date"] and r["symbol"] == row["symbol"] and r["source"] != "intent":
            if r["source"] == "replay": rows[i] = row; _save(edge, rows); return True                # the real desk row supersedes a replay row
            if not r["result_bp"] and row["result_bp"] != "":
                r.update({k: row[k] for k in ("exit_date", "exit_price", "result_bp")}); _save(edge, rows); return True
            return False
    _save(edge, rows + [row]); return True


def record_intent_result(edge: str, row: dict) -> bool:
    """Append a priced intent (source intent). Deduped on intent_id only; an existing replay or reconstructed row for the same day is a different observation and stays."""
    if row.get("source") != "intent" or not row.get("intent_id"): return False
    row = dict(row); row["regime_tags"] = json.dumps(with_gamma(json.loads(row.get("regime_tags") or "{}"), row["date"])); rows = load(edge)
    if any(r.get("intent_id") == row["intent_id"] for r in rows): return False
    _save(edge, rows + [row]); return True


def relabel_reconstructed() -> dict:
    """Idempotent: rows labelled paper or live that do not pass is_forward were built or captured after the fact; they become source reconstructed (metadata only, results unchanged).
    Edges journalled by another desk journal (EXTERNAL) keep their labels: they are imported unverified and already fail is_forward."""
    out = {"relabelled": 0}
    for edge in all_edges():
        if edge in EXTERNAL: continue
        rows, changed = load(edge), False
        for r in rows:
            if r["source"] in ("paper", "live") and not is_forward(r): r["source"] = "reconstructed"; changed = True; out["relabelled"] += 1
        if changed: _save(edge, rows)
    return out


def yahoo(symbol: str) -> str:
    return symbol.replace("/", "-")


def is_crypto(symbol: str) -> bool:
    return "/" in symbol or symbol.endswith("-USD")


def fetch_closes(symbol: str) -> pd.Series:
    """Daily closes indexed by date. Tests replace this function."""
    import yfinance as yf
    d = yf.download(yahoo(symbol), period="6mo", auto_adjust=True, progress=False)
    c = d["Close"]; c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    return c.dropna()


def fetch_bars(symbol: str) -> pd.DataFrame:
    """Daily Open and Close indexed by date (auto adjusted). Tests replace this function."""
    import yfinance as yf
    d = yf.download(yahoo(symbol), period="6mo", auto_adjust=True, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d[["Open", "Close"]].dropna()


SESSION_DONE_ET = time(16, 20)          # a NY session counts as finished from 16:20 ET (was 16:30). The closing print is in by then, and the 21:25 UK daily run is 16:25 ET in winter, so 16:30 made the run miss the day.


def last_complete(symbol: str, now: datetime | None = None) -> date:
    """Latest fully finished session date: UTC yesterday for crypto, else the last NY session closed by 16:20 ET."""
    now = now or datetime.now(timezone.utc)
    if is_crypto(symbol): return (now.astimezone(timezone.utc) - pd.Timedelta(days=1)).date()
    n = now.astimezone(NY); d = n.date()
    if n.weekday() < 5 and n.time() >= SESSION_DONE_ET: return d
    return np.busday_offset(d, -1, roll="backward").astype(object) if n.weekday() < 5 else np.busday_offset(d, 0, roll="backward").astype(object)


def _dates(s: pd.Series) -> pd.Series:
    s = s.copy(); s.index = [pd.Timestamp(i).date() for i in s.index]; return s


def settle(asof: date | None = None, now: datetime | None = None) -> dict:
    """Price every matured open row. asof caps the exit date (default: last complete session per symbol)."""
    out = {"settled": 0, "open": 0, "failed": []}; cache: dict = {}
    for edge in all_edges():
        if edge in EXTERNAL: continue
        rows, changed = load(edge), False
        for r in rows:
            if r["result_bp"] != "": continue
            sym = r["symbol"]; lim = asof or last_complete(sym, now)
            try:
                if sym not in cache: cache[sym] = _dates(fetch_closes(sym))
                c = cache[sym]; after = c[[d > date.fromisoformat(r["date"]) and d <= lim for d in c.index]]
                h = int(r["horizon_days"])
                if len(after) < h: out["open"] += 1; continue
                ex_d, ex_p = after.index[h - 1], float(after.iloc[h - 1])
                ret = (ex_p / float(r["entry_price"]) - 1) * 1e4 * (1 if r["side"] == "long" else -1)
                r.update(exit_date=str(ex_d), exit_price=round(ex_p, 4), result_bp=round(ret - float(r["cost_bp"]), 2)); changed = True; out["settled"] += 1
            except Exception as e:
                out["failed"].append(f"{edge} {sym} {r['date']}: {type(e).__name__}: {str(e)[:60]}"); out["open"] += 1
        if changed: _save(edge, rows)
    return out


def import_external() -> dict:
    """Read the dip journal and the NQ desk journal into the generic journal (no duplicates, results carried over)."""
    n = {"dip": 0, "noise": 0}
    dp = os.environ.get("DIP_JOURNAL") or os.path.join(data_dir(), "dip_journal.csv")
    if os.path.exists(dp):
        for r in csv.DictReader(open(dp)):
            edge = f"{r['symbol']}_OVERNIGHT_DIP"
            row = {"edge": edge, "date": r["date"], "symbol": r["symbol"], "side": "long", "entry_price": r["entry_price"], "horizon_days": 1, "cost_bp": 2,
                   "regime_tags": json.dumps(with_gamma({"vix": r.get("vix", "")}, r["date"])), "exit_date": r.get("exit_date", ""), "exit_price": r.get("exit_price", ""),
                   "result_bp": r.get("result_bp", ""), "source": "paper"}
            n["dip"] += _upsert(edge, row)
    lp = os.environ.get("LIVE_JOURNAL") or (None if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "live", "journal.csv"))
    if lp and os.path.exists(lp):
        for r in csv.DictReader(open(lp)):
            side, e, x = int(float(r["side"])), float(r["entry"]), float(r["exit"])
            row = {"edge": "NOISE_NQ", "date": r["date"], "symbol": "NQ", "side": "long" if side > 0 else "short", "entry_price": e, "horizon_days": 0,
                   "cost_bp": 1, "regime_tags": json.dumps(with_gamma({}, r["date"])), "exit_date": r["date"], "exit_price": x, "result_bp": round(side * (x / e - 1) * 1e4 - 1, 2), "source": "live"}
            n["noise"] += _upsert("NOISE_NQ", row)
    return n


if __name__ == "__main__":
    print(import_external(), settle())
