"""Shadow book: every edge at PAPER or TESTED on the ladder that is not a prop edge, run daily as if live with $100,000 (env SHADOW_EQUITY). SHADOW ONLY.

It never sends an order: it does not import the broker submit path, exec_jev or guard, never touches algo/ARMED, and the only broker call is a READ of Alpaca paper
positions for the reconciliation line (and only when keys are in the environment). Orders reach Alpaca paper only through algo/run_daily.py plus algo/guard.py.

  python3 -m algo.shadow_book run         process every new finished session, update the ledger and write desk/shadow/pnl_YYYYMMDD.md
  python3 -m algo.shadow_book report      rewrite the report for the last processed session
  python3 -m algo.shadow_book weights     recompute the book weights now (normally monthly) and print them

Method (all rules are in algo/shadow_rules.py, copied from the cards and genie conditions):
  * Fills: a rule decided near the close fills at the close of that session; overnight exits fill at the next open; BTC is decided from completed bars and fills at the open of the
    next UTC day. Costs are the card cost per side as a fee, plus slippage per side (SLIP_BP, 1bp more for close fills because the close print is not known when the decision is taken).
  * Size: sleeve weights from half Kelly (means cut 50 percent, covariance shrunk half way, long only) on each edge's own daily marked series, capped so the edge's worst
    backtest day costs at most 6 percent, then x 0.29 (sizing.BOOK_SCALE_OF_HALF_KELLY), then the vol target per sleeve (a 10 percent a year sleeve), then the drawdown governor
    (sizing.governor on the shadow equity). Exact copies and edges correlated above 0.8 are counted once. Recomputed on the first run of each month from data up to the month before.
  * Mark to market every session at the close; per edge P&L is realised plus open minus fees and sums to the equity change exactly.
  * 0DTE condor: an options line modelled from the underlying (no option quotes here): $1 wide, 0.5 percent out at 14:30 ET, credit fixed at the historical median, held to the close.
    Skipped on event days, Fed or NFP days, VIX at or above VIX3M, VIX9D above VIX, QQQ gamma negative at the prior close, or when data is missing (fails closed).
Everything in this file is a model of what the desk would have done. It is not a statement of fills or profit.
"""
from __future__ import annotations
import csv, json, math, os, sys
from datetime import datetime, date, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, ladder, sizing, shadow_rules as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UK, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
SLEEVE_VOL, CAP_DAY, HALF_KELLY, DUP_CORR, MAX_GROSS = 0.10, 0.06, 0.5, 0.80, 1.5
CONDOR_CREDIT, CONDOR_WING, CONDOR_OFF, CONDOR_RISK_FRAC, OPT_COMM = 0.10, 1.0, 0.005, 0.005, 0.65
LEDGER_COLS = ["id", "date", "decision", "edge", "symbol", "action", "side", "qty", "ref_price", "fill_price", "slip_bp", "cost_bp", "fee_usd", "notional", "equity_before", "governor", "reason", "captured_at", "source", "fill_basis"]
EQUITY_COLS = ["date", "equity", "cash", "gross", "net", "lots", "pnl_day", "pnl_pct", "peak", "drawdown", "governor"]
EDGE_COLS = ["date", "edge", "pnl", "cum"]
FILL_BASIS = {"close": "session close print, decision modelled near 15:50 ET (simulated, never forward evidence)", "open": "session open print (simulated, never forward evidence)"}
CLOSED_COLS = ["edge", "symbol", "side", "qty", "entry_date", "exit_date", "entry_fill", "exit_fill", "entry_px", "exit_px", "gross_usd", "fees_usd", "net_usd", "notional", "frac_equity", "hold", "why_in", "why_out", "kind"]


def sdir() -> str:
    d = os.path.join(journal.data_dir(), "shadow"); os.makedirs(d, exist_ok=True); return d


def report_dir() -> str:
    d = os.path.join(journal.data_dir(), "shadow_reports") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "shadow")
    os.makedirs(d, exist_ok=True); return d


# ------------------------------------------------------------------ live feeds (tests pass a fake with the same methods)
class Feeds:
    def daily(self, sym: str) -> pd.DataFrame:
        """Daily bars, auto adjusted. The cache is trusted for 30 minutes only (the harness cache is 12 hours, too old for an evening run)."""
        from algo import harness
        p = os.path.join(harness.cache_dir(), sym.replace("^", "_").replace("=", "_").replace("/", "_") + ".parquet")
        import time as _t
        if os.path.exists(p) and _t.time() - os.path.getmtime(p) < 1800: return pd.read_parquet(p)
        try:
            import yfinance as yf
            d = yf.download(sym, period="max", auto_adjust=True, progress=False); d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
            d = d.dropna(); d = d[~d.index.duplicated()]
            if d.empty: raise ValueError(f"no data for {sym}")
            d.to_parquet(p); return d
        except Exception:
            if os.path.exists(p): return pd.read_parquet(p)
            raise

    def minute(self, sym: str, day) -> pd.DataFrame | None:
        """Yahoo 1 minute bars for one New York session (Yahoo keeps about 30 days), index in New York time, or None."""
        import yfinance as yf
        d0 = pd.Timestamp(day).normalize()
        d = yf.download(sym, start=d0.strftime("%Y-%m-%d"), end=(d0 + pd.Timedelta(days=2)).strftime("%Y-%m-%d"), interval="1m", auto_adjust=False, progress=False)
        if d is None or not len(d): return None
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]; idx = pd.DatetimeIndex(d.index)
        d.index = (idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")).tz_convert(NY)
        d = d[d.index.date == d0.date()]; return d if len(d) else None

    def events(self, day) -> list | None:
        """High impact US events for the NY session `day` from the live or 30 minute cached feed (algo.watch.Feeds.events), or None when unknown (fails closed)."""
        try:
            from algo import watch
            ev = watch.Feeds().events()
        except Exception:
            return None
        key = f"{pd.Timestamp(day):%a %d %b}"; wk = pd.Timestamp(day).isocalendar()[:2]
        now_wk = datetime.now(UK).isocalendar()[:2]
        if tuple(wk) != tuple(now_wk) and not (datetime.now(UK).weekday() >= 5 and tuple(wk) == tuple((datetime.now(UK) - timedelta(days=2)).isocalendar()[:2])): return None
        return [e for e in ev if str(e.get("uk", "")).startswith(key)]


def gamma_fn_from_table():
    """(sym, date) -> 'pos' or 'neg' for the gamma row dated exactly that close, else None."""
    from algo import gamma
    d = gamma.load(); m = {(r.symbol, r.date): r.sign for r in d.itertuples() if gamma.valid(r._asdict())}       # an invalid row is no evidence either way
    return lambda sym, D: m.get((sym, pd.Timestamp(D).normalize()))


# ------------------------------------------------------------------ the book
def _py(o):
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating,)): return float(o)
    if isinstance(o, (np.bool_,)): return bool(o)
    if isinstance(o, (pd.Timestamp, datetime, date)): return str(o)[:10]
    raise TypeError(type(o))


