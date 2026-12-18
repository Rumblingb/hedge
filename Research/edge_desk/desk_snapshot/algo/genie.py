"""Genie: a regime aware conductor. PAPER plan and SHADOW orders only. It never places an order.

Reads the market state, evaluates every edge in algo/genie_edges.py, applies the 85% confidence gate to
anything that would add risk, sizes with capped half Kelly and the drawdown governor, and writes
<data dir>/genie_plan_YYYYMMDD.json and genie_jev_shadow.json. Every edge that fires is also journalled as a would trade
(algo/journal.py); the ladder (algo/ladder.py) decides from those journals whether an edge is PAPER or only WATCH.
It does not import the broker, guard or Jev modules. Paper orders reach Alpaca only through
algo/run_daily.py plus algo/guard.py. Jev stays shadow until Rajiv arms it himself.

Run: python3 -m algo.genie [--fresh-state]
  --fresh-state  rebuild the state with algo.state.build() (this writes algo/data/state_YYYYMMDD.json, as the desk does)
Env: GENIE_EQUITY (paper equity in $, default 100000; also switches on the drawdown governor against peak_equity.json)
"""
from __future__ import annotations
import glob, json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo.log import step
from algo import confidence, sizing, journal, ladder, dial, intents, book_true, genie_edges as E

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")           # inputs (state, kelly weights, test series)
UK = ZoneInfo("Europe/London")
HALF_KELLY = 0.5
TAKES_RISK = ("long", "short", "strangle", "book")
PAPER_OK = ("PAPER", "CANDIDATE")           # statuses that may become a paper order (WATCH and OFF never do)
NOT_JOURNALLED = ("NOISE_NQ", "ODTE_QQQ", "SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP", "BTC_SUNDAY_REOPEN")   # handled by their own journals, read by journal.import_external


def load_state(fresh: bool):
    if fresh:
        from algo import state
        return state.build(), "rebuilt now"
    files = sorted(glob.glob(os.path.join(DATA, "state_*.json")))
    if not files: raise SystemExit("no saved state; run python3 -m algo.genie --fresh-state")
    return json.load(open(files[-1])), os.path.basename(files[-1])


def regime(st):
    b, v, t, r = st["buckets"], st["vol"], st["trend"], st["rates"]
    scale = {"calm": 1.0, "normal": 1.0, "high": 0.7, "panic": 0.5}[b["vol_regime"]]
    txt = (f"{b['vol_regime']} vol (VIX {v['vix']}, term {v['vix_term_ratio']} {'backwardation' if b['vix_backwardation'] else 'contango'}), "
           f"{b['trend_regime']} trend (NDX {100 * t['ndx_vs_200d']:+.1f}% vs 200d, {100 * t['ndx_off_high']:+.1f}% off high), "
           f"rates shock {'YES' if b['rates_shock'] else 'no'} (30y {r['us30y']}%, {r['us30y_20d_change_bp']:+.0f}bp in 20d), "
           f"oil shock {'YES' if b['oil_shock'] else 'no'}")
    return {"text": txt, "vol_scale": scale, "trend": b["trend_regime"], "buckets": b}


def governor(equity: float):
    """Research drawdown sizing; invalid observed equity or peak blocks new risk."""
    if isinstance(equity, bool) or not isinstance(equity, (int, float)) or not np.isfinite(equity) or equity <= 0:
        return 0.0, None, "invalid research equity; risk blocked"
    if "GENIE_EQUITY" not in os.environ:
        return 1.0, 0.0, "no observed equity given; assumed research capital only"
    p = os.path.join(DATA, "peak_equity.json")
    try:
        with open(p) as f: control = json.load(f)
        peak = control["peak"]
        if isinstance(peak, bool) or not isinstance(peak, (int, float)) or not np.isfinite(peak) or peak <= 0:
            raise ValueError("invalid peak equity")
    except (OSError, ValueError, TypeError, KeyError):
        return 0.0, None, "observed equity lacks a valid peak; risk blocked"
    peak = max(equity, peak); dd = 1 - equity / peak
    return sizing.governor(dd), dd, f"desk {100 * dd:.1f}% below peak"


