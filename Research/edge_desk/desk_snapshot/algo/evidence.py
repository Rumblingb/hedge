"""Evidence reconciliation: one table per tracked rule, one receipt per day, and every status label derived from the latest receipt. Research only: no orders, no keys.

Each rule has a STABLE ID (its ladder name, never reused) and a VERSION HASH: sha256 over the hashes of its code and parameters (the genie condition and registry parameters,
the harness card file, the shadow rule function, the intraday lab strategy, or the condor model). A changed hash is a new version (algo/data/evidence/versions.json).
Evidence is kept in strictly separate types and is never added across types:
  historical replay          backtests and walk forward replays of old data (harness cards, the intraday lab, journal rows with source replay)
  forward reconstructed      would trades built after the fact (source reconstructed, and legacy rows with no capture proof)
  forward intent settled     intents written BEFORE the entry and priced after the exit (source intent), plus paper or live rows whose timestamps prove the capture came first
  simulated quote fills      the shadow book's simulated fills (not broker fills; for the condor, a modelled credit with no quotes)
  broker confirmed fills     fills confirmed by a broker (algo/data/broker_fills.csv), none exist
A replay row never counts as forward proof; only the intent and verified capture type counts toward forward statistics and toward small live.

STATUS (derived by derive_status, written into algo/data/evidence/receipt_YYYYMMDD.json and read by the ladder, genie, scorecard and pre open brief):
  OFF, BLOCKED, UNVERIFIED (assumed fills, no quotes), DEMOTED (shadow WATCH weight 0), ALARM (forward below its floor), NO_EVIDENCE, REPLAY_ONLY (no forward row yet),
  FORWARD_EARLY (fewer than 30 forward trades), FORWARD_BUILDING (30 to 59), FORWARD_UNCONFIRMED (60 or more but mean or t too low), FORWARD_SUPPORTED (60 or more, mean above 0, t at least 2).
  FORWARD_SUPPORTED is still only a flag: promotion to small live needs Rajiv.

  python3 -m algo.evidence          rebuild the receipt and desk/EVIDENCE.md now
  python3 -m algo.evidence status   print the status of every rule from the latest receipt
"""
from __future__ import annotations
import csv, glob, hashlib, inspect, json, math, os, re, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import numpy as np

UK, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LSEG_CATALOG = os.environ.get("LSEG_CATALOG") or "/Users/brain/lse-edge/cache/catalog.parquet"
LSEG_DOCS = ("/Users/brain/lse-edge/options/tape.py", "/Users/brain/lse-edge/options/condor.py", "/Users/brain/lse-edge/options/spread.py")
EARLY_N, BUILD_N, SUPPORT_N, SUPPORT_T = 30, 60, 60, 2.0
TYPES = ("replay", "reconstructed", "intent", "verified_capture", "unverified")
BLOCKED_STUDIES = {
    "STOCK_MOVER_STUDY": {
        "status": "BLOCKED", "title": "Stocks that move 5 to 20 percent and their industry spillovers",
        "reason": "A fair continuation versus reversal test needs data this desk does not have: the full point in time universe including delisted and merged names (the cached files hold survivors), trading halts and corporate actions, short borrow availability and fees, "
                  "and news or filings stamped with their publication time. Without them the result would be survivorship biased and could not be traded at the prices assumed.",
        "data_needed": ["point in time constituents with delistings and corporate actions", "halt and limit up or down history", "short borrow rate and availability by name and date",
                        "news and filing feed with publication timestamps (not date only)", "non movers and losing names in the same universe, selected by information available before entry", "industry and beta peer map as of each date"]}}


# ------------------------------------------------------------------ paths and small helpers
def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def ev_dir() -> str:
    d = os.path.join(data_dir(), "evidence"); os.makedirs(d, exist_ok=True); return d


