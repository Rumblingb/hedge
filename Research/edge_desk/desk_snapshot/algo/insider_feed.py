"""INSIDER_BUY_100K: officer and director open market purchases from SEC Form 4, captured as forward INTENTS before the entry. Paper and shadow only, no orders, no broker, no keys.

Frozen spec (SPEC_TEXT below, sha256 in SPEC_SHA256 and in the genie registry meta). One signal = one Form 4 filing with code P purchases of at least 100k USD by an officer or director,
no 10b5-1 plan mention, one signal per issuer per 60 days, price above 5 USD and 20 day average dollar volume between 5m and 200m USD. Enter at the open of the first session after the
signal date, exit at the close of the 5th session (entry session is the first, horizon 5 as in algo/intents.py). 5 percent sleeve, equal weight, at most 10 concurrent.

Data: EDGAR daily index (form.YYYYMMDD.idx) for the list of Form 4 filings, then each filing's full submission text (acceptance time and the ownership XML). User-Agent is sent on every
request, at most about 7 requests a second. Raw index files and the raw submissions of every filing that has a P row are cached under <data dir>/insider/. Price and volume come from yfinance.

  python3 -m algo.insider_feed run [--date YYYY-MM-DD] [--no-intents]   process the latest EDGAR business day (or the given day), write intents, write desk/INSIDER_FEED.md
  python3 -m algo.insider_feed status                                    last run result
  python3 -m algo.insider_feed report                                    forward trades: net at 10 bp per side and at the 23 bp per side penalty

A network problem never crashes the rest of the desk: run_safe() catches everything, records the error in insider/status.json and desk/INSIDER_FEED.md, and algo/health.py reports it.
A signal whose entry open is already too close or past when the filing is processed is MISSED and is never backdated into an intent.
"""
from __future__ import annotations
import hashlib, json, os, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, time as dtime, timedelta, timezone
from zoneinfo import ZoneInfo
import pandas as pd

RULE = "INSIDER_BUY_100K"
UA = "RajivDesk research your-email@example.com"
NY, UK, UTC = ZoneInfo("America/New_York"), ZoneInfo("Europe/London"), timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MIN_VALUE, MIN_PRICE, ADV_MIN, ADV_MAX, ADV_N = 100_000.0, 5.0, 5e6, 200e6, 20
DEDUPE_DAYS, HORIZON, SLEEVE, MAX_CONC = 60, 5, 0.05, 10
COST_SIDE_BP, PENALTY_SIDE_BP = 10.0, 23.0
KILL_N, KILL_MEAN_BP = 120, 10.0
CLOSE_ET = dtime(16, 0)
MIN_GAP = 0.15                       # seconds between EDGAR requests: under 7 a second, the SEC limit is 10
MAX_DAYS_PER_RUN = 5

SPEC_TEXT = """INSIDER_BUY_100K frozen spec v1 (8 Oct 2026). Long only, no stops, paper and shadow only.
Signal: an SEC Form 4 (not 4/A) with open market purchases, transaction code P in the non derivative table, reported by an officer or a director (reportingOwnerRelationship isOfficer or isDirector),
where the sum of shares x price of the P rows in ONE filing is at least 100000 USD. A filing with the aff10b5One flag or any footnote that mentions 10b5-1 is excluded.
One signal per issuer (CIK) per 60 calendar days: a later signal inside 60 days of an earlier signal for the same issuer is dropped.
Universe: last close before the signal date above 5 USD, and the 20 session average of close x volume (raw prices) between 5 million and 200 million USD.
Signal date: the filing acceptance time in New York. Accepted after 16:00 ET, or on a day that is not a session: the next session. Otherwise the same day.
Entry: the open of the first session after the signal date. Exit: the close of the 5th session counting the entry session as the first (horizon 5, as algo/intents.py).
Sleeve: 5 percent of equity, equal weight across concurrent signals, at most 10 concurrent. A signal that arrives with 10 already open is skipped.
Costs: 10 bp per side in the headline result, and a 23 bp per side penalty column reported next to it.
Kill rule: after about 120 forward trades (settled intents), if the mean net return (10 bp per side) is under 10 bp, demote.
"""
SPEC_SHA256 = hashlib.sha256(SPEC_TEXT.encode()).hexdigest()

