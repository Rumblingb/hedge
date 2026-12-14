"""Real time intelligence watcher. PAPER and ALERTS ONLY: it reads free data and writes lines. No orders, no broker, no keys, never starts itself.

  python3 -m algo.watch --once [--now 2026-10-02T15:30:00+01:00]    one pass (tests and scheduled tasks use this)
  python3 -m algo.watch --loop                                      polls every 5 minutes through the US session, then stops (run it yourself, nothing here starts it)

Polls Yahoo NQ=F, ^VIX, ^VIX9D, BTC-USD and the ForexFactory red folder calendar (algo.state.calendar_week). Alerts go to <data>/alerts.jsonl and one plain line
to algo/logs/watch.log when:
  * NQ crosses a noise band level (open or prior close, widened by the 14 session average move at that minute, as in intraday_lab.NoiseBand)
  * VIX9D / VIX goes above 1
  * a red folder US event is within 15 minutes (any time of day)
  * NQ moves more than 1 percent in 30 minutes
  * BTC moves more than 3 percent in an hour (any time of day)
  * the research 0DTE window opens at 14:30 New York on a verified full session with a fresh event calendar
Each alert fires once (state kept in <data>/watch_state.json, reset each day). A feed that fails is reported in the log and never stops the other checks.
"""
from __future__ import annotations
import json, os, sys, time
from datetime import datetime, time as dtime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
UK, NY, UTC = ZoneInfo("Europe/London"), ZoneInfo("America/New_York"), ZoneInfo("UTC")
NQ_MOVE, NQ_MINUTES, BTC_MOVE, BTC_MINUTES, EVENT_MINUTES, ODTE_AT, POLL_SECONDS = 0.01, 30, 0.03, 60, 15, dtime(14, 30), 300


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def alerts_path() -> str: return os.path.join(data_dir(), "alerts.jsonl")
def state_path() -> str: return os.path.join(data_dir(), "watch_state.json")
def log_path() -> str:
    from algo import log
    os.makedirs(log.LOGDIR, exist_ok=True); return os.path.join(log.LOGDIR, "watch.log")


def in_session(now_ny: datetime) -> bool:
    return now_ny.weekday() < 5 and dtime(9, 30) <= now_ny.time() < dtime(16, 0)


# ------------------------------------------------------------------ feeds (tests replace this class)
class Feeds:
    def bars(self, sym: str, interval: str = "1m", period: str = "1d") -> pd.DataFrame:
        import yfinance as yf
        d = yf.download(sym, period=period, interval=interval, auto_adjust=False, progress=False, prepost=True)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]; d = d.dropna(subset=["Close"])
        idx = pd.DatetimeIndex(d.index); d.index = idx.tz_localize(UTC) if idx.tz is None else idx.tz_convert(UTC)
        if d.empty: raise ValueError(f"no Yahoo bars for {sym}")
        return d

    def events(self) -> list[dict]:
        """Use a same-day cache for at most 30 minutes. Failed refresh is unavailable.

        A stale or future cache must never establish an event-free day.
        Coverage is the provider's listed high-impact USD events, not all news.
        """
        p = os.path.join(data_dir(), "watch_events.json")
        stamp = time.time(); today = datetime.fromtimestamp(stamp, UK).date().isoformat()
        try:
            with open(p) as f: c = json.load(f)
        except (ValueError, OSError): c = None
        if isinstance(c, dict) and c.get("date") == today:
            fetched = c.get("fetched")
            if isinstance(fetched, (int, float)) and np.isfinite(fetched) and 0 <= stamp - fetched < 1800 and isinstance(c.get("events"), list):
                return c["events"]
        from algo import state
        ev = state.calendar_week()
        if not isinstance(ev, list): raise ValueError("calendar response is not a list")
        with open(p, "w") as f: json.dump({"date": today, "fetched": stamp, "events": ev}, f)
        return ev

    def session_info(self, now: datetime) -> dict | None:
        """No verified exchange calendar is configured. Never infer full sessions.

        A future offline calendar provider must return date, is_session, aware open
        and close, and source. A weekday clock alone cannot clear the 0DTE gate.
        """
        return None

    def noise_levels(self, now: datetime) -> dict:
        """Today's open, prior close and the 14 session sigma by minute for NQ, from Yahoo 1m bars (cached per New York date)."""
        day = now.astimezone(NY).date(); p = os.path.join(data_dir(), f"watch_noise_{day:%Y%m%d}.json")
        if os.path.exists(p): return json.load(open(p))
        from algo import intraday_lab as L
        data = L.Data.from_frame("NQ", L.fetch_1m("NQ", now), roll_set=set()); dates = [t.date() for t in data.dates]
        if day not in dates: raise ValueError("no NQ session bars for today yet")
        d = dates.index(day); valid = [k for k in range(d) if data.nbars[k] >= int(0.8 * L.NB)]
        if len(valid) < 14: raise ValueError(f"only {len(valid)} prior sessions in the Yahoo window, need 14")
        prior = valid[-14:]; sig = np.nanmean(data.absmove[prior], axis=0)
        out = {"date": str(day), "open": float(data.day_open[d]), "prev_close": float(data.day_close[prior[-1]]), "sigma": [None if not np.isfinite(x) else float(x) for x in sig]}
        json.dump(out, open(p, "w")); return out


