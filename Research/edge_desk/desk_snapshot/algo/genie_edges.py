"""Genie edge registry: one entry per edge, each with a condition function.

A condition takes (state, cx) and returns (fire, side, reason) or (fire, side, reason, extra).
  state  the market state dict (algo/state.py, or the latest saved one)
  cx     Ctx: cached yfinance data plus the clocks (cx.px, cx.done, cx.trade_day)
  side   "long", "short" (both add risk), "exit" (reduces risk), "strangle" (options, watch only) or None
Nothing here sends anything anywhere. Conditions only read data.

Status words follow desk/BOOK.md: PAPER, CANDIDATE, WATCH, OFF.
  report_only  genie shows the signal but never plans an order (the live desk or a human owns it)
  conf         P(edge > 0) from our tests (algo/confidence.py), None when no test series exists yet
  max_w        cap on notional as a share of equity
"""
from __future__ import annotations
import json, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from algo import journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
NY, UTC = ZoneInfo("America/New_York"), ZoneInfo("UTC")
REGISTRY: dict[str, dict] = {}

# FOMC decision days 2026 (second day of each meeting). Verify against the Fed calendar before relying on it.
FOMC_DECISION_DAYS = {"2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"}

EARN_UNIVERSE = ("AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO ORCL CRM ADBE NFLX AMD INTC CSCO QCOM TXN IBM NOW INTU MU AMAT "
                 "JPM BAC WFC GS MS C V MA AXP UNH JNJ PFE MRK ABBV LLY TMO ABT AMGN WMT COST HD LOW TGT NKE MCD SBUX KO PEP "
                 "PG DIS CMCSA XOM CVX COP CAT DE BA GE HON UPS").split()


def edge(name, status, instrument, horizon, conf=None, max_w=0.0, report_only=False, bull_only_scale=1.0):
    """Register a condition function as an edge."""
    def deco(fn):
        REGISTRY[name] = dict(name=name, status=status, instrument=instrument, horizon=horizon, conf=conf,
                              max_w=max_w, report_only=report_only, bull_only_scale=bull_only_scale, cond=fn)
        return fn
    return deco


class Ctx:
    """Cached data and clocks shared by all conditions in one run."""
    def __init__(self, now: datetime | None = None):
        self.now_ny = (now or datetime.now(UTC)).astimezone(NY)
        self.now_utc = self.now_ny.astimezone(UTC)
        n, d = self.now_ny, self.now_ny.date()
        if n.weekday() >= 5: d = np.busday_offset(d, 0, roll="forward").astype(object)
        elif n.time() >= time(16, 0): d = np.busday_offset(d, 1).astype(object)
        self.trade_day = d              # next US session to trade (holidays ignored)
        self.quality: list[str] = []    # data problems, copied into the plan
        self._px: dict = {}

    def px(self, sym, period="1y", interval="1d"):
        k = (sym, period, interval)
        if k not in self._px:
            import yfinance as yf
            d = yf.download(sym, period=period, interval=interval, auto_adjust=True, progress=False)
            d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
            d = d.dropna()
            if d.empty: raise ValueError(f"no data for {sym}")
            self._px[k] = d
        return self._px[k]

    def closes(self, tickers, period="2y"):
        """Close prices for many tickers in one download (cached)."""
        k = ("many", tuple(tickers), period)
        if k not in self._px:
            import yfinance as yf
            self._px[k] = yf.download(list(tickers), period=period, auto_adjust=True, progress=False)["Close"].dropna(how="all")
        return self._px[k]

    def done(self, df, kind="ny"):
        """Drop today's unfinished daily bar. NY sessions finish at 16:20 ET here (journal.SESSION_DONE_ET); the UTC crypto day only at midnight."""
        now = self.now_ny if kind == "ny" else self.now_utc
        df = df[df.index.date <= now.date()]        # also lets a test replay an earlier day
        last = df.index[-1].date()
        partial = last > now.date() or (last == now.date() and (kind == "utc" or now.time() < journal.SESSION_DONE_ET))
        return df.iloc[:-1] if partial else df


def ledger() -> dict:
    p = os.path.join(DATA, "ledger.json")     # what the paper desk holds, written by run_daily.py; read only
    return json.load(open(p)) if os.path.exists(p) else {}


def _rsi(x, n):
    d = x.diff(); up = d.clip(lower=0).ewm(alpha=1 / n).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n).mean()
    return 100 - 100 / (1 + up / dn)


# ---------------------------------------------------------------- 1. NOISE_NQ
@edge("NOISE_NQ", "PAPER", "NQ futures (intraday)", "intraday", conf=0.928, max_w=0.0, report_only=True)
def noise_nq(st, cx):
    return False, None, "intraday edge, handled by the live desk (live/desk_daemon.py); genie only reports that"


# ---------------------------------------------------------------- 2. IBS_QQQ
@edge("IBS_QQQ", "CANDIDATE", "QQQ", "1 to 5 days, decided 15:40 ET", conf=0.976, max_w=0.588, bull_only_scale=0.5)
def ibs_qqq(st, cx):
    q = cx.done(cx.px("QQQ", "1y")); c = q.Close
    ibs = float(((c - q.Low) / (q.High - q.Low)).iloc[-1]); r2 = float(_rsi(c, 2).iloc[-1])
    held = ledger().get("QQQ", 0); d = q.index[-1].date()
    info = f"QQQ {d}: IBS {ibs:.2f}, RSI2 {r2:.1f}, desk holds {held} sh"
    x = {"symbol": "QQQ", "price": float(c.iloc[-1]), "data_date": str(d), "held": held}
    if held > 0 and r2 > 50: return True, "exit", info + " -> RSI2 above 50, exit at the close", x
    if held == 0 and r2 < 10 and ibs < 0.25: return True, "long", info + " -> RSI2 below 10 and IBS below 0.25", x
    return False, None, info + " -> no signal", x


