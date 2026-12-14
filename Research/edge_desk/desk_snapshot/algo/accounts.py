"""Total risk across every account: the shadow book, the prop journal intents and any account Rajiv types into algo/data/accounts.json by hand.

Reads files only. It never calls a broker, never reads a key, never sends anything. Balances and loss room are typed by a person, never fetched.

  python3 -m algo.accounts          print the aggregate and every hard limit result (exit 1 if a hard limit is breached)

Hard limits (all must hold, a breach is an alert and freezes growth, it is never fixed silently):
  * per account: open risk (declared positions plus what the account would mirror) at most RISK_FRACTION_OF_ROOM of the loss room Rajiv entered; no room entered means blocked
  * per account: contracts per symbol at most the account's cap, and Topstep accounts at most TOPSTEP_MICRO_CAP micro contracts in total (the research says 1 to 2)
  * shadow book: sleeve scale at most 0.29 (sizing.BOOK_SCALE_OF_HALF_KELLY), open risk at most 6 percent of equity (a backtest worst day cap, not a loss bound), gross at most 1.5 times equity
  * the drawdown governor below 1.0 is a warning that freezes growth
can_open() is the one function a future execution layer must call before sizing anything. It only answers yes or no with reasons.
"""
from __future__ import annotations
import csv, json, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
from algo import journal

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK = ZoneInfo("Europe/London")
TYPES = ("topstep_combine", "topstep_xfa", "alpaca_paper", "alpaca_live", "ibkr")
TOPSTEP = ("topstep_combine", "topstep_xfa")
FOLLOWS = ("shadow_book", "prop_journal", "none")
TOPSTEP_MICRO_CAP = 2
RISK_FRACTION_OF_ROOM = 0.5
BOOK_SCALE_CEILING = 0.29
WORST_DAY_CAP = 0.06
MAX_GROSS = 1.5
STALE_DAYS = 7
POINT_VALUE = {"MNQ": 2.0, "MES": 5.0, "NQ": 20.0, "ES": 50.0, "MYM": 0.5, "M2K": 5.0, "MGC": 10.0}
MICROS = {"MNQ", "MES", "MYM", "M2K", "MGC"}
DEFAULT_STOP_PCT = 0.05
TEMPLATE = {
    "_readme": ("Fill this in by hand. Nothing here is fetched or guessed. enabled false accounts are checked for typing mistakes but never counted. balance and loss_room are dollars from your own dashboard: "
                "loss_room is how much you can still lose before the account fails (Topstep: the distance to the trailing max loss limit; Alpaca live: the most you would tolerate losing). "
                "follows says what the account mirrors: shadow_book (scaled by balance), prop_journal (one micro contract per prop intent) or none. positions: type what is open, for example "
                "{\"symbol\": \"MNQ\", \"qty\": 1, \"side\": \"long\", \"stop_points\": 40} or {\"symbol\": \"QQQ\", \"qty\": 10, \"side\": \"long\", \"price\": 500, \"stop_pct\": 0.05}."),
    "updated": "",
    "limits": {"topstep_micro_cap": TOPSTEP_MICRO_CAP, "risk_fraction_of_room": RISK_FRACTION_OF_ROOM},
    "accounts": [
        {"name": "topstep_combine_1", "type": "topstep_combine", "enabled": False, "balance": 50000, "loss_room": 2000, "contract_caps": {"MNQ": 2, "MES": 2}, "follows": "prop_journal", "positions": [],
         "notes": "EXAMPLE, replace the numbers from your Topstep dashboard"},
        {"name": "topstep_xfa_1", "type": "topstep_xfa", "enabled": False, "balance": 50000, "loss_room": 2000, "contract_caps": {"MNQ": 2, "MES": 2}, "follows": "prop_journal", "positions": [],
         "notes": "EXAMPLE, an Express Funded Account"},
        {"name": "alpaca_paper_1", "type": "alpaca_paper", "enabled": False, "balance": 100000, "loss_room": 25000, "contract_caps": {}, "follows": "shadow_book", "positions": [],
         "notes": "EXAMPLE, the paper account run_daily uses"},
        {"name": "alpaca_live_1", "type": "alpaca_live", "enabled": False, "balance": 0, "loss_room": 0, "contract_caps": {}, "follows": "shadow_book", "positions": [],
         "notes": "EXAMPLE, stays disabled until Rajiv arms it"},
        {"name": "ibkr_1", "type": "ibkr", "enabled": False, "balance": 0, "loss_room": 0, "contract_caps": {}, "follows": "none", "positions": [], "notes": "EXAMPLE, not used yet"},
    ],
}