def effective_stage(name, spec):
    """Ladder decides risk eligibility. An absent or unavailable entry grants no risk."""
    try: st = ladder.stage_of(name)
    except Exception: return "OFF"
    if st is None: return "OFF" if spec["status"] == "OFF" else "WATCH"
    return "PAPER" if st in ("PAPER", "SMALL_LIVE", "FULL") else "OFF" if st == "OFF" else "WATCH"


def kelly_notional(name: str):
    """Half Kelly notional per unit of equity from the desk's kelly_weights.json (50% haircut means, stress cap in sleeves)."""
    w = json.load(open(os.path.join(DATA, "kelly_weights.json"))); full, cap = w["50% haircut"], w["50% haircut cap"]
    if name not in full: return None
    raw = pd.read_parquet(os.path.join(DATA, "edges_raw.parquet"), columns=[name])[name]
    return min(HALF_KELLY * full[name], cap[name]) * 0.10 / (raw.std() * np.sqrt(252))


def _ev(name) -> str:
    """Evidence status of an edge from the latest evidence receipt (algo/evidence.py), NO_RECEIPT when none exists."""
    try:
        from algo import evidence
        return evidence.status_label(name)
    except Exception: return "NO_RECEIPT"


def gate_check(name, stage, table):
    """Why an edge may not add risk. Empty list means it may."""
    why = []
    if stage not in PAPER_OK: why.append(f"ladder stage {stage} is report only")
    if name not in table.index: why.append("no test series in edges_raw.parquet, so no tested confidence (gate fails closed)")
    else:
        p = table.loc[name, "P(edge > 0)"]
        if not confidence.allowed(name):
            why.append(f"haircut score {p} below {confidence.GATE}" if p < confidence.GATE else f"BOOK status {confidence.STATUS.get(name, '?')} not allowed in confidence.py")
    return why