# ---------------------------------------------------------------- 3. BTC_TREND
@edge("BTC_TREND", "CANDIDATE", "BTC/USD", "trend, rebalanced daily", conf=0.982, max_w=0.30)
def btc_trend(st, cx):
    c = cx.done(cx.px("BTC-USD", "1y"), "utc").Close; sma = float(c.rolling(100).mean().iloc[-1])
    d = c.index[-1].date(); held = ledger().get("BTC/USD_notional", 0.0)
    info = f"BTC {d}: close {c.iloc[-1]:,.0f} vs 100 day average {sma:,.0f}, desk holds ${held:,.0f}"
    x = {"symbol": "BTC/USD", "price": float(c.iloc[-1]), "data_date": str(d), "held": held}
    if c.iloc[-1] > sma: return True, "long", info + " -> above the average, LONG", x
    if held > 0: return True, "exit", info + " -> below the average, exit", x
    return False, None, info + " -> below the average, FLAT", x


# ---------------------------------------------------------------- 4. EARNINGS_GAP_CONT (new, untested, paper only)
def _earnings_dates(t, cache, now):
    rec = cache.get(t + "|all")           # keeps every date, future ones too; the caller filters
    if rec and (now - datetime.fromisoformat(rec["fetched"])).days < 7: return rec["dates"]
    import yfinance as yf
    d = yf.Ticker(t).get_earnings_dates(limit=12)
    dates = sorted(x.tz_convert(NY).isoformat() for x in d.index)
    cache[t + "|all"] = {"fetched": datetime.now(UTC).isoformat(), "dates": dates}
    return dates


@edge("EARNINGS_GAP_CONT", "CANDIDATE", "about 60 US large caps", "days 2 to 10 after earnings", conf=None, max_w=0.05)
def earnings_gap_cont(st, cx):
    """First session after earnings (the reaction day R): move from the prior close minus beta times the SPY move.
    If it is beyond +/-5%, go with it from day 2 (R+1 open) to day 10 (R+9 close). Beta from 250 sessions before R."""
    cp = os.path.join(journal.data_dir(), "genie_earnings_cache.json")
    cache = json.load(open(cp)) if os.path.exists(cp) else {}
    cl = cx.done(cx.closes(list(EARN_UNIVERSE) + ["SPY"])).ffill(); ret = cl.pct_change(); idx = cl.index
    def fetch(t):
        try: return t, [x for x in _earnings_dates(t, cache, cx.now_utc) if datetime.fromisoformat(x) <= cx.now_ny], None
        except Exception as e: return t, [], f"{type(e).__name__}: {str(e)[:60]}"
    with ThreadPoolExecutor(6) as ex: got = list(ex.map(fetch, EARN_UNIVERSE))
    json.dump(cache, open(cp, "w"), indent=0)
    entries, holds, bad = [], [], [f"{t} {e}" for t, _, e in got if e]
    for t, dates, err in got:
        if err or t not in cl or not dates:
            if not err: bad.append(f"{t} no earnings dates")
            continue
        for ds in dates[-2:]:
            dt = datetime.fromisoformat(ds)
            first = pd.Timestamp(dt.date() if dt.hour < 16 else dt.date() + timedelta(days=1))   # after close: next session
            R = int(idx.searchsorted(first))
            k = len(idx) - 1 - R                     # sessions completed since the reaction day
            if R >= len(idx) or R < 130 or k > 8: continue
            hist = ret[[t, "SPY"]].iloc[max(1, R - 250):R].dropna()
            beta = float(hist.cov().iloc[0, 1] / hist["SPY"].var())
            r, s = float(cl[t].iloc[R] / cl[t].iloc[R - 1] - 1), float(cl["SPY"].iloc[R] / cl["SPY"].iloc[R - 1] - 1)
            ab = r - beta * s
            if abs(ab) <= 0.05: continue
            rec = {"symbol": t, "side": "long" if ab > 0 else "short", "reaction_day": str(idx[R].date()), "move_pct": round(100 * r, 1),
                   "beta": round(beta, 2), "abnormal_pct": round(100 * ab, 1), "day_in_window": k + 2,
                   "exit_after": str(np.busday_offset(idx[R].date(), 9)),
                   "price": float(cl[t].iloc[-1]), "data_date": str(idx[-1].date())}
            (entries if k == 0 else holds).append(rec)
    n = len(EARN_UNIVERSE)
    txt = lambda L: ", ".join(f"{e['symbol']} {e['side']} {e['abnormal_pct']:+.1f}%" for e in L) or "none"
    if bad: cx.quality.append(f"EARNINGS_GAP_CONT: {len(bad)} of {n} tickers without earnings dates ({', '.join(bad[:6])}...)")
    reason = f"{n - len(bad)}/{n} names checked; new entries today (day 2): {txt(entries)}; already inside days 2 to 10: {txt(holds)}"
    return bool(entries), (entries[0]["side"] if entries else None), reason, {"entries": entries, "holds": holds}