def data_dir() -> str: return journal.data_dir()
def path() -> str: return os.path.join(data_dir(), "accounts.json")


def ensure_template() -> bool:
    """Create the template once. Never overwrites a file a person has edited."""
    p = path()
    if os.path.exists(p): return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: json.dump(TEMPLATE, f, indent=1)
    return True


def _num(x, default=None):
    try:
        v = float(x)
        return v if v == v and abs(v) != float("inf") else default
    except (TypeError, ValueError): return default


def load() -> dict:
    """{"accounts": [normalised], "limits": {...}, "problems": [...], "updated": str}. A typing mistake is a problem, never silently repaired."""
    ensure_template(); problems = []
    try:
        with open(path()) as f: raw = json.load(f)
    except (OSError, ValueError) as e:
        return {"accounts": [], "limits": dict(topstep_micro_cap=TOPSTEP_MICRO_CAP, risk_fraction_of_room=RISK_FRACTION_OF_ROOM), "problems": [f"accounts.json unreadable ({type(e).__name__}); fix it by hand"], "updated": ""}
    lim = dict(topstep_micro_cap=TOPSTEP_MICRO_CAP, risk_fraction_of_room=RISK_FRACTION_OF_ROOM); user = raw.get("limits") or {}
    for k in lim:                                                    # a person may only tighten a hard limit here, never loosen it
        v = _num(user.get(k))
        if v is not None and 0 < v <= lim[k]: lim[k] = v
        elif v is not None: problems.append(f"limit {k} {user.get(k)} is looser than the hard limit {lim[k]}: ignored")
    out, seen = [], set()
    for i, a in enumerate(raw.get("accounts") or []):
        nm = str(a.get("name") or f"account_{i}")
        if nm in seen: problems.append(f"{nm}: duplicate name"); continue
        seen.add(nm)
        if a.get("type") not in TYPES: problems.append(f"{nm}: type must be one of {', '.join(TYPES)}"); continue
        fol = a.get("follows", "none")
        if fol not in FOLLOWS: problems.append(f"{nm}: follows must be one of {', '.join(FOLLOWS)}"); fol = "none"
        bal, room = _num(a.get("balance"), 0.0), _num(a.get("loss_room"), 0.0)
        caps = {str(k).upper(): _num(v, 0) for k, v in (a.get("contract_caps") or {}).items()}
        pos = []
        for p_ in a.get("positions") or []:
            sym = str(p_.get("symbol", "")).upper(); q = _num(p_.get("qty"))
            if not sym or q is None or q < 0 or p_.get("side") not in ("long", "short"): problems.append(f"{nm}: a position needs symbol, qty and side long or short"); continue
            pos.append({"symbol": sym, "qty": q, "side": p_["side"], "price": _num(p_.get("price")), "stop_points": _num(p_.get("stop_points")), "stop_pct": _num(p_.get("stop_pct"))})
        out.append({"name": nm, "type": a["type"], "enabled": bool(a.get("enabled")), "balance": bal, "loss_room": room, "contract_caps": caps, "follows": fol, "positions": pos, "notes": str(a.get("notes", ""))})
    return {"accounts": out, "limits": lim, "problems": problems, "updated": str(raw.get("updated") or "")}


# ------------------------------------------------------------------ risk of one account
def position_risk(p: dict) -> float:
    """Dollars lost if the stop is hit: futures qty x point value x stop points; anything else market value x stop percent (default 5 percent). A missing stop or price counts as zero here
    and check_limits() raises a HARD item for it, so unknown risk is never treated as safe."""
    sym = p["symbol"]
    if sym in POINT_VALUE:
        pts = p.get("stop_points")
        return float(p["qty"] * POINT_VALUE[sym] * (pts if pts is not None else 0.0))
    px = p.get("price") or 0.0; pct = p.get("stop_pct") if p.get("stop_pct") is not None else DEFAULT_STOP_PCT
    return float(p["qty"] * px * pct)


def contracts(acct: dict) -> dict:
    out: dict = {}
    for p in acct["positions"]: out[p["symbol"]] = out.get(p["symbol"], 0.0) + p["qty"]
    return out


