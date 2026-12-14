"""DIPDAY paper runner on Alpaca PAPER. Research desk, stage 1 of the live book (see RULES.md).
Run every 10 minutes on weekdays; each mode acts only inside its New York time window and is idempotent.
  python3 dipday.py tick        do whatever the clock says (signal and entry orders after the close, exit orders in the afternoon, reconcile)
  python3 dipday.py status      print state, no orders
  python3 dipday.py tick --dry  everything except sending orders
Keys come from the environment only (APCA_API_KEY_ID, APCA_API_SECRET_KEY) and are never printed."""
import os, sys, json, csv, math, time, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone, date
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); UK = ZoneInfo("Europe/London")
TRADE = "https://paper-api.alpaca.markets"; DATA = "https://data.alpaca.markets"
FUNDS = ("QQQ", "SPY", "IWM", "DIA"); ALLOC, MAX_GROSS = 0.20, 0.80; FILL_TOL = 0.005; SLEEVE_STOP = 0.04
EXPECT_BP = {"QQQ": 32, "SPY": 21, "IWM": 25, "DIA": 12}
LEDGER, STATE, LOG = os.path.join(HERE, "ledger.csv"), os.path.join(HERE, "state.json"), os.path.join(HERE, "runner.log")
SHEET_DIR = "/Users/brain/memorybrain/Shared-Brain/Agent-Claude/live"
assert TRADE.startswith("https://paper-api."), "paper only"

def log(msg):
    line = f"{datetime.now(UK).strftime('%Y-%m-%d %H:%M:%S')} UK  {msg}"; print(line); open(LOG, "a").write(line + "\n")

def req(method, base, path, params=None, body=None):
    k, s = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not k or not s: raise SystemExit("no Alpaca keys in the environment")
    if base not in (TRADE, DATA): raise SystemExit("host not allowed")
    url = base + path + ("?" + urllib.parse.urlencode(params) if params else "")
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                               headers={"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s, "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(r, timeout=20) as x: return json.loads(x.read() or b"null")
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 500, 502, 503) and attempt < 3: time.sleep(2 + 3 * attempt); continue
            raise RuntimeError(f"{method} {path} HTTP {e.code}: {msg}")
        except urllib.error.URLError:
            if attempt < 3: time.sleep(3); continue
            raise

def state():
    try: return json.load(open(STATE))
    except Exception: return {"paused": False, "pause_reason": "", "done": {}}
def save(st): json.dump(st, open(STATE, "w"), indent=1, default=str)

def daily_bars(sym, days=90):
    st = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")
    b = req("GET", DATA, f"/v2/stocks/{sym}/bars", {"timeframe": "1Day", "start": st, "limit": 1000, "adjustment": "split", "feed": "sip"})["bars"] or []
    return [(datetime.fromisoformat(x["t"].replace("Z", "+00:00")).astimezone(NY).date(), x["o"], x["h"], x["l"], x["c"]) for x in b]

def signal(bars):
    """RSI2 (Wilder, alpha 1/2, same as the tests) below 10 and IBS below 0.25 on the last bar."""
    up = dn = 0.0; rsi = None
    for i in range(1, len(bars)):
        d = bars[i][4] - bars[i - 1][4]; up = 0.5 * max(d, 0) + 0.5 * up if i > 1 else max(d, 0); dn = 0.5 * max(-d, 0) + 0.5 * dn if i > 1 else max(-d, 0)
        rsi = 100.0 if dn == 0 else 100 - 100 / (1 + up / dn)
    o, h, l, c = bars[-1][1:5]; ibs = (c - l) / (h - l) if h > l else 0.5
    return (rsi is not None and rsi < 10 and ibs < 0.25), rsi, ibs

def clock(): return req("GET", TRADE, "/v2/clock")
def next_session(after: date):
    cal = req("GET", TRADE, "/v2/calendar", {"start": (after + timedelta(days=1)).isoformat(), "end": (after + timedelta(days=10)).isoformat()})
    return date.fromisoformat(cal[0]["date"]) if cal else None
def session_on(d: date):
    cal = req("GET", TRADE, "/v2/calendar", {"start": d.isoformat(), "end": d.isoformat()})
    return cal[0] if cal else None

def ledger_rows():
    if not os.path.exists(LEDGER): return []
    return list(csv.DictReader(open(LEDGER)))
def ledger_write(rows):
    cols = ["signal_date", "trade_date", "fund", "rsi2", "ibs", "signal_close", "qty", "entry_id", "exit_id", "entry_fill", "official_open", "exit_fill", "official_close", "pnl_usd", "ret_bp", "entry_slip_bp", "exit_slip_bp", "status", "note"]
    with open(LEDGER, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow({c: r.get(c, "") for c in cols}) for r in rows]