# ---------------------------------------------------------------- 5. BTC_DROP10_BOUNCE (WATCH)
@edge("BTC_DROP10_BOUNCE", "WATCH", "BTC/USD", "1 day", max_w=0.0)
def btc_drop10(st, cx):
    c = cx.done(cx.px("BTC-USD", "3mo"), "utc").Close; r = float(c.iloc[-1] / c.iloc[-2] - 1)
    msg = f"BTC {c.index[-1].date()} day move {100 * r:+.1f}%"
    return (r <= -0.10), ("long" if r <= -0.10 else None), msg + (" -> 10% down day, long BTC next day" if r <= -0.10 else " -> no 10% drop"), {"symbol": "BTC/USD"}


# ---------------------------------------------------------------- 6. VIX_JUMP_QQQ (WATCH)
@edge("VIX_JUMP_QQQ", "WATCH", "QQQ", "1 day", max_w=0.0)
def vix_jump(st, cx):
    v = cx.done(cx.px("^VIX", "3mo")).Close; r = float(v.iloc[-1] / v.iloc[-2] - 1)
    msg = f"VIX {v.index[-1].date()} {v.iloc[-1]:.1f}, day move {100 * r:+.1f}%"
    return (r >= 0.20), ("long" if r >= 0.20 else None), msg + (" -> up 20%+, long QQQ next day" if r >= 0.20 else " -> no 20% jump"), {"symbol": "QQQ"}


# ---------------------------------------------------------------- 7. MONDAY_PM_REBOUND (WATCH, report only)
@edge("MONDAY_PM_REBOUND", "WATCH", "QQQ (NQ tested)", "Monday close to Wednesday close", max_w=0.0, report_only=True)
def monday_pm(st, cx):
    """Monday afternoon (about 13:30 to 16:00 ET, 1h bars) in the bottom fifth of the trailing 52 Mondays."""
    last = cx.done(cx.px("QQQ", "1mo")).index[-1].date()
    if last.weekday() != 0: return False, None, f"last completed session {last:%a %d %b} is not a Monday"
    h = cx.px("QQQ", "730d", "1h"); h = h.set_axis(h.index.tz_convert(NY))
    h = h[(h.index.dayofweek == 0) & (h.index.time >= time(13, 30))]
    pm = h.groupby(h.index.date).apply(lambda g: g.Close.iloc[-1] / g.Open.iloc[0] - 1).iloc[-52:]
    if pm.index[-1] != last: return False, None, "no 1h bars for the latest Monday"
    q20, v = float(np.quantile(pm, 0.2)), float(pm.iloc[-1]); rank = float((pm < v).mean())
    msg = f"Monday {last} PM move {100 * v:+.2f}%, rank {rank:.0%} of last {len(pm)} Mondays (bottom fifth is below {100 * q20:+.2f}%)"
    return v <= q20, ("long" if v <= q20 else None), msg + (" -> would buy Monday close, sell Wednesday close" if v <= q20 else " -> no signal"), {"symbol": "QQQ"}


# ---------------------------------------------------------------- 8. ODTE_QQQ (WATCH)
@edge("ODTE_QQQ", "WATCH", "QQQ options", "same day 15:00 to 16:00 ET", conf=0.991, max_w=0.0)
def odte_qqq(st, cx):
    """Short 30 delta strangle at 15:00 ET. Skip: Fed day, NFP day, a red folder US event today, VIX at or above VIX3M, VIX9D above VIX."""
    day, skip = cx.trade_day, []
    if str(day) in FOMC_DECISION_DAYS: skip.append("Fed decision day")
    if day.weekday() == 4 and day.day <= 7: skip.append("first Friday of the month (NFP day by rule)")
    ev, key = st.get("events_this_week"), f"{day:%a %d %b}"
    if not isinstance(ev, list): skip.append("event calendar unavailable, cannot rule out a red folder day")
    else:
        today_ev = [e["event"] for e in ev if e["uk"].startswith(key)]
        if any("FOMC" in e or "Federal Funds" in e for e in today_ev): skip.append("Fed event in calendar")
        if any("Non-Farm" in e for e in today_ev): skip.append("NFP day (calendar)")
        if today_ev: skip.append("red folder US event day: " + ", ".join(sorted(set(today_ev))[:3]))
    try:
        v, v3, v9 = (float(cx.done(cx.px(s, "3mo")).Close.iloc[-1]) for s in ("^VIX", "^VIX3M", "^VIX9D"))
        if v / v3 >= 1.0: skip.append(f"VIX at or above VIX3M (ratio {v / v3:.3f})")
        if v9 / v > 1.0: skip.append(f"VIX9D above VIX (ratio {v9 / v:.3f})")
        vtxt = f" [VIX/VIX3M {v / v3:.3f}, VIX9D/VIX {v9 / v:.3f}]"
    except Exception as e:
        skip.append(f"vol term data unavailable ({type(e).__name__})"); vtxt = ""
    try:                      # Round 15: no premium selling when QQQ dealer gamma is negative at the prior close (r15: the condor loses in negative gamma). Fails closed.
        from algo import gamma
        g_skip, g_why = gamma.skip_condor(day)
        if g_skip: skip.append(g_why)
        vtxt += f" [{g_why}]"
    except Exception as e:
        skip.append(f"gamma data unavailable ({type(e).__name__})")
    msg = f"trade day {key}: " + ("skip, " + "; ".join(skip) if skip else "no skip condition") + vtxt
    return (not skip), ("strangle" if not skip else None), msg, {"symbol": "QQQ", "size_note": "1 strangle per $30k (BOOK cap)"}