def shadow_snapshot() -> dict:
    """The shadow book from its own files: equity, drawdown, governor, scale, open risk (each open lot at its rule's worst backtest day), gross and net. {"available": False, ...} when there is no book."""
    d = os.path.join(data_dir(), "shadow"); sp, ep, wp = (os.path.join(d, n) for n in ("state.json", "equity.csv", "weights.json"))
    try:
        with open(sp) as f: s = json.load(f)
        W = json.load(open(wp)) if os.path.exists(wp) else {}
        rows = list(csv.DictReader(open(ep))) if os.path.exists(ep) else []
    except (OSError, ValueError) as e: return {"available": False, "why": f"shadow book files unreadable ({type(e).__name__})"}
    if not rows: return {"available": False, "why": "the shadow book has no processed session yet"}
    last = rows[-1]; eq = float(last["equity"]); peak = max(float(s.get("peak") or eq), eq); dd = max(0.0, 1 - eq / peak) if peak else 0.0
    risk, expo = 0.0, {}
    for l in s.get("lots", []):
        mv = float(l["qty"]) * float(l.get("entry_px") or 0.0); expo[l["sym"]] = expo.get(l["sym"], 0.0) + mv        # entry value: the report holds the mark to market, this is an exposure bound
        wd = (W.get("edges", {}).get(l.get("rule"), {}) or {}).get("worst_day_unit")
        risk += abs(mv) * abs(wd if wd is not None else 0.05)
    from algo import sizing
    return {"available": True, "date": last["date"], "equity": eq, "peak": peak, "drawdown": dd, "governor": float(sizing.governor(dd)), "book_scale": float(W.get("book_scale", BOOK_SCALE_CEILING)),
            "gross": float(last.get("gross") or 0.0), "net": float(last.get("net") or 0.0), "gross_x": (float(last.get("gross") or 0.0) / eq) if eq else 0.0, "open_risk_usd": risk,
            "open_risk_pct": (risk / eq) if eq else 0.0, "exposure": expo, "lots": len(s.get("lots", [])), "days": len(rows), "last_date": s.get("last_date")}


def prop_snapshot() -> dict:
    """Prop journal intents still waiting for their session (path intents and genie intents). Risk is an ESTIMATE: one ATR of stop distance on one micro contract. The real stop is the RTH open, known only in the session."""
    out = {"pending": [], "contracts": {}, "risk_usd": 0.0, "notes": []}
    try:
        from algo import path_intents as PI
        for it in PI.waiting():
            sym = "MNQ" if str(it.get("symbol", "")).startswith("NQ") else str(it.get("symbol", ""))
            if sym not in POINT_VALUE: continue                      # ETF intents (GLD) belong to the shadow book, not the prop sleeve
            atr = _num(it.get("atr"), 0.0) or 0.0
            out["pending"].append({"rule": it.get("rule"), "session": it.get("planned_session"), "symbol": sym, "contracts": 1, "est_risk_usd": atr * POINT_VALUE[sym]})
            out["contracts"][sym] = out["contracts"].get(sym, 0) + 1; out["risk_usd"] += atr * POINT_VALUE[sym]
    except Exception as e: out["notes"].append(f"prop intents unavailable ({type(e).__name__}: {str(e)[:60]})")
    return out


def aggregate() -> dict:
    """Everything in one place. Never raises for a missing source, it says what is missing."""
    A = load(); sh = shadow_snapshot(); pr = prop_snapshot(); accts = []
    for a in A["accounts"]:
        decl = sum(position_risk(p) for p in a["positions"]); cnt = contracts(a); mirror, mirror_cnt = 0.0, {}
        if a["enabled"] and a["follows"] == "shadow_book" and sh.get("available"): mirror = sh["open_risk_pct"] * a["balance"]
        if a["enabled"] and a["follows"] == "prop_journal":
            mirror, mirror_cnt = pr["risk_usd"], dict(pr["contracts"])
        accts.append(dict(a, declared_risk=decl, mirror_risk=mirror, open_risk=decl + mirror, contract_count=cnt, mirror_contracts=mirror_cnt))
    en = [x for x in accts if x["enabled"]]
    return {"asof": datetime.now(UK).isoformat(timespec="seconds"), "limits": A["limits"], "problems": A["problems"], "updated": A["updated"], "shadow": sh, "prop": pr, "accounts": accts,
            "total_open_risk_usd": sum(x["open_risk"] for x in en), "total_balance": sum(x["balance"] for x in en), "enabled": len(en), "armed": os.path.exists(os.path.join(HERE, "ARMED"))}