# ------------------------------------------------------------------ helpers
def _load_state(today: str, now: datetime | None = None) -> dict:
    now = now or datetime.now(UK)
    default = {"date": today, "noise": "inside", "vix_term": False, "events": [], "nq_move": None, "btc_move": None, "odte": False}
    try:
        with open(state_path()) as f: st = json.load(f)
    except FileNotFoundError: return default
    except (ValueError, OSError): return {**default, "_warnings": ["invalid watcher state reset"]}
    if not isinstance(st, dict): return {**default, "_warnings": ["invalid watcher state reset"]}
    if st.get("date") != today: return default
    warnings = []
    for key in ("noise", "vix_term", "events", "odte", "nq_move", "btc_move"):
        value = st.get(key, default[key]); valid = True
        if key == "noise": valid = value in ("inside", "above", "below")
        elif key in ("vix_term", "odte"): valid = type(value) is bool
        elif key == "events": valid = isinstance(value, list) and all(isinstance(x, str) for x in value)
        elif value is not None:
            try:
                t = datetime.fromisoformat(value)
                valid = t.tzinfo is not None and t.utcoffset() is not None and t <= now and (now - t).total_seconds() <= 86400
            except (ValueError, TypeError): valid = False
        if valid: default[key] = value
        else: warnings.append(f"invalid {key} dedup state reset")
    if warnings: default["_warnings"] = warnings
    return default


def _save_state(st: dict): json.dump(st, open(state_path(), "w"), indent=1)


def _checked_bars(df: pd.DataFrame, now: datetime, interval: int) -> pd.DataFrame:
    """Reject stale/future/invalid observations rather than calling them quiet."""
    if df.empty or "Close" not in df: raise ValueError("no observed closes")
    idx = pd.DatetimeIndex(df.index)
    if idx.tz is None or idx.has_duplicates or not idx.is_monotonic_increasing:
        raise ValueError("bars need ordered unique aware timestamps")
    c = df["Close"].to_numpy(dtype=float)
    if not np.isfinite(c).all() or (c <= 0).any(): raise ValueError("invalid prices")
    age = (pd.Timestamp(now) - idx[-1]).total_seconds()
    if age < 0: raise ValueError("future bar")
    if age > max(300, interval * 120): raise ValueError("stale bars")
    return df


def _move(df: pd.DataFrame, minutes: int) -> tuple[float, float, float] | None:
    """Require the full lookback and a reference within one observed bar interval."""
    c = df["Close"].astype(float)
    if not len(c): return None
    target = c.index[-1] - pd.Timedelta(minutes=minutes); old = c[c.index <= target]
    if not len(old): return None
    steps = c.index.to_series().diff().dropna().dt.total_seconds()
    step = float(steps.median()) if len(steps) else 0
    if step <= 0 or step > 300 or (target - old.index[-1]).total_seconds() > step:
        return None
    # A multi-minute gap anywhere in the requested window is not a complete move.
    window = c.loc[old.index[-1]:]
    if (window.index.to_series().diff().dropna().dt.total_seconds() > 2 * step).any(): return None
    ref, last = float(old.iloc[-1]), float(c.iloc[-1])
    if not np.isfinite([ref, last]).all() or ref <= 0 or last <= 0: return None
    return last, ref, last / ref - 1


