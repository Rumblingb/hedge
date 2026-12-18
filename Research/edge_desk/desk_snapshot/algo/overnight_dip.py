"""Overnight dip PAPER logger (SPY and IWM). Journal only: it never sends an order of any kind.

Rule: near the close, if the price is more than 0.5% below the prior daily close and the prior close is above its
200 day SMA, log a paper entry at that price. Next morning, log the next session's open as the exit.

  python3 -m algo.overnight_dip check    run about 20:50 UK (15:50 ET)
  python3 -m algo.overnight_dip settle   run the next morning after 14:31 UK
Env: DIP_JOURNAL redirects the journal (default algo/data/dip_journal.csv);
     DIP_NOW (ISO time with offset) fakes the clock for a dry run;
     DIP_MAX_AGE_MIN is how old the last 1m bar may be, default 20 (raise it only for a dry run).
Fail closed: not a US trading day, stale or missing data means a message, no row, exit 0.
"""
from __future__ import annotations
import csv, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import pandas as pd
from algo.log import step

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL = os.environ.get("DIP_JOURNAL", os.path.join(ROOT, "algo", "data", "dip_journal.csv"))
NY = ZoneInfo("America/New_York")
SYMBOLS = ("SPY", "IWM")
DROP, COST_BP_PER_SIDE = 0.005, 1.0
CHECK_LOG = os.path.join(os.path.dirname(JOURNAL), "dip_check_log.csv")   # one line per symbol per check: proves the 20:50 run happened and why it logged nothing
CHECK_COLS = ["uk_time", "ny_date", "symbol", "logged", "message"]
COLS = ["date", "symbol", "entry_price", "day_change_pct", "vix", "reason", "exit_date", "exit_price", "result_bp"]


def _daily(sym, period="2y"):
    import yfinance as yf
    d = yf.download(sym, period=period, auto_adjust=True, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    return d.dropna()


def read_rows():
    return list(csv.DictReader(open(JOURNAL))) if os.path.exists(JOURNAL) else []


def write_rows(rows):
    tmp = JOURNAL + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    os.replace(tmp, JOURNAL)


def log_check(now_ny, sym, msg, logged):
    """Append what the check decided. The journal only gets a row on a dip case, so without this a quiet day looks like a broken run."""
    try:
        new = not os.path.exists(CHECK_LOG)
        with open(CHECK_LOG, "a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(CHECK_COLS)
            w.writerow([datetime.now(ZoneInfo("Europe/London")).strftime("%Y-%m-%d %H:%M:%S"), str(now_ny.date()), sym, int(bool(logged)), msg])
    except Exception: pass


def check_symbol(sym, now_ny, max_age_min, vix):
    """Returns (message, row or None). Every failure returns a message and no row."""
    import yfinance as yf
    m = yf.download(sym, period="5d", interval="1m", auto_adjust=True, progress=False)
    m.columns = [c[0] if isinstance(c, tuple) else c for c in m.columns]
    m = m.dropna()
    if m.empty: return f"{sym}: no 1m data, no row", None
    ts = m.index[-1].tz_convert(NY) if m.index.tz else m.index[-1].tz_localize("UTC").tz_convert(NY)
    if ts.date() != now_ny.date() or now_ny.weekday() >= 5:
        return f"{sym}: not a US trading day (last bar {ts:%a %d %b %H:%M} ET), no row", None
    age = (now_ny - ts).total_seconds() / 60
    if age > max_age_min: return f"{sym}: last bar is {age:.0f} min old (limit {max_age_min:.0f}), no row", None
    d = _daily(sym); d = d[d.index.date < now_ny.date()]            # completed sessions before today
    if len(d) < 201: return f"{sym}: not enough daily history, no row", None
    prior, sma = float(d.Close.iloc[-1]), float(d.Close.iloc[-200:].mean())
    price = float(m.Close.iloc[-1]); chg = price / prior - 1
    base = f"{sym}: {price:.2f} at {ts:%H:%M} ET is {100 * chg:+.2f}% vs prior close {prior:.2f}, prior close {'above' if prior > sma else 'below'} 200d SMA {sma:.2f}"
    if not (chg < -DROP and prior > sma): return base + " -> no dip case, no row", None
    row = {"date": str(now_ny.date()), "symbol": sym, "entry_price": round(price, 4), "day_change_pct": round(100 * chg, 3), "vix": vix,
           "reason": f"down {-100 * chg:.2f}% vs prior close {prior:.2f}, prior close above 200d SMA {sma:.2f}"}
    return base + " -> DIP CASE, paper entry logged (buy at the close, sell next open)", row


def check():
    now = datetime.fromisoformat(os.environ["DIP_NOW"]) if os.environ.get("DIP_NOW") else datetime.now(timezone.utc)   # DIP_NOW: dry runs only
    now_ny = now.astimezone(NY); max_age = float(os.environ.get("DIP_MAX_AGE_MIN", 20))
    with step("dip.check", journal=JOURNAL) as S:
        try: vix = round(float(_daily("^VIX", "5d").Close.iloc[-1]), 2)
        except Exception: vix = ""
        rows, logged = read_rows(), 0
        for sym in SYMBOLS:
            try: msg, row = check_symbol(sym, now_ny, max_age, vix)
            except Exception as e: msg, row = f"{sym}: data problem ({type(e).__name__}: {str(e)[:80]}), no row", None
            if row and any(r["date"] == row["date"] and r["symbol"] == sym for r in rows):
                msg, row = f"{sym}: already logged for {row['date']}, no second row", None
            print(msg); log_check(now_ny, sym, msg, row)
            if row: rows.append(row); logged += 1
        if logged or not os.path.exists(JOURNAL): write_rows(rows)      # the journal file always exists (header only when no dip case yet)
        S["rows_logged"] = logged


def settle():
    with step("dip.settle", journal=JOURNAL) as S:
        rows, done = read_rows(), 0
        openrows = [r for r in rows if not r.get("exit_date")]
        if not openrows: print("no open rows"); return
        for r in openrows:
            try:
                d = _daily(r["symbol"], "1mo"); nxt = d[d.index.date > datetime.fromisoformat(r["date"]).date()]
                if nxt.empty: print(f"{r['symbol']} {r['date']}: next session has not opened yet, still open"); continue
                ex = float(nxt.Open.iloc[0]); bp = (ex / float(r["entry_price"]) - 1) * 1e4 - 2 * COST_BP_PER_SIDE
                r.update(exit_date=str(nxt.index[0].date()), exit_price=round(ex, 4), result_bp=round(bp, 1)); done += 1
                print(f"{r['symbol']} {r['date']}: bought {float(r['entry_price']):.2f}, next open {ex:.2f} on {r['exit_date']}, {bp:+.1f} bp after 1 bp per side")
            except Exception as e: print(f"{r['symbol']} {r['date']}: data problem ({type(e).__name__}: {str(e)[:80]}), left open")
        if done: write_rows(rows)
        S["settled"] = done


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("check", "settle"): raise SystemExit("usage: python3 -m algo.overnight_dip check|settle")
    try: check() if cmd == "check" else settle()
    except Exception as e: print(f"{cmd}: failed closed ({type(e).__name__}: {str(e)[:100]}), no row written")