def check_limits(agg: dict | None = None) -> list:
    """List of {"level": "HARD" or "WARN", "where", "msg"}. Any HARD item means: freeze growth and raise an alert."""
    agg = agg or aggregate(); out = []; lim = agg["limits"]
    hard = lambda w, m: out.append({"level": "HARD", "where": w, "msg": m}); warn = lambda w, m: out.append({"level": "WARN", "where": w, "msg": m})
    for p in agg["problems"]: warn("accounts.json", p)
    sh = agg["shadow"]
    if sh.get("available"):
        if sh["book_scale"] > BOOK_SCALE_CEILING + 1e-9: hard("shadow book", f"sleeve scale {sh['book_scale']} is above the 0.29 ceiling")
        if sh["open_risk_pct"] > WORST_DAY_CAP + 1e-9: hard("shadow book", f"open risk {100 * sh['open_risk_pct']:.2f}% of equity is above the 6% worst day cap")
        if sh["gross_x"] > MAX_GROSS + 1e-9: hard("shadow book", f"gross {sh['gross_x']:.2f}x equity is above {MAX_GROSS}x")
        if sh["governor"] < 1.0: warn("shadow book", f"drawdown governor x{sh['governor']:.2f} (drawdown {100 * sh['drawdown']:.1f}%): growth is frozen")
    else: warn("shadow book", sh.get("why", "not available"))
    micro_cap = lim["topstep_micro_cap"]; today = date.today()
    for a in agg["accounts"]:
        if not a["enabled"]: continue
        nm = a["name"]
        if a["loss_room"] <= 0: hard(nm, "no loss room entered, so no risk is allowed")
        elif a["open_risk"] > lim["risk_fraction_of_room"] * a["loss_room"] + 1e-9:
            hard(nm, f"open risk ${a['open_risk']:,.0f} is above {int(100 * lim['risk_fraction_of_room'])}% of the loss room ${a['loss_room']:,.0f}")
        for p_ in a["positions"]:
            if p_["qty"] > 0 and ((p_["symbol"] in POINT_VALUE and p_["stop_points"] is None) or (p_["symbol"] not in POINT_VALUE and not p_["price"])):
                hard(nm, f"position {p_['symbol']} has no {'stop_points' if p_['symbol'] in POINT_VALUE else 'price'}: its risk is unknown, so it is not allowed")
        total_c = dict(a["contract_count"])
        for s, n in a["mirror_contracts"].items(): total_c[s] = total_c.get(s, 0) + n
        for s, n in total_c.items():
            cap = a["contract_caps"].get(s)
            if cap is not None and n > cap: hard(nm, f"{n:g} {s} contracts is above the cap {cap:g}")
        if a["type"] in TOPSTEP:
            micros = sum(n for s, n in total_c.items() if s in MICROS)
            if micros > micro_cap: hard(nm, f"{micros:g} micro contracts is above the Topstep cap of {micro_cap:g}")
            if any(s not in MICROS and n > 0 for s, n in total_c.items()): hard(nm, "full size futures are not allowed on a Topstep account here")
        if a["type"] in ("alpaca_live", "ibkr") and agg["updated"]:
            try:
                if (today - date.fromisoformat(agg["updated"][:10])).days > STALE_DAYS: warn(nm, f"accounts.json was last updated {agg['updated'][:10]}: balances may be stale")
            except ValueError: warn("accounts.json", "updated must be a date like 2026-10-06")
        elif a["type"] in ("alpaca_live", "ibkr"): warn(nm, "accounts.json has no updated date")
    if agg["armed"]: warn("ARMED", "algo/ARMED exists. A person created it; nothing in the blackbox creates or reads it for any decision")
    return out