class Book:
    """Positions, cash, ledger and marks. unit=True is the research mode: every edge trades a fixed notional of 1.0 (shares may be fractional) to give daily marked series."""
    def __init__(self, path: str | None = None, unit: bool = False, equity0: float = 100_000.0):
        self.path, self.unit = path, unit
        self.s = {"start_equity": float(equity0), "start_date": None, "last_date": None, "cash": float(equity0), "peak": float(equity0), "next_id": 1, "lots": [], "rule_state": {},
                  "edge_realized": {}, "edge_costs": {}, "edge_cum": {}, "condor_days": [], "condor_log": [], "weights_month": None, "prev_equity": float(equity0)}
        self.new = {"ledger": [], "closed": [], "equity": [], "edge": []}
        self.unit_pnl: dict = {}; self.unit_closed: list = []; self._ud: dict = {}; self.captured_at = None; self.skipped: list = []
        self.condor_w = None            # shadow weight of the condor line; None reads algo/evidence.py (0 while UNVERIFIED), a test may set 1.0

    # ---- persistence. Write ahead: the day's rows and the new state are written to pending.json first and then applied idempotently (rows already in a csv are skipped),
    # so a crash between the csv append and the state commit cannot duplicate a session when the book restarts.
    FILES = (("ledger", LEDGER_COLS, "ledger", ("id", "date", "action", "edge", "symbol")), ("closed_trades", CLOSED_COLS, "closed", ("edge", "symbol", "entry_date", "exit_date", "qty")),
             ("equity", EQUITY_COLS, "equity", ("date",)), ("edge_pnl", EDGE_COLS, "edge", ("date", "edge")))

    @classmethod
    def load(cls, path: str, equity0: float) -> "Book":
        b = cls(path, False, equity0); cls._recover(path); p = os.path.join(path, "state.json")
        if os.path.exists(p):
            with open(p) as f: b.s.update(json.load(f))
            b.is_new = False
        else: b.is_new = True
        return b

    @staticmethod
    def _recover(path: str):
        wal = os.path.join(path, "pending.json")
        if not os.path.exists(wal): return
        try:
            with open(wal) as f: pend = json.load(f)
        except ValueError: return
        if not pend.get("applied") and "state" in pend: Book._apply(path, pend)

    @staticmethod
    def _ensure_header(p: str, cols: list):
        if not os.path.exists(p): return
        with open(p, newline="") as f: rd = csv.DictReader(f); old = rd.fieldnames or []; rows = list(rd)
        if old == cols: return
        tmp = p + ".tmp"
        with open(tmp, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
        os.replace(tmp, p)

    @staticmethod
    def _apply(path: str, pend: dict):
        for name, cols, key, idk in Book.FILES:
            p = os.path.join(path, f"{name}.csv"); Book._ensure_header(p, cols); have = set(); fresh = not os.path.exists(p)
            if not fresh:
                with open(p, newline="") as f: have = {tuple(str(r.get(c, "")) for c in idk) for r in csv.DictReader(f)}
            with open(p, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
                if fresh: w.writeheader()
                for r in pend["rows"].get(key, []):
                    k = tuple(str(r.get(c, "")) for c in idk)
                    if k in have: continue
                    w.writerow(r); have.add(k)
        tmp = os.path.join(path, "state.json.tmp")
        with open(tmp, "w") as f: json.dump(pend["state"], f, indent=1, default=_py)
        os.replace(tmp, os.path.join(path, "state.json"))
        with open(os.path.join(path, "positions.json"), "w") as f: json.dump(pend["state"]["lots"], f, indent=1, default=_py)
        done = os.path.join(path, "pending.json.tmp")
        with open(done, "w") as f: json.dump({"applied": True, "last_date": pend["state"].get("last_date")}, f)
        os.replace(done, os.path.join(path, "pending.json"))

    def save(self):
        d = self.path; os.makedirs(d, exist_ok=True)
        pend = json.loads(json.dumps({"applied": False, "state": self.s, "rows": {"ledger": self.new["ledger"], "closed": self.new["closed"], "equity": self.new["equity"], "edge": self.new["edge"]}}, default=_py))
        tmp = os.path.join(d, "pending.json.tmp")
        with open(tmp, "w") as f: json.dump(pend, f)
        os.replace(tmp, os.path.join(d, "pending.json"))
        self._apply(d, pend)
        for k in self.new: self.new[k] = []

    # ---- valuation
    def equity(self, D, P, which="Close") -> float:
        return float(self.s["cash"] + sum(l["qty"] * P.price(l["sym"], D, which) for l in self.s["lots"]))

    def _mark(self, l, D, P, fill):
        """Value of a lot on the clock of a fill. A close fill sees the close of D. An open fill is BTC at 00:00 UTC: BTC is seen at its open, everything else at the last close BEFORE D (not D's open or close)."""
        if fill == "close": return P.price(l["sym"], D)
        if journal.is_crypto(l["sym"]): return P.price(l["sym"], D, "Open")
        v = P.mark_before(l["sym"], D)
        return v if v == v else float(l["entry_px"])             # no earlier close in the data: the entry price is the last thing known

    def equity_clock(self, D, P, fill) -> float:
        return float(self.s["cash"] + sum(l["qty"] * self._mark(l, D, P, fill) for l in self.s["lots"]))

    # ---- fills
    def _slip(self, sym, fill): return R.SLIP_BP.get(sym, 2.0) + (R.PROXY_BP if fill == "close" else 0.0)

    def _log(self, row):
        row = dict(row); first = str(row.get("decision", "")).split()[0] if row.get("decision") else ""
        row.setdefault("captured_at", self.captured_at or datetime.now(UK).isoformat(timespec="seconds")); row.setdefault("source", "simulated_shadow")
        row.setdefault("fill_basis", FILL_BASIS.get(first, "modelled from the underlying (simulated, never forward evidence)"))
        self.new["ledger"].append({k: (round(v, 6) if isinstance(v, float) else v) for k, v in row.items()})

    def _px(self, sym, side, fill, D, P):
        ref = P.price(sym, D, "Close" if fill == "close" else "Open"); slip = self._slip(sym, fill)
        return ref, slip, (ref * (1 + slip / 1e4) if side > 0 else ref * (1 - slip / 1e4))

    def _gross(self, D, P, fill): return sum(abs(l["qty"]) * self._mark(l, D, P, fill) for l in self.s["lots"])

    def _enter_group(self, edge, rk, acts, D, P, eq, gov, frac):
        """All legs of a hedged position or none: one common scale so the legs keep their ratio under the gross limit, and every leg must round to at least one share."""
        for a in acts:
            if not P.has(a["sym"]) or P.pos(a["sym"], D) is None: return []
        base = [frac * eq * gov * a["share"] for a in acts]; G = sum(base); room = max(MAX_GROSS * eq - self._gross(D, P, acts[0]["fill"]), 0.0); scale = min(1.0, room / G) if G > 0 else 0.0
        for a, n in zip(acts, base):
            px = self._px(a["sym"], a["side"], a["fill"], D, P)[2]
            if math.floor(n * scale / px) <= 0:
                self.skipped.append(f"{edge}: hedged entry on {D.date()} skipped, the {a['sym']} leg rounds to zero shares at this size"); return []
        return [x for x in (self._enter(edge, rk, a, D, P, eq, gov, frac, scale=scale) for a in acts) if x]

    def _enter(self, edge, rk, a, D, P, eq, gov, frac, scale=None):
        sym, side, fill = a["sym"], a["side"], a["fill"]
        if not P.has(sym) or P.pos(sym, D) is None: return None
        ref, slip, px = self._px(sym, side, fill, D, P); buying = side > 0
        notional = (1.0 if self.unit else frac * eq * gov) * a["share"]; capped = ""
        if scale is not None: notional *= scale
        elif not self.unit:                                        # gross exposure limit: new risk is cut to fit under MAX_GROSS x equity (a margin account cannot run more)
            gross = self._gross(D, P, fill); room = max(MAX_GROSS * eq - gross, 0.0)
            if notional > room: notional, capped = room, f" (cut to fit the {MAX_GROSS:g}x gross limit)"
        qty = notional / px if self.unit else (math.floor(notional / px * 1e6) / 1e6 if sym == "BTC-USD" else math.floor(notional / px))
        if qty <= 0: return None
        qty = qty * side; cost_bp = R.RULES[rk]["cost_bp"]; fee = abs(qty) * px * cost_bp / 1e4
        self.s["cash"] -= qty * px + fee; e = self.s; e["edge_costs"][edge] = e["edge_costs"].get(edge, 0.0) + fee
        lot = {"id": e["next_id"], "edge": edge, "rule": rk, "sym": sym, "qty": float(qty), "entry_date": D.date().isoformat(), "entry_px": float(px), "entry_fill": fill, "fee_in": float(fee),
               "notional": float(abs(qty) * px), "frac_equity": float(abs(qty) * px / eq) if (eq and not self.unit) else 0.0, "i_entry": P.pos(sym, D), "why_in": a["meta"].get("why", "") + capped,
               "meta": {k: v for k, v in a["meta"].items() if k != "why"}}
        lot["meta"]["exit_open"] = bool(a["exit_open"]); e["next_id"] += 1; e["lots"].append(lot)
        if self.unit:                                              # research series: return on a constant notional (rebalanced daily), so a months long BTC hold is not a growing position
            lot["w"], lot["last"] = float(a["share"]), float(px); self._ud[edge] = self._ud.get(edge, 0.0) - float(a["share"]) * cost_bp / 1e4
        if not self.unit:
            self._log(dict(id=lot["id"], date=D.date().isoformat(), decision=f"{'close' if fill == 'close' else 'open'} {D.date()}", edge=edge, symbol=sym, action="open", side="buy" if buying else "sell", qty=qty, ref_price=ref,
                           fill_price=px, slip_bp=slip, cost_bp=cost_bp, fee_usd=fee, notional=abs(qty) * px, equity_before=eq, governor=gov, reason=lot["why_in"]))
        return lot

    def _exit(self, lot, D, P, fill, why):
        sym = lot["sym"]; ref = P.price(sym, D, "Close" if fill == "close" else "Open"); slip = self._slip(sym, fill); buying = lot["qty"] < 0
        px = ref * (1 + slip / 1e4) if buying else ref * (1 - slip / 1e4); cost_bp = R.RULES[lot["rule"]]["cost_bp"]; fee = abs(lot["qty"]) * px * cost_bp / 1e4
        gross = lot["qty"] * (px - lot["entry_px"]); e = self.s; e["cash"] += lot["qty"] * px - fee
        e["edge_realized"][lot["edge"]] = e["edge_realized"].get(lot["edge"], 0.0) + gross; e["edge_costs"][lot["edge"]] = e["edge_costs"].get(lot["edge"], 0.0) + fee
        e["lots"] = [l for l in e["lots"] if l["id"] != lot["id"]]
        if self.unit: self._ud[lot["edge"]] = self._ud.get(lot["edge"], 0.0) + (1 if lot["qty"] > 0 else -1) * lot["w"] * (px / lot["last"] - 1) - lot["w"] * cost_bp / 1e4
        ip = P.pos(sym, D); rec = dict(edge=lot["edge"], symbol=sym, side="long" if lot["qty"] > 0 else "short", qty=lot["qty"], entry_date=lot["entry_date"], exit_date=D.date().isoformat(), entry_fill=lot["entry_fill"], exit_fill=fill,
                                       entry_px=lot["entry_px"], exit_px=px, gross_usd=gross, fees_usd=lot["fee_in"] + fee, net_usd=gross - lot["fee_in"] - fee, notional=lot["notional"], frac_equity=lot["frac_equity"],
                                       hold=(ip - lot["i_entry"]) if (ip is not None and lot.get("i_entry") is not None) else None, why_in=lot["why_in"], why_out=why, kind="etf" if sym != "BTC-USD" else "crypto")
        if self.unit: self.unit_closed.append(dict(rec, rule=lot["rule"], meta=lot["meta"]))
        else:
            self.new["closed"].append(rec)
            self._log(dict(id=lot["id"], date=D.date().isoformat(), decision=f"{'close' if fill == 'close' else 'open'} {D.date()}", edge=lot["edge"], symbol=sym, action="close", side="buy" if buying else "sell", qty=lot["qty"], ref_price=ref,
                           fill_price=px, slip_bp=slip, cost_bp=cost_bp, fee_usd=fee, notional=abs(lot["qty"]) * px, equity_before=float("nan"), governor=float("nan"), reason=why))
        return rec

    # ---- one session
    def _phase(self, D, P, W, phase, edges, gamma_fn, eq, gov):
        for edge, rk in edges:
            spec = R.RULES[rk]
            if spec["phase"] != phase: continue
            lots = [l for l in self.s["lots"] if l["edge"] == edge]; st = self.s["rule_state"].setdefault(edge, {})
            acts = spec["fn"](R.Ctx(P, D, lots, st, gamma_fn))
            for a in acts:
                if a["op"] == "exit":
                    lot = next((l for l in self.s["lots"] if l["id"] == a["lot"]), None)
                    if lot: self._exit(lot, D, P, a["fill"], a["why"])
            frac = 1.0 if self.unit else (W or {}).get("edges", {}).get(rk, {}).get("frac", 0.0); ents = [a for a in acts if a["op"] == "enter"]
            if not (frac > 0 and ents): continue
            if spec.get("atomic") and len(ents) > 1 and not self.unit: self._enter_group(edge, rk, ents, D, P, eq, gov, frac)
            else:
                for a in ents: self._enter(edge, rk, a, D, P, eq, gov, frac)

    def step(self, D, P, W, gamma_fn=None, edges=None, feeds=None, condor=False, only_open=False):
        """One session. Order of the day: 00:00 UTC rules (BTC, sized on what was known then), overnight exits at the open, rules decided on the close, the condor, the marks.
        only_open=True is a weekend or holiday day when only the 00:00 UTC rules (BTC) run: no marks, no new session."""
        D = pd.Timestamp(D).normalize(); ds = D.date().isoformat(); s = self.s
        eq0 = self.equity_clock(D, P, "open"); gov = 1.0 if self.unit else sizing.governor(max(0.0, 1 - eq0 / s["peak"]))
        if only_open:
            self._phase(D, P, W, "open", edges, gamma_fn, eq0, gov); return
        if s["start_date"] is None: s["start_date"] = ds
        self._phase(D, P, W, "open", edges, gamma_fn, eq0, gov)               # 1. rules decided from completed bars, filled at 00:00 UTC (sized before the session opens)
        for lot in list(s["lots"]):                                           # 2. overnight exits at the open of this session
            if lot["meta"].get("exit_open") and lot["entry_date"] < ds: self._exit(lot, D, P, "open", "overnight exit at the open")
        eq_pre = self.equity(D, P); s["peak"] = max(s["peak"], eq_pre); gov = 1.0 if self.unit else sizing.governor(max(0.0, 1 - eq_pre / s["peak"]))
        self._phase(D, P, W, "close", edges, gamma_fn, eq_pre, gov)           # 3. rules decided on this close, filled at this close
        if edges is not None and not self.unit:                               # an edge that left the book (demoted, removed) does not keep a position nobody manages
            names = {n for n, _ in edges}
            for lot in list(s["lots"]):
                if lot["edge"] not in names and P.pos(lot["sym"], D) is not None: self._exit(lot, D, P, "close", "edge no longer in the book (demoted or removed): closed at this close")
        if condor and not self.unit: self._condor(D, P, feeds, eq_pre, gov, gamma_fn)
        if self.unit:                                                          # research mode: constant notional daily returns
            for l in s["lots"]:
                m = P.price(l["sym"], D); self._ud[l["edge"]] = self._ud.get(l["edge"], 0.0) + (1 if l["qty"] > 0 else -1) * l["w"] * (m / l["last"] - 1); l["last"] = m
            for n, _ in (edges or []): self.unit_pnl.setdefault(n, {})[D] = self._ud.pop(n, 0.0)
            s["last_date"] = ds; return
        eq = self.equity(D, P); s["peak"] = max(s["peak"], eq)                # 4. marks
        names = set(s["edge_realized"]) | set(s["edge_costs"]) | {l["edge"] for l in s["lots"]} | set(e for e, _ in (edges or []))
        for n in sorted(names):
            unreal = sum(l["qty"] * (P.price(l["sym"], D) - l["entry_px"]) for l in s["lots"] if l["edge"] == n)
            cum = s["edge_realized"].get(n, 0.0) - s["edge_costs"].get(n, 0.0) + unreal; pnl = cum - s["edge_cum"].get(n, 0.0); s["edge_cum"][n] = cum
            self.new["edge"].append(dict(date=ds, edge=n, pnl=round(pnl, 4), cum=round(cum, 4)))
        mv = [l["qty"] * P.price(l["sym"], D) for l in s["lots"]]; prev = s["prev_equity"]
        self.new["equity"].append(dict(date=ds, equity=round(eq, 2), cash=round(s["cash"], 2), gross=round(sum(abs(m) for m in mv), 2), net=round(sum(mv), 2), lots=len(mv), pnl_day=round(eq - prev, 2),
                                       pnl_pct=round(100 * (eq / prev - 1), 4), peak=round(s["peak"], 2), drawdown=round(100 * (1 - eq / s["peak"]), 3), governor=round(gov, 3)))
        s["prev_equity"] = eq; s["last_date"] = ds

    # ---- the 0DTE condor options line (modelled from the underlying, no option quotes)
    def _condor(self, D, P, feeds, eq, gov, gamma_fn):
        from algo import genie_edges as E, gamma, condor_contract as CC
        s, ds, day = self.s, D.date().isoformat(), D.date()
        if ds in s["condor_days"]: return
        w = self.condor_w if self.condor_w is not None else condor_weight()
        why = []
        if not R.is_session(day) or P.pos("QQQ", D) is None: return
        if ds in E.FOMC_DECISION_DAYS: why.append("Fed decision day")
        if day.weekday() == 4 and day.day <= 7: why.append("first Friday of the month (NFP day by rule)")
        ev = feeds.events(day) if feeds is not None else None
        if ev is None: why.append("event calendar unavailable for that day, cannot rule out a red folder day")
        elif ev: why.append("red folder US event day: " + ", ".join(sorted({e["event"] for e in ev})[:3]))
        try:
            def prior(sym):
                d = P.f[sym]; k = d.index.searchsorted(D, side="left") - 1
                if k < 0: raise KeyError(sym)
                return float(d["Close"].iloc[k])
            v, v3, v9 = prior("^VIX"), prior("^VIX3M"), prior("^VIX9D")
            if v / v3 >= 1.0: why.append(f"VIX at or above VIX3M ({v / v3:.3f})")
            if v9 / v > 1.0: why.append(f"VIX9D above VIX ({v9 / v:.3f})")
        except Exception as e: why.append(f"vol term data unavailable ({type(e).__name__})")
        g_skip, g_why = gamma.skip_condor(day)
        if g_skip: why.append(g_why)
        rec = {"date": ds, "status": "skipped" if why else "traded", "why": why or ["no skip condition"], "gamma": g_why}
        if not why:
            m = feeds.minute("QQQ", day) if feeds is not None else None
            if m is None: rec.update(status="skipped", why=["no 1 minute QQQ bars for that session (Yahoo keeps about 30 days)"])
            else:
                at = m[(m.index.time >= time(14, 30)) & (m.index.time < time(14, 32))]       # the entry is the 14:30 ET minute; a later bar is a different trade
                if at.empty: rec.update(status="skipped", why=["no 14:30 ET bar (a bar from a later minute is not accepted as the entry)"])
                else:
                    S = float(at["Open"].iloc[0]); kc, kp = math.ceil(S * (1 + CONDOR_OFF)), math.floor(S * (1 - CONDOR_OFF)); credit = CONDOR_CREDIT; risk1 = (CONDOR_WING - credit) * 100
                    n = int(CONDOR_RISK_FRAC * eq * gov // risk1)
                    if n < 1: rec.update(status="skipped", why=[f"risk budget {CONDOR_RISK_FRAC * eq * gov:,.0f} below one condor ({risk1:.0f})"])
                    else:
                        ST = float(P.price("QQQ", D, "Close")); pay = max(ST - kc, 0) - max(ST - kc - CONDOR_WING, 0) + max(kp - ST, 0) - max(kp - CONDOR_WING - ST, 0)
                        itm = int(ST > kc) + int(ST < kp); comm = OPT_COMM * n * 4 + OPT_COMM * n * 2 * itm; gross = n * 100 * (credit - pay)
                        lc = CC.lifecycle(S, kc, kp, ST, weight=w, status="UNVERIFIED" if w <= 0 else "VERIFIED", quote_basis="trade_print_modelled" if w <= 0 else "synchronized_bid_ask_with_size")
                        if w <= 0:      # UNVERIFIED: no synchronized bid and ask with size behind the credit. The modelled day is journalled, but no cash, lot, ledger or edge result is touched.
                            rec.update(status="journal_only", why=["0DTE condor is UNVERIFIED (no synchronized bid and ask with size): shadow weight 0, journal only line"], S=round(S, 2), short_call=kc, short_put=kp, wing=CONDOR_WING, contracts=n,
                                       credit=credit, settle=round(ST, 2), pnl_gross=round(gross, 2), commissions=round(comm, 2), max_loss=round(n * risk1, 2), **lc)
                            s["condor_days"].append(ds); s["condor_log"] = (s["condor_log"] + [rec])[-60:]; CC.append(self.path, rec); return
                        rec.update(**lc)
                        s["cash"] += gross - comm; s["edge_realized"]["ODTE_CONDOR"] = s["edge_realized"].get("ODTE_CONDOR", 0.0) + gross; s["edge_costs"]["ODTE_CONDOR"] = s["edge_costs"].get("ODTE_CONDOR", 0.0) + comm
                        rec.update(S=round(S, 2), short_call=kc, short_put=kp, wing=CONDOR_WING, contracts=n, credit=credit, settle=round(ST, 2), pnl_gross=round(gross, 2), commissions=round(comm, 2), max_loss=round(n * risk1, 2))
                        for act, px_, note in (("open", credit, f"sell {n} QQQ condor {kp - CONDOR_WING:g}/{kp:g}p {kc:g}/{kc + CONDOR_WING:g}c at 14:30 ET, modelled credit"), ("close", pay, f"settle at the close {ST:.2f}, payoff {pay:.2f}")):
                            self._log(dict(id=0, date=ds, decision=f"14:30 ET {day}", edge="ODTE_CONDOR", symbol="QQQ_CONDOR", action=act, side="sell" if act == "open" else "buy", qty=n, ref_price=S if act == "open" else ST, fill_price=px_,
                                           slip_bp=0, cost_bp=0, fee_usd=comm / 2, notional=n * risk1, equity_before=eq, governor=gov, reason=note))
                        self.new["closed"].append(dict(edge="ODTE_CONDOR", symbol="QQQ_CONDOR", side="short", qty=n, entry_date=ds, exit_date=ds, entry_fill="14:30 ET", exit_fill="close", entry_px=credit, exit_px=pay, gross_usd=gross, fees_usd=comm,
                                                       net_usd=gross - comm, notional=n * risk1, frac_equity=n * risk1 / eq if eq else 0, hold=0, why_in="modelled condor", why_out=note, kind="option"))
        if "exit_mode" not in rec: rec.update(CC.lifecycle(weight=w, status="UNVERIFIED" if w <= 0 else "VERIFIED", quote_basis="trade_print_modelled" if w <= 0 else "synchronized_bid_ask_with_size"))
        s["condor_days"].append(ds); s["condor_log"] = (s["condor_log"] + [rec])[-60:]; CC.append(self.path, rec)


def condor_weight() -> float:
    """Shadow weight of the 0DTE condor line from the evidence module: 0 while UNVERIFIED (journal only), 1 once synchronized bid and ask quotes with size are on record. Fails closed."""
    try:
        from algo import evidence
        return float(evidence.condor_weight())
    except Exception: return 0.0


# ------------------------------------------------------------------ what is in the book
def demotions_path() -> str: return os.path.join(sdir(), "demotions.json")


def load_demotions() -> dict:
    """{rule key: {"since", "reason", "evidence"}}. A demoted rule is WATCH at weight 0 in the shadow book: no new entries, an open position is closed at the next close. Only a person removes an entry."""
    try:
        with open(demotions_path()) as f: d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}


def demote(rule: str, reason: str, evidence: str, when=None) -> bool:
    """Record a demotion once (idempotent) and log it to demotions.csv. Never touches the ladder file or the human controls."""
    d = load_demotions()
    if rule in d: return False
    when = (when or datetime.now(UK)).strftime("%Y-%m-%d"); d[rule] = {"since": when, "reason": reason, "evidence": evidence, "stage": "WATCH", "weight": 0.0}
    with open(demotions_path(), "w") as f: json.dump(d, f, indent=1)
    p = os.path.join(sdir(), "demotions.csv"); fresh = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.writer(f)
        if fresh: w.writerow(["date", "rule", "to", "weight", "reason", "evidence"])
        w.writerow([when, rule, "WATCH", 0.0, reason, evidence])
    return True


def select_edges() -> dict:
    """Ladder edges at PAPER or TESTED, split into the book (name, rule key), exact copies, prop edges, demoted rules, edges without a shadow rule."""
    L = ladder.load()["edges"]; out = {"book": [], "copies": [], "prop": [], "unmodelled": [], "demoted": []}; seen = {}; dem = load_demotions()
    cand = [(n, ladder.stage_of(n)) for n in L if ladder.stage_of(n) in ("PAPER", "TESTED")]
    for n, st in sorted(cand, key=lambda t: (0 if t[1] == "PAPER" else 1, t[0])):
        if n in R.PROP or n.endswith("_NQ") or n.endswith("_ES") or n.startswith("NOISE"): out["prop"].append(n); continue
        k = R.ALIAS.get(n, n)
        if k not in R.RULES: out["unmodelled"].append(n); continue
        if k in dem: out["demoted"].append((n, dem[k]["reason"])); continue
        if k in seen: out["copies"].append((n, seen[k], "same rule, counted once")); continue
        seen[k] = n; out["book"].append((n, k))
    return out


def load_panel(feeds, keys, log=print):
    syms = sorted({s for k in keys for s in R.RULES[k]["symbols"]} | {"SPY", "QQQ", "^VIX", "^VIX3M", "^VIX9D"}); frames = {}
    for s in syms:
        try: frames[s] = feeds.daily(s)
        except Exception as e: log(f"  no daily data for {s}: {type(e).__name__}: {str(e)[:60]}")
    return R.Panel(frames)


# ------------------------------------------------------------------ research run: unit series, weights
def unit_run(P, keys, gamma_fn=None, upto=None):
    """Every rule on its own at a fixed notional of 1.0 through the whole history: daily marked series (net of costs) and the closed trades."""
    b = Book(unit=True, equity0=1.0); sess = P.sessions("SPY"); edges = [(k, k) for k in keys]; sset = set(sess)
    days = [(t, True) for t in sess[200:]]
    if "BTC_TREND" in keys and P.has("BTC-USD"):                  # BTC trades every calendar day: its 00:00 UTC decisions also run on weekends and holidays
        bi = P.f["BTC-USD"].index; days += [(t, False) for t in bi[(bi > sess[200]) & (bi <= sess[-1])] if t not in sset]; days.sort(key=lambda x: x[0])
    for D, is_s in days:
        if upto is not None and D > pd.Timestamp(upto): break
        b.step(D, P, None, gamma_fn, edges=edges, only_open=not is_s)
    U = pd.DataFrame({k: pd.Series(v) for k, v in b.unit_pnl.items()}).sort_index().reindex(columns=keys).fillna(0.0)
    return U, b.unit_closed


def compute_weights(U: pd.DataFrame, asof) -> dict:
    """Half Kelly sleeve weights from the unit series up to `asof`, capped at 6 percent worst day per edge, x 0.29, vol targeted, duplicates counted once."""
    from algo import book_risk
    U = U.loc[:pd.Timestamp(asof)]; life, scaled, notes = {}, {}, {}
    for k in U.columns:
        nz = U[k].ne(0)
        if nz.sum() < 60: notes[k] = "fewer than 60 active days in the history, not traded"; continue
        first = nz.idxmax(); x = U[k].loc[first:]; vol = float(x.std() * math.sqrt(252))
        if not vol > 0: notes[k] = "no variance"; continue
        life[k] = (first, vol); scaled[k] = (U[k].where(U.index >= first)) * (SLEEVE_VOL / vol)
    if not scaled: return {"asof": str(pd.Timestamp(asof).date()), "edges": {}, "dropped": [], "notes": notes, "book_history": {}}
    sc = pd.DataFrame(scaled); caps = book_risk.worst_day_caps(sc); kept, dropped = book_risk.dedupe(sc)
    padded = sc[kept].fillna(0.0); mu, cov = sizing.estimate(padded, kept, haircut=0.5, cov_shrink=0.5)
    w = sizing.kelly_weights(mu, cov, fraction=HALF_KELLY, long_only=True, max_w=caps[kept].to_numpy()); edges = {}
    for k in kept:
        first, vol = life[k]; worst = float(-U[k].min()); frac = sizing.BOOK_SCALE_OF_HALF_KELLY * float(w[k]) * SLEEVE_VOL / vol
        if worst > 0: frac = min(frac, CAP_DAY / worst)
        edges[k] = {"frac": round(frac, 5), "kelly_sleeve": round(float(w[k]), 4), "cap_sleeve": round(float(caps[k]), 3) if np.isfinite(caps[k]) else None, "vol_unit": round(vol, 4), "worst_day_unit": round(-worst, 5),
                    "first": str(first.date()), "sharpe": round(float(sc[k].mean() / sc[k].std() * math.sqrt(252)), 2), "unit_bp_per_active_day": round(1e4 * float(U[k][U[k].ne(0)].mean()), 2),
                    "note": "" if w[k] > 0 else "half Kelly weight is zero (the daily marked backtest does not support a long weight)"}
    for b_, a_, c_ in dropped: notes[b_] = f"counted once: correlation {c_} with {a_} (above {DUP_CORR})"
    port = sum(U[k] * edges[k]["frac"] for k in kept); hist = {}; mult = 1.0
    if len(port) > 250 and float(port.min()) < 0:                       # book level cap, recalibrated on these marked series: the sized book's worst day at most 6 percent and its max drawdown at most 25 percent
        mult = min(1.0, CAP_DAY / abs(float(port.min()))); lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if book_risk.max_dd(port * mid) > 0.25: hi = mid
            else: lo = mid
        mult = max(0.0, min(mult, lo))
        if mult < 1.0:
            for k in kept: edges[k]["frac"] = round(edges[k]["frac"] * mult, 5)
            port = port * mult
    if len(port) > 250:
        eq = (1 + port).cumprod(); hist = {"vol_ann": round(float(port.std() * math.sqrt(252)), 4), "worst_day": round(float(port.min()), 4), "max_drawdown": round(float((1 - eq / eq.cummax()).max()), 4),
                                           "cagr_in_sample": round(float(np.exp(np.log1p(port).mean() * 252) - 1), 4), "from": str(port.index[0].date()), "to": str(port.index[-1].date()),
                                           "note": "this sizing run through the backtest history: in sample, not a loss limit"}
    return {"asof": str(pd.Timestamp(asof).date()), "book_scale": sizing.BOOK_SCALE_OF_HALF_KELLY, "book_cap_mult": round(mult, 4), "edges": edges, "dropped": [list(t) for t in dropped], "notes": notes, "book_history": hist}


def ensure_weights(book: Book, P, keys, D, gamma_fn, log=print, force=False):
    """Weights are recomputed on the first run of each month from data up to the last day of the month before."""
    month = pd.Timestamp(D).strftime("%Y-%m"); p = os.path.join(book.path, "weights.json") if book.path else None
    if p and os.path.exists(p) and not force:
        W = json.load(open(p))
        if W.get("month") == month and sorted(W.get("keys", [])) == sorted(keys): return W
    asof = pd.Timestamp(D).replace(day=1) - pd.Timedelta(days=1)
    log(f"  computing book weights as of {asof.date()} (one unit run per rule through the whole history)")
    U, trades = unit_run(P, keys, gamma_fn, upto=asof)
    W = compute_weights(U, asof); W["month"], W["keys"] = month, list(keys)
    try:
        from algo import shadow_review
        W["review_backtest"] = shadow_review.backtest_table(P, trades, W, asof)
    except Exception as e: W["review_backtest"] = {"error": f"{type(e).__name__}: {str(e)[:100]}"}
    if p:
        with open(p, "w") as f: json.dump(W, f, indent=1, default=_py)
    book.s["weights_month"] = month; return W


# ------------------------------------------------------------------ reconciliation (read only)
class ReadOnlyAlpaca:
    """The only broker object the shadow book touches. It wraps the reviewed read only adapter (algo/broker_alpaca.py: GET only, fixed paper host, its submit and every write refuse)
    and exposes account() and positions() and nothing else: no submit, no orders, no cancel. Orders reach Alpaca paper only through algo/run_daily.py plus algo/guard.py."""
    __slots__ = ("_account", "_positions")

    def __init__(self):
        from algo import broker_alpaca as BA
        b = BA.AlpacaPaper()                                 # raises NoKeys without keys in the environment
        object.__setattr__(self, "_account", b.account); object.__setattr__(self, "_positions", b.positions)

    def account(self): return self._account()
    def positions(self): return self._positions()


def broker_read_authorised(flag=None) -> bool:
    """Like run_daily's --broker-read: broker reads are off unless the person asks (flag, or SHADOW_BROKER_READ=1 in the environment)."""
    return bool(flag) if flag is not None else os.environ.get("SHADOW_BROKER_READ") == "1"


def reconcile(book: Book, P, broker=None, allow_read=None) -> str:
    """One line: shadow positions against Alpaca PAPER positions, read only (account and positions). Never sends anything.
    No keys: 'Alpaca not connected (no keys)'. Keys but no authorisation: offline. A broker object may be passed in (tests); it is only asked for positions() and account()."""
    try:
        if broker is None:
            from algo import broker_alpaca as BA
            BA._keys()                                       # NoKeys without keys in the environment
            if not broker_read_authorised(allow_read): return "Alpaca read not authorised (offline; set SHADOW_BROKER_READ=1 or run with --broker-read to compare with the paper account)"
            broker = ReadOnlyAlpaca()
        pos, acct = broker.positions(), None
        try: acct = float(broker.account().get("equity"))
        except Exception: pass
    except Exception as e:
        if type(e).__name__ == "NoKeys": return "Alpaca not connected (no keys)"
        return f"Alpaca reconcile unavailable ({type(e).__name__}: {str(e)[:80]})"
    norm = lambda s: "BTC-USD" if s.replace("/", "").replace("-", "").upper() == "BTCUSD" else s
    theirs = {norm(p["symbol"]): float(p.get("market_value") or 0.0) for p in pos}
    mine: dict = {}
    for l in book.s["lots"]: mine[l["sym"]] = mine.get(l["sym"], 0.0) + l["qty"] * P.price(l["sym"], pd.Timestamp(book.s["last_date"]))
    eq = book.equity(pd.Timestamp(book.s["last_date"]), P); diffs = []
    for sym in sorted(set(mine) | set(theirs)):
        a = mine.get(sym, 0.0) / eq; b = (theirs.get(sym, 0.0) / acct) if acct else float("nan")
        if not (abs(a) < 0.001 and (b != b or abs(b) < 0.001)): diffs.append(f"{sym} shadow {100 * a:+.1f}% vs Alpaca {('%+.1f%%' % (100 * b)) if b == b else 'n/a'}")
    return "Alpaca paper reconciliation (exposure as % of equity): " + ("positions match within 0.1% of equity" if not diffs else "; ".join(diffs))


# ------------------------------------------------------------------ the daily report
def _csv(name) -> pd.DataFrame:
    p = os.path.join(sdir(), f"{name}.csv"); return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()


def stats(book: Book, D, P, W) -> dict:
    ds = pd.Timestamp(D).date().isoformat(); eq = _csv("equity"); ep = _csv("edge_pnl"); cl = _csv("closed_trades"); s = book.s
    cur = float(eq[eq.date == ds].equity.iloc[0]) if (len(eq) and (eq.date == ds).any()) else book.equity(pd.Timestamp(D), P)
    prev_month = eq[eq.date < ds[:7] + "-01"]; base = float(prev_month.equity.iloc[-1]) if len(prev_month) else s["start_equity"]
    day = eq[eq.date == ds].iloc[0] if len(eq) and (eq.date == ds).any() else None
    worst = eq.loc[eq.pnl_pct.idxmin()] if len(eq) else None
    risk = 0.0; expo: dict = {}
    for l in s["lots"]:
        px = P.price(l["sym"], pd.Timestamp(D)); mv = l["qty"] * px; expo[l["sym"]] = expo.get(l["sym"], 0.0) + mv
        wd = (W or {}).get("edges", {}).get(l["rule"], {}).get("worst_day_unit")
        risk += abs(mv) * abs(wd if wd is not None else 0.05)
    ed = []
    for name in sorted(set(ep.edge) if len(ep) else []):
        x = ep[ep.edge == name]; t = float(x[x.date == ds].pnl.sum()); mtd = float(x[x.date.str[:7] == ds[:7]].pnl.sum()); tot = float(x.pnl.sum())
        c_today = cl[(cl.edge == name) & (cl.exit_date == ds)] if len(cl) else cl
        ed.append(dict(edge=name, today=t, mtd=mtd, since=tot, closed=int(len(c_today)), open=int(sum(1 for l in s["lots"] if l["edge"] == name))))
    return dict(date=ds, equity=cur, today_usd=float(day.pnl_day) if day is not None else 0.0, today_pct=float(day.pnl_pct) if day is not None else 0.0, mtd_usd=cur - base, mtd_pct=100 * (cur / base - 1),
                since_usd=cur - s["start_equity"], since_pct=100 * (cur / s["start_equity"] - 1), drawdown=100 * (1 - cur / s["peak"]), max_dd=float(eq.drawdown.max()) if len(eq) else 0.0,
                worst_day=(str(worst.date), float(worst.pnl_pct), float(worst.pnl_day)) if worst is not None else None, open_risk_usd=risk, open_risk_pct=100 * risk / cur if cur else 0.0,
                gross=sum(abs(v) for v in expo.values()), net=sum(expo.values()), expo=expo, edges=ed, n_lots=len(s["lots"]), days=int(len(eq)))


def write_report(book: Book, D, P, sel, W, review_md: str, recon: str, notes: list | None = None) -> tuple[str, str]:
    st = stats(book, D, P, W); s = book.s; d = pd.Timestamp(D); money = lambda v: f"{'-' if v < 0 else '+'}${abs(v):,.0f}"
    head = (f"Shadow book {d:%a %d %b %Y}: equity ${st['equity']:,.0f}, today {money(st['today_usd'])} ({st['today_pct']:+.2f}%), month to date {money(st['mtd_usd'])} ({st['mtd_pct']:+.2f}%), "
            f"since start {money(st['since_usd'])} ({st['since_pct']:+.2f}%), drawdown {st['drawdown']:.2f}%, {st['n_lots']} open positions, gross {100 * st['gross'] / st['equity']:.0f}% of equity")
    L = [f"# Shadow book P&L, session {d:%a %d %b %Y}", "", f"Headline: {head}.", "",
         "SHADOW ONLY. Every number below is a model of what the desk would have done: fills at the close or open per each rule, card costs plus slippage, no orders sent, nothing sent to any broker.",
         f"Started {s['start_date']} with ${s['start_equity']:,.0f}; {st['days']} sessions processed.", "", "## Book summary", "",
         f"* Equity ${st['equity']:,.2f}; peak ${s['peak']:,.2f}; drawdown {st['drawdown']:.2f}% now, {st['max_dd']:.2f}% worst since start.",
         f"* Today {money(st['today_usd'])} ({st['today_pct']:+.3f}%); month to date {money(st['mtd_usd'])} ({st['mtd_pct']:+.2f}%); since start {money(st['since_usd'])} ({st['since_pct']:+.2f}%)."]
    if st["worst_day"]: L.append(f"* Worst day so far {st['worst_day'][0]}: {st['worst_day'][1]:+.2f}% ({money(st['worst_day'][2])}).")
    gov = sizing.governor(max(0.0, 1 - st["equity"] / s["peak"])); L += [f"* Drawdown governor: sizing x {gov:.2f} (starts at 10% drawdown, floor 0.25 at 25%).",
          f"* Open risk: ${st['open_risk_usd']:,.0f} ({st['open_risk_pct']:.2f}% of equity) if every open position had its edge's worst backtest day. A backtest worst day does not bound a future one.", "", "## P&L by edge", "",
          "| edge | today | month to date | since start | closed today | open now |", "|---|---|---|---|---|---|"]
    for e in sorted(st["edges"], key=lambda x: -abs(x["since"])): L.append(f"| {e['edge']} | {money(e['today'])} | {money(e['mtd'])} | {money(e['since'])} | {e['closed']} | {e['open']} |")
    if not st["edges"]: L.append("| none yet | | | | | |")
    L += ["", "## Open positions", ""]
    if s["lots"]:
        L += ["| edge | symbol | qty | entry | mark | value | P&L | since |", "|---|---|---|---|---|---|---|---|"]
        for l in sorted(s["lots"], key=lambda x: (x["edge"], x["sym"])):
            px = P.price(l["sym"], d); L.append(f"| {l['edge']} | {l['sym']} | {l['qty']:g} | {l['entry_px']:.2f} | {px:.2f} | {money(l['qty'] * px)} | {money(l['qty'] * (px - l['entry_px']))} | {l['entry_date']} |")
    else: L.append("Flat at the close.")
    L += ["", "## Exposure by asset (% of equity)", ""]
    L += [f"* {sym}: {100 * v / st['equity']:+.1f}% ({money(v)})" for sym, v in sorted(st["expo"].items(), key=lambda t: -abs(t[1]))] or ["* none"]
    L += [f"* Net {100 * st['net'] / st['equity']:+.1f}%, gross {100 * st['gross'] / st['equity']:.1f}%, cash ${s['cash']:,.0f}."]
    cl = s.get("condor_log", [])[-1:] ; L += ["", "## Options line (0DTE condor, modelled)", ""]
    if cl:
        c = cl[0]; L.append(f"* {c['date']}: {c['status']}. " + ("; ".join(c["why"]) if c["status"] == "skipped" else f"{('JOURNAL ONLY, UNVERIFIED, weight 0, no cash moved: would have been ' if c['status'] == 'journal_only' else '')}{c['contracts']} QQQ condors {c['short_put']}p/{c['short_call']}c $1 wings, entry {c['S']}, settle {c['settle']}, P&L ${c['pnl_gross']:,.0f} gross, ${c['commissions']:,.2f} commissions, max loss ${c['max_loss']:,.0f}."))
        L.append(f"* Gamma: {c.get('gamma', 'n/a')}.")
    else: L.append("* No condor day processed yet.")
    L += ["", review_md.rstrip(), "", "## Reconciliation", "", f"* {recon}", "", "## Not in the shadow book", ""]
    L += [f"* {n}: prop firm edge (NQ or ES futures intraday), traded by the prop sleeve, not here." for n in sel["prop"]]
    L += [f"* {n}: {why} ({k})." for n, k, why in sel["copies"]]
    dem = load_demotions(); L += [f"* {k}: DEMOTED to WATCH, weight 0, since {v['since']}. {v['reason']} Evidence: {v['evidence']}" for k, v in dem.items()]
    L += [f"* {n}: no shadow rule written yet, so it is not simulated (add one in algo/shadow_rules.py)." for n in sel["unmodelled"]]
    L += [f"* {k}: {v}." for k, v in (W or {}).get("notes", {}).items()]
    zero = [k for k, v in (W or {}).get("edges", {}).items() if v["frac"] <= 0]; L += [f"* {k}: weight zero, the daily marked backtest does not support a long position." for k in zero]
    bh = (W or {}).get("book_history") or {}
    if bh: L += ["", f"Sizing in history ({bh['from']} to {bh['to']}, in sample, not a limit): book vol {100 * bh['vol_ann']:.1f}%, worst day {100 * bh['worst_day']:.1f}%, max drawdown {100 * bh['max_drawdown']:.1f}%, growth {100 * bh['cagr_in_sample']:.1f}% a year."]
    for n in (notes or []): L.append(f"* {n}")
    L += ["", "Weights (fraction of equity per edge before the governor, set " + str((W or {}).get("asof")) + "): " + ", ".join(f"{k} {100 * v['frac']:.1f}%" for k, v in (W or {}).get("edges", {}).items() if v["frac"] > 0), "", "Paper and shadow only. Nothing here sends an order."]
    p = os.path.join(report_dir(), f"pnl_{d:%Y%m%d}.md")
    with open(p, "w") as f: f.write("\n".join(L) + "\n")
    return p, head


# ------------------------------------------------------------------ the daily run
def run(now=None, feeds=None, broker=None, log=print, start_equity=None, force_weights=False, allow_broker_read=None) -> dict:
    now = now or datetime.now(UK); feeds = feeds or Feeds()
    book = Book.load(sdir(), float(start_equity or os.environ.get("SHADOW_EQUITY", 100_000))); sel = select_edges(); keys = sorted({k for _, k in sel["book"]}); book.captured_at = now.isoformat(timespec="seconds")
    if not keys: raise RuntimeError("no edges at PAPER or TESTED with a shadow rule")
    P = load_panel(feeds, keys, log); n_ny = now.astimezone(NY)
    cutoff = n_ny.date() if (n_ny.weekday() >= 5 or n_ny.hour * 60 + n_ny.minute >= 16 * 60 + 20) else (n_ny - timedelta(days=1)).date()
    done = [t for t in P.sessions("SPY") if t.date() <= cutoff]; notes = []
    if not done: raise RuntimeError("no finished session in the data")
    if book.is_new: todo = [done[-1]]
    else:
        todo = [t for t in done if t > pd.Timestamp(book.s["last_date"])]
        if len(todo) > 60: notes.append(f"{len(todo) - 60} older unprocessed sessions skipped (gap longer than 60 sessions)"); todo = todo[-60:]
    gfn = gamma_fn_from_table(); opts = ladder.stage_of("ODTE_QQQ") not in (None, "OFF"); W = None; sset = set(P.sessions("SPY")); prev = None if book.is_new else pd.Timestamp(book.s["last_date"])
    for D in todo:
        if prev is not None and "BTC_TREND" in keys and P.has("BTC-USD"):        # BTC decides every UTC day: weekend and holiday days run only its 00:00 UTC rules before the next session
            for t in [t for t in P.f["BTC-USD"].index if prev < t < D and t not in sset]:
                W = ensure_weights(book, P, keys, t, gfn, log); book.step(t, P, W, gfn, edges=sel["book"], only_open=True)
        W = ensure_weights(book, P, keys, D, gfn, log, force_weights and D == todo[0])
        book.step(D, P, W, gfn, edges=sel["book"], feeds=feeds, condor=opts); prev = D
        if D != todo[-1]:                                            # a catch up run: every trading day still gets its own report, not only the last one
            try: write_report(book, D, P, sel, W, "## Daily improvement review\n\nCatch up run: the improvement review is written for the latest session only.", "not run for a catch up session",
                              [f"Catch up: this session was processed late, on {now:%a %d %b %H:%M} UK, with data up to its own close only."])
            except Exception as e: notes.append(f"report for {D.date()} not written ({type(e).__name__}: {str(e)[:80]})")
    if W is None:                                                   # nothing new to process: refresh the weights only when the month or the set of rules changed (a demotion) or on request
        W = ensure_weights(book, P, keys, pd.Timestamp(book.s["last_date"]), gfn, log, force_weights) if not book.is_new else {}
    if not todo: notes.append("no new finished session since the last run; report rewritten")
    notes += book.skipped; book.save(); last = pd.Timestamp(book.s["last_date"])
    try:
        from algo import shadow_review
        review_md, rev = shadow_review.daily(book, last, P, W, feeds)
    except Exception as e: review_md, rev = f"## Daily improvement review\n\nUnavailable ({type(e).__name__}: {str(e)[:100]}).", {}
    recon = reconcile(book, P, broker, allow_broker_read); path, head = write_report(book, last, P, sel, W, review_md, recon, notes)
    log(head); log(f"report {path}"); log(recon)
    return {"date": book.s["last_date"], "headline": head, "report": path, "processed": [str(t.date()) for t in todo], "recon": recon, "flags": rev.get("flags", []), "edges": [n for n, _ in sel["book"]]}


def brief_lines() -> list:
    """Lines for the pre open brief: where the shadow book stands and what it will do at the open. Reads files only."""
    b = Book.load(sdir(), 100_000.0)
    if b.is_new: return ["* Shadow book not started yet: python3 -m algo.living daily starts it (SHADOW ONLY, nothing is sent)."]
    eq = _csv("equity")
    if not len(eq): return ["* Shadow book has no processed session yet."]
    last = eq.iloc[-1]; lots = b.s["lots"]; night = [l for l in lots if l["meta"].get("exit_open")]; hold = [l for l in lots if not l["meta"].get("exit_open")]
    L = [f"* As of {b.s['last_date']}: equity ${last.equity:,.0f}, last session {last.pnl_day:+,.0f} ({last.pnl_pct:+.2f}%), drawdown {last.drawdown:.2f}%, governor x{last.governor:.2f}, {len(lots)} open positions."]
    if night: L.append("* Sells at today's open (overnight trades): " + ", ".join(f"{l['sym']} {l['qty']:g} ({l['edge']})" for l in night))
    if hold: L.append("* Carried: " + ", ".join(f"{l['sym']} {l['qty']:g} ({l['edge']}, since {l['entry_date']})" for l in hold))
    cl = b.s.get("condor_log", [])[-1:]
    if cl: L.append(f"* Last condor day {cl[0]['date']}: {cl[0]['status']}" + (f" ({'; '.join(cl[0]['why'])})" if cl[0]["status"] in ("skipped", "journal_only") else ""))
    return L


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv; cmd = argv[0] if argv else "run"
    if cmd == "run": run(force_weights="--force-weights" in argv, allow_broker_read=True if "--broker-read" in argv else None); return 0
    if cmd == "weights":
        f = Feeds(); sel = select_edges(); keys = sorted({k for _, k in sel["book"]}); P = load_panel(f, keys); b = Book.load(sdir(), 100000.0)
        W = ensure_weights(b, P, keys, pd.Timestamp(datetime.now(NY).date()), gamma_fn_from_table(), force=True)
        for k, v in W["edges"].items(): print(f"{k:28s} frac {100 * v['frac']:5.2f}%  kelly {v['kelly_sleeve']:.3f}  cap {v['cap_sleeve']}  vol {v['vol_unit']:.3f}  worst {100 * v['worst_day_unit']:.1f}%  from {v['first']}")
        print(W["notes"], W["book_history"]); return 0
    if cmd == "report":
        b = Book.load(sdir(), 100000.0)
        if b.is_new: print("no shadow book yet, run python3 -m algo.shadow_book run"); return 1
        f = Feeds(); sel = select_edges(); keys = sorted({k for _, k in sel["book"]}); P = load_panel(f, keys); W = json.load(open(os.path.join(sdir(), "weights.json")))
        p, head = write_report(b, pd.Timestamp(b.s["last_date"]), P, sel, W, "## Daily improvement review\n\nSee the last full run.", reconcile(b, P)); print(head); print(p); return 0
    raise SystemExit("usage: python3 -m algo.shadow_book run | report | weights")


if __name__ == "__main__":
    sys.exit(main())
