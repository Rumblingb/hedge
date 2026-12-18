"""Second shadow portfolio, "AI_CORE_TILTS": a core of always long equal risk QQQ, SPY, GLD and BTC plus four rule tilts at haircut size.
Source: outputs/robust/ai_system.md section 6 point 4 (the honest mix to carry forward as a research default). SHADOW ONLY: it sends nothing, uses no broker, no key, no order path, never creates algo/ARMED.

  python3 -m algo.portfolio2 run        process every new finished session, write the next session's targets BEFORE its open, write desk/PORTFOLIO2.md
  python3 -m algo.portfolio2 replay     in memory replay over the history (REPLAY, never forward), saved as a summary only
  python3 -m algo.portfolio2 show       print the report

Rules (frozen here, copied from the study, nothing tuned):
  * core: QQQ, SPY, GLD, BTC. Each sleeve is 1/4 of equity scaled to 10 percent a year volatility from the trailing 60 day volatility (cap 1.5x). No leverage ever: total gross is capped at 1.0 of equity.
  * tilts, each at the 50 percent haircut size (0.5 x 1/4 x the same vol scale): BTC trend (last complete close above the 100 day average), Monday QQQ (a Monday down more than 0.5 percent: held for the next session),
    IBS QQQ (RSI(2) below 10 and IBS below 0.25: held until RSI(2) is above 50), GLD Donchian 55 (the frozen B1 rule from algo/gld_donchian.py). No AI sleeve, no short side.
  * timing, one session slower than the desk's close fill on purpose: decide with data to the close of session t (BTC uses the bar of t minus 1, because its bar closes after the US close), fill at the OPEN of t+1.
  * costs: 1 bp a side on ETFs and 10 bp a side on BTC on the traded value; a trade is made only when a sleeve is off its target by 0.5 percent of equity or must go to zero.
  * the drawdown governor (sizing.governor on this portfolio's own equity) scales every target.
Forward honesty: the targets for session t+1 are appended to algo/data/portfolio2/targets.jsonl (hash chained, written_at must be at least 5 minutes before that open) and the session is later priced from them.
A session processed without a ledger line written before its open is marked "late" and is never forward. Replay and forward are never added together.
"""
from __future__ import annotations
import csv, hashlib, json, math, os, sys
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal, shadow_rules as R, sizing

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK, NY, UTC = ZoneInfo("Europe/London"), ZoneInfo("America/New_York"), timezone.utc
NAME = "AI_CORE_TILTS"
CORE = ["QQQ", "SPY", "GLD", "BTC-USD"]
TILTS = {"BTC_TREND": "BTC-USD", "MONDAY_QQQ": "QQQ", "IBS_QQQ": "QQQ", "GLD_DONCHIAN55": "GLD"}
SLEEVE_VOL, VOL_CAP, HAIRCUT, TILT_UNIT, GROSS_CAP, BAND, VOL_N = 0.10, 1.5, 0.5, 0.25, 1.0, 0.005, 60
COST_BP = {"BTC-USD": 10.0}; COST_DEFAULT_BP = 1.0
LEAD = timedelta(minutes=5)
COLS = ["date", "equity", "cash", "gross", "net", "pnl_day", "pnl_pct", "peak", "drawdown", "governor", "source", "traded"]


def pdir() -> str:
    d = os.path.join(journal.data_dir(), "portfolio2"); os.makedirs(d, exist_ok=True); return d


def report_path() -> str:
    return os.path.join(journal.data_dir(), "PORTFOLIO2.md") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "PORTFOLIO2.md")