def can_open(name: str, symbol: str, qty: float, risk_usd: float, agg: dict | None = None) -> tuple:
    """(ok, reasons). A new position of qty contracts or shares of symbol that could lose risk_usd, on the account called name. Answers only, sends nothing."""
    agg = agg or aggregate(); sym = symbol.upper(); reasons = []
    a = next((x for x in agg["accounts"] if x["name"] == name), None)
    if a is None: return False, [f"unknown account {name}"]
    if not a["enabled"]: return False, [f"{name} is not enabled"]
    if any(c["level"] == "HARD" and c["where"] in (name, "shadow book") for c in check_limits(agg)): reasons.append("a hard limit is already breached")
    if a["loss_room"] <= 0: reasons.append("no loss room entered")
    elif a["open_risk"] + risk_usd > agg["limits"]["risk_fraction_of_room"] * a["loss_room"] + 1e-9: reasons.append(f"adds ${risk_usd:,.0f} on top of ${a['open_risk']:,.0f} open: above {int(100 * agg['limits']['risk_fraction_of_room'])}% of the loss room")
    have = a["contract_count"].get(sym, 0) + a["mirror_contracts"].get(sym, 0); cap = a["contract_caps"].get(sym)
    if cap is not None and have + qty > cap: reasons.append(f"{have + qty:g} {sym} would exceed the cap {cap:g}")
    if a["type"] in TOPSTEP:
        micros = sum(n for s, n in {**a["contract_count"]}.items() if s in MICROS) + sum(a["mirror_contracts"].values()) + (qty if sym in MICROS else 0)
        if sym not in MICROS: reasons.append("Topstep accounts take micro contracts only")
        elif micros > agg["limits"]["topstep_micro_cap"]: reasons.append(f"{micros:g} micros would exceed the Topstep cap {agg['limits']['topstep_micro_cap']:g}")
    return (not reasons), reasons


def lines(agg: dict | None = None, checks: list | None = None) -> list:
    """Markdown lines for desk/BLACKBOX_STATUS.md."""
    agg = agg or aggregate(); checks = check_limits(agg) if checks is None else checks; sh = agg["shadow"]; pr = agg["prop"]; L = []
    if sh.get("available"):
        L.append(f"* Shadow book {sh['date']}: equity ${sh['equity']:,.0f}, drawdown {100 * sh['drawdown']:.2f}%, governor x{sh['governor']:.2f}, scale {sh['book_scale']}, {sh['lots']} open lots, gross {sh['gross_x']:.2f}x, open risk ${sh['open_risk_usd']:,.0f} ({100 * sh['open_risk_pct']:.2f}% of equity, each lot at its rule's worst backtest day).")
        if sh["exposure"]: L.append("* Shadow exposure at entry value: " + ", ".join(f"{k} ${v:,.0f}" for k, v in sorted(sh["exposure"].items(), key=lambda t: -abs(t[1]))))
    else: L.append(f"* Shadow book: {sh.get('why')}.")
    if pr["pending"]: L.append("* Prop intents waiting (journal only, one micro each, risk is an estimate of one ATR): " + "; ".join(f"{p['rule']} {p['session']} about ${p['est_risk_usd']:,.0f}" for p in pr["pending"]))
    else: L.append("* Prop intents waiting: none.")
    en = [a for a in agg["accounts"] if a["enabled"]]
    if en:
        L += ["", "| account | type | balance | loss room | open risk | contracts | follows |", "|---|---|---|---|---|---|---|"]
        for a in en:
            c = {**a["contract_count"]}
            for s, n in a["mirror_contracts"].items(): c[s] = c.get(s, 0) + n
            L.append(f"| {a['name']} | {a['type']} | ${a['balance']:,.0f} | ${a['loss_room']:,.0f} | ${a['open_risk']:,.0f} | {', '.join(f'{s} {n:g}' for s, n in c.items()) or 'none'} | {a['follows']} |")
        L.append(f"\nTotal open risk across enabled accounts ${agg['total_open_risk_usd']:,.0f} on ${agg['total_balance']:,.0f} of balance.")
    else: L.append("* No account is enabled in algo/data/accounts.json yet (a template Rajiv fills by hand). Only the shadow book and the prop intents are counted.")
    hard = [c for c in checks if c["level"] == "HARD"]; warn = [c for c in checks if c["level"] == "WARN"]
    L += ["", f"Hard limits: {'ALL HOLD' if not hard else str(len(hard)) + ' BREACHED'}."] + [f"* HARD, {c['where']}: {c['msg']}" for c in hard] + [f"* warning, {c['where']}: {c['msg']}" for c in warn]
    return L


def main(argv=None) -> int:
    agg = aggregate(); ch = check_limits(agg); print("\n".join(lines(agg, ch)))
    return 1 if any(c["level"] == "HARD" for c in ch) else 0


if __name__ == "__main__":
    sys.exit(main())