def order(sym, side, qty, tif, cid, dry):
    if dry: log(f"DRY would send {side} {qty} {sym} {tif} id {cid}"); return {"id": "dry", "client_order_id": cid}
    try: return req("POST", TRADE, "/v2/orders", body={"symbol": sym, "qty": str(qty), "side": side, "type": "market", "time_in_force": tif, "client_order_id": cid})
    except RuntimeError as e:
        if "client_order_id must be unique" in str(e): log(f"already sent {cid}"); return req("GET", TRADE, "/v2/orders:by_client_order_id", {"client_order_id": cid})
        raise

def write_sheet(sig_date, trade_date, rows, equity):
    os.makedirs(SHEET_DIR, exist_ok=True); p = os.path.join(SHEET_DIR, f"signal-sheet-{trade_date}.md")
    L = [f"# Signal sheet for {trade_date} (from the {sig_date} close)", "", "Paper rule DIPDAY. For information. Any real money order is Rajiv's own decision and is placed by him.", ""]
    if not rows: L += ["No dip day signal. Nothing to do."]
    else:
        L += ["| Fund | RSI2 | IBS | Close | Paper size | What the rule does | Expected (backtest) |", "|---|---|---|---|---|---|---|"]
        for r in rows: L.append(f"| {r['fund']} | {float(r['rsi2']):.1f} | {float(r['ibs']):.2f} | {float(r['signal_close']):.2f} | {r['qty']} shares (20% of ${equity:,.0f}) | buy at the open, sell at the close | +{EXPECT_BP[r['fund']]}bp |")
        L += ["", "No stop in the tested rule. Worst tested day on one fund: about -9%."]
    open(p, "w").write("\n".join(L) + "\n")

