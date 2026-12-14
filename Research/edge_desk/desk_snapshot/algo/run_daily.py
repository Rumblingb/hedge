"""Daily orchestrator for the Alpaca paper sleeve of the book.

Legs (UK times; US market 14:30 to 21:00 UK):
  open   about 14:00 UK (09:00 ET): sell overnight GLD and SLV at the open (OPG), rebalance BTC trend.
  close  about 20:40 UK (15:40 ET): IBS and RSI(2) on QQQ (buy or exit at the close, CLS),
         buy GLD and SLV at the close (CLS) for the overnight hold.

Default is a PLAN (dry run). Orders are sent only with --send AND the file algo/ARMED present AND
no algo/KILL file AND every guard check passing. Only the desk's own positions are managed: the
ledger algo/data/ledger.json records what the desk bought, so other systems sharing the paper
account are never touched.

Sizing: 50% haircut means, provisional ceiling 0.29 of half Kelly, in notional per equity.
Phase 1: --send is refused before any broker read or transport.

Usage: python3 -m algo.run_daily open|close [--send]
"""
from __future__ import annotations
import json, os, sys
from datetime import date, datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo.log import step, write
from algo import guard, sizing

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
LEDGER = os.path.join(DATA, "ledger.json")
UK = ZoneInfo("Europe/London")
KELLY_FRACTION = 0.25
# GLD and SLV overnight are OFF after the 27 Sep audit (metal beta, not an edge). IBS live haircut: decide at 15:40.
ENABLED = {"IBS_QQQ": True, "ON_GLD": False, "ON_SLV": False, "BTC_TREND": True}


def size_multiplier(equity: float) -> float:
    """Research multiplier on half Kelly, capped at 0.29; reserve leverage is disabled."""
    # Reserve based leverage cannot raise the authorised research ceiling.
    return min(KELLY_FRACTION / 0.5, sizing.BOOK_SCALE_OF_HALF_KELLY)



def weights(mult: float = sizing.BOOK_SCALE_OF_HALF_KELLY):
    if not np.isfinite(mult) or mult < 0: raise ValueError("invalid book scale")
    mult = min(mult, sizing.BOOK_SCALE_OF_HALF_KELLY)
    w = json.load(open(os.path.join(DATA, "kelly_weights.json")))
    full, cap = w["50% haircut"], w["50% haircut cap"]
    raw = pd.read_parquet(os.path.join(DATA, "edges_raw.parquet"))
    out = {}
    for k, on in ENABLED.items():
        if not on or k not in full:
            out[k] = 0.0; continue
        sleeves = min(0.5 * full[k], 2 * cap[k]) * mult     # mult 0.5 == min(quarter Kelly, cap)
        per_sleeve = 0.10 / (raw[k].std() * np.sqrt(252))      # notional per unit equity per sleeve
        out[k] = round(float(sleeves * per_sleeve), 3)          # notional as a share of equity
    return out


def _yf(sym, period="1y"):
    import yfinance as yf
    d = yf.download(sym, period=period, auto_adjust=True, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d.dropna()


def _rsi(x, n):
    d = x.diff(); up = d.clip(lower=0).ewm(alpha=1 / n).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


def ledger():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}


def save_ledger(L):
    json.dump(L, open(LEDGER, "w"), indent=1)


def reconcile(broker):
    """Rebuild the desk's holdings from its own FILLED orders (client_order_id starts with ED-)."""
    L = {}
    for o in broker.orders(status="all"):
        if not str(o.get("client_order_id", "")).startswith("ED-"): continue
        q = float(o.get("filled_qty") or 0)
        if q == 0: continue
        sgn = 1 if o["side"] == "buy" else -1
        sym = o["symbol"]
        if sym in ("BTC/USD", "BTCUSD"):
            L["BTC/USD_notional"] = L.get("BTC/USD_notional", 0.0) + sgn * q * float(o.get("filled_avg_price") or 0)
        else:
            L[sym] = L.get(sym, 0) + sgn * int(q)
    return L