# ================================================================ ROUND 12 EDGES (29 Sep 2026)
def _sma_ok(cx, sym="SPY"):
    c = cx.done(cx.px(sym, "2y")).Close; sma = float(c.rolling(200).mean().iloc[-1])
    return bool(c.iloc[-1] > sma), f"{sym} {c.iloc[-1]:.2f} {'above' if c.iloc[-1] > sma else 'below'} 200d {sma:.2f}"


def _month_pos(day):
    """(trading day number in its month, is last trading day of month), weekdays only (holidays ignored)."""
    d = np.datetime64(day); first = d.astype("datetime64[M]").astype("datetime64[D]")
    return int(np.busday_count(first, d)) + 1, np.busday_offset(d, 1).astype("datetime64[M]") != d.astype("datetime64[M]")


# ---- FUT_TREND: 12 minus 1 month time series trend on 8 futures (blocked until it has a test series and a STATUS entry)
FUT_MARKETS = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "GC=F", "6E=F", "6J=F"]
@edge("FUT_TREND", "CANDIDATE", "8 futures (ES NQ ZN ZB CL GC 6E 6J)", "weekly rebalance", conf=0.95, max_w=1.0)
def fut_trend(st, cx):
    """signal = sign(C[t-21]/C[t-252] - 1); weight = signal x 10% / 60d EWMA vol (annualised) / 8, cap 3x each.
    Tested: P 0.95 (halves 0.86 / 0.89), Sharpe 0.6, QQQ correlation 0.06. Weak when stock bond correlation is positive."""
    legs, miss = [], []
    for s in FUT_MARKETS:
        try:
            c = cx.done(cx.px(s, "2y")).Close
            sig = 1 if c.iloc[-22] / c.iloc[-253] - 1 > 0 else -1
            vol = float(c.pct_change().ewm(span=60).std().iloc[-1] * np.sqrt(252))
            legs.append({"symbol": s, "side": "long" if sig > 0 else "short", "weight": round(sig * min(0.10 / vol / 8, 3.0), 3), "vol": round(vol, 3),
                         "price": float(c.iloc[-1]), "data_date": str(c.index[-1].date())})
        except Exception as e: miss.append(f"{s} {type(e).__name__}")
    if miss: cx.quality.append("FUT_TREND missing: " + ", ".join(miss))
    sp, tl = cx.done(cx.px("SPY", "1y")).Close.pct_change(), cx.done(cx.px("TLT", "1y")).Close.pct_change()
    corr = float(sp.iloc[-63:].corr(tl.iloc[-63:]))
    flag = f"63d SPY/TLT correlation {corr:+.2f}" + (" POSITIVE, trend is weak in this regime, size down" if corr > 0 else " negative, normal for this edge")
    due = cx.trade_day.weekday() == 0
    book = ", ".join(f"{l['symbol'].replace('=F', '')} {l['side']} {l['weight']:+.2f}x" for l in legs)
    return bool(legs), "book" if legs else None, f"{'REBALANCE DUE (Monday)' if due else 'targets (weekly rebalance, next Monday)'}: {book}; {flag}", {"legs": legs, "rebalance_due": due, "record": due, "spy_tlt_corr63": round(corr, 3)}


# ---- SPY_OVERNIGHT_DIP and IWM_OVERNIGHT_DIP: buy the close after a down day above the 200d, sell next open
def _dip(sym, conf):
    def cond(st, cx):
        n = cx.now_ny; live = n.weekday() < 5 and time(15, 45) <= n.time() < time(16, 0)
        raw = cx.px(sym, "2y"); c = (raw if live else cx.done(raw)).Close      # near the close use the live bar
        r = float(c.iloc[-1] / c.iloc[-2] - 1); sma = float(c.rolling(200).mean().iloc[-1]); up = c.iloc[-1] > sma
        vix = st["vol"]["vix"]; hit = r < -0.005 and up
        msg = (f"{sym} {c.index[-1].date()}{' (live bar)' if live else ''}: day {100 * r:+.2f}%, {'above' if up else 'below'} 200d, VIX {vix}"
               f"{' (above 22, stronger case)' if vix > 22 else ''}")
        if hit and not live: msg += " -> was a dip case at that close (already passed); evaluate at 20:50 UK (15:50 ET), the daily run only sees yesterday"
        elif hit: msg += " -> BUY AT THE CLOSE, sell next open"
        else: msg += " -> no dip case; needs a 20:50 UK run to see today"
        return hit, ("long" if hit else None), msg, {"symbol": sym, "live": live}
    return cond
edge("SPY_OVERNIGHT_DIP", "WATCH", "SPY", "close to next open", conf=0.99, max_w=0.0)(_dip("SPY", 0.99))
edge("IWM_OVERNIGHT_DIP", "WATCH", "IWM", "close to next open", conf=None, max_w=0.0)(_dip("IWM", None))