def build_orders(name, spec, side, x, w, equity):
    """Paper order dicts for run_daily style execution, notional in $."""
    if name == "EARNINGS_GAP_CONT":
        n = max(len(x["entries"]), 1); per = min(0.005, w / n) if w else 0
        return [{"edge": name, "symbol": e["symbol"], "side": "buy" if e["side"] == "long" else "sell_short", "notional": round(per * equity), "tif": "day"} for e in x["entries"]]
    if side == "exit":
        return [{"edge": name, "symbol": x["symbol"], "side": "sell", "qty": x["held"], "tif": "cls" if x["symbol"] == "QQQ" else "gtc"}] if x["held"] else []
    n = w * equity
    if name == "FUT_TREND":      # vol targeted legs, w is the sleeve scale (max_w x regime x governor)
        return [{"edge": name, "symbol": l["symbol"], "side": "buy" if l["weight"] > 0 else "sell_short", "notional": round(abs(l["weight"]) * n), "tif": "day"} for l in x["legs"]]
    if name == "BTC_TREND":
        diff = n - x["held"]
        return [{"edge": name, "symbol": "BTC/USD", "side": "buy" if diff > 0 else "sell", "notional": round(abs(diff)), "tif": "gtc"}] if abs(diff) > 0.02 * equity else []
    return [{"edge": name, "symbol": x["symbol"], "side": "buy", "qty": int(n // x["price"]), "notional": round(n), "tif": "cls"}]


def _would_trades(r, cx):
    """(symbol, side, entry price, price date) for each leg of a fired edge, entry at the latest completed close."""
    x = r["extra"]
    if "legs" in x: return [(l["symbol"], l["side"], l["price"], l["data_date"]) for l in x["legs"]]
    if "entries" in x: return [(e["symbol"], e["side"], e["price"], e["data_date"]) for e in x["entries"]]
    if "top12" in x: return [(s, "long", p, x["data_date"]) for s, p in x["prices"].items()]
    sym = x["symbol"]
    if "price" in x: return [(sym, r["side"], x["price"], x["data_date"])]
    kind = "utc" if journal.is_crypto(sym) else "ny"
    c = cx.done(cx.px(journal.yahoo(sym), "1mo"), kind).Close
    return [(sym, r["side"], float(c.iloc[-1]), str(c.index[-1].date()))]


def record_would_trades(results, cx, st):
    """Journal every fired edge (WATCH or PAPER) as a would trade. Edges with their own journal are skipped, journal.import_external reads them."""
    tags, n = journal.regime_tags(st), 0
    for r in results:
        spec = E.REGISTRY[r["name"]]; bt = spec.get("bt")
        if effective_stage(r["name"], spec) == "OFF": continue
        if r["name"] in NOT_JOURNALLED or not r["fire"] or r["side"] not in ("long", "short", "book") or not bt or r["extra"].get("record") is False: continue
        try:
            for sym, side, px, d in _would_trades(r, cx):
                n += journal.record(r["name"], d, sym, side, px, bt["h"], bt["cost_bp"], tags)
        except Exception as e:
            cx.quality.append(f"journal skipped for {r['name']}: {type(e).__name__}: {str(e)[:60]}")
    return n


def record_intents(results, cx, st, now) -> dict:
    """Write an INTENT for every fired journalled edge BEFORE its entry (algo/intents.py): the next tradable open, with the rule, the reference price, no stop (time exit) and the planned exit.
    The journal prices intents only after their entry and exit sessions finish; that is the only forward evidence. The same fired edges are also journalled as reconstructed would trades."""
    tags, rows = journal.with_gamma(journal.regime_tags(st), str(cx.trade_day)), []
    for r in results:
        spec = E.REGISTRY[r["name"]]; bt = spec.get("bt")
        if effective_stage(r["name"], spec) == "OFF": continue
        if r["name"] in NOT_JOURNALLED or not r["fire"] or r["side"] not in ("long", "short", "book") or not bt or r["extra"].get("record") is False: continue
        try:
            for sym, side, px, d in _would_trades(r, cx):
                rows.append(intents.make(r["name"], sym, side, px, d, bt["h"], bt["cost_bp"], now, tags, r["stage"], r["decision"], r.get("weight"), st["as_of"]))
        except Exception as e:
            cx.quality.append(f"intent skipped for {r['name']}: {type(e).__name__}: {str(e)[:60]}")
    try: return intents.write(rows, now)
    except Exception as e:
        cx.quality.append(f"intents not written: {type(e).__name__}: {str(e)[:60]}"); return {"written": 0, "duplicate": 0, "refused": [str(e)[:80]], "file": None}


def apply_book_cap(orders: list, equity: float) -> dict:
    """Gross limit on the risk adding orders of one plan (1.5x equity, the shadow book's limit; guard.py still allows 2x). Scales their notional and quantity down together. Exits are never scaled."""
    adds = [o for o in orders if o.get("side") in ("buy", "sell_short") and o.get("notional")]; tot = sum(abs(o["notional"]) for o in adds); lim = book_true.MAX_GROSS * equity
    if tot <= lim or tot <= 0: return {"gross_planned": round(tot), "gross_limit": round(lim), "scaled_by": 1.0}
    f = lim / tot
    for o in adds:
        o["notional"] = round(o["notional"] * f)
        if "qty" in o: o["qty"] = int(o["qty"] * f)
    return {"gross_planned": round(tot), "gross_limit": round(lim), "scaled_by": round(f, 4)}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    now = datetime.now(UK); equity = float(os.environ.get("GENIE_EQUITY", 100_000)); out = journal.data_dir(); os.makedirs(out, exist_ok=True)
    with step("genie.state") as S:
        st, src = load_state("--fresh-state" in argv); rg = regime(st)
        S.update(source=src, as_of=st["as_of"])
    cx = E.Ctx()
    if (cx.now_ny.date() - datetime.fromisoformat(st["as_of"]).date()).days > 4:
        cx.quality.append(f"state is old (as of {st['as_of']}); run with --fresh-state")
    gov, dd, gnote = governor(equity); cap = book_true.cap_status()
    results = []
    for name, spec in E.REGISTRY.items():
        with step(f"genie.edge.{name}") as S:
            try:
                r = spec["cond"](st, cx); fire, side, reason = r[:3]; x = r[3] if len(r) > 3 else {}
            except Exception as e:
                fire, side, reason, x = False, None, f"ERROR {type(e).__name__}: {str(e)[:120]}", {}
                cx.quality.append(f"{name} failed: {reason}")
            S.update(fire=bool(fire), side=side)
        results.append(dict(name=name, status=spec["status"], stage=effective_stage(name, spec), instrument=spec["instrument"], horizon=spec["horizon"],
                            conf=spec["conf"], fire=bool(fire), side=side, reason=reason, extra=x, decision="NO_SIGNAL", evidence=_ev(name)))
    with step("genie.gate_and_size") as S:
        table = confidence.table(); orders, blocked = [], []
        for r in results:
            spec = E.REGISTRY[r["name"]]
            if r["name"] in table.index: r["conf_now"] = float(table.loc[r["name"], "P(edge > 0)"])
            if r["reason"].startswith("ERROR"): r["decision"] = "ERROR"; continue
            if not r["fire"]: r["decision"] = "REPORT" if spec["report_only"] and r["stage"] == "PAPER" else "NO_SIGNAL"; continue
            if spec["report_only"]: r["decision"] = "REPORT"; continue
            if r["side"] not in TAKES_RISK:                       # exits reduce risk, no gate, as in run_daily
                r["orders"] = build_orders(r["name"], spec, r["side"], r["extra"], 0, equity)
                r["decision"] = "PAPER_ORDER" if r["orders"] else "NO_SIGNAL"; orders += r["orders"]; continue
            why = gate_check(r["name"], r["stage"], table)
            if why:
                r["decision"] = "WOULD_TRADE" if r["stage"] not in PAPER_OK else "BLOCKED"; r["blocked_why"] = why
                if r["decision"] == "BLOCKED": blocked.append(r)
                continue
            base = kelly_notional(r["name"]); w = min(base, spec["max_w"]) if base is not None else spec["max_w"]
            scale = rg["vol_scale"] * (spec["bull_only_scale"] if rg["trend"] == "bear" else 1.0) * gov
            scale *= sizing.BOOK_SCALE_OF_HALF_KELLY * cap["mult"]          # the corrected book scale (algo/book_true.py) can only lower the 0.29 ceiling
            w_final = w * scale
            try:        # aggression dial (algo/dial.py): shown always, applied only when dial_status.json says it beat fixed sizing out of sample; capped at 6% worst day and the guard limit
                dl = dial.apply(r["name"], w * scale, journal.regime_tags(st)); r["dial"] = {k: dl[k] for k in ("mult", "evidence", "regime", "weight_with_dial", "applied", "notes")}; w_final = dl["weight"]
            except Exception as ex:
                cx.quality.append(f"dial skipped for {r['name']}: {type(ex).__name__}: {str(ex)[:60]}")
            ec = book_true.edge_cap(r["name"])                                  # this edge's own worst marked day costs at most 6 percent of equity
            if ec is not None and w_final > ec: w_final, r["edge_cap_applied"] = ec, round(ec, 4)
            r["weight"] = round(w_final, 3); r["scales"] = {"regime_vol": rg["vol_scale"], "bear_trend": rg["trend"] == "bear", "governor": gov, "book_cap_mult": round(cap["mult"], 4)}
            r["orders"] = build_orders(r["name"], spec, r["side"], r["extra"], r["weight"], equity)
            r["decision"] = "PAPER_ORDER" if r["orders"] else "NO_SIGNAL"; orders += r["orders"]
        gross = apply_book_cap(orders, equity); S.update(paper_orders=len(orders), blocked=len(blocked), gross_scaled_by=gross["scaled_by"])
    with step("genie.journal") as S:
        recorded = record_would_trades(results, cx, st); S["recorded"] = recorded
        ires = record_intents(results, cx, st, now); S["intents"] = ires["written"]
    jev = [dict(o, mode="SHADOW", sent=False, note="intended Jev order, nothing sent, algo.exec_jev not imported") for o in orders]
    plan = {"generated_uk": now.strftime("%Y-%m-%d %H:%M:%S"), "trade_day": str(cx.trade_day), "mode": "PAPER_PLAN_AND_SHADOW_ONLY",
            "live_orders_placed": 0, "state_source": src, "state_as_of": st["as_of"], "regime": rg, "equity_assumed": equity,
            "governor": {"mult": gov, "drawdown": dd, "note": gnote}, "dial": {"enabled": dial.enabled(), "why": dial.status().get("why", "")}, "edges": results, "paper_orders": orders, "journal_rows_recorded": recorded, "intents": {k: ires[k] for k in ("written", "duplicate", "refused")}, "book_cap": {**cap, **gross},
            "jev_shadow_orders": jev, "data_quality": cx.quality,
            "path_to_alpaca": "algo/run_daily.py plus algo/guard.py only; genie never sends"}
    with step("genie.write") as S:
        p = os.path.join(out, f"genie_plan_{now:%Y%m%d}.json"); json.dump(plan, open(p, "w"), indent=1, default=str)
        json.dump({"as_of": plan["generated_uk"], "mode": "SHADOW", "sent": False, "orders": jev}, open(os.path.join(out, "genie_jev_shadow.json"), "w"), indent=1, default=str)
        S["plan"] = p
    report(plan, results, orders, jev, blocked)
    return plan


def report(plan, results, orders, jev, blocked):
    print(f"GENIE {plan['generated_uk']} UK, for trade day {plan['trade_day']}. PAPER PLAN AND SHADOW ONLY, no live orders.")
    print(f"State as of {plan['state_as_of']} ({plan['state_source']}).")
    print(f"Regime: {plan['regime']['text']}.")
    print(f"Sizing: equity ${plan['equity_assumed']:,.0f} assumed, half Kelly capped, regime scale {plan['regime']['vol_scale']}, governor {plan['governor']['mult']:.2f} ({plan['governor']['note']}).\n")
    d = plan.get("dial", {}); print(f"Aggression dial: {'ON' if d.get('enabled') else 'OFF (shadow only, shown per edge when one sizes)'} ({d.get('why', '')}).\n")
    print("EDGES (stage is the ladder stage, not the registry status; haircut is the haircut score, a heuristic from the t statistic and not a probability; the evidence column is read from the latest evidence receipt)")
    for r in results:
        conf = f"haircut {r['conf_now']:.3f}" if "conf_now" in r else f"haircut {r['conf']} (reg)" if r["conf"] else "untested"
        print(f"  {r['decision']:11s} {r['name']:18s} {r['stage']:9s} {conf:17s} {r.get('evidence', 'NO_RECEIPT'):18s} {r['reason']}")
        for why in (r.get("blocked_why", []) if r["decision"] == "BLOCKED" else []): print(f"  {'':11s} {'':18s} blocked: {why}")
        if r["decision"] in ("WOULD_TRADE", "BLOCKED"):
            print(f"  {'':11s} {'':18s} would trade: {r['side']} {r['instrument']} (no order planned)")
    print("\nFIRES:", ", ".join(r["name"] for r in results if r["fire"]) or "none")
    print("BLOCKED:", "; ".join(f"{r['name']} ({r['blocked_why'][0]})" for r in blocked) or "none")
    print(f"JOURNAL: {plan['journal_rows_recorded']} new would trade rows recorded (source reconstructed, never forward evidence)")
    it = plan.get("intents", {}); print(f"INTENTS: {it.get('written', 0)} written before entry, {it.get('duplicate', 0)} already on file" + (f", refused: {it['refused']}" if it.get("refused") else "") + " (forward evidence once priced, algo/intents.py)")
    bc = plan.get("book_cap", {}); print(f"BOOK CAP: {bc.get('note', '')}; gross planned ${bc.get('gross_planned', 0):,} against limit ${bc.get('gross_limit', 0):,} (scaled by {bc.get('scaled_by', 1.0)})")
    print("\nPLANNED PAPER ORDERS (plan only, run_daily.py plus guard.py are the only path to Alpaca paper)")
    for o in orders: print("  ", {k: v for k, v in o.items() if k != "edge"}, "from", o["edge"])
    if not orders: print("   none")
    print("\nJEV SHADOW ORDERS (written to genie_jev_shadow.json, nothing sent)")
    for o in jev: print("  ", o["side"], o["symbol"], o.get("qty", ""), f"${o.get('notional', 0):,}", "SHADOW")
    if not jev: print("   none")
    if plan["data_quality"]: print("\nDATA QUALITY:", *plan["data_quality"], sep="\n  ")


if __name__ == "__main__":
    main()