def plan(leg: str, equity: float, L: dict):
    """Returns (orders, data_date, notes). Orders are dicts with symbol, side, notional or qty, tif, edge."""
    W = weights(size_multiplier(equity)); orders, notes = [], []
    if leg == "close":
        q = _yf("QQQ"); c = q.Close; ibs = (c - q.Low) / (q.High - q.Low); r2 = _rsi(c, 2)
        dd = q.index[-1].date(); held = L.get("QQQ", 0.0)
        notes.append(f"QQQ {dd}: close {c.iloc[-1]:.2f}, IBS {ibs.iloc[-1]:.2f}, RSI2 {r2.iloc[-1]:.1f}, desk holds {held} sh")
        if held > 0 and r2.iloc[-1] > 50:
            orders.append({"symbol": "QQQ", "side": "sell", "qty": held, "price_bound": float(c.iloc[-1]), "notional": held * float(c.iloc[-1]), "tif": "cls", "edge": "IBS_QQQ", "adds_risk": False})
        elif held == 0 and r2.iloc[-1] < 10 and ibs.iloc[-1] < 0.25:
            # capped just under the guard's per order limit (guard unchanged): 0.947x wanted, 0.588x traded
            n = min(W["IBS_QQQ"], 0.98 * guard.MAX_ORDER_PCT) * equity
            orders.append({"symbol": "QQQ", "side": "buy", "qty": int(n // c.iloc[-1]), "price_bound": float(c.iloc[-1]), "notional": int(n // c.iloc[-1]) * float(c.iloc[-1]), "tif": "cls", "edge": "IBS_QQQ"})
        for sym, k in (("GLD", "ON_GLD"), ("SLV", "ON_SLV")):
            if W[k] <= 0: continue
            px = _yf(sym, "1mo").Close
            n = W[k] * equity
            orders.append({"symbol": sym, "side": "buy", "qty": int(n // px.iloc[-1]), "price_bound": float(px.iloc[-1]), "notional": int(n // px.iloc[-1]) * float(px.iloc[-1]), "tif": "cls", "edge": k})
        return orders, dd, notes
    if leg == "open":
        for sym, k in (("GLD", "ON_GLD"), ("SLV", "ON_SLV")):
            if L.get(sym, 0) > 0:
                px = float(_yf(sym, "5d").Close.iloc[-1])
                orders.append({"symbol": sym, "side": "sell", "price_bound": px, "notional": L[sym] * px, "qty": L[sym], "tif": "opg", "edge": k, "adds_risk": False})
        b = _yf("BTC-USD", "1y"); c = b.Close; sma = c.rolling(100).mean()
        dd = b.index[-2].date()                                   # last complete UTC day
        on = bool(c.iloc[-2] > sma.iloc[-2])
        target = W["BTC_TREND"] * equity if on else 0.0
        cur = L.get("BTC/USD_notional", 0.0)
        notes.append(f"BTC {dd}: close {c.iloc[-2]:.0f} vs SMA100 {sma.iloc[-2]:.0f} -> {'LONG' if on else 'FLAT'}, target ${target:,.0f}, desk holds ${cur:,.0f}")
        diff = target - cur
        if abs(diff) > 0.02 * equity:
            orders.append({"symbol": "BTC/USD", "side": "buy" if diff > 0 else "sell", "notional": abs(diff), "tif": "gtc",
                           "edge": "BTC_TREND", "adds_risk": diff > 0})
        return orders, dd, notes
    raise SystemExit("leg must be open or close")


PEAK = os.path.join(DATA, "peak_equity.json")


def drawdown_multiplier(equity: float, update: bool) -> tuple[float, float]:
    """Drawdown governor (sizing.governor) on the desk's peak equity. Only a live broker equity updates the peak."""
    from algo import sizing
    peak = equity
    if os.path.exists(PEAK):
        peak = max(peak, json.load(open(PEAK)).get("peak", equity))
    if update: json.dump({"peak": peak, "uk": datetime.now(UK).isoformat()}, open(PEAK, "w"))
    dd = 1 - equity / peak if peak > 0 else 0.0
    return sizing.governor(dd), dd


def runtime_controls(leg: str, o: dict, data_date, open_symbols: set) -> list[str]:
    """Controls the audit found written but not enforced (27 Sep). Apply to orders that add risk.
       1 freshness per leg: the close leg needs today's New York bar; the open leg needs the last complete UTC day.
       2 the 85% edge confidence gate (algo/confidence.py) with the BOOK status allow list.
       3 no second order while the desk already has an open order in that symbol."""
    why = []
    if o["symbol"] in open_symbols: why.append("desk already has an open order in this symbol")
    if not o.get("adds_risk", True): return why
    from algo import ladder
    try:
        if ladder.stage_of(o["edge"]) not in ("PAPER", "SMALL_LIVE", "FULL"):
            why.append("ladder does not permit new risk")
    except Exception:
        why.append("ladder unavailable, new risk blocked")
    ny_today = datetime.now(ZoneInfo("America/New_York")).date()
    if leg == "close" and data_date != ny_today: why.append(f"close leg needs today's bar, have {data_date}")
    if data_date > datetime.now(ZoneInfo("UTC")).date(): why.append("signal date is in the future")
    if leg == "open" and (datetime.now(ZoneInfo("UTC")).date() - data_date).days != 1: why.append(f"open leg data stale ({data_date})")
    try:
        from algo import confidence
        if not confidence.allowed(o["edge"]): why.append("below the 85% edge confidence gate or not allowed by BOOK status")
    except Exception as e:
        why.append(f"confidence gate unavailable: {e}")
    return why


def main():
    if "--send" in sys.argv:
        raise SystemExit("Phase 1 is research only; broker order transport is disabled")
    leg = sys.argv[1] if len(sys.argv) > 1 else "close"
    send = "--send" in sys.argv
    now = datetime.now(UK)
    L = ledger()
    with step("run_daily", leg=leg, send=send) as S:
        broker, acct = None, None
        try:
            from algo.broker_alpaca import AlpacaPaper
            if "--broker-read" not in sys.argv:
                raise RuntimeError("offline plan; use --broker-read only for authorised account reads")
            broker = AlpacaPaper(); acct = broker.account()
            equity = float(acct["equity"])
            L = reconcile(broker); save_ledger(L)
        except Exception as e:
            broker, acct = None, None
            equity = 100_000.0
            print(f"(no broker connection: {e}; planning on $100,000)")
        orders, dd, notes = plan(leg, equity, L)
        print(f"Edge Desk {leg} leg, {now:%a %d %b %Y %H:%M} UK, equity ${equity:,.0f}, size mult {size_multiplier(equity):.2f}, weights {weights(size_multiplier(equity))}")
        for n in notes: print("  " + n)
        gross = sum(abs(float(p["market_value"])) for p in (broker.positions() if broker else []))
        open_orders = broker.orders("open") if broker else []
        open_symbols = {x["symbol"] for x in open_orders if str(x.get("client_order_id", "")).startswith("ED-")}
        # reserve exposure for every open order in the account (any system): notional if given, else qty x last price
        for x in open_orders:
            try:
                n = float(x.get("notional") or 0) or float(x.get("qty") or 0) * float(_yf(x["symbol"].replace("/", "-"), "5d").Close.iloc[-1])
                if x.get("side") == "buy": gross += abs(n)
            except Exception:
                gross = float("inf")  # unknown pending exposure blocks all new risk
        gmult, ddown = drawdown_multiplier(equity, update=broker is not None)
        if gmult < 1: print(f"  drawdown governor: desk is {100*ddown:.1f}% below peak, new risk scaled to {gmult:.2f}x")
        sent = 0
        for o in orders:
            if o.get("adds_risk", True) and gmult < 1:
                if o.get("qty"): o["qty"] = int(o["qty"] * gmult)
                if o.get("notional"): o["notional"] = o["notional"] * gmult
            gross_after = gross + (o.get("notional") or 0) * (1 if o.get("adds_risk", True) else -1)
            why = runtime_controls(leg, o, dd, open_symbols) + guard.check_order(o, acct or {"equity": equity, "last_equity": equity}, gross_after, dd)
            if not why: gross = gross_after                     # later orders see the exposure already accepted
            tag = "BLOCKED " + "; ".join(why) if why else ("SEND" if send and guard.armed() and broker else "PLAN")
            print(f"  {tag:8s} {o['edge']:10s} {o['side']:4s} {o['symbol']:7s} qty {o.get('qty', '-')} notional {o.get('notional', 0):,.0f} tif {o['tif']}")
            if tag == "SEND":
                if o["tif"] in ("cls", "opg") and not o.get("qty"):
                    print("    skipped: auction orders need a whole share quantity"); continue
                cid = f"ED-{date.today():%Y%m%d}-{leg}-{o['edge']}-{o['symbol'].replace('/', '')}"
                if o["symbol"] == "BTC/USD":
                    r = broker.submit("BTC/USD", o["side"], notional=o["notional"], tif="gtc", client_order_id=cid)
                    L["BTC/USD_notional"] = L.get("BTC/USD_notional", 0.0) + (o["notional"] if o["side"] == "buy" else -o["notional"])
                else:
                    r = broker.submit(o["symbol"], o["side"], qty=o["qty"], tif=o["tif"], client_order_id=cid)
                    L[o["symbol"]] = L.get(o["symbol"], 0) + (o["qty"] if o["side"] == "buy" else -o["qty"])
                write({"step": "order.sent", "order": o, "id": r.get("id"), "status": r.get("status")})
                sent += 1
        if sent: save_ledger(L)
        if not guard.armed(): print("  (not armed: create algo/ARMED to allow sending; algo/KILL stops everything)")
        S.update({"orders": len(orders), "sent": sent})


if __name__ == "__main__":
    main()