def md_path() -> str:
    return os.path.join(data_dir(), "EVIDENCE.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "EVIDENCE.md")


def _sha(b) -> str:
    return hashlib.sha256(b if isinstance(b, bytes) else str(b).encode()).hexdigest()


def _src(o) -> str:
    try: return inspect.getsource(o)
    except (OSError, TypeError): return f"<no source {getattr(o, '__name__', o)}>"


def _file_sha(p: str) -> str | None:
    try:
        with open(p, "rb") as f: return _sha(f.read())
    except OSError: return None


def _f(v):
    try:
        x = float(v); return x if math.isfinite(x) else None
    except (TypeError, ValueError): return None


# ------------------------------------------------------------------ the rule id and version hash
def card_files() -> dict:
    """edge name or card id -> card path, read from the META text of every card (no card code is run)."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "algo", "cards", "*.py"))):
        b = os.path.basename(p)
        if b.startswith("_") or b in ("__init__.py", "TEMPLATE.py"): continue
        t = open(p).read(); i = re.search(r'\bid\s*=\s*"([^"]+)"', t); e = re.search(r'\bedge\s*=\s*"([^"]+)"', t)
        if i: out.setdefault(i.group(1), p)
        if e: out.setdefault(e.group(1), p)
    return out


def components(name: str) -> dict:
    """sha256 of every piece of code and parameters that defines the rule. Empty pieces are left out."""
    c = {}
    try:
        from algo import genie_edges as E
        spec = E.REGISTRY.get(name)
        if spec: c["genie_condition"] = _sha(_src(spec["cond"]) + json.dumps({k: spec.get(k) for k in ("instrument", "horizon", "max_w", "bull_only_scale", "report_only")}, sort_keys=True, default=str))
    except Exception: pass
    cf = card_files().get(name)
    if cf: c["card"] = _file_sha(cf)
    if name in ("NQ_PDH_PDL_BREAK", "GLD_DONCHIAN55"):          # registered studies: the frozen rule hash from the prereg file plus the module that runs it
        try:
            from algo import studies
            c["frozen_rule"] = studies.STUDIES[name]["rule_sha256"]; c["module"] = _file_sha(os.path.join(ROOT, "algo", "nq_pdh.py" if name == "NQ_PDH_PDL_BREAK" else "gld_donchian.py"))
        except Exception: pass
    if name == "INSIDER_BUY_100K":                                                      # frozen spec text hash plus the module that runs it
        try:
            from algo import insider_feed
            c["frozen_rule"] = insider_feed.SPEC_SHA256; c["module"] = _file_sha(os.path.join(ROOT, "algo", "insider_feed.py"))
        except Exception: pass
    for n, mod in (("NQ_ORB15_2R", "nq_orb15"), ("BTC_SHOCK_FOLLOW_24H", "btc_shock"), ("IBS_MULTI", "ibs_multi")):          # frozen spec text hash plus the module that runs it
        if name == n:
            try:
                m = __import__(f"algo.{mod}", fromlist=["SPEC_SHA256"]); c["frozen_rule"] = m.SPEC_SHA256; c["module"] = _file_sha(os.path.join(ROOT, "algo", f"{mod}.py"))
            except Exception: pass
    try:
        from algo import shadow_rules as R
        spec = R.RULES.get(R.ALIAS.get(name, name))
        if spec: c["shadow_rule"] = _sha(_src(spec["fn"]) + json.dumps({k: v for k, v in spec.items() if k != "fn"}, sort_keys=True, default=str) + json.dumps(R.SLIP_BP, sort_keys=True))
    except Exception: pass
    try:
        from algo import intraday_lab as L
        nm = {"NOISE_NQ": "NOISE_BAND_NQ"}.get(name, name)
        for st in L.lineup():
            for inst in ("NQ", "ES"):
                if L.edge_id(st, inst) == nm: c["lab_strategy"] = _sha(_src(type(st)) + nm + repr(sorted((k, str(v)) for k, v in vars(st).items() if k != "label")) + f"|comm {L.COMM}")
        if nm in ("OVERNIGHT_QQQ", "OVERNIGHT_SPY"): c["lab_strategy"] = _sha(_src(L.run_overnight_etf) + f"|etf_bp {L.ETF_BP}")
    except Exception: pass
    for n, f in (("BTC_SUNDAY_REOPEN", "btc_sunday.py"), ("SPY_OVERNIGHT_DIP", "overnight_dip.py"), ("IWM_OVERNIGHT_DIP", "overnight_dip.py"), ("overnight_dip_spy", "overnight_dip.py")):
        if name == n: c["module"] = _file_sha(os.path.join(ROOT, "algo", f))
    if name == "ODTE_QQQ":
        try:
            from algo import shadow_book as SB, gamma, condor_contract as CC
            c["condor_model"] = _sha(_src(SB.Book._condor) + _src(gamma.skip_condor) + json.dumps([SB.CONDOR_CREDIT, SB.CONDOR_WING, SB.CONDOR_OFF, SB.CONDOR_RISK_FRAC, SB.OPT_COMM, CC.CONTRACT_VERSION]))
        except Exception: pass
    return {k: v for k, v in c.items() if v}


def rule_hash(comp: dict) -> str:
    return _sha(json.dumps(comp, sort_keys=True)) if comp else _sha("no code found")


def version_of(name: str, h: str, today: str, write: bool = True) -> int:
    """1 for the first hash ever seen for this rule, +1 for every change. Persisted in versions.json (append only history)."""
    p = os.path.join(ev_dir(), "versions.json")
    try: V = json.load(open(p))
    except Exception: V = {}
    hist = V.setdefault(name, [])
    if not hist or hist[-1]["hash"] != h:
        if hist and any(x["hash"] == h for x in hist): return [x["hash"] for x in hist].index(h) + 1
        hist.append({"hash": h, "first_seen": today})
        if write: json.dump(V, open(p, "w"), indent=1)
    return [x["hash"] for x in hist].index(h) + 1


# ------------------------------------------------------------------ evidence of each type
def _lab_cost_text() -> str:
    """The futures cost sentence, read from the intraday lab constants so the text can never drift from the numbers used."""
    try:
        from algo import intraday_lab
        return intraday_lab.COST_TEXT
    except Exception:
        return "futures commission as in the intraday lab (constants unavailable)"


def classify(r: dict) -> str:
    """The evidence type of one journal row. Replay and reconstructed are what they say; paper or live rows are forward only when their timestamps prove it (journal.is_forward)."""
    from algo import journal
    s = r.get("source") or "unverified"
    if s == "replay": return "replay"
    if s == "reconstructed": return "reconstructed"
    if journal.is_forward(r): return "intent" if s == "intent" else "verified_capture"
    return "unverified"


def journal_evidence(name: str, asof: datetime | None = None) -> dict:
    """Per type: settled n, open n, independent days (distinct entry dates of settled rows), first and last dates, mean bp, and the list of open rows (with overdue flags)."""
    from algo import journal
    rows = journal.load(name); out = {t: {"settled": 0, "open": 0, "days": set(), "first": None, "last": None, "bp": []} for t in TYPES}; open_rows = []
    for r in rows:
        t = classify(r); b = out[t]
        if r.get("result_bp") not in (None, ""):
            b["settled"] += 1; b["days"].add(r["date"]); b["bp"].append(float(r["result_bp"]))
            ds = r.get("exit_date") or r["date"]; b["first"] = min(filter(None, [b["first"], r["date"]])); b["last"] = max(filter(None, [b["last"], ds]))
        else:
            b["open"] += 1; open_rows.append(r | {"_type": t})
    res = {}
    for t, b in out.items():
        x = np.array(b["bp"]) if b["bp"] else None
        res[t] = {"settled": b["settled"], "open": b["open"], "independent_days": len(b["days"]), "first": b["first"], "last": b["last"],
                  "mean_bp": round(float(x.mean()), 2) if x is not None else None,
                  "t": round(float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), 2) if x is not None and len(x) > 2 and x.std(ddof=1) > 0 else None, "cum_bp": round(float(x.sum()), 1) if x is not None else 0.0}
    return {"types": res, "open_rows": open_rows}


def overdue(r: dict, asof: datetime | None = None) -> bool:
    """An open row whose exit session has already finished (it should have been priced)."""
    from algo import journal
    try:
        h = int(float(r.get("horizon_days") or 0)); d0 = datetime.fromisoformat(str(r["date"])).date()
        last = journal.last_complete(r["symbol"], asof)
        if journal.is_crypto(r["symbol"]): return (last - d0).days >= max(h, 1)
        return int(np.busday_count(d0, last)) >= max(h, 1) and last > d0
    except Exception: return False


def historical_evidence(name: str) -> dict:
    """Backtest facts from the harness card results and the intraday lab results (by edge name)."""
    best = None; srcs = []
    try:
        from algo import studies
        z = studies.load().get(name)
        if z: return {"n": z["n"], "first": z["first"], "last": z["last"], "mean_bp": z["mean_bp"], "t": z.get("t_weekly_clustered"), "haircut_score": z["haircut_score"], "gate_pass": z["gate_passed"], "holm_p": z["holm_p"], "dsr": z["dsr"],
                      "cost": z["cost"], "source": f"registered study outputs/robust/breakouts.md {z['rule_id']} (sha256 {z['rule_sha256'][:16]}), study verdict {z['study_verdict']}", "run_uk": None}
    except Exception: pass
    for p in sorted(glob.glob(os.path.join(data_dir(), "card_results", "*.json"))):
        try: r = json.load(open(p))
        except Exception: continue
        if r.get("edge") == name or r.get("id") == name:
            srcs.append(r.get("id")); m = r.get("meta") or {}
            cand = {"n": r.get("n"), "first": r.get("first"), "last": r.get("last"), "mean_bp": r.get("mean_bp"), "t": r.get("t_clustered"), "haircut_score": r.get("p_haircut"), "gate_pass": r.get("gate_pass"),
                    "cost": (f"{m.get('cost_bp_per_side')} bp per side" if m.get("cost_bp_per_side") is not None else None), "source": f"card {r.get('id')}", "run_uk": r.get("run_uk")}
            if best is None or (cand["n"] or 0) > (best["n"] or 0): best = cand
    try:
        lab = json.load(open(os.path.join(data_dir(), "intraday_lab_results.json")))
        lab = lab if isinstance(lab, list) else lab.get("results", [])
        nm = {"NOISE_NQ": "NOISE_BAND_NQ"}.get(name, name)
        for r in lab:
            if r.get("edge") == nm and r.get("n"):
                cand = {"n": r["n"], "first": r.get("first"), "last": r.get("last"), "mean_bp": r.get("mean_bp"), "t": r.get("t_wk"), "haircut_score": r.get("P"), "gate_pass": r.get("gate") == "PASS",
                        "cost": f"intraday lab costs ({r.get('cost_bp')} bp per unit trade; {_lab_cost_text()})", "source": f"intraday lab {r['edge']}", "run_uk": None}
                if best is None or cand["n"] > (best["n"] or 0): best = cand
    except Exception: pass
    return best or {"n": 0, "first": None, "last": None, "source": "none found", "cost": None}


def shadow_evidence(name: str) -> dict:
    """The shadow book's simulated fills for this edge: closed trades, open lots, net result. Simulated fills are never broker fills."""
    n, net, first, last, lots = 0, 0.0, None, None, 0
    p = os.path.join(data_dir(), "shadow", "closed_trades.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            if r.get("edge") == name:
                n += 1; net += float(r.get("net_usd") or 0); first = min(filter(None, [first, r["entry_date"]])); last = max(filter(None, [last, r["exit_date"]]))
    try:
        st = json.load(open(os.path.join(data_dir(), "shadow", "state.json"))); lots = sum(1 for l in st.get("lots", []) if l.get("edge") == name)
    except Exception: pass
    return {"closed": n, "open_lots": lots, "net_usd": round(net, 2), "first": first, "last": last}


def broker_confirmed(name: str) -> int:
    p = os.path.join(data_dir(), "broker_fills.csv")
    try: return sum(1 for r in csv.DictReader(open(p)) if r.get("edge") == name)
    except OSError: return 0


def rule_costs(name: str, hist: dict) -> str:
    from algo import journal
    try:
        from algo import shadow_rules as R
        s = R.RULES.get(R.ALIAS.get(name, name))
        if s: return f"{hist.get('cost') or 'card cost'}; shadow book: {s['cost_bp']} bp per side plus slippage {sorted({R.SLIP_BP.get(x, 0) for x in s['symbols']})} bp per side"
    except Exception: pass
    if hist.get("cost"): return hist["cost"]
    cb = sorted({r.get("cost_bp") for r in journal.load(name) if r.get("cost_bp") not in (None, "")})
    return f"journal cost {', '.join(map(str, cb))} bp per trade" if cb else "no cost recorded"


# ------------------------------------------------------------------ status
def derive_status(*, off=False, blocked=False, unverified=False, demoted=False, forward_n=0, forward_mean=None, forward_t=None, forward_alarm=False, has_replay=False) -> str:
    """The status label from the evidence alone. Only forward trades (settled intents and verified captures) count as forward; replay and reconstructed rows never do."""
    if off: return "OFF"
    if blocked: return "BLOCKED"
    if unverified: return "UNVERIFIED"
    if demoted: return "DEMOTED"
    if forward_alarm: return "ALARM"
    if forward_n <= 0: return "REPLAY_ONLY" if has_replay else "NO_EVIDENCE"
    if forward_n < EARLY_N: return "FORWARD_EARLY"
    if forward_n < BUILD_N: return "FORWARD_BUILDING"
    return "FORWARD_SUPPORTED" if (forward_mean or 0) > 0 and (forward_t or 0) >= SUPPORT_T else "FORWARD_UNCONFIRMED"


def condor_quotes_verified() -> bool:
    """True only when someone recorded, in algo/data/evidence/condor_quote_verification.json, that synchronized bid and ask quotes with size exist and were used for the credit."""
    try:
        v = json.load(open(os.path.join(ev_dir(), "condor_quote_verification.json")))
        return bool(v.get("synchronized_bid_ask_with_size") is True and v.get("source"))
    except Exception: return False


def condor_weight() -> float:
    """Shadow weight of the 0DTE condor line: 0 while UNVERIFIED (no synchronized bid and ask with size behind the credit), 1 (the full CONDOR_RISK_FRAC) once verified. Fails closed."""
    return 1.0 if condor_quotes_verified() else 0.0


def log_condor_weight() -> bool:
    """Log once, in the shadow demotion log (algo/data/shadow/demotions.csv), that the condor line has shadow weight 0 while it is UNVERIFIED. Returns True when a line was written."""
    if condor_weight() > 0: return False
    from algo import shadow_book as SB
    return SB.demote("ODTE_CONDOR", "0DTE condor UNVERIFIED: shadow weight 0, journal only until synchronized bid and ask quotes with size exist",
                     "desk/EVIDENCE.md and Codex review 2 Oct 2026: every fill is a trade print with an assumed spread, the four legs have no common fill time")


def lseg_answer() -> dict:
    """Does LSEG offer QQQ or SPY option bid/ask with sizes, and do XSP or SPX options exist? From the cached catalog file and the scripts that read the vault only (no pull)."""
    out = {"checked_from": [], "quotes_with_size": None, "spx_xsp_options": None, "summary": ""}
    facts, catalog_ok = [], False
    try:
        import pandas as pd
        c = pd.read_parquet(LSEG_CATALOG); out["checked_from"].append(f"{LSEG_CATALOG} ({len(c)} symbols, cached {datetime.fromtimestamp(os.path.getmtime(LSEG_CATALOG), UK):%d %b %Y})")
        o = c[c["dataset"] == "options"]; sy = set(o["symbol"].astype(str).str.upper())
        out["options_symbols_total"] = len(sy); out["has_spy_qqq_options"] = {"SPY": "SPY" in sy, "QQQ": "QQQ" in sy}
        hit = sorted(s for s in sy if s in ("SPX", "SPXW", "XSP", "NDX", "XND", "^SPX", "$SPX"))
        out["spx_xsp_options"] = bool(hit); out["spx_xsp_symbols_found"] = hit
        qcols = [x for x in c.columns if any(k in x.lower() for k in ("bid", "ask", "quote", "bsize", "asize"))]
        out["catalog_quote_columns"] = qcols; catalog_ok = True
        facts.append(f"the catalog lists options for {len(sy):,} underlyings including SPY and QQQ (SPY: {'SPY' in sy}, QQQ: {'QQQ' in sy}); SPX, SPXW, XSP, NDX, XND options: {hit or 'none listed'} (the only SPX named option rows are SPX Technologies, SPXC); catalog columns with bid, ask or size of quotes: {qcols or 'none'}")
    except Exception as e: facts.append(f"catalog not readable here ({type(e).__name__})")
    docs = []
    for p in LSEG_DOCS:
        try:
            t = open(p).read()
            for ln in t.splitlines():
                if re.search(r"no quotes|ships no quotes|prints only|trade prints", ln, re.I): docs.append(f"{os.path.basename(p)}: {ln.strip()[:150]}"); break
            out["checked_from"].append(p)
        except OSError: pass
    out["script_notes"] = docs
    out["quotes_with_size"] = False if (docs or catalog_ok) else None
    facts.append("the vendor scripts state the vault ships trade prints only, no quotes" if docs else "no script statement found")
    if not (docs or catalog_ok):
        out["summary"] = "Not checked: neither the cached LSEG catalog nor the vault scripts could be read here. Treat option quotes with size as unavailable and the condor as unverified until the vendor confirms in writing. " + "; ".join(facts) + "."
        return out
    out["summary"] = ("Not offered through the vault as far as the cached catalog and our scripts show: option data is trade prints and daily or minute bars (ts, price, size, exchange; open, high, low, close, volume), with no bid, ask or quote size. "
                      "SPX, XSP and other index options are not listed. This is read from cached files dated before the check and from our scripts, not a vendor confirmation: ask the vendor in writing before relying on it. " + "; ".join(facts) + ".")
    return out


# ------------------------------------------------------------------ sessions and open positions
def missing_sessions(asof: datetime | None = None) -> dict:
    """Sessions the shadow book, the genie and the gamma table should have processed and did not."""
    from algo import journal, shadow_rules as R
    now = asof or datetime.now(timezone.utc); last = journal.last_complete("SPY", now); out = {"last_complete_session": str(last)}
    def sessions(a, b):
        d, res = datetime.fromisoformat(str(a)).date(), []
        while d <= b:
            if R.is_session(d): res.append(str(d))
            d = (np.datetime64(d) + 1).astype(object)
        return res
    try:
        st = json.load(open(os.path.join(data_dir(), "shadow", "state.json"))); have = {r["date"] for r in csv.DictReader(open(os.path.join(data_dir(), "shadow", "equity.csv")))}
        exp = sessions(st["start_date"], last); out["shadow"] = {"start": st["start_date"], "expected": len(exp), "processed": len(have & set(exp)), "missing": [d for d in exp if d not in have]}
    except Exception as e: out["shadow"] = {"error": f"{type(e).__name__}: {str(e)[:80]}", "missing": []}
    try:
        plans = sorted(os.path.basename(p)[11:19] for p in glob.glob(os.path.join(data_dir(), "genie_plan_*.json"))); days = {f"{p[:4]}-{p[4:6]}-{p[6:]}" for p in plans}
        exp = sessions(f"{plans[0][:4]}-{plans[0][4:6]}-{plans[0][6:]}", last); out["genie"] = {"first_plan": min(days), "plans": len(days), "missing": [d for d in exp if d not in days]}
    except Exception as e: out["genie"] = {"error": f"{type(e).__name__}: {str(e)[:80]}", "missing": []}
    try:
        from algo import gamma
        g = gamma.load(); gq = g[g.symbol == "QQQ"].date.max(); out["gamma"] = {"last_row": str(gq.date()), "sessions_behind": int(np.busday_count(gq.date(), last))}
    except Exception as e: out["gamma"] = {"error": f"{type(e).__name__}: {str(e)[:80]}"}
    return out


# ------------------------------------------------------------------ the receipt
def tracked_rules() -> list[str]:
    from algo import ladder
    names = list(ladder.load()["edges"])
    if "ODTE_QQQ" not in names: names.append("ODTE_QQQ")
    return names


def build(now: datetime | None = None, write: bool = True) -> dict:
    """Build the receipt for every tracked rule from the journals, the ladder, the shadow book, the test ledger and the intents. Writes receipt_YYYYMMDD.json and desk/EVIDENCE.md."""
    from algo import ladder, intents, multitest, studies
    STUDY_NAMES = set(studies.STUDIES)
    now = now or datetime.now(UK); today = f"{now:%Y-%m-%d}"; L = ladder.load()["edges"]; H = ladder.human(); MT = multitest.table(); dem = {}
    try:
        from algo import shadow_book as SB
        dem = SB.load_demotions()
    except Exception: pass
    waiting: dict = {}
    try:
        from algo import journal as J
        priced = {r["intent_id"] for n in J.all_edges() for r in J.load(n) if r.get("intent_id")}
        for i in intents.load():
            if i["intent_id"] not in priced: waiting.setdefault(i["rule"], []).append(i["intent_id"])
        from algo import path_intents as PI
        for i in PI.waiting(): waiting.setdefault(i["rule"], []).append(i["intent_id"])
    except Exception: pass
    rules = {}
    for name in tracked_rules():
        e = L.get(name, {"stage": "IDEA"}); comp = components(name); h = rule_hash(comp); ver = version_of(name, h, today, write)
        je = journal_evidence(name, now); T = je["types"]; hist = historical_evidence(name)
        if not hist.get("n") and e.get("bt_mean_bp") is not None:          # no card or lab result in this folder: the ladder's own backtest stats are the only historical evidence (n unknown)
            hist = {**hist, "n": None, "mean_bp": e.get("bt_mean_bp"), "source": f"ladder backtest stats only: {str(e.get('notes', ''))[:110]}", "ladder_only": True}
        sh = shadow_evidence(name); fw_n = T["intent"]["settled"] + T["verified_capture"]["settled"]
        from algo import journal as J
        fx = [r for r in J.settled(name) if classify(r) in ("intent", "verified_capture")]
        fx_bp = np.array([float(r["result_bp"]) for r in fx]); fw_mean = float(fx_bp.mean()) if len(fx_bp) else None
        fw_t = float(fx_bp.mean() / (fx_bp.std(ddof=1) / math.sqrt(len(fx_bp)))) if len(fx_bp) > 2 and fx_bp.std(ddof=1) > 0 else None
        _, floor = ladder.expected_floor(e, fw_n); alarm = bool(floor is not None and fw_n >= ladder.MIN_N_DEMOTE and float(fx_bp.sum()) < floor)
        blocked_h = H.get("invalid") or name in H.get("off", [])
        status = derive_status(off=(e["stage"] == "OFF" or bool(blocked_h)), unverified=(name == "ODTE_QQQ" and not condor_quotes_verified()), demoted=(name in dem), forward_n=fw_n, forward_mean=fw_mean,
                               forward_t=fw_t, forward_alarm=alarm, has_replay=bool(hist.get("n")) or bool(hist.get("ladder_only")) or T["replay"]["settled"] > 0)
        opens = [{"date": r["date"], "symbol": r["symbol"], "side": r["side"], "horizon_days": r.get("horizon_days"), "type": r["_type"], "source": r.get("source"), "overdue": overdue(r, now)} for r in je["open_rows"]]
        mt = next((MT["ids"][i] for i in MT["ids"] if MT["ids"][i]["edge"] == name or i == name), None)
        if mt is None and name in STUDY_NAMES:                              # a registered study: the numbers the study printed, always flagged for review (best of its family, chosen after the fact)
            z = studies.STUDIES[name]
            mt = {"family": z["family"], "family_variants": z["family_variants"], "haircut_score": z["haircut_score"], "p_holm": z["holm_p"], "dsr": z["dsr"], "survives_adjusted_test": z["survives_adjusted_test"], "flagged_for_review": True, "flags": z["flags"]}
        rules[name] = {"id": name, "version": ver, "rule_hash": h, "components": {k: v[:16] for k, v in comp.items()}, "stage": e["stage"], "status": status, "demoted": name in dem,
                       "historical": hist, "types": T, "forward_settled": fw_n, "forward_mean_bp": None if fw_mean is None else round(fw_mean, 2), "forward_t": None if fw_t is None else round(fw_t, 2),
                       "intents_waiting": len(waiting.get(name, [])), "simulated_shadow_fills": sh, "broker_confirmed_fills": broker_confirmed(name), "costs": rule_costs(name, hist),
                       "open_positions": opens, "open_count": len(opens) + sh["open_lots"] + len(waiting.get(name, [])), "overdue_open": sum(1 for o in opens if o["overdue"]),
                       "multitest": None if mt is None else {**{k: mt[k] for k in ("family", "family_variants", "haircut_score", "p_holm", "dsr", "survives_adjusted_test", "flagged_for_review")}, **({"flags": mt["flags"]} if mt.get("flags") else {})}}
    rules["ODTE_QQQ"]["condor"] = {"quotes_verified": condor_quotes_verified(), "shadow_weight": condor_weight(), "journal_only": condor_weight() == 0.0}
    MTX = {k: MT[k] for k in ("overall", "families", "flagged_for_review", "reported_studies", "label", "note")}; MTX["flagged_for_review"] = sorted(set(MTX["flagged_for_review"]) | {n for n in STUDY_NAMES if n in rules})
    rec = {"generated_uk": now.strftime("%Y-%m-%d %H:%M:%S"), "date": today, "rules": rules, "studies": BLOCKED_STUDIES, "multitest": MTX,
           "missing_sessions": missing_sessions(now), "lseg_options_quotes": lseg_answer(), "demotions": dem,
           "counts": {"forward_settled": sum(r["forward_settled"] for r in rules.values()), "reconstructed": sum(r["types"]["reconstructed"]["settled"] + r["types"]["unverified"]["settled"] for r in rules.values()),
                      "replay_rows": sum(r["types"]["replay"]["settled"] for r in rules.values()), "open": sum(len(r["open_positions"]) for r in rules.values())},
           "note": "Replay never counts as forward proof. Only settled intents and verified captures are forward evidence. Status labels in the ladder, genie, scorecard and pre open brief are read from this receipt."}
    rec["receipt_sha256"] = _sha(json.dumps(rec, sort_keys=True, default=str))
    if write:
        p = os.path.join(ev_dir(), f"receipt_{now:%Y%m%d}.json"); json.dump(rec, open(p, "w"), indent=1, default=str); rec["receipt_path"] = p
        os.makedirs(os.path.dirname(md_path()), exist_ok=True)
        with open(md_path(), "w") as f: f.write(render(rec, MT))
    return rec


# ------------------------------------------------------------------ reading the receipt (used by the ladder, genie, scorecard and pre open brief)
_CACHE: dict = {}


def latest_receipt() -> dict | None:
    ps = sorted(glob.glob(os.path.join(data_dir(), "evidence", "receipt_*.json")))
    if not ps: return None
    p = ps[-1]; key = (p, os.path.getmtime(p))
    if _CACHE.get("key") != key:
        try: _CACHE["key"], _CACHE["rec"] = key, json.load(open(p))
        except Exception: return None
    return _CACHE["rec"]


def status_label(name: str, with_date: bool = False) -> str:
    """The evidence status of a rule from the latest receipt, 'NO_RECEIPT' when none exists (never guessed)."""
    r = latest_receipt()
    if r is None: return "NO_RECEIPT"
    x = r["rules"].get(name)
    if x is None: return "NOT_TRACKED"
    return f"{x['status']} (receipt {r['date']})" if with_date else x["status"]


def forward_counts() -> dict:
    r = latest_receipt()
    return {"forward": r["counts"]["forward_settled"], "reconstructed": r["counts"]["reconstructed"], "replay_rows": r["counts"]["replay_rows"], "date": r["date"]} if r else {}


# ------------------------------------------------------------------ the document
def _row(label, t, note=""):
    return f"| {label} | {t['settled']} | {t['open']} | {t['independent_days']} | {(t['first'] or '')}{(' to ' + t['last']) if t['last'] else ''} | {note} |"


def render(rec: dict, MT: dict | None = None) -> str:
    from algo import multitest, condor_contract as CC
    MT = MT or multitest.table(); R = rec["rules"]; ms = rec["missing_sessions"]; c = rec["counts"]
    L = [f"# Evidence, {rec['generated_uk'][:16]} UK", "", "Rebuilt by every living daily run from algo/data/evidence/receipt_" + rec["date"].replace("-", "") + f".json (sha256 {rec['receipt_sha256'][:16]}). Research and paper only: nothing here sends an order.", "",
         "Rules of this document: every rule has a stable ID and a version hash. Evidence types are kept strictly apart and never added together. A replay or backtest row is never forward proof. "
         "Only settled intents (written before the entry) and verified captures are forward evidence. Status labels in the ladder, genie, scorecard and pre open brief are read from the latest receipt.", "",
         f"Futures cost basis (prop rules, intraday lab): {_lab_cost_text()}. Changed on 6 Oct 2026 from $0.74 per micro per side, the real Topstep figures; the lab was rerun, no gate verdict changed (net about $0.26 a trade better).", "",
         f"Totals: {c['forward_settled']} forward settled trades; {c['reconstructed']} reconstructed after the fact (never forward); {c['replay_rows']} replay rows; {c['open']} open journal rows; 0 broker confirmed fills.", "",
         "Status words: " + "; ".join(["OFF", "BLOCKED", "UNVERIFIED (assumed fills, no quotes)", "DEMOTED (shadow WATCH, weight 0)", "ALARM (forward below floor)", "NO_EVIDENCE", "REPLAY_ONLY (no forward row yet)", "FORWARD_EARLY (under 30)", "FORWARD_BUILDING (30 to 59)", "FORWARD_UNCONFIRMED", "FORWARD_SUPPORTED (60 or more, mean above 0, t at least 2; still needs Rajiv for small live)"]) + ".", "",
         "## Summary", "", "| rule | version | hash | ladder stage | status | forward | reconstructed | backtest n | open | flags |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n, r in R.items():
        T = r["types"]; flags = [x for x in ("flagged for review (adjusted test)" if (r["multitest"] or {}).get("flagged_for_review") else "", "demoted in the shadow book" if r["demoted"] else "", f"{r['overdue_open']} open row(s) overdue" if r["overdue_open"] else "") if x]
        L.append(f"| {n} | v{r['version']} | {r['rule_hash'][:10]} | {r['stage']} | {r['status']} | {r['forward_settled']} | {T['reconstructed']['settled'] + T['unverified']['settled']} | {r['historical'].get('n') or 0} | {r['open_count']} | {'; '.join(flags)} |")
    L += ["", "## One table per rule", ""]
    for n, r in R.items():
        T, h, sh = r["types"], r["historical"], r["simulated_shadow_fills"]; mt = r["multitest"]
        L += [f"### {n}", "", f"ID {n}, version v{r['version']}, rule hash {r['rule_hash']}. Components (first 16 hex): {', '.join(f'{k} {v}' for k, v in r['components'].items()) or 'none found'}.",
              f"Ladder stage {r['stage']}. Status: {r['status']}.", "",
              "| evidence type | settled | open | independent days or events | source dates | note |", "|---|---|---|---|---|---|",
              f"| historical replay (backtest) | {h.get('n') or 0} | | {'trades, not independent days' if h.get('n') else ''} | {(h.get('first') or '')}{(' to ' + str(h.get('last'))) if h.get('last') else ''} | {h.get('source')}; mean {h.get('mean_bp')} bp, t {h.get('t')}, haircut score {h.get('haircut_score')} |",
              _row("replay journal rows", T["replay"], "walk forward replay of the last year; never forward"),
              _row("forward reconstructed (after the fact)", T["reconstructed"], "built after the fact; never forward evidence"),
              _row("unverified legacy or imported rows", T["unverified"], "no proof the decision came first; never forward"),
              _row("forward intent settled", T["intent"], f"written before entry, priced after exit; {r['intents_waiting']} waiting"),
              _row("forward verified capture", T["verified_capture"], "timestamps prove the capture came first"),
              f"| simulated quote fills (shadow book) | {sh['closed']} | {sh['open_lots']} | | {(sh['first'] or '')}{(' to ' + sh['last']) if sh['last'] else ''} | simulated, not broker fills; net ${sh['net_usd']} |",
              f"| broker confirmed fills | {r['broker_confirmed_fills']} | | | | none recorded |", "",
              f"Costs used: {r['costs']}. Unresolved open exposure: {r['open_count']} (journal rows {len(r['open_positions'])}, shadow lots {sh['open_lots']}, intents waiting {r['intents_waiting']}"
              + (f"; {r['overdue_open']} overdue, should have been priced" if r["overdue_open"] else "") + ")."
              + (f" Multiple testing: family '{mt['family']}', {mt['family_variants']} variants tried, haircut score {mt['haircut_score']}, Holm p {mt['p_holm']}, deflated Sharpe {mt['dsr']}" + ("; FLAGGED FOR REVIEW (no automatic change)." if mt["flagged_for_review"] else ".") + (" Flags: " + "; ".join(mt["flags"]) + "." if mt.get("flags") else "") if mt else ""), ""]
    L += ["## Missing sessions", "",
          f"* Last complete session: {ms['last_complete_session']}.",
          f"* Shadow book: {ms['shadow'].get('processed', '?')} of {ms['shadow'].get('expected', '?')} sessions processed since {ms['shadow'].get('start', '?')}; missing: {', '.join(ms['shadow'].get('missing', [])) or 'none'}" + (f" ({ms['shadow']['error']})" if 'error' in ms['shadow'] else "") + ".",
          f"* Genie plans: {ms['genie'].get('plans', '?')} plan files since {ms['genie'].get('first_plan', '?')}; sessions with no plan file: {', '.join(ms['genie'].get('missing', [])) or 'none'}.",
          f"* Gamma table: last QQQ row {ms['gamma'].get('last_row', '?')}, {ms['gamma'].get('sessions_behind', '?')} sessions behind the last complete session (stale after 2 business days, the condor skip then fails closed).", "",
          "## Open positions (every journal row without a result, and the shadow book lots)", "", "| rule | entry date | symbol | side | horizon | type | overdue |", "|---|---|---|---|---|---|---|"]
    rows = [(n, o) for n, r in R.items() for o in r["open_positions"]]
    L += [f"| {n} | {o['date']} | {o['symbol']} | {o['side']} | {o['horizon_days']} | {o['type']} | {'YES' if o['overdue'] else 'no'} |" for n, o in rows] or ["| none | | | | | | |"]
    try:
        st = json.load(open(os.path.join(data_dir(), "shadow", "state.json")))
        L += ["", "Shadow book lots: " + (", ".join(f"{l['edge']} {l['sym']} qty {l['qty']} since {l['entry_date']}" for l in st.get("lots", [])) or "none") + "."]
    except Exception: pass
    L += ["", "## Multiple testing", ""] + multitest.lines(MT) + [""]
    cw = R.get("ODTE_QQQ", {}).get("condor", {}); la = rec["lseg_options_quotes"]
    L += ["## 0DTE condor: UNVERIFIED", "",
          f"Status {R['ODTE_QQQ']['status']}. Shadow weight {cw.get('shadow_weight', 0.0)} ({'journal only: the modelled line is logged, no cash or position is affected' if cw.get('journal_only', True) else 'verified'}). Reason: the credit is a fixed modelled number and every fill in the r14 and condor studies is a trade print with an assumed spread; "
          "Codex's review found the four legs can each use their first print in a 3 minute window with no common fill time. Until synchronized bid and ask quotes with size exist the result is unverified, not positive.", "",
          f"Lifecycle fields every condor journal row now carries (algo/condor_contract.py, {CC.CONTRACT_VERSION}): {', '.join(CC.FIELDS)}. A pre close exit and a hold to 16:00 are recorded separately so they can be compared fairly; an ETF option short leg in the money at the close sets the assignment and residual share risk flags.", "",
          "### Does LSEG offer QQQ or SPY option bid and ask with size, and XSP or SPX options?", "", la["summary"], "",
          "Sources read: " + "; ".join(la["checked_from"]) + ".", "",
          "## Vendor permission (LSEG automated use)", "", "Codex noted that LSEG's terms for automated use are unresolved. The daily automated gamma pull is therefore opt in: it runs only when the environment variable LSEG_AUTOMATED_OK=1 is set. "
          "Otherwise gamma uses the last cached row, which is marked stale after 2 business days, and the condor skip fails closed. Every skipped pull is logged in algo/data/gamma_pull_log.jsonl.", "",
          "## Convexity pre registrations", "", "Frozen hypotheses (no refinement allowed): desk/prereg/NFP_OPTION_ENTRY_v1.md and desk/prereg/EARNINGS_WING_CHEAP_IV_v1.md. Evidence logs are appended by living daily only when a qualifying fresh event occurs.", ""]
    try:
        from algo import prereg
        for k, v in prereg.summary().items(): L.append(f"* {k}: {v['events']} qualifying fresh events logged (need {v['needed']}), log {v['log']}")
    except Exception as e: L.append(f"* prereg status unavailable ({type(e).__name__})")
    L += ["", "## Blocked studies", ""]
    for k, s in rec["studies"].items():
        L += [f"### {k}: {s['status']}", "", f"{s['title']}. {s['reason']}", "", "Data needed: " + "; ".join(s["data_needed"]) + ".", ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if a and a[0] == "status":
        r = latest_receipt()
        if r is None: print("no receipt yet: python3 -m algo.evidence"); return 1
        for n, x in r["rules"].items(): print(f"{x['status']:20s} {n:26s} forward {x['forward_settled']:3d}  stage {x['stage']}")
        return 0
    r = build(); c = r["counts"]
    print(f"evidence receipt {r['date']}: {len(r['rules'])} rules, forward settled {c['forward_settled']}, reconstructed {c['reconstructed']}, replay rows {c['replay_rows']}, open {c['open']}; {md_path()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