def rule_version() -> str:
    return hashlib.sha256(json.dumps([CORE, TILTS, SLEEVE_VOL, VOL_CAP, HAIRCUT, TILT_UNIT, GROSS_CAP, BAND, VOL_N, COST_BP, COST_DEFAULT_BP], sort_keys=True).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ causal signals
def _vol(P: R.Panel, s: str, D) -> float:
    """Trailing 60 day annualised volatility known at the close of D (BTC: bars before D only). 0 when there is not enough history."""
    idx = P.f[s].index; D = pd.Timestamp(D).normalize()
    k = idx.searchsorted(D, side="left") - 1 if s == "BTC-USD" else idx.searchsorted(D, side="right") - 1
    if k < VOL_N: return 0.0
    c = P.f[s]["Close"].to_numpy(float)[k - VOL_N:k + 1]; r = np.diff(np.log(c)); v = float(np.std(r, ddof=1) * math.sqrt(365 if s == "BTC-USD" else 252))
    return v if v == v else 0.0


def _ibs_flags(P: R.Panel) -> np.ndarray:
    key = ("p2_ibs",)
    if key not in P._ind:
        r2, ibs = P.arr("QQQ", "rsi2g"), P.arr("QQQ", "ibs"); fl = np.zeros(len(r2), bool); pos = False
        for i in range(len(r2)):
            if pos:
                if r2[i] > 50: pos = False
            elif r2[i] < 10 and ibs[i] < 0.25: pos = True
            fl[i] = pos
        P._ind[key] = fl
    return P._ind[key]


def _gld_next(P: R.Panel, D) -> bool:
    """In GLD for the session after D (the frozen B1 engine: trades from the full arrays are causal, the last bar uses the engine's pending signal)."""
    from algo import gld_donchian as G
    if not P.has("GLD"): return False
    key = ("p2_gld",)
    if key not in P._ind:
        A = {"o": P.arr("GLD", "open"), "h": P.arr("GLD", "high"), "l": P.arr("GLD", "low"), "c": P.arr("GLD", "close"), "idx": P.f["GLD"].index}; P._ind[key] = (A, G.engine(A))
    A, E = P._ind[key]; n = len(A["c"]); i = P.pos("GLD", D)
    if i is None: return False
    if i + 1 <= n - 1: return any(e <= i + 1 and (x is None or i + 1 < x) for e, x in E["trades"])
    st = E["state"]; return bool((st["pos"] and not st["pending_exit"]) or (not st["pos"] and st["pending_entry"]))


def flags(P: R.Panel, D) -> dict:
    """The four tilt flags for the session after D, from data known at the close of D."""
    D = pd.Timestamp(D).normalize(); out = {k: False for k in TILTS}; iq = P.pos("QQQ", D)
    if P.has("BTC-USD"):
        idx = P.f["BTC-USD"].index; k = idx.searchsorted(D, side="left") - 1
        if k >= 100: out["BTC_TREND"] = bool(P.arr("BTC-USD", "close")[k] > P.arr("BTC-USD", "sma100")[k])
    if iq is not None:
        out["MONDAY_QQQ"] = bool(D.weekday() == 0 and P.arr("QQQ", "ret1")[iq] < -0.005); out["IBS_QQQ"] = bool(_ibs_flags(P)[iq])
    out["GLD_DONCHIAN55"] = bool(_gld_next(P, D)); return out


def targets(P: R.Panel, D) -> dict:
    """Target weights (fraction of equity, before the governor) for the session after D, the flags and the vols used."""
    D = pd.Timestamp(D).normalize(); fl = flags(P, D); w = {s: 0.0 for s in CORE}; vols = {}
    for s in CORE:
        if not P.has(s): continue
        vols[s] = _vol(P, s, D); sc = min(VOL_CAP, SLEEVE_VOL / vols[s]) if vols[s] > 0 else 0.0
        w[s] += sc / len(CORE)
        for t, sym in TILTS.items():
            if sym == s and fl[t]: w[s] += HAIRCUT * TILT_UNIT * sc
    g = sum(w.values())
    if g > GROSS_CAP: w = {k: v * GROSS_CAP / g for k, v in w.items()}
    return {"weights": {k: round(v, 6) for k, v in w.items()}, "flags": fl, "vols": {k: round(v, 4) for k, v in vols.items()}}


# ------------------------------------------------------------------ the ledger of targets (written before the open)
def ledger_path() -> str: return os.path.join(pdir(), "targets.jsonl")
def _sha(s: str) -> str: return hashlib.sha256(s.encode()).hexdigest()


def ledger() -> list:
    p = ledger_path(); out = []
    if os.path.exists(p):
        for line in open(p):
            line = line.rstrip("\n")
            if line.strip():
                try: out.append(json.loads(line))
                except ValueError: continue
    return out


def verify_chain() -> tuple:
    p = ledger_path()
    if not os.path.exists(p): return True, 0
    prev, n = "", 0
    for line in open(p):
        line = line.rstrip("\n")
        if not line.strip(): continue
        try: d = json.loads(line)
        except ValueError: return False, n
        if d.get("prev", "") != prev: return False, n
        prev = _sha(line); n += 1
    return True, n


def open_at(session) -> datetime:
    return datetime.combine(pd.Timestamp(session).date(), time(9, 30), NY)


def write_target(session, data_through, weights, fl, governor, now=None) -> dict:
    """Append the target for `session` once. Refused when its open is less than 5 minutes away or passed (a late write is never forward)."""
    now = (now or datetime.now(UTC)).astimezone(UTC); sid = str(pd.Timestamp(session).date())
    if any(r["for_session"] == sid for r in ledger()): return {"written": 0, "why": "already written"}
    if open_at(session).astimezone(UTC) - now < LEAD: return {"written": 0, "why": "the open is under 5 minutes away or passed"}
    ok, _ = verify_chain()
    if not ok: raise RuntimeError("portfolio2 target ledger chain is broken")
    prev = ""
    if os.path.exists(ledger_path()):
        ls = [l.rstrip("\n") for l in open(ledger_path()) if l.strip()]
        prev = _sha(ls[-1]) if ls else ""
    row = {"for_session": sid, "data_through": str(pd.Timestamp(data_through).date()), "written_at": now.isoformat(timespec="seconds"), "rule_version": rule_version(), "weights": weights, "flags": fl, "governor": round(governor, 4), "prev": prev}
    with open(ledger_path(), "a") as f: f.write(json.dumps(row, sort_keys=True) + "\n")
    return {"written": 1}


# ------------------------------------------------------------------ the portfolio
class Port:
    def __init__(self, equity0: float, persist: bool):
        self.persist = persist; self.s = {"start_equity": float(equity0), "start_date": None, "last_date": None, "cash": float(equity0), "peak": float(equity0), "qty": {}, "prev_equity": float(equity0)}
        self.rows: list = []; self.fills: list = []

    @classmethod
    def load(cls, equity0: float) -> "Port":
        b = cls(equity0, True); p = os.path.join(pdir(), "state.json"); b.is_new = not os.path.exists(p)
        if not b.is_new: b.s.update(json.load(open(p)))
        return b

    def save(self):
        if not self.persist: return
        for name, cols, rows in (("equity", COLS, self.rows), ("fills", ["date", "symbol", "side", "qty", "price", "notional", "cost", "source"], self.fills)):
            p = os.path.join(pdir(), name + ".csv"); fresh = not os.path.exists(p); have = set()
            if not fresh: have = {r["date"] + r.get("symbol", "") + r.get("side", "") for r in csv.DictReader(open(p))}
            with open(p, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
                if fresh: w.writeheader()
                for r in rows:
                    if r["date"] + r.get("symbol", "") + r.get("side", "") not in have: w.writerow(r)
        tmp = os.path.join(pdir(), "state.json.tmp"); json.dump(self.s, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(pdir(), "state.json"))

    def value(self, P, D, which):
        return self.s["cash"] + sum(q * P.price(sym, D, which) for sym, q in self.s["qty"].items())

    def governor(self) -> float:
        eq = self.s["prev_equity"]; dd = max(0.0, 1 - eq / self.s["peak"]) if self.s["peak"] else 0.0
        return float(sizing.governor(dd))

    def session(self, P, D, weights: dict, source: str):
        """Fill the targets at the open of D, mark at the close of D."""
        D = pd.Timestamp(D).normalize(); eq_open = self.value(P, D, "Open"); traded = 0
        for s in CORE:
            w = float(weights.get(s, 0.0)); px = P.price(s, D, "Open") if P.has(s) else float("nan")
            if not (px == px and px > 0): continue
            cur = self.s["qty"].get(s, 0.0); want = w * eq_open / px
            if abs(want - cur) * px / eq_open < BAND and not (w == 0 and cur > 0): continue
            dq = want - cur; notional = abs(dq) * px; cost = notional * COST_BP.get(s, COST_DEFAULT_BP) / 1e4
            self.s["cash"] -= dq * px + cost; self.s["qty"][s] = want if want > 1e-12 else 0.0; traded += 1
            self.fills.append({"date": str(D.date()), "symbol": s, "side": "buy" if dq > 0 else "sell", "qty": round(abs(dq), 6), "price": round(px, 4), "notional": round(notional, 2), "cost": round(cost, 4), "source": source})
        self.s["qty"] = {k: v for k, v in self.s["qty"].items() if v > 0}
        eq = self.value(P, D, "Close"); self.s["peak"] = max(self.s["peak"], eq); dd = max(0.0, 1 - eq / self.s["peak"]); pnl = eq - self.s["prev_equity"]
        gross = sum(abs(q) * P.price(sym, D, "Close") for sym, q in self.s["qty"].items()); net = gross
        self.rows.append({"date": str(D.date()), "equity": round(eq, 2), "cash": round(self.s["cash"], 2), "gross": round(gross, 2), "net": round(net, 2), "pnl_day": round(pnl, 2),
                          "pnl_pct": round(100 * pnl / self.s["prev_equity"], 4), "peak": round(self.s["peak"], 2), "drawdown": round(dd, 5), "governor": round(float(sizing.governor(dd)), 4), "source": source, "traded": traded})
        self.s["prev_equity"] = eq; self.s["last_date"] = str(D.date())
        if self.s["start_date"] is None: self.s["start_date"] = str(D.date())


def load_panel(feeds, log=print) -> R.Panel:
    fr = {}
    for s in CORE + ["SPY"]:
        if s in fr: continue
        try: fr[s] = feeds.daily(s)
        except Exception as e: log(f"  no daily data for {s}: {type(e).__name__}: {str(e)[:60]}")
    return R.Panel(fr)


def _cutoff(now: datetime):
    n = now.astimezone(NY)
    return n.date() if (n.weekday() >= 5 or n.hour * 60 + n.minute >= 16 * 60 + 20) else (n - timedelta(days=1)).date()


def run(now=None, feeds=None, log=print, start_equity=None) -> dict:
    """Process every new finished session, then write the next session's target. Nothing is sent anywhere."""
    from algo import shadow_book as SB
    now = (now or datetime.now(UTC)); now = now.astimezone(UTC) if now.tzinfo else now.replace(tzinfo=UK).astimezone(UTC)
    feeds = feeds or SB.Feeds(); b = Port.load(float(start_equity or os.environ.get("PORTFOLIO2_EQUITY", 100_000))); P = load_panel(feeds, log)
    if not P.has("SPY"): raise RuntimeError("no SPY data, so no session calendar")
    cut = _cutoff(now); done = [t for t in P.sessions("SPY") if t.date() <= cut]; notes = []
    if not done: raise RuntimeError("no finished session in the data")
    led = {r["for_session"]: r for r in ledger()}; chain_ok, _ = verify_chain(); processed = []
    if b.is_new:                                                       # start flat at the last finished close: nothing is bought retroactively
        b.s["last_date"] = str(done[-1].date()); b.s["start_date"] = b.s["last_date"]; todo = []; notes.append(f"started flat at the {b.s['last_date']} close with ${b.s['start_equity']:,.0f}")
    else:
        todo = [t for t in done if t > pd.Timestamp(b.s["last_date"])]
        if len(todo) > 60: notes.append(f"{len(todo) - 60} older sessions skipped"); todo = todo[-60:]
    sess = list(P.sessions("SPY"))
    for T in todo:
        i = sess.index(T); prevD = sess[i - 1]; r = led.get(str(T.date()))
        fwd = bool(r and chain_ok and datetime.fromisoformat(r["written_at"]) <= open_at(T).astimezone(UTC) - LEAD and r.get("rule_version") == rule_version())
        if fwd: w, src = r["weights"], "forward"
        else:
            tg = targets(P, prevD); w = {k: v * b.governor() for k, v in tg["weights"].items()}; src = "late"
            notes.append(f"{T.date()} had no target written before its open: priced as LATE, not forward")
        b.session(P, T, w, src); processed.append(str(T.date()))
    last = pd.Timestamp(b.s["last_date"]); nxt = R.next_session(last); wr = {"written": 0, "why": "no session"}
    if not any(r["for_session"] == str(pd.Timestamp(nxt).date()) for r in ledger()):
        tg = targets(P, last); gov = b.governor(); wr = write_target(nxt, last, {k: round(v * gov, 6) for k, v in tg["weights"].items()}, tg["flags"], gov, now)
        if not wr["written"]: notes.append(f"target for {pd.Timestamp(nxt).date()} not written: {wr['why']}")
    b.save(); rep = write_report(b, P, notes); ok, n = verify_chain()
    if not ok: raise RuntimeError("portfolio2 target ledger chain is broken")
    return {"date": b.s["last_date"], "processed": processed, "equity": b.rows[-1]["equity"] if b.rows else b.s["prev_equity"], "report": rep, "notes": notes, "target_written": wr.get("written", 0), "ledger": n}


# ------------------------------------------------------------------ replay (in memory, never forward)
def perf(ret: pd.Series, per_year: int = 252) -> dict:
    r = ret.dropna().astype(float)
    if len(r) < 30: return {"n": int(len(r))}
    eq = (1 + r).cumprod(); mid = len(r) // 2; sh = lambda x: float(x.mean() / x.std() * math.sqrt(per_year)) if x.std() > 0 else 0.0
    last2 = r[r.index >= r.index[-1] - pd.Timedelta(days=730)]
    return {"n": int(len(r)), "from": str(r.index[0].date()), "to": str(r.index[-1].date()), "cagr": float(eq.iloc[-1] ** (per_year / len(r)) - 1), "vol": float(r.std() * math.sqrt(per_year)), "sharpe": sh(r),
            "max_drawdown": float((1 - eq / eq.cummax()).max()), "worst_day": float(r.min()), "sharpe_h1": sh(r.iloc[:mid]), "sharpe_h2": sh(r.iloc[mid:]), "sharpe_last2y": sh(last2) if len(last2) > 60 else None}


def replay(P: R.Panel, sessions: int = 1500, start_equity: float = 100_000.0) -> pd.Series:
    """Daily returns of the portfolio run over the last `sessions` sessions with the same code. REPLAY: hindsight universe, one bull run."""
    b = Port(start_equity, False); cut = _cutoff(datetime.now(UTC)); sess = [t for t in P.sessions("SPY") if t.date() <= cut]      # finished sessions only
    first = max(VOL_N + 105, len(sess) - sessions); out = {}
    for i in range(first, len(sess)):
        tg = targets(P, sess[i - 1]); prev = b.s["prev_equity"]; b.session(P, sess[i], {k: v * b.governor() for k, v in tg["weights"].items()}, "replay"); out[sess[i]] = b.s["prev_equity"] / prev - 1
    return pd.Series(out)


def replay_summary(feeds=None, log=print, sessions: int = 1500) -> dict:
    from algo import shadow_book as SB
    P = load_panel(feeds or SB.Feeds(), log); r = replay(P, sessions); s = perf(r)
    s.update(label="REPLAY of the same code, in sample, hindsight universe and a bull run: never forward evidence", rule_version=rule_version())
    with open(os.path.join(pdir(), "replay_summary.json"), "w") as f: json.dump(s, f, indent=1)
    r.rename("ret").rename_axis("date").to_csv(os.path.join(pdir(), "replay_daily.csv"))
    return s


# ------------------------------------------------------------------ report
def stats_forward() -> dict:
    p = os.path.join(pdir(), "equity.csv")
    if not os.path.exists(p): return {"days": 0}
    rows = list(csv.DictReader(open(p))); fw = [r for r in rows if r["source"] == "forward"]
    return {"days": len(rows), "forward_days": len(fw), "late_days": len(rows) - len(fw), "last": rows[-1] if rows else None}


def write_report(b: Port, P: R.Panel, notes: list | None = None) -> str:
    from algo import shadow_book as SB
    st = stats_forward(); L = [f"# Second shadow portfolio, {NAME}", "", "SHADOW ONLY. A model of what a core plus tilts mix would have done, one session slower than the desk's close fill, 1 bp ETFs and 10 bp BTC. Nothing is sent to any broker.", ""]
    eq = b.s["prev_equity"]; since = 100 * (eq / b.s["start_equity"] - 1); dd = 100 * (1 - eq / b.s["peak"]) if b.s["peak"] else 0.0
    L += [f"* Started {b.s['start_date']} with ${b.s['start_equity']:,.0f}, last session {b.s['last_date']}: equity ${eq:,.0f}, since start {since:+.2f}%, drawdown {dd:.2f}%, governor x{b.governor():.2f}.",
          f"* Sessions processed {st.get('days', 0)}: forward {st.get('forward_days', 0)} (target written before the open), late {st.get('late_days', 0)} (never counted as forward)."]
    if b.s["qty"]: L.append("* Holds: " + ", ".join(f"{s} {q:.4g} (${q * P.price(s, b.s['last_date'], 'Close'):,.0f})" for s, q in b.s["qty"].items()))
    else: L.append("* Flat.")
    nxt = ledger()[-1] if ledger() else None
    if nxt: L.append(f"* Next target (session {nxt['for_session']}, written {nxt['written_at'][:16]} UTC, before its open): " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in nxt["weights"].items()) + "; tilts on: " + (", ".join(k for k, v in nxt["flags"].items() if v) or "none"))
    sh = SB.Book.load(SB.sdir(), 100_000.0)
    if not sh.is_new:
        e = sh.s["prev_equity"] if "prev_equity" in sh.s else 0; L.append(f"* Next to the current shadow book: it is at ${e:,.0f} since ${sh.s['start_equity']:,.0f} (last session {sh.s['last_date']}). Both started within days of each other, so neither number says anything about skill yet.")
    rs = os.path.join(pdir(), "replay_summary.json")
    if os.path.exists(rs):
        r = json.load(open(rs))
        if r.get("n", 0) >= 30: L += ["", "## Replay (not forward)", f"* {r['from']} to {r['to']}: growth {100 * r['cagr']:.1f}% a year, Sharpe {r['sharpe']:.2f}, max drawdown {100 * r['max_drawdown']:.1f}%, worst day {100 * r['worst_day']:.1f}%, halves {r['sharpe_h1']:.2f} and {r['sharpe_h2']:.2f}.",
                                         "* This is the same code on history: hindsight universe (QQQ, GLD and BTC were the winners), one bull run, Yahoo data. Do not read it as a forecast."]
    for n in notes or []: L.append(f"* {n}")
    L += ["", "Paper and shadow only. Nothing here sends an order."]
    p = report_path(); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write("\n".join(L) + "\n")
    return p


def summary_line() -> str:
    st = stats_forward(); p = os.path.join(pdir(), "state.json")
    if not os.path.exists(p): return "second portfolio not started yet"
    s = json.load(open(p)); eq = s["prev_equity"]; dd = 100 * (1 - eq / s["peak"]) if s["peak"] else 0.0
    return f"{NAME}: equity ${eq:,.0f} ({100 * (eq / s['start_equity'] - 1):+.2f}% since {s['start_date']}), drawdown {dd:.2f}%, {st.get('forward_days', 0)} forward sessions, {st.get('late_days', 0)} late"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv; cmd = argv[0] if argv else "run"
    if cmd == "run": r = run(); print(f"{r['date']} equity ${r['equity']:,.0f}, processed {r['processed'] or 'none'}, target written {r['target_written']}, report {r['report']}"); [print(" ", n) for n in r["notes"]]; return 0
    if cmd == "replay": print(json.dumps(replay_summary(), indent=1)); return 0
    if cmd == "show": print(summary_line()); return 0
    raise SystemExit("usage: python3 -m algo.portfolio2 run | replay | show")


if __name__ == "__main__":
    sys.exit(main())