def tick(dry=False):
    st = state(); now = datetime.now(NY); today = now.date(); ck = clock(); rows = ledger_rows()
    if st.get("paused"): log(f"PAUSED: {st.get('pause_reason')}. No new entries."); 
    # 1. after today's close (16:20 to 23:59 NY on a session day): signals and entry orders for the next session
    sess = session_on(today)
    sig_day = None
    if sess and now.time() >= datetime.strptime("16:20", "%H:%M").time(): sig_day = today                      # normal: after today's close
    elif sess and now.time() < datetime.strptime("09:20", "%H:%M").time():                                       # catch up before the open on yesterday's close
        prev = req("GET", TRADE, "/v2/calendar", {"start": (today - timedelta(days=10)).isoformat(), "end": (today - timedelta(days=1)).isoformat()})
        sig_day = date.fromisoformat(prev[-1]["date"]) if prev else None
    if sig_day and st["done"].get("signals") != str(sig_day):
        acct = req("GET", TRADE, "/v2/account"); eq = float(acct["equity"]); nxt = next_session(sig_day); new = []
        for f in FUNDS:
            bars = [b for b in daily_bars(f) if b[0] <= sig_day]
            if not bars or bars[-1][0] != sig_day: log(f"{f}: no bar for {sig_day} yet, retry later"); return save(st)
            ok, rsi, ibs = signal(bars); log(f"{f} {sig_day}: RSI2 {rsi:.1f}, IBS {ibs:.2f}, signal {ok}")
            if ok: new.append(dict(signal_date=str(sig_day), trade_date=str(nxt), fund=f, rsi2=f"{rsi:.2f}", ibs=f"{ibs:.3f}", signal_close=f"{bars[-1][4]:.2f}", qty=str(max(1, int(ALLOC * eq / bars[-1][4]))), status="signal"))
        gross = sum(int(r["qty"]) * float(r["signal_close"]) for r in new)
        if gross > MAX_GROSS * eq: log("gross over 80% of equity, trimming"); new = new[:int(MAX_GROSS / ALLOC)]
        for r in new:
            if st.get("paused"): r["status"] = "skipped_paused"; continue
            # a day market order sent after the close queues for the next open (paper does not fill opg orders)
            o = order(r["fund"], "buy", int(r["qty"]), "day", f"edk-dip-in-{r['fund']}-{r['trade_date']}", dry); r["entry_id"] = o.get("client_order_id"); r["status"] = "entry_sent" if not dry else "dry"
        rows += new; write_sheet(sig_day, nxt, new, eq); st["done"]["signals"] = str(sig_day); log(f"signals done for {sig_day}: {len(new)} entries for {nxt}")
    # 2. on a session day between 15:30 and 15:48 NY: market on close exits for today's filled entries
    if sess and datetime.strptime("15:50", "%H:%M").time() <= now.time() <= datetime.strptime("15:58", "%H:%M").time() and st["done"].get("exits") != str(today):
        for r in rows:
            if r["trade_date"] == str(today) and r["status"] == "entry_sent":
                o = req("GET", TRADE, "/v2/orders:by_client_order_id", {"client_order_id": r["entry_id"]}); filled = int(float(o.get("filled_qty") or 0))
                if filled <= 0: r["status"] = "entry_not_filled"; r["note"] = o.get("status", ""); log(f"{r['fund']}: entry not filled ({o.get('status')})"); continue
                # market at about 15:50 New York (paper does not fill cls orders)
                x = order(r["fund"], "sell", filled, "day", f"edk-dip-out-{r['fund']}-{r['trade_date']}", dry); r["exit_id"] = x.get("client_order_id"); r["qty"] = str(filled); r["status"] = "exit_sent"
        st["done"]["exits"] = str(today); log(f"exit orders done for {today}")
    # 3. after 16:10 NY: reconcile fills against the official open and close, run the checks
    if now.time() >= datetime.strptime("16:10", "%H:%M").time():
        day_pnl = {}
        for r in rows:
            if r["status"] != "exit_sent": continue
            e = req("GET", TRADE, "/v2/orders:by_client_order_id", {"client_order_id": r["entry_id"]}); x = req("GET", TRADE, "/v2/orders:by_client_order_id", {"client_order_id": r["exit_id"]})
            if x.get("status") != "filled": continue
            b = [z for z in daily_bars(r["fund"], 10) if str(z[0]) == r["trade_date"]]
            if not b: continue
            ef, xf, q = float(e["filled_avg_price"]), float(x["filled_avg_price"]), int(r["qty"]); oo, oc = b[0][1], b[0][4]
            r.update(entry_fill=f"{ef:.4f}", exit_fill=f"{xf:.4f}", official_open=f"{oo:.4f}", official_close=f"{oc:.4f}", pnl_usd=f"{(xf - ef) * q:.2f}", ret_bp=f"{(xf / ef - 1) * 1e4:.1f}",
                     entry_slip_bp=f"{(ef / oo - 1) * 1e4:.1f}", exit_slip_bp=f"{(xf / oc - 1) * 1e4:.1f}", status="closed")
            day_pnl[r["trade_date"]] = day_pnl.get(r["trade_date"], 0.0) + (xf - ef) * q
            if abs(ef / oo - 1) > FILL_TOL or abs(xf / oc - 1) > FILL_TOL: st.update(paused=True, pause_reason=f"fill defect {r['fund']} {r['trade_date']}"); log("PAUSE: fill defect")
            log(f"closed {r['fund']} {r['trade_date']}: {r['ret_bp']}bp, ${r['pnl_usd']}, entry slip {r['entry_slip_bp']}bp, exit slip {r['exit_slip_bp']}bp")
        if day_pnl:
            eq = float(req("GET", TRADE, "/v2/account")["equity"])
            for d, p in day_pnl.items():
                if p < -SLEEVE_STOP * eq: st.update(paused=True, pause_reason=f"sleeve lost {p:.0f} on {d}"); log("PAUSE: sleeve loss")
        closed = [float(r["ret_bp"]) for r in rows if r["status"] == "closed"]
        if len(closed) >= 30:
            m = sum(closed) / len(closed); sd = (sum((v - m) ** 2 for v in closed) / (len(closed) - 1)) ** 0.5
            if m < -sd / math.sqrt(len(closed)): log(f"EDGE FLAG: mean {m:.1f}bp below zero by more than one standard error over {len(closed)} trades")
    ledger_write(rows); save(st)

def status():
    st = state(); rows = ledger_rows(); acct = req("GET", TRADE, "/v2/account"); ck = clock()
    print(f"paper equity ${float(acct['equity']):,.2f}; market open {ck['is_open']}; next open {ck['next_open']}; paused {st.get('paused')} {st.get('pause_reason','')}")
    closed = [r for r in rows if r["status"] == "closed"]; print(f"ledger rows {len(rows)}, closed trades {len(closed)}" + (f", mean {sum(float(r['ret_bp']) for r in closed)/len(closed):+.1f}bp" if closed else ""))
    for f in FUNDS:
        ok, rsi, ibs = signal(daily_bars(f)); b = daily_bars(f, 5)[-1]; print(f"  {f}: last bar {b[0]} close {b[4]:.2f}, RSI2 {rsi:.1f}, IBS {ibs:.2f}, signal {ok}")

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "status"
    if a == "tick": tick(dry="--dry" in sys.argv)
    else: status()