# ---- SHORT_VOL_GATE
@edge("SHORT_VOL_GATE", "WATCH", "SVXY", "hold while VIX/VIX3M below 1.00", conf=0.92, max_w=0.25)
def short_vol_gate(st, cx):
    v, v3 = cx.done(cx.px("^VIX", "3mo")).Close, cx.done(cx.px("^VIX3M", "3mo")).Close
    ratio = float(v.iloc[-1] / v3.iloc[-1]); on = ratio < 1.0
    tail = "TAIL: worst day -34%, max drawdown -64% at 1x, cap 0.25x in any future sizing"
    return on, ("long" if on else None), f"VIX/VIX3M {ratio:.3f} ({v.index[-1].date()}) -> {'hold SVXY' if on else 'flat'}; {tail}", {"symbol": "SVXY", "ratio": round(ratio, 3)}


# ---- OPEX_WED: Wednesday two days before the monthly third Friday
def _opex_wed(d):
    first = d.replace(day=1); fri = first + timedelta(days=(4 - first.weekday()) % 7 + 14)
    return fri - timedelta(days=2)

@edge("OPEX_WED", "WATCH", "SPY / QQQ", "that Wednesday session", conf=0.96, max_w=0.0)
def opex_wed(st, cx):
    d = cx.trade_day; w = _opex_wed(d)
    if w < d: w = _opex_wed((d.replace(day=1) + timedelta(days=32)).replace(day=1))
    note = "P 0.96 but no mechanism, one of 12 cells scanned"
    return (w == d), ("long" if w == d else None), (f"trade day is the OPEX Wednesday, long SPY/QQQ ({note})" if w == d else f"next OPEX Wednesday {w:%a %d %b} ({note})"), {"symbol": "SPY"}


# ---- TURN_OF_MONTH
@edge("TURN_OF_MONTH", "WATCH", "SPY", "last close of month to close of day 3", conf=None, max_w=0.0)
def turn_of_month(st, cx):
    dom, last = _month_pos(cx.trade_day); ok, note = _sma_ok(cx)
    inwin = last or dom <= 3
    msg = (f"trade day {cx.trade_day:%a %d %b} is {'the last trading day of the month, buy at the close' if last else f'month trading day {dom}, exit at the close of day 3' if dom <= 3 else f'month trading day {dom}, outside the window'}; {note}; "
           "two tests disagree (P 0.97 vs dead against placebo)")
    return (inwin and ok), ("long" if inwin and ok else None), msg, {"symbol": "SPY", "record": dom == 1}   # entry is the last close of the month


# ---- MOM_12_1
@edge("MOM_12_1", "WATCH", "top 12 of ~60 large caps", "monthly", conf=None, max_w=0.0)
def mom_12_1(st, cx):
    cl = cx.done(cx.closes(list(EARN_UNIVERSE) + ["SPY"])).ffill()
    m = (cl.iloc[-22] / cl.iloc[-253] - 1).drop("SPY").dropna().sort_values(ascending=False)
    top = m.head(12); ok, note = _sma_ok(cx); dom, _ = _month_pos(cx.trade_day)
    due = dom == 1
    names = ", ".join(f"{s} {100 * v:+.0f}%" for s, v in top.items())
    msg = (f"{'REBALANCE DUE (first session of month)' if due else 'monthly, next rebalance first session of the month'}; {note}; top 12: {names}; "
           "weak and survivor biased (universe is today's large caps)")
    return (due and ok), ("long" if due and ok else None), msg, {"top12": {s: round(float(v), 3) for s, v in top.items()},
                                                             "prices": {s: float(cl[s].iloc[-1]) for s in top.index}, "data_date": str(cl.index[-1].date())}


# ---------------------------------------------------------------- BTC_SUNDAY_REOPEN (WATCH, report only, journalled by algo/btc_sunday.py)
@edge("BTC_SUNDAY_REOPEN", "WATCH", "BTC/USD (MBT on CME)", "Sunday 23:00 to Monday 05:00 UK", max_w=0.0, report_only=True)
def btc_sunday_reopen(st, cx):
    """If BTC moved at least 0.5% from Friday 21:00 UK to Sunday 23:00 UK, go with the weekend move at the reopen, stop 1.5%, out 05:00 UK Monday."""
    from algo import btc_sunday as B
    s = B.weekend_state(cx.px("BTC-USD", "60d", "1h"), cx.now_utc.astimezone(ZoneInfo("Europe/London")))
    if s["move"] is None: return False, None, "no weekend bars yet"
    txt = f"weekend {s['sunday']:%a %d %b}: move {100 * s['move']:+.2f}% (Fri 21:00 to Sun 23:00 UK), " + ("trade signal" if s["trade"] else "under 0.5%, no trade")
    live = s["trade"] and s["phase"] == "live"
    return live, (("long" if s["side"] > 0 else "short") if live else None), txt + (" (window open until 05:00 UK Monday)" if live else " (window closed)"), {"symbol": "BTC/USD", "record": False}