def parse_event(uk: str, now: datetime) -> datetime | None:
    """Prefer a full aware ISO time. Legacy labels use the nearest matching year.

    Ambiguous/nonexistent London wall times and incorrect weekdays are rejected.
    """
    if not isinstance(uk, str): return None
    try:
        t = datetime.fromisoformat(uk)
        if t.tzinfo is None or t.utcoffset() is None: return None
        return t.astimezone(UK) if abs((t - now).total_seconds()) <= 8 * 86400 else None
    except ValueError: pass
    candidates = []
    for year in (now.year - 1, now.year, now.year + 1):
        try:
            wall = datetime.strptime(f"{year} {uk}", "%Y %a %d %b %H:%M")
            if wall.strftime("%a") != uk[:3]: continue
            t = wall.replace(tzinfo=UK)
            if t.utcoffset() != t.replace(fold=1).utcoffset(): continue
            if t.astimezone(UTC).astimezone(UK).replace(tzinfo=None) != wall: continue
            candidates.append(t)
        except ValueError: continue
    if not candidates: return None
    t = min(candidates, key=lambda x: abs((x - now).total_seconds()))
    return t if abs((t - now).total_seconds()) <= 8 * 86400 else None


def _session_info(feeds, now: datetime) -> dict | None:
    provider = getattr(feeds, "session_info", None)
    if not callable(provider): return None
    info = provider(now)
    if info is None: return None
    if not isinstance(info, dict) or info.get("date") != now.astimezone(NY).date().isoformat() or not info.get("source"):
        raise ValueError("invalid session calendar metadata")
    if type(info.get("is_session")) is not bool: raise ValueError("invalid session flag")
    if not info["is_session"]: return info
    for key in ("open", "close"):
        t = datetime.fromisoformat(info[key])
        if t.tzinfo is None or t.utcoffset() is None or t.astimezone(NY).date() != now.astimezone(NY).date():
            raise ValueError("invalid session boundary")
    if datetime.fromisoformat(info["close"]) <= datetime.fromisoformat(info["open"]): raise ValueError("invalid session boundaries")
    return info


def write_alert(kind: str, text: str, data: dict, now: datetime) -> dict:
    rec = {"ts_uk": now.astimezone(UK).strftime("%Y-%m-%d %H:%M:%S"), "kind": kind, "text": text, "data": data}
    with open(alerts_path(), "a") as f: f.write(json.dumps(rec, default=str) + "\n")
    with open(log_path(), "a") as f: f.write(f"{rec['ts_uk']} UK ALERT {kind}: {text}\n")
    return rec