RE_10B5 = re.compile(r"10\s*b\s*5\s*-?\s*1", re.I)
RE_IDX = re.compile(r"^(\S+)\s+(.*?)\s+(\d{1,10})\s+(\d{8})\s+(edgar/data/\S+)\s*$")


class FeedError(RuntimeError):
    """A network or parse problem the desk must see."""


class NotFound(FeedError):
    pass


# ------------------------------------------------------------------ paths
def data_dir() -> str:
    from algo import journal
    d = os.path.join(journal.data_dir(), "insider")
    for s in ("", "index", "raw", "parsed"): os.makedirs(os.path.join(d, s), exist_ok=True)
    return d


def desk_report_path() -> str:
    from algo import journal
    return os.path.join(journal.data_dir(), "INSIDER_FEED.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "INSIDER_FEED.md")


def _jl(path: str) -> list:
    out = []
    if os.path.exists(path):
        for ln in open(path):
            ln = ln.strip()
            if ln:
                try: out.append(json.loads(ln))
                except ValueError: continue
    return out


def _append(path: str, rows: list):
    with open(path, "a") as f:
        for r in rows: f.write(json.dumps(r, default=str, sort_keys=True) + "\n")


# ------------------------------------------------------------------ http (injectable; tests never touch the network)
_last = [0.0]


def http_get(url: str, tries: int = 4) -> bytes:
    for k in range(tries):
        wait = MIN_GAP - (time.monotonic() - _last[0])
        if wait > 0: time.sleep(wait)
        _last[0] = time.monotonic()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise NotFound(f"404 {url}")
            if e.code in (403, 429, 500, 502, 503, 504) and k < tries - 1: time.sleep(2.0 * (k + 1)); continue
            raise FeedError(f"HTTP {e.code} {url}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            if k < tries - 1: time.sleep(2.0 * (k + 1)); continue
            raise FeedError(f"{type(e).__name__}: {str(e)[:80]} {url}")
    raise FeedError(f"no answer {url}")


# ------------------------------------------------------------------ calendar helpers
def _R():
    from algo import shadow_rules as R
    return R


def signal_date(accepted: datetime) -> date:
    """Same day when accepted at or before 16:00 ET on a session; otherwise the next session."""
    a = accepted.astimezone(NY); d = a.date()
    return _R().next_session(d) if (a.time() > CLOSE_ET or not _R().is_session(d)) else d


def entry_day(sig: date) -> date: return _R().next_session(sig)


def exit_day(entry: date) -> date:
    from algo import intents
    return intents.exit_session("X", entry, HORIZON)


# ------------------------------------------------------------------ EDGAR index and filing parsing
def parse_index(text: str) -> list:
    """Form 4 rows (form type exactly 4) of an EDGAR form.idx, one per accession."""
    out, seen = [], set()
    for ln in text.splitlines():
        m = RE_IDX.match(ln)
        if not m or m.group(1) != "4": continue
        path = m.group(5); acc = os.path.basename(path)[:-4] if path.endswith(".txt") else os.path.basename(path)
        if acc in seen: continue
        seen.add(acc); out.append({"accession": acc, "path": path, "cik": m.group(3), "name": m.group(2).strip(), "filed": m.group(4)})
    return out


def _b(x) -> bool: return str(x or "").strip().lower() in ("1", "true")


def _t(el, p: str) -> str:
    if el is None: return ""
    n = el.find(p); return (n.text or "").strip() if n is not None and n.text else ""


def _num(x):
    try: return float(str(x).replace(",", ""))
    except ValueError: return None


def parse_submission(text: str) -> dict:
    """Acceptance time (New York, aware) and the ownership XML of a full submission .txt."""
    m = re.search(r"<ACCEPTANCE-DATETIME>\s*(\d{14})", text)
    x = re.search(r"<XML>\s*(.*?)</XML>", text, re.S)
    if not m or not x: raise FeedError("submission has no acceptance time or no XML")
    acc = datetime.strptime(m.group(1), "%Y%m%d%H%M%S").replace(tzinfo=NY)
    return {"accepted": acc, "xml": x.group(1).strip()}


def parse_form4_xml(xml: str) -> dict:
    """Fields the rule needs from the ownership XML. P value = sum of shares x price over the non derivative code P rows."""
    root = ET.fromstring(xml)
    iss = root.find("issuer"); owners = []
    for ro in root.findall("reportingOwner"):
        rel = ro.find("reportingOwnerRelationship")
        owners.append({"name": _t(ro, "reportingOwnerId/rptOwnerName"), "cik": _t(ro, "reportingOwnerId/rptOwnerCik"), "is_officer": _b(_t(rel, "isOfficer")), "is_director": _b(_t(rel, "isDirector")),
                       "is_ten_percent": _b(_t(rel, "isTenPercentOwner")), "title": _t(rel, "officerTitle")})
    foot = {f.get("id"): " ".join("".join(f.itertext()).split()) for f in root.findall("footnotes/footnote")}
    flag = _b(_t(root, "aff10b5One")); txs = []
    for tx in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
        txs.append({"code": _t(tx, "transactionCoding/transactionCode"), "date": _t(tx, "transactionDate/value"), "shares": _num(_t(tx, "transactionAmounts/transactionShares/value")),
                    "price": _num(_t(tx, "transactionAmounts/transactionPricePerShare/value")), "ad": _t(tx, "transactionAmounts/transactionAcquiredDisposedCode/value"),
                    "security": _t(tx, "securityTitle/value"), "footnotes": [f.get("id") for f in tx.iter("footnoteId")]})
    p = [t for t in txs if t["code"] == "P" and t["shares"] and t["price"]]
    return {"doc_type": _t(root, "documentType"), "issuer_cik": _t(iss, "issuerCik"), "issuer_name": _t(iss, "issuerName"), "symbol": _t(iss, "issuerTradingSymbol").upper(), "owners": owners,
            "officer_or_director": any(o["is_officer"] or o["is_director"] for o in owners), "aff10b5One": flag, "footnote_10b5_1": any(RE_10B5.search(v) for v in foot.values()),
            "plan_10b5_1": flag or any(RE_10B5.search(v) for v in foot.values()), "n_p_rows": len(p), "p_value": float(sum(t["shares"] * t["price"] for t in p)), "txs": txs, "footnotes": foot}


def compact(accession: str, accepted: datetime, f: dict) -> dict:
    """What is kept for every parsed filing (the raw XML is cached too when the filing has a P row)."""
    return {"accession": accession, "accepted_et": accepted.astimezone(NY).isoformat(timespec="seconds"), "issuer_cik": f["issuer_cik"], "issuer_name": f["issuer_name"], "symbol": f["symbol"],
            "p_value": round(f["p_value"], 2), "n_p_rows": f["n_p_rows"], "officer_or_director": f["officer_or_director"], "plan_10b5_1": f["plan_10b5_1"],
            "owners": [o["name"] for o in f["owners"]], "title": next((o["title"] for o in f["owners"] if o["title"]), "")}


def qualifies(c: dict) -> tuple:
    """(True, "") or (False, reason) for the filing level part of the rule."""
    if c["n_p_rows"] == 0: return False, "no code P purchase"
    if c["p_value"] < MIN_VALUE: return False, f"purchases {c['p_value']:.0f} USD under {MIN_VALUE:.0f}"
    if not c["officer_or_director"]: return False, "not an officer or director"
    if c["plan_10b5_1"]: return False, "10b5-1 plan"
    if not c["symbol"] or c["symbol"] in ("NONE", "N/A"): return False, "no trading symbol"
    return True, ""


# ------------------------------------------------------------------ price and volume universe, dedupe, capacity
def yahoo_bars(sym: str):
    """Raw Close and Volume per date from yfinance (3 months), None when Yahoo has nothing for the symbol, FeedError when the call itself breaks."""
    try:
        import yfinance as yf
        d = yf.Ticker(sym.replace(".", "-")).history(period="3mo", auto_adjust=False)
    except Exception as e:
        raise FeedError(f"yahoo {sym}: {type(e).__name__}: {str(e)[:60]}")
    if d is None or d.empty or "Close" not in d or "Volume" not in d: return None
    d = d[["Close", "Volume"]].dropna(); d.index = [pd.Timestamp(i).date() for i in d.index]
    return d[~pd.Index(d.index).duplicated()]


def universe_check(bars, sig: date) -> tuple:
    """(ok, reason, stats). Uses only sessions strictly before the signal date."""
    if bars is None or len(bars) == 0: return False, "no price data", None
    d = bars[[i < sig for i in bars.index]]
    if len(d) < ADV_N: return False, f"only {len(d)} sessions of history", None
    w = d.tail(ADV_N); price = float(d["Close"].iloc[-1]); adv = float((w["Close"] * w["Volume"]).mean()); st = {"price": round(price, 4), "adv_usd": round(adv), "ref_date": str(d.index[-1])}
    if not price > MIN_PRICE: return False, f"price {price:.2f} not above {MIN_PRICE:.0f}", st
    if not (ADV_MIN <= adv <= ADV_MAX): return False, f"20 day dollar volume {adv / 1e6:.1f}m outside {ADV_MIN / 1e6:.0f}m to {ADV_MAX / 1e6:.0f}m", st
    return True, "", st


def recent_signal(signals: list, issuer_cik: str, sig: date):
    """The earlier signal record for the same issuer less than 60 calendar days away, else None."""
    for s in signals:
        if s.get("issuer_cik") == issuer_cik and abs((sig - date.fromisoformat(s["signal_date"])).days) < DEDUPE_DAYS: return s
    return None


def concurrent_at(signals: list, day: date) -> int:
    """Accepted positions whose holding window (entry session to exit session) contains `day`."""
    return sum(1 for s in signals if s.get("status") == "accepted" and date.fromisoformat(s["entry_day"]) <= day <= date.fromisoformat(s["exit_day"]))


def build_intent(c: dict, sig: date, E: date, X: date, st: dict, weight: float, k: int, now: datetime) -> dict:
    """An intent in the format of algo/intents.py with the entry and exit of THIS rule (the frozen spec decides the entry day, not the next open after now)."""
    from algo import intents
    row = intents.make(RULE, c["symbol"], "long", st["price"], st["ref_date"], HORIZON, 2 * COST_SIDE_BP, now, stage="PAPER", decision="trade", weight=weight)
    at = datetime.combine(E, dtime(9, 30), NY)                       # same form as intents.make: New York time for equities
    row.update(intent_id=intents.intent_id(RULE, c["symbol"], "long", E), planned_entry_at=at.isoformat(timespec="seconds"), rule_version=intents.rule_version())
    row["exit"] = {"type": "time", "sessions": HORIZON, "basis": "close", "planned_exit_date": str(X)}
    row["tags"] = {"spec_sha256": SPEC_SHA256, "accession": c["accession"], "issuer_cik": c["issuer_cik"], "issuer": c["issuer_name"], "owners": c["owners"], "title": c["title"], "purchase_usd": c["p_value"],
                   "accepted_et": c["accepted_et"], "signal_date": str(sig), "entry_day": str(E), "exit_day": str(X), "price": st["price"], "adv_usd": st["adv_usd"], "concurrent": k,
                   "sleeve": SLEEVE, "cost_side_bp": COST_SIDE_BP, "penalty_cost_side_bp": PENALTY_SIDE_BP, "penalty_roundtrip_bp": 2 * PENALTY_SIDE_BP}
    return row


def evaluate(cands: list, signals: list, bars_fn, now: datetime, write_intents: bool = True) -> dict:
    """Run the signal rules on filing level candidates (already qualified), oldest acceptance first. `signals` is the persistent ledger, extended in place with every real signal.
    Returns {"decisions": [...], "intents": [...], "new_signals": [...]}."""
    from algo import intents
    dec, rows, new = [], [], []
    for c in sorted(cands, key=lambda x: x["accepted_et"]):
        accepted = datetime.fromisoformat(c["accepted_et"]); sig = signal_date(accepted); E = entry_day(sig); X = exit_day(E)
        d = {"accession": c["accession"], "symbol": c["symbol"], "issuer_cik": c["issuer_cik"], "accepted_et": c["accepted_et"], "signal_date": str(sig), "entry_day": str(E), "exit_day": str(X), "purchase_usd": c["p_value"]}
        prior = recent_signal(signals, c["issuer_cik"], sig)
        if prior: d.update(status="rejected_dedupe", reason=f"signal for this issuer on {prior['signal_date']} within {DEDUPE_DAYS} days"); dec.append(d); continue
        ok, why, st = universe_check(bars_fn(c["symbol"]), sig)
        if not ok: d.update(status="rejected_universe", reason=why); dec.append(d); continue
        rec = {**d, "stats": st}; k = concurrent_at(signals, E) + 1
        at = datetime.combine(E, dtime(9, 30), NY)
        if at.astimezone(UTC) - now.astimezone(UTC) < intents.LEAD: rec.update(status="missed", reason=f"entry open {at:%a %d %b %H:%M} ET is not at least 5 minutes ahead of the processing time"); signals.append(rec); new.append(rec); dec.append(rec); continue
        if k > MAX_CONC: rec.update(status="skipped_capacity", reason=f"{MAX_CONC} positions already open at the entry"); signals.append(rec); new.append(rec); dec.append(rec); continue
        w = round(SLEEVE / min(k, MAX_CONC), 5); rec.update(status="accepted", reason="", weight=w, concurrent=k)
        if write_intents: rows.append(build_intent(c, sig, E, X, st, w, k, now))
        signals.append(rec); new.append(rec); dec.append(rec)
    return {"decisions": dec, "intents": rows, "new_signals": new}


# ------------------------------------------------------------------ the daily run
def _prev_session(d: date) -> date:
    d = d - timedelta(1)
    while not _R().is_session(d): d -= timedelta(1)
    return d


def index_url(day: date) -> str: return f"https://www.sec.gov/Archives/edgar/daily-index/{day.year}/QTR{(day.month - 1) // 3 + 1}/form.{day:%Y%m%d}.idx"


def get_index_text(day: date, fetch, now: datetime) -> str:
    """The day's form.idx. A finished day is cached and reused; the current day is always fetched again (the file grows until the day ends)."""
    p = os.path.join(data_dir(), "index", f"form.{day:%Y%m%d}.idx")
    if day < now.astimezone(NY).date() and os.path.exists(p): return open(p, encoding="utf-8", errors="replace").read()
    try: text = fetch(index_url(day)).decode("utf-8", "replace")
    except NotFound: raise
    except FeedError as e:
        if "HTTP 403" in str(e) and day >= now.astimezone(NY).date(): raise NotFound(f"index for {day} not published yet ({e})")     # SEC answers 403 for a daily index file that does not exist yet
        raise
    if "Form Type" not in text[:2000]: raise FeedError(f"index for {day} is not a form.idx file")
    open(p, "w", encoding="utf-8").write(text); return text


def pick_days(now: datetime, fetch, state: dict, only: date | None) -> list:
    """[(day, index text)] oldest first: the latest session with an index, plus any unprocessed sessions since the last processed one (at most MAX_DAYS_PER_RUN)."""
    if only: return [(only, get_index_text(only, fetch, now))]
    d = now.astimezone(NY).date()
    if not _R().is_session(d): d = _prev_session(d)
    for _ in range(6):
        try: latest, text = d, get_index_text(d, fetch, now); break
        except NotFound: d = _prev_session(d)
    else: raise FeedError("no EDGAR daily index found for the last 6 sessions")
    done = set(state.get("processed", [])); last = max(done) if done else None
    days = [latest]
    if last:
        x = _prev_session(latest)
        while str(x) > last and len(days) < MAX_DAYS_PER_RUN: days.insert(0, x); x = _prev_session(x)
    out = []
    for x in days:
        if str(x) in done: continue
        out.append((x, text if x == latest else get_index_text(x, fetch, now)))
    return out


def _state_path() -> str: return os.path.join(data_dir(), "state.json")
def _load_state() -> dict:
    try: return json.load(open(_state_path()))
    except (OSError, ValueError): return {}


def fetch_filings(day: date, forms: list, fetch, res: dict) -> list:
    """Parse every Form 4 of the day (cached per accession in parsed/YYYYMMDD.jsonl, so a re run only fetches what is missing). Returns the compact rows."""
    pf = os.path.join(data_dir(), "parsed", f"{day:%Y%m%d}.jsonl"); done = {r["accession"]: r for r in _jl(pf)}; streak = 0
    for f in forms:
        if f["accession"] in done: continue
        try:
            text = fetch("https://www.sec.gov/Archives/" + f["path"]).decode("utf-8", "replace"); sub = parse_submission(text); px = parse_form4_xml(sub["xml"])
            c = compact(f["accession"], sub["accepted"], px)
            if px["n_p_rows"]: open(os.path.join(data_dir(), "raw", f"{f['accession']}.txt"), "w", encoding="utf-8").write(text)
            _append(pf, [c]); done[f["accession"]] = c; streak = 0
        except (ET.ParseError, FeedError) as e:
            if isinstance(e, ET.ParseError) or "no acceptance time" in str(e):      # a malformed filing is recorded and skipped, it must not block the day
                c = {"accession": f["accession"], "error": f"parse: {str(e)[:60]}"}; _append(pf, [c]); done[f["accession"]] = c; res["parse_errors"] += 1; continue
            res["errors"].append(f"{day} {f['accession']}: {e}"); res["fetch_errors"] += 1; streak += 1
            if streak >= 5: raise FeedError(f"EDGAR unreachable: 5 filings in a row failed ({e})")
    return [r for r in done.values() if "error" not in r]


def run(now: datetime | None = None, fetch=None, bars=None, only_date: date | None = None, write_intents: bool = True) -> dict:
    """One pass. Raises nothing for a bad filing; FeedError for a day that could not be fetched (run_safe turns that into a loud status)."""
    from algo import intents
    now = (now or datetime.now(UTC)).astimezone(UTC); fetch = fetch or http_get; bars = bars or yahoo_bars; state = _load_state(); cache: dict = {}
    res = {"ok": True, "ran_at": now.astimezone(UK).isoformat(timespec="seconds"), "days": [], "forms4": 0, "parsed": 0, "p_filings": 0, "candidates": 0, "signals": 0, "accepted": 0, "written": 0, "missed": 0,
           "skipped_capacity": 0, "rejected_dedupe": 0, "rejected_universe": 0, "no_price_data": 0, "fetch_errors": 0, "parse_errors": 0, "errors": [], "refused": [], "decisions": [], "spec_sha256": SPEC_SHA256}

    def bars_fn(sym):
        if sym not in cache: cache[sym] = bars(sym)
        return cache[sym]
    signals = _jl(os.path.join(data_dir(), "signals.jsonl")); seen_acc = {s["accession"] for s in signals}
    for day, text in pick_days(now, fetch, state, only_date):
        forms = parse_index(text); res["forms4"] += len(forms)
        rows = fetch_filings(day, forms, fetch, res); res["parsed"] += len(rows)
        P = [r for r in rows if r["n_p_rows"] > 0]; res["p_filings"] += len(P)
        cands = []
        for r in P:
            ok, why = qualifies(r)
            if ok and r["accession"] not in seen_acc: cands.append(r)
        res["candidates"] += len(cands)
        out = evaluate(cands, signals, bars_fn, now, write_intents)
        nd = [d for d in out["decisions"] if d["status"] == "rejected_universe" and d["reason"] == "no price data"]
        if len(nd) >= 3 and len(nd) == len(out["decisions"]): raise FeedError(f"Yahoo returned no price data for any of {len(nd)} candidates (network or vendor problem)")
        if write_intents and out["intents"]:
            w = intents.write(out["intents"], now); res["written"] += w["written"]; res["refused"] += w["refused"]
        for d in out["decisions"]:
            res["decisions"].append(d)
            if d["status"] in ("missed", "skipped_capacity", "rejected_dedupe", "rejected_universe"): res[d["status"]] += 1
        res["no_price_data"] += len(nd); res["signals"] += len(out["new_signals"]); res["accepted"] += sum(1 for s in out["new_signals"] if s["status"] == "accepted")
        _append(os.path.join(data_dir(), "signals.jsonl"), out["new_signals"]); _append(os.path.join(data_dir(), "candidates.jsonl"), [{**d, "run": res["ran_at"], "day": str(day)} for d in out["decisions"]])
        seen_acc |= {s["accession"] for s in out["new_signals"]}
        if res["fetch_errors"] == 0 and not only_date and day < now.astimezone(NY).date():       # the current day's index is still growing: it is looked at again
            state.setdefault("processed", []).append(str(day)); state["processed"] = sorted(set(state["processed"]))[-60:]
        res["days"].append(str(day))
    json.dump(state, open(_state_path(), "w"), indent=1)
    if res["fetch_errors"]: res["ok"] = False
    res["kill"] = kill_check()
    return res


# ------------------------------------------------------------------ forward evidence, kill rule, status files, health
def forward_rows() -> list:
    """Settled forward intents of this rule with gross, net at 10 bp per side and net at the 23 bp per side penalty."""
    from algo import journal
    out = []
    for r in journal.settled(RULE):
        if not journal.is_forward(r): continue
        try:
            net = float(r["result_bp"]); gross = net + float(r.get("cost_bp") or 2 * COST_SIDE_BP)
            out.append({"date": r.get("date"), "symbol": r.get("symbol"), "gross_bp": gross, "net_bp": net, "net_penalty_bp": gross - 2 * PENALTY_SIDE_BP})
        except (TypeError, ValueError): continue
    return out


def forward_stats() -> dict:
    rows = forward_rows(); n = len(rows)
    m = lambda k: (sum(r[k] for r in rows) / n) if n else None
    return {"n": n, "mean_gross_bp": m("gross_bp"), "mean_net_bp": m("net_bp"), "mean_net_penalty_bp": m("net_penalty_bp"), "kill_n": KILL_N, "kill_mean_bp": KILL_MEAN_BP}


def kill_check() -> dict:
    """After KILL_N forward trades, a mean net return (10 bp per side) under KILL_MEAN_BP demotes the rule in the shadow book's demotion file (WATCH, weight 0; only a person removes it)."""
    s = forward_stats(); s["triggered"] = False
    if s["n"] >= KILL_N and s["mean_net_bp"] < KILL_MEAN_BP:
        s["triggered"] = True
        try:
            from algo import shadow_book as SB
            SB.demote(RULE, f"kill rule: mean net {s['mean_net_bp']:+.1f} bp over {s['n']} forward trades, under {KILL_MEAN_BP:.0f} bp", f"insider_feed forward_stats, spec sha256 {SPEC_SHA256[:16]}")
        except Exception as e: s["demote_error"] = f"{type(e).__name__}: {str(e)[:80]}"
    return s


def status_path() -> str: return os.path.join(data_dir(), "status.json")


def load_status() -> dict:
    try: return json.load(open(status_path()))
    except (OSError, ValueError): return {}


def write_status(res: dict) -> str:
    slim = {k: v for k, v in res.items() if k != "decisions"}; slim["decisions_n"] = len(res.get("decisions", []))
    json.dump(slim, open(status_path(), "w"), indent=1, default=str)
    L = ["# Insider feed (INSIDER_BUY_100K)", "", f"Written {datetime.now(UK):%a %d %b %Y %H:%M} UK by python3 -m algo.insider_feed. Paper and shadow only, no orders.", "",
         ("OK" if res["ok"] else "ERROR: the feed did not complete, see below. Nothing else in the desk was stopped.") + f" {summary_line(res)}", "", f"Frozen spec sha256 {SPEC_SHA256}", ""]
    if res.get("errors"): L += ["## Errors", ""] + [f"* {e}" for e in res["errors"][:20]] + ([f"* ... {len(res['errors']) - 20} more"] if len(res["errors"]) > 20 else []) + [""]
    if res.get("refused"): L += ["## Intents refused", ""] + [f"* {e}" for e in res["refused"]] + [""]
    D = res.get("decisions", [])
    if D:
        L += ["## Signals and decisions this run", "", "| symbol | signal date | entry | exit | purchase USD | decision | note |", "|---|---|---|---|---|---|---|"]
        for d in D: L.append(f"| {d['symbol']} | {d['signal_date']} | {d['entry_day']} | {d['exit_day']} | {d['purchase_usd']:,.0f} | {d['status']} | {d.get('reason', '')} |")
        L.append("")
    k = res.get("kill") or forward_stats()
    L += ["## Forward evidence", "", f"Settled forward trades {k['n']} of about {KILL_N} needed for the kill test." + ("" if not k["n"] else f" Mean gross {k['mean_gross_bp']:+.1f} bp, net at 10 bp a side {k['mean_net_bp']:+.1f} bp, net at the 23 bp a side penalty {k['mean_net_penalty_bp']:+.1f} bp."),
          f"Kill rule: at {KILL_N} trades a mean net under {KILL_MEAN_BP:.0f} bp demotes the rule." + (" TRIGGERED: demoted." if k.get("triggered") else ""), ""]
    p = desk_report_path(); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("\n".join(L) + "\n"); return p


def summary_line(res: dict) -> str:
    if not res.get("days") and not res.get("ok", True): return f"INSIDER_FEED ERROR: {'; '.join(res.get('errors', ['unknown'])[:2])}"
    s = (f"INSIDER_FEED days {', '.join(res.get('days', [])) or 'none'}: {res.get('forms4', 0)} Form 4, {res.get('p_filings', 0)} with code P, {res.get('candidates', 0)} pass the filing rules, "
         f"{res.get('signals', 0)} signals ({res.get('accepted', 0)} accepted, {res.get('missed', 0)} missed, {res.get('skipped_capacity', 0)} capacity, rejected {res.get('rejected_dedupe', 0)} dedupe and {res.get('rejected_universe', 0)} universe), "
         f"{res.get('written', 0)} intents written")
    return s + ("" if res.get("ok", True) else f"; ERROR {res.get('fetch_errors', 0)} filings not fetched, see desk/INSIDER_FEED.md")


def run_safe(**kw) -> dict:
    """run() that never raises: any failure becomes a loud status (status.json, desk/INSIDER_FEED.md, algo/health.py) and the rest of the desk carries on."""
    try: res = run(**kw)
    except Exception as e:
        res = {"ok": False, "ran_at": datetime.now(UK).isoformat(timespec="seconds"), "days": [], "errors": [f"{type(e).__name__}: {str(e)[:200]}"], "decisions": [], "fetch_errors": 1, "spec_sha256": SPEC_SHA256}
    try: write_status(res)
    except Exception as e: res.setdefault("errors", []).append(f"status not written: {type(e).__name__}: {str(e)[:80]}")
    return res


def health_problems() -> list:
    """For algo/health.py: a problem line when the last feed run did not complete. Reads one small file, never calls a vendor."""
    try:
        s = load_status()
        if s and not s.get("ok", True): return [f"insider feed run of {str(s.get('ran_at', ''))[:16]} did not complete: {'; '.join(s.get('errors', ['unknown'])[:2])[:200]}"]
    except Exception: pass
    return []


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv); cmd = a[0] if a else "status"
    if cmd == "run":
        kw = {"write_intents": "--no-intents" not in a}
        if "--date" in a: kw["only_date"] = date.fromisoformat(a[a.index("--date") + 1])
        r = run_safe(**kw); print(summary_line(r))
        for e in r.get("errors", [])[:10]: print("  ERROR", e)
        for d in r.get("decisions", []): print(f"  {d['symbol']:6s} signal {d['signal_date']} entry {d['entry_day']} exit {d['exit_day']} {d['purchase_usd']:>12,.0f} USD  {d['status']} {d.get('reason', '')}")
        return 0 if r["ok"] else 1
    if cmd == "report": print(json.dumps(forward_stats(), indent=1)); return 0
    print(json.dumps({k: v for k, v in load_status().items() if k != "decisions"}, indent=1)); return 0


if __name__ == "__main__":
    sys.exit(main())