# ---------------------------------------------------------------- SPY_NEG_GAMMA_5D (Round 15, TESTED on the ladder, paper journal only)
@edge("SPY_NEG_GAMMA_5D", "WATCH", "SPY", "5 sessions from the close", conf=0.94, max_w=0.0, report_only=True)
def spy_neg_gamma_5d(st, cx):
    """Long SPY at the close when the SPY dealer gamma proxy is negative at that close, hold 5 sessions (r15: +46bp net per trade after the burn in
    is dropped, n 734; the r15 headline +57bp, P 0.94, n 765 included 31 burn in days). OVERLAPS the dip edges: SPY dips mostly happen on negative gamma days.
    Gamma for the close is read from the row dated that close, never an older or later one."""
    from algo import gamma
    q = cx.done(cx.px("SPY", "1y")).Close; d = q.index[-1].date(); r = gamma.latest("SPY", before=d + timedelta(days=1))
    x = {"symbol": "SPY", "price": float(q.iloc[-1]), "data_date": str(d)}
    if r is None or pd.Timestamp(r["date"]).date() != d: return False, None, f"no SPY gamma row for the {d} close yet (python3 -m algo.gamma update runs in living daily)", x
    neg = r["sign"] == "neg"
    return neg, ("long" if neg else None), f"SPY gamma at the {d} close is {'NEGATIVE' if neg else 'positive'} (GEX {r['gex'] / 1e9:+.1f}bn per 1%)" + (" -> paper long SPY for 5 sessions (overlaps the dip edges)" if neg else " -> no signal"), x


# ---------------------------------------------------------------- journal and ladder inputs
# h: sessions held in the paper journal, cost: round trip bp, mean and sd: bp per trade from our tests (BOOK.md, STATUS.md), src says where.
# "estimate" means the mean is the stated test figure or a guess and the sd is typical daily vol x sqrt(horizon): replace with the tested sd.
# ODTE_QQQ is journalled in dollars by live/odte_desk.py, so it has no entry here.
BT = {
    "NOISE_NQ": (0, 1, 4.7, 55, "BOOK 0.111R at about 42bp per R, sd estimate"),
    "IBS_QQQ": (1, 2, 28, 130, "BOOK, overridden from edges_raw.parquet when seeding"),
    "BTC_TREND": (1, 2, 22, 350, "estimate, overridden from edges_raw.parquet when seeding"),
    "EARNINGS_GAP_CONT": (9, 10, 72, 700, "Round 10: +72bp after cost days 2 to 10, sd estimate"),
    "BTC_DROP10_BOUNCE": (1, 20, 127, 500, "Round 10 near miss (+127bp, P 0.84), sd estimate"),
    "VIX_JUMP_QQQ": (1, 2, 45, 150, "Round 10 near miss (+45bp, P 0.82), sd estimate"),
    "MONDAY_PM_REBOUND": (2, 2, 63, 200, "BOOK 3c on NQ (+63bp), sd estimate"),
    "FUT_TREND": (5, 2, 15, 300, "estimate from Sharpe 0.6, per leg per week"),
    "SPY_OVERNIGHT_DIP": (1, 2, 7, 60, "Round 12: about 7bp net, sd estimate"),
    "IWM_OVERNIGHT_DIP": (1, 2, 7, 80, "SPY figure reused, sd estimate"),
    "SHORT_VOL_GATE": (1, 4, 15, 300, "estimate, tail severe"),
    "OPEX_WED": (1, 2, 8, 100, "estimate (P 0.96 but no mechanism)"),
    "TURN_OF_MONTH": (3, 2, 15, 150, "estimate (tests disagree)"),
    "MOM_12_1": (21, 10, 50, 800, "estimate, survivor biased"),
    "SPY_NEG_GAMMA_5D": (5, 2, 45.9, 271.3, "r15 gamma proxy, SPY negative gamma close, 5 sessions, n 734 after the burn in, net of 2bp (headline +57bp n 765 included burn in)"),
    "BTC_SUNDAY_REOPEN": (0, 10, 8.88, 135.29, "Yahoo BTC-USD hourly, 2 years, n 72, t 0.56 (research: +$27 per MBT on spot, P 0.96, only P 0.71 on CME)"),
}
def _computed_bt_stats():
    """Real per trade mean and sd from algo/bt_stats.py, used in preference to the estimates above (BT_STATS env overrides the path)."""
    try: return json.load(open(os.environ.get("BT_STATS") or os.path.join(DATA, "bt_stats.json")))["edges"]
    except Exception: return {}


for _n, _s in _computed_bt_stats().items():
    if _n in BT and _s.get("mean_bp") is not None: BT[_n] = (BT[_n][0], BT[_n][1], _s["mean_bp"], _s["sd_bp"], _s["source"])
for _n, _r in REGISTRY.items():
    _b = BT.get(_n); _r["bt"] = dict(zip(("h", "cost_bp", "mean_bp", "sd_bp", "src"), _b)) if _b else None


# ---------------------------------------------------------------- INSIDER_BUY_100K (paper, forward intents written by algo/insider_feed.py)
@edge("INSIDER_BUY_100K", "PAPER", "US stocks after an officer or director buys 100k USD or more (SEC Form 4, code P)", "5 sessions from the open after the signal date", conf=None, max_w=0.0, report_only=True)
def insider_buy_100k(st, cx):
    """Never fires from here: the signals come from EDGAR Form 4 filings and are written as intents (before the entry) by algo/insider_feed.py, which also owns the frozen spec (sha256 in this edge's meta)."""
    return False, None, "signals come from SEC Form 4 filings via algo/insider_feed.py (forward intents), not from market state"