# ------------------------------------------------------------------ one pass
def run_once(now: datetime | None = None, feeds: Feeds | None = None) -> dict:
    now = now or datetime.now(UK)
    if now.tzinfo is None or now.utcoffset() is None: raise ValueError("now requires an aware timestamp")
    now = now.astimezone(UK); feeds = feeds or Feeds(); ny = now.astimezone(NY)
    today = ny.strftime("%Y-%m-%d"); st = _load_state(today, now); alerts, notes = [], st.pop("_warnings", []); live = in_session(ny)
    nq = None
    def note(msg): notes.append(msg)
    session = None
    try: session = _session_info(feeds, now)
    except Exception as ex: note(f"session calendar unavailable ({type(ex).__name__}: {str(ex)[:60]})")
    if session is not None:
        live = session["is_session"] and datetime.fromisoformat(session["open"]) <= now < datetime.fromisoformat(session["close"])
    coverage = {"state": "reset_invalid" if notes else "fresh", "session_calendar": "verified" if session is not None else "unverified_clock_window", "calendar": "unavailable", "nq": "not_checked", "noise": "not_checked", "vix": "not_checked", "btc": "not_checked"}

    events, ev_today = [], None
    try:
        events = feeds.events()
        if not isinstance(events, list): raise ValueError("events are not a list")
        parsed = []
        for e in events:
            if not isinstance(e, dict) or not isinstance(e.get("event"), str): raise ValueError("invalid event")
            t = parse_event(e.get("at", e.get("uk")), now)
            if t is None: raise ValueError("invalid or ambiguous event time")
            parsed.append((e, t))
        ev_today = [e for e, t in parsed if t.astimezone(NY).date() == ny.date()]
        coverage["calendar"] = "fresh_provider_list"
        for e, t in parsed:
            mins = (t - now).total_seconds() / 60; key = f"{t.isoformat()}|{e['event']}"
            if 0 <= mins <= EVENT_MINUTES and key not in st["events"]:
                st["events"].append(key); alerts.append(write_alert("event", f"red folder US event in {mins:.0f} minutes at {t:%H:%M} UK: {e['event']} (forecast {e.get('forecast')}, previous {e.get('previous')})", e, now))
    except Exception as ex: note(f"calendar unavailable ({type(ex).__name__}: {str(ex)[:60]})")

    if live:
        try:
            nq = _checked_bars(feeds.bars("NQ=F", "1m"), now, 1); coverage["nq"] = "fresh"; mv = _move(nq, NQ_MINUTES)
            if mv is None: coverage["nq"] = "incomplete_lookback"; note("NQ move unavailable: incomplete 30 minute lookback")
            if mv and abs(mv[2]) > NQ_MOVE:
                last_a = st.get("nq_move"); fresh = last_a is None or (now - datetime.fromisoformat(last_a)).total_seconds() > NQ_MINUTES * 60
                if fresh:
                    st["nq_move"] = now.isoformat(); alerts.append(write_alert("nq_move", f"NQ {100 * mv[2]:+.2f}% in {NQ_MINUTES} minutes ({mv[1]:.2f} to {mv[0]:.2f})", {"last": mv[0], "ref": mv[1], "pct": mv[2]}, now))
        except Exception as ex:
            nq = None; coverage["nq"] = "unavailable"; note(f"NQ bars unavailable ({type(ex).__name__}: {str(ex)[:60]})")
        try:
            lv = feeds.noise_levels(now); i = int((ny - ny.replace(hour=9, minute=30, second=0, microsecond=0)).total_seconds() // 60) - 1; i = min(max(i, 0), 389)
            if lv.get("date") != ny.date().isoformat(): raise ValueError("noise levels date mismatch")
            s = lv["sigma"][i]; px = float(nq["Close"].iloc[-1]) if nq is not None else None
            if s is None or px is None: coverage["noise"] = "unavailable"; note("noise band: no sigma or price yet")
            else:
                if not np.isfinite([s, lv["open"], lv["prev_close"]]).all() or s < 0 or s >= 1 or min(lv["open"], lv["prev_close"]) <= 0: raise ValueError("invalid noise levels")
                coverage["noise"] = "fresh"
                up, dn = max(lv["open"], lv["prev_close"]) * (1 + s), min(lv["open"], lv["prev_close"]) * (1 - s)
                where = "above" if px > up else "below" if px < dn else "inside"
                if where != st["noise"]:
                    if where != "inside": alerts.append(write_alert("noise_band", f"NQ crossed {'above the upper' if where == 'above' else 'below the lower'} noise band: {px:.2f} against {up:.2f} / {dn:.2f}", {"price": px, "upper": up, "lower": dn, "side": where}, now))
                    st["noise"] = where
        except Exception as ex: coverage["noise"] = "unavailable"; note(f"noise band unavailable ({type(ex).__name__}: {str(ex)[:60]})")
        try:
            v, v9 = _checked_bars(feeds.bars("^VIX", "5m"), now, 5), _checked_bars(feeds.bars("^VIX9D", "5m"), now, 5); coverage["vix"] = "fresh"; ratio = float(v9["Close"].iloc[-1]) / float(v["Close"].iloc[-1])
            if ratio > 1 and not st["vix_term"]:
                st["vix_term"] = True; alerts.append(write_alert("vix9d_vix", f"VIX9D/VIX is {ratio:.3f}, above 1 (short term fear above 30 day)", {"ratio": ratio, "vix": float(v["Close"].iloc[-1]), "vix9d": float(v9["Close"].iloc[-1])}, now))
            elif ratio <= 1: st["vix_term"] = False
        except Exception as ex: coverage["vix"] = "unavailable"; note(f"VIX feeds unavailable ({type(ex).__name__}: {str(ex)[:60]})")
        if ODTE_AT <= ny.time() < dtime(14, 35) and not st["odte"]:
            full_session = session is not None and session["is_session"] and datetime.fromisoformat(session["close"]).astimezone(NY).time() >= dtime(16, 0)
            if not full_session: note("0DTE window unavailable: full exchange session unverified or early close")
            elif ev_today is None: note("0DTE window unavailable: calendar coverage unavailable")
            elif coverage["nq"] != "fresh": note("0DTE window unavailable: fresh complete NQ observations required")
            else:
                st["odte"] = True
                if not ev_today: alerts.append(write_alert("odte_window", f"Research 0DTE window is open (14:30 New York, {now:%H:%M} UK); fresh provider calendar has no red folder event listed today", {"events_today": 0, "event_coverage": "provider_list_only", "execution_ready": False}, now))
                else: note(f"0DTE window open but {len(ev_today)} red folder event(s) today, no alert")
    else: note("US session closed: NQ, noise band and VIX checks skipped")

    try:
        b = _checked_bars(feeds.bars("BTC-USD", "5m"), now, 5); coverage["btc"] = "fresh"; mv = _move(b, BTC_MINUTES)
        if mv is None: coverage["btc"] = "incomplete_lookback"; note("BTC move unavailable: incomplete 60 minute lookback")
        if mv and abs(mv[2]) > BTC_MOVE:
            last_a = st.get("btc_move"); fresh = last_a is None or (now - datetime.fromisoformat(last_a)).total_seconds() > BTC_MINUTES * 60
            if fresh: st["btc_move"] = now.isoformat(); alerts.append(write_alert("btc_move", f"BTC {100 * mv[2]:+.2f}% in {BTC_MINUTES} minutes ({mv[1]:.0f} to {mv[0]:.0f})", {"last": mv[0], "ref": mv[1], "pct": mv[2]}, now))
    except Exception as ex: coverage["btc"] = "unavailable"; note(f"BTC bars unavailable ({type(ex).__name__}: {str(ex)[:60]})")

    _save_state(st)
    with open(log_path(), "a") as f: f.write(f"{now:%Y-%m-%d %H:%M:%S} UK pass: {len(alerts)} alerts" + (f"; {'; '.join(notes)}" if notes else "") + "\n")
    return {"time_uk": now.strftime("%Y-%m-%d %H:%M"), "session_open": live, "alerts": alerts, "notes": notes, "coverage": coverage, "monitoring_complete": all(coverage[k] in ("verified", "fresh_provider_list", "fresh") for k in coverage), "execution_ready": False}


def loop() -> int:
    """Poll every 5 minutes until the US session ends. Started by hand only."""
    while True:
        now = datetime.now(UK)
        if now.astimezone(NY).weekday() >= 5 or now.astimezone(NY).time() >= dtime(16, 0): break
        r = run_once(now); print(f"{r['time_uk']} UK: {len(r['alerts'])} alerts; coverage {'complete' if r['monitoring_complete'] else 'INCOMPLETE'}" + (f" ({'; '.join(r['notes'])})" if r["notes"] else ""), flush=True); time.sleep(POLL_SECONDS)
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--loop" in argv: return loop()
    if "--once" not in argv: raise SystemExit("usage: python3 -m algo.watch --once [--now ISO] | --loop")
    now = datetime.fromisoformat(argv[argv.index("--now") + 1]) if "--now" in argv else None
    r = run_once(now)
    print(f"WATCH {r['time_uk']} UK, US session {'open' if r['session_open'] else 'closed'}: {len(r['alerts'])} alerts. Nothing is traded.")
    print("Coverage: " + ("complete" if r["monitoring_complete"] else "INCOMPLETE") + "; " + "; ".join(f"{key}={value}" for key, value in r["coverage"].items()))
    for a in r["alerts"]: print(f"  ALERT {a['kind']}: {a['text']}")
    for n in r["notes"]: print(f"  note: {n}")
    return 0 if r["monitoring_complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