def _insider_meta():
    from algo import insider_feed as IF
    REGISTRY["INSIDER_BUY_100K"]["spec_sha256"] = IF.SPEC_SHA256
    REGISTRY["INSIDER_BUY_100K"]["bt"] = {"h": IF.HORIZON, "cost_bp": 2 * IF.COST_SIDE_BP, "mean_bp": None, "sd_bp": None,
                                          "src": f"no desk backtest (REPLAY_ONLY needs a desk replay; the cloud result below is NOT ingested as evidence); frozen spec sha256 {IF.SPEC_SHA256[:16]}; costs 10 bp per side, 23 bp per side penalty column; kill at 120 forward trades if mean net under 10 bp. "
                                          "CLOUD REPLAY r21 (8 Oct 2026) verdict REPLAY_WEAK: 4,941 trades 2010 to Oct 2026, gross +31.8 bp, net +11.8 bp at 10 bp per side (t 0.93), -14.2 bp at the 23 bp per side penalty, about -1.9 bp since 2020; "
                                          "38.6 percent of filings lacked price data (survivorship). Trade file stays in the cloud. Status stays PAPER with the existing kill rule"}


_insider_meta()


# ---------------------------------------------------------------- NQ_ORB15_2R (paper, forward intents written by algo/nq_orb15.py)
@edge("NQ_ORB15_2R", "WATCH", "NQ (traded as MNQ), prop journal only", "intraday, flat 15:55 ET", conf=None, max_w=0.0, report_only=True)       # demoted PAPER to WATCH on 8 Oct 2026: fails cross market replication r21 (0/7 markets, pooled -0.118R); forward intents keep running
def nq_orb15_2r(st, cx):
    """Never fires from here: 15 minute opening range breakout, target 2R. The standing intent is written the evening before and the session is replayed after the close by algo/nq_orb15.py (frozen spec sha256 in this edge's meta)."""
    return False, None, "signals come from the 09:30 to 09:45 ET range via algo/nq_orb15.py (forward intents), not from market state"


@edge("BTC_SHOCK_FOLLOW_24H", "WATCH", "BTC-USD hourly (paper journal only)", "24 hours from the next hourly open", conf=None, max_w=0.0, report_only=True)
def btc_shock_follow_24h(st, cx):
    """Never fires from here: POST_HOC_LEAD. Follow a 3 sigma hourly BTC move for 24 hours. The sign was chosen after seeing cloud data, so this is a lead to test forward, not a tested edge. Forward intents by algo/btc_shock.py."""
    return False, None, "POST_HOC_LEAD: windows and trades come from algo/btc_shock.py (forward intents only), not from market state"


def _new_rule_meta():
    from algo import nq_orb15 as NQ, btc_shock as BS
    REGISTRY["NQ_ORB15_2R"]["spec_sha256"] = NQ.SPEC_SHA256
    REGISTRY["NQ_ORB15_2R"]["bt"] = {"h": 0, "cost_bp": None, "mean_bp": None, "sd_bp": None, "unit": "R", "mean_r": NQ.REFERENCE["mean_r"], "n": NQ.REFERENCE["n"], "trades_per_month": 20.4,
                                     "sd_r": 1.3, "sd_source": "ESTIMATE, not from the study (a 2R target, 1R stop rule has a per trade sd of roughly 1.2 to 1.4 R); the proof tracker uses the forward sd from 20 trades",
                                     "src": f"cloud study reference only, NOT a desk replay: {NQ.REFERENCE['source']}, n {NQ.REFERENCE['n']}, +{NQ.REFERENCE['mean_r']}R net per trade, raw p {NQ.REFERENCE['raw_p']}; frozen spec sha256 {NQ.SPEC_SHA256[:16]}. "
                                            "DEMOTED to WATCH 8 Oct 2026: fails cross market replication r21 (0 of 7 markets positive after spread, pooled -0.118R); cost story. Forward intents keep running so evidence still accrues"}
    REGISTRY["BTC_SHOCK_FOLLOW_24H"]["spec_sha256"] = BS.SPEC_SHA256
    REGISTRY["BTC_SHOCK_FOLLOW_24H"]["label"] = BS.LABEL
    REGISTRY["BTC_SHOCK_FOLLOW_24H"]["bt"] = {"h": 1, "cost_bp": 12.0, "mean_bp": None, "sd_bp": None, "ref_mean_bp": 25.0, "ref_sd_bp": 300.0, "unit": "bp", "label": BS.LABEL, "trades_per_month": None,
                                              "sd_source": "ESTIMATE, not from the study (24 hour BTC return sd of about 3 percent); the proof tracker uses the forward sd from 20 trades",
                                              "src": f"POST_HOC_LEAD, cloud reference only, NOT a desk replay: Binance 2021 to Sep 2026, +0.25 percent net per trade, positive every year, last 2 years +0.19 percent, sign chosen after seeing the data; frozen spec sha256 {BS.SPEC_SHA256[:16]}"}


_new_rule_meta()


# ---------------------------------------------------------------- IBS_MULTI (paper, forward intents written by algo/ibs_multi.py, modelled in the shadow book)
@edge("IBS_MULTI", "PAPER", "QQQ SPY IWM DIA EFA EWJ EWG EWU EEM (US listed ETFs)", "1 to 5 days, decided at the close", conf=None, max_w=0.0, report_only=True)
def ibs_multi(st, cx):
    """Never fires from here: the IBS_QQQ rule unchanged on nine ETFs. Forward intents are written by algo/ibs_multi.py (frozen spec sha256 in this edge's meta); the shadow book trades the same basket."""
    return False, None, "signals come from algo/ibs_multi.py (forward intents, one per ETF), not from market state"


def _ibs_multi_meta():
    from algo import ibs_multi as M
    R = M.REFERENCE
    REGISTRY["IBS_MULTI"]["spec_sha256"] = M.SPEC_SHA256
    REGISTRY["IBS_MULTI"]["bt"] = {"h": 1, "cost_bp": 2 * M.COST_SIDE_BP, "mean_bp": None, "sd_bp": None, "unit": "bp", "ref_mean_bp": 100 * R["pooled_mean_pct"], "ref_sd_bp": M.SD_BP_ESTIMATE, "trades_per_month": M.TRADES_PER_MONTH,
                                   "sd_source": "ESTIMATE from a throw away desk data check (Yahoo bars 1993 to Oct 2026, 2,288 trades on the nine ETFs, next open fill, sd 243 bp), not the harness and not ingested; the proof tracker uses the forward sd from 20 trades",
                                   "src": f"REFERENCE only, NOT a desk replay: {R['source']}: {R['markets_positive']} markets positive at {R['cost_side_bp']} bp per side, pooled +{R['pooled_mean_pct']} percent per trade, t {R['pooled_t']} ({R['clustered_t']} clustered by month); "
                                          f"SPY +0.67, IWM +0.64, DIA +0.50, EFA +0.22, EWJ +0.61, EWG +0.25, EWU +0.39, EEM +0.84 percent per trade. Trades a month 5.9 is the basket rate over the last ten years of cached bars; the nine ETFs are correlated, so independent trades are fewer. "
                                          f"Frozen spec sha256 {M.SPEC_SHA256[:16]}"}


_ibs_multi_meta()


# ---------------------------------------------------------------- NOISE_STOP05 (POST HOC lead, paired C30 and H2 shadow by algo/noise_stop05.py)
@edge("NOISE_STOP05", "WATCH", "NQ (traded as MNQ), paper shadow only", "intraday, flat 15:55 ET", conf=None, max_w=0.0, report_only=True)
def noise_stop05(st, cx):
    """Never fires from here: POST_HOC_LEAD. The published NQ noise area breakout (C30) plus a protective stop of 0.5 band widths (H2). The stop size was chosen after looking at holdout charts, so only forward sessions count.
    Both versions are replayed from the same bars each evening by algo/noise_stop05.py (frozen spec sha256 in this edge's meta, preregistration desk/prereg/NOISE_STOP05_v1.md)."""
    return False, None, "POST_HOC_LEAD: sessions and trades come from algo/noise_stop05.py (forward intents, C30 and H2 side by side), not from market state"


def _noise_stop05_meta():
    from algo import noise_stop05 as NS
    R = NS.REFERENCE
    REGISTRY["NOISE_STOP05"]["spec_sha256"] = NS.SPEC_SHA256
    REGISTRY["NOISE_STOP05"]["label"] = NS.LABEL
    REGISTRY["NOISE_STOP05"]["bt"] = {"h": 0, "cost_bp": round(NS.COST_PTS / 18710.0 * 1e4, 2), "mean_bp": None, "sd_bp": None, "ref_mean_bp": R["mean_bp"], "ref_sd_bp": R["sd_bp"], "unit": "bp", "label": NS.LABEL,
                                      "trades_per_month": round(NS.TRADES_PER_WEEK * 52 / 12, 1),
                                      "sd_source": "research reference (holdout H2 trades, sd of net points over entry price), not a desk replay; the proof tracker uses the forward sd from 20 trades",
                                      "src": f"POST_HOC_LEAD, research reference only, NOT a desk replay and NOT evidence: {R['source']}; the 0.5 band width stop was chosen after looking at holdout charts (12 Oct 2026), so only forward sessions from 14 Oct 2026 count. "
                                             f"Expected trade rate about {NS.TRADES_PER_WEEK} a week. Frozen spec sha256 {NS.SPEC_SHA256[:16]}; PASS needs 60 forward trades, H2 mean above the paired C30 mean, paired t of 1.65 or more and H2 positive; KILL if H2 is negative or below C30 at 60"}


_noise_stop05_meta()


# ---------------------------------------------------------------- ADD NEW EDGES BELOW
# Template (copy, rename, fill in, then add the name to confidence.STATUS and the test series to edges_raw when tested):
#   @edge("NAME", "WATCH", "SYMBOL", "horizon", conf=None, max_w=0.0)
#   def name(st, cx):
#       q = cx.done(cx.px("SYMBOL")); ...
#       return fire, side, "reason", {"symbol": "SYMBOL"}          # extra dict is optional
# Ideas waiting for a test or a paper spec:
#   PLACEHOLDER VIX_ABOVE_40_PANIC_BUY  (BOOK 5, rare event playbook; state["playbook_flags"] already has the trigger)
#   PLACEHOLDER EARNINGS_MISS_SHORT     (BOOK 3b, WATCH, needs an EPS miss feed and borrow cost)
#   PLACEHOLDER ON_GLD / ON_SLV         (OFF, metal beta)
#   PLACEHOLDER CROSS_SECTIONAL_CRYPTO  (BOOK 6, not rebuilt)
