"""Daily dealer gamma proxy for SPY and QQQ (Round 15, research proxy, paper and shadow only, no orders).

The vault has no open interest, so this is the r15 volume built proxy (run_r15_gamma.py, build_gex): pseudo open interest is the
cumulative traded volume of each contract since its first print, zeroed at expiry; dealers are long calls and short puts;
GEX is in dollars per 1 percent move; the zero gamma level is where GEX crosses zero when spot is re run with each IV held fixed.
It is a proxy, not true dealer positioning. Findings (r15): positive gamma cuts the next day range by about 17 percent (t about -7,
both halves, placebo p 0).

  LSEG_AUTOMATED_OK=1 python3 -m algo.gamma update    pull the new SPY and QQQ option daily bars (small LSEG budget, checked and logged), extend the table.
                                  OPT IN: without LSEG_AUTOMATED_OK=1 no vendor call is made (LSEG's terms for automated use are unresolved, Codex review 2 Oct).
                                  The table then keeps its last cached row, which is stale after 2 business days, and the condor skip fails closed.
  python3 -m algo.gamma show      latest gamma lines
  python3 -m algo.gamma seed      (re)build the table from the r15 csv files and rebuild the contract state from the cached option files

Files (in the data dir): gamma_daily.csv (the table), gamma_state_SPY.parquet and gamma_state_QQQ.parquet (open contract volume as of the last day),
gamma_state.json (last date per symbol), gamma_pull_log.jsonl (one line per pull with the GB used).
The first sign convention day is the CLOSE: the row dated D describes the gamma at the close of D and is used for the session after D only.
"""
from __future__ import annotations
import json, math, os, sys, time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UK, NY = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
OPT = "/Users/brain/lse-edge/options"
GAM = OPT + "/cache/gamma"
SYMS = ("SPY", "QQQ")
COLS = ["date", "symbol", "spot", "gex", "sign", "zero_gamma", "zg_gap_pct", "above_zg", "call_wall", "put_wall", "tot_gamma", "gex_near", "range_pct", "source"]
PULL_CAP_GB = 0.05          # one evening update may use at most this much of the vault quota (the r15 history pull was 0.18 GB in total)
STALE_BDAYS = 2             # a gamma row more than this many business days older than the session is stale and not used (the condor skip then fails closed)
AUTOMATED_ENV = "LSEG_AUTOMATED_OK"     # the daily automated LSEG pull runs only when this environment variable is exactly "1"
BURN_IN = 60                # the proxy needs 60 sessions of volume history before it means anything


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def lseg_automated_ok() -> bool:
    """True only when the person has opted in to automated LSEG use for this run (LSEG_AUTOMATED_OK=1)."""
    return os.environ.get(AUTOMATED_ENV) == "1"


def _bdays(a, b) -> int:
    return int(np.busday_count(pd.Timestamp(a).date(), pd.Timestamp(b).date()))


def table_path() -> str: return os.path.join(data_dir(), "gamma_daily.csv")
def state_path(sym: str) -> str: return os.path.join(data_dir(), f"gamma_state_{sym}.parquet")
def meta_path() -> str: return os.path.join(data_dir(), "gamma_state.json")
def log_path() -> str: return os.path.join(data_dir(), "gamma_pull_log.jsonl")


# ------------------------------------------------------------------ the table
_CACHE: dict = {}


def load() -> pd.DataFrame:
    """The table, cached per path, modification time and size (journals ask for thousands of tags)."""
    p = table_path()
    if not os.path.exists(p): return pd.DataFrame(columns=COLS)
    key = (p, os.path.getmtime(p), os.path.getsize(p))
    if _CACHE.get("key") != key:
        d = pd.read_csv(p); d["date"] = pd.to_datetime(d["date"]); _CACHE["key"], _CACHE["df"] = key, d.sort_values(["symbol", "date"]).reset_index(drop=True)
    return _CACHE["df"]


def _save(d: pd.DataFrame):
    d = d.drop_duplicates(["symbol", "date"], keep="last").sort_values(["symbol", "date"]); os.makedirs(data_dir(), exist_ok=True)
    tmp = table_path() + ".tmp"; d[COLS].to_csv(tmp, index=False, date_format="%Y-%m-%d", float_format="%.6g"); os.replace(tmp, table_path())


def _row(sym, date, spot, gex, zg, call_wall, put_wall, tot, near, rng, source):
    gap = (100 * (spot / zg - 1)) if zg == zg and zg else float("nan")
    return dict(date=pd.Timestamp(date).normalize(), symbol=sym, spot=spot, gex=gex, sign="pos" if gex > 0 else "neg", zero_gamma=zg, zg_gap_pct=gap,
                above_zg=(1 if spot > zg else 0) if zg == zg and zg else float("nan"), call_wall=call_wall, put_wall=put_wall, tot_gamma=tot, gex_near=near, range_pct=rng, source=source)


def seed_from_r15(src_dir: str | None = None) -> pd.DataFrame:
    """Start the table from the r15 daily csv files (research output, read only). The first 60 sessions of each symbol are burn in and dropped."""
    src_dir = src_dir or os.path.join(ROOT, "outputs", "robust"); frames = []
    for s in SYMS:
        p = os.path.join(src_dir, f"r15_gamma_daily_{s}.csv")
        if not os.path.exists(p): continue
        d = pd.read_csv(p, parse_dates=["date"]).sort_values("date").iloc[BURN_IN:]
        for r in d.itertuples():
            frames.append(_row(s, r.date, float(r.S), float(r.gex), float(r.zero_gamma) if r.zero_gamma == r.zero_gamma else float("nan"), float(r.call_wall), float(r.put_wall),
                               float(r.tot_gamma), float(r.gex_near), float((r.h - r.l) / r.c), "r15 csv"))
    out = pd.DataFrame(frames, columns=COLS); _save(out); return out


# ------------------------------------------------------------------ reading it
def latest(sym: str = "QQQ", before=None) -> dict | None:
    """The newest gamma row for sym dated strictly before `before` (a date; default: no limit), as a dict, or None."""
    d = load(); d = d[d.symbol == sym]
    if before is not None: d = d[d.date < pd.Timestamp(before).normalize()]
    return None if d.empty else d.iloc[-1].to_dict()


def valid(r: dict | None) -> bool:
    """A usable row: sign is exactly pos or neg, spot and GEX are finite numbers, and the sign agrees with the GEX. Anything else is not evidence of positive or of negative gamma."""
    try:
        g, s = float(r["gex"]), float(r["spot"])
        return r["sign"] in ("pos", "neg") and math.isfinite(g) and math.isfinite(s) and s > 0 and (g > 0) == (r["sign"] == "pos")
    except (TypeError, ValueError, KeyError):
        return False


def prior_close(sym: str, day) -> dict | None:
    """Gamma at the close before the session `day`: the newest row dated before `day`, None when it is more than STALE_BDAYS business days old (a long gap is stale, not current)
    or when the newest row is invalid (unknown sign, NaN GEX): an unreadable row never counts as positive gamma."""
    r = latest(sym, before=day)
    if r is None or not valid(r): return None
    return r if _bdays(r["date"], day) <= STALE_BDAYS else None


def tag(day=None, sym: str = "QQQ") -> str:
    """'neg', 'pos' or 'na' (no usable row) for the gamma tag on a journal row: the gamma at the prior close before `day` (default today, NY date)."""
    day = day or datetime.now(NY).date(); r = prior_close(sym, day)
    return "na" if r is None else str(r["sign"])


def skip_condor(day, sym: str = "QQQ") -> tuple[bool, str]:
    """(skip, why). The 0DTE condor is skipped when QQQ gamma at the prior close is negative. No usable row is also a skip (fail closed)."""
    r = prior_close(sym, day)
    if r is None:
        raw = latest(sym, before=day)
        if raw is not None and not valid(raw): return True, f"{sym} gamma row dated {pd.Timestamp(raw['date']).date()} is invalid (sign {raw['sign']!r}, GEX {raw['gex']}), cannot rule out negative gamma"
        if raw is not None:
            return True, (f"{sym} gamma row dated {pd.Timestamp(raw['date']).date()} is stale ({_bdays(raw['date'], day)} business days old, limit {STALE_BDAYS}); the automated LSEG pull is "
                          f"{'on' if lseg_automated_ok() else f'off, opt in with {AUTOMATED_ENV}=1'}, cannot rule out negative gamma")
        return True, f"no {sym} gamma row before {day} (table missing), cannot rule out negative gamma"
    if r["sign"] == "neg": return True, f"{sym} gamma negative at the prior close ({pd.Timestamp(r['date']).date()}, GEX {r['gex'] / 1e9:+.1f}bn per 1%)"
    return False, f"{sym} gamma positive at the prior close ({pd.Timestamp(r['date']).date()}, GEX {r['gex'] / 1e9:+.1f}bn per 1%)"


def describe(sym: str, day=None) -> str:
    r = prior_close(sym, day or datetime.now(NY).date())
    if r is None: return f"{sym}: no usable gamma row (missing, invalid or stale; the automated LSEG pull needs {AUTOMATED_ENV}=1)"
    zg = f", zero gamma {r['zero_gamma']:.1f} (spot {r['zg_gap_pct']:+.1f}% {'above' if r['above_zg'] == 1 else 'below'} it)" if r["zero_gamma"] == r["zero_gamma"] else ", no zero gamma crossing in the +/-12% scan"
    return f"{sym} {'POSITIVE' if r['sign'] == 'pos' else 'NEGATIVE'} gamma at the {pd.Timestamp(r['date']):%a %d %b} close (GEX {r['gex'] / 1e9:+.1f}bn per 1%{zg})"


def range_ratio(sym: str = "QQQ") -> dict:
    """Mean next day range in percent after negative and after positive gamma closes, from the table itself (information for the noise band note)."""
    d = load(); d = d[d.symbol == sym].reset_index(drop=True)
    if len(d) < 100: return {}
    nxt = d.range_pct.shift(-1); neg, pos = nxt[d.sign == "neg"].dropna(), nxt[d.sign == "pos"].dropna()
    if len(neg) < 30 or len(pos) < 30: return {}
    return {"neg_pct": round(100 * float(neg.mean()), 2), "pos_pct": round(100 * float(pos.mean()), 2), "ratio": round(float(neg.mean() / pos.mean()), 2), "n_neg": int(len(neg)), "n_pos": int(len(pos))}


def noise_band_note(day=None) -> str:
    """Information only for the pre open brief: gamma and what it implies for the NQ noise band range. Never changes prop sizing."""
    r = prior_close("QQQ", day or datetime.now(NY).date()); rr = range_ratio("QQQ")
    if r is None: return "gamma unavailable, no note (prop sizing is unchanged anyway)"
    neg = r["sign"] == "neg"; fact = f"QQQ next day range averages {rr['neg_pct']}% after negative gamma closes against {rr['pos_pct']}% after positive ones (x{rr['ratio']}, history of this table)" if rr else "range history too short"
    return (f"{describe('QQQ', day)}. {'Negative gamma: moves tend to be larger, so expect a wider day and more band crossings' if neg else 'Positive gamma: moves tend to be dampened, so expect a narrower day'}; {fact}. "
            f"The r15 test of the NQ noise band found +0.12R in negative gamma against +0.03R in positive (difference t about -1.3, not significant). INFORMATION ONLY: prop sizing stays at 1 micro, nothing changes.")


# ------------------------------------------------------------------ the per day computation (port of run_r15_gamma.build_gex, one day at a time)
def _bs_funcs():
    sys.path.insert(0, ROOT)
    import run_r15_gamma as R
    return R.bs_iv, R.bs_gamma


def gex_day(S: float, d, K: np.ndarray, E: np.ndarray, CP: np.ndarray, cum: np.ndarray, ci: np.ndarray, px: np.ndarray, vol: np.ndarray, bs_iv=None, bs_gamma=None) -> dict | None:
    """GEX for one close. K, E (datetime64[D]), CP (+1 call, -1 put), cum are per contract arrays AFTER today's volume was added;
    ci, px, vol are today's prints (contract index, close, volume). Returns None when the day is too thin (fewer than 20 live contracts or 3 usable IV points)."""
    if bs_iv is None: bs_iv, bs_gamma = _bs_funcs()
    d64 = np.datetime64(pd.Timestamp(d).date()); dte = (E - d64).astype("timedelta64[D]").astype(int)
    live = (cum > 0) & (dte >= 1) & (dte <= 45) & (np.abs(K / S - 1) <= 0.20)
    if live.sum() < 20: return None
    tc, te, tcp = K[ci], dte[ci], CP[ci]
    sel = (te >= 1) & (te <= 60) & (px >= 0.05) & (vol >= 1) & (np.abs(tc / S - 1) <= 0.15) & (((tcp > 0) & (tc >= S)) | ((tcp < 0) & (tc < S)))
    iv_obs = np.full(len(ci), np.nan)
    if sel.any(): iv_obs[sel] = bs_iv(px[sel], S, tc[sel], te[sel] / 365.0, tcp[sel])
    good = sel & np.isfinite(iv_obs) & (iv_obs > 0.03) & (iv_obs < 3.5)
    if good.sum() < 3: return None
    ivmed = float(np.median(iv_obs[good])); curves = {}; tc_g, iv_g, ee_g = tc[good], iv_obs[good], E[ci][good]
    for e in np.unique(ee_g):
        m = ee_g == e
        if m.sum() >= 3: o = np.argsort(tc_g[m]); curves[e] = (tc_g[m][o], iv_g[m][o])
    li = np.where(live)[0]; Kl, El, CPl, Tl, OIl = K[li], E[li], CP[li], dte[li] / 365.0, cum[li]
    ivl = np.full(len(li), ivmed)
    for e, (ks, ivs) in curves.items():
        m = El == e
        if m.any(): ivl[m] = np.interp(Kl[m], ks, ivs)
    ivl = np.clip(ivl, 0.05, 3.0); w = CPl * OIl * 100.0 * 0.01; gam0 = bs_gamma(S, Kl, Tl, ivl)
    g_calls = float((gam0 * OIl * 100 * S * S * 0.01)[CPl > 0].sum()); g_puts = float((gam0 * OIl * 100 * S * S * 0.01)[CPl < 0].sum())
    grid = np.linspace(0.88, 1.12, 49); gex_grid = np.array([(bs_gamma(S * gg, Kl, Tl, ivl) * w * (S * gg) ** 2).sum() for gg in grid])
    sg = np.sign(gex_grid); cr = np.where(sg[:-1] * sg[1:] < 0)[0]; zg = float("nan")
    if len(cr):
        lv = [S * (grid[k] + (grid[k + 1] - grid[k]) * (-gex_grid[k]) / (gex_grid[k + 1] - gex_grid[k])) for k in cr]; zg = float(lv[int(np.argmin(np.abs(np.array(lv) - S)))])
    nt = dte[li] <= 5; near = float((gam0 * OIl * 100 * S * S * 0.01 * CPl)[nt].sum()); wc = wp = float("nan")
    if (CPl > 0).any(): wc = float(pd.Series((gam0 * OIl)[CPl > 0]).groupby(Kl[CPl > 0]).sum().idxmax())
    if (CPl < 0).any(): wp = float(pd.Series((gam0 * OIl)[CPl < 0]).groupby(Kl[CPl < 0]).sum().idxmax())
    return dict(gex=g_calls - g_puts, tot=g_calls + g_puts, near=near, zg=zg, call_wall=wc, put_wall=wp, ivmed=ivmed, n_live=int(len(li)))


# ------------------------------------------------------------------ contract state
def _meta() -> dict:
    try: return json.load(open(meta_path()))
    except Exception: return {}


def _save_meta(m: dict): json.dump(m, open(meta_path(), "w"), indent=1)


def build_state_from_cache(sym: str, log=print) -> str:
    """Rebuild the open contract volume state from every cached option file (slow, once). Returns the last date."""
    sys.path.insert(0, ROOT); import run_r15_gamma as R
    x = R.load_opts(sym); last = x.date.max(); log(f"{sym}: {len(x):,} option rows to {last.date()}")
    g = x.groupby("osi").agg(cum=("cumvol", "last"), K=("strike", "last"), E=("expiry", "last"), CP=("cp", "last")).reset_index()
    g = g[g.E > last]; g["E"] = g.E.values.astype("datetime64[D]"); g.to_parquet(state_path(sym)); m = _meta(); m[sym] = str(last.date()); _save_meta(m); return str(last.date())


def _load_state(sym: str) -> pd.DataFrame: return pd.read_parquet(state_path(sym))


def advance_state(sym: str, bars: pd.DataFrame, ohlc: pd.DataFrame, source: str, bs=None) -> tuple[list[dict], pd.DataFrame, str | None]:
    """Add new daily option bars (columns ts, expiry, opt_type, strike, osi, close, volume) on top of the saved state, one session at a time.
    ohlc: daily SPY or QQQ bars with columns o, h, l, c indexed by date (spot is the close). Returns (new table rows, new state, last date)."""
    st = _load_state(sym).copy(); st["E"] = st.E.values.astype("datetime64[D]")
    b = bars.copy(); b["date"] = pd.to_datetime(b["ts"]).dt.tz_convert(None).dt.normalize(); b["expiry"] = pd.to_datetime(b["expiry"])
    b = b.drop_duplicates(["date", "osi"], keep="last"); b["cp"] = np.where(b.opt_type == "C", 1, -1).astype("int8"); b["volume"] = b.volume.astype("float64")
    last = pd.Timestamp(_meta().get(sym)) if _meta().get(sym) else None
    if last is not None: b = b[b.date > last]
    rows, idx = [], {o: i for i, o in enumerate(st.osi)}
    K, E, CP, cum, osis = st.K.to_numpy(float), st.E.to_numpy("datetime64[D]"), st.CP.to_numpy(int), st.cum.to_numpy(float), list(st.osi)
    bs_iv, bs_gamma = bs if bs else _bs_funcs(); done = None
    for d, t in b.sort_values(["date", "osi"]).groupby("date"):
        if d not in ohlc.index: continue
        S = float(ohlc.c.loc[d]); ci = np.empty(len(t), int)
        for j, (o, k, e, cp) in enumerate(zip(t.osi, t.strike, t.expiry, t.cp)):
            if o not in idx:
                idx[o] = len(osis); osis.append(o); K = np.append(K, float(k)); E = np.append(E, np.datetime64(pd.Timestamp(e).date())); CP = np.append(CP, int(cp)); cum = np.append(cum, 0.0)
            ci[j] = idx[o]
        cum[ci] = cum[ci] + t.volume.to_numpy()        # a contract prints once a day, so this is its running total
        r = gex_day(S, d, K, E, CP, cum, ci, t.close.to_numpy(float), t.volume.to_numpy(float), bs_iv, bs_gamma)
        done = d
        if r is None: continue
        rows.append(_row(sym, d, S, r["gex"], r["zg"], r["call_wall"], r["put_wall"], r["tot"], r["near"], float((ohlc.h.loc[d] - ohlc.l.loc[d]) / ohlc.c.loc[d]), source))
    keep = E > np.datetime64((done or last or pd.Timestamp("1970-01-01")).date())
    new = pd.DataFrame({"osi": np.array(osis)[keep], "cum": cum[keep], "K": K[keep], "E": E[keep], "CP": CP[keep]})
    return rows, new, (str(done.date()) if done is not None else None)


# ------------------------------------------------------------------ pulling (small, budget checked, logged)
def _log_pull(rec: dict):
    os.makedirs(data_dir(), exist_ok=True)
    with open(log_path(), "a") as f: f.write(json.dumps(rec) + "\n")


def pull_bars(sym: str, a: str, b: str, log=print) -> tuple[pd.DataFrame | None, float]:
    """Export SPY or QQQ option daily bars a..b from the vault. The queue call returns est_bytes first, so the budget is checked BEFORE the download.
    Returns (frame or None, GB used). Raises RuntimeError if the estimate is over the per update cap or the vault budget."""
    p = f"{GAM}/{sym}_{a}_{b}.parquet"
    if os.path.exists(p): return pd.read_parquet(p), 0.0                     # a cached file is a local read, not a vendor call
    if not lseg_automated_ok(): raise PermissionError(f"automated LSEG pull not authorised: set {AUTOMATED_ENV}=1 to opt in (LSEG's terms for automated use are unresolved)")
    sys.path.insert(0, OPT); sys.path.insert(0, os.path.dirname(OPT)); sys.path.insert(0, ROOT)
    import xport
    from mf import lse_budget
    lse_budget.check(0.01, f"gamma update options 1d {sym} {a}..{b} (pre-check)")
    j = None
    for att in range(3):
        try: j = xport.queue("options", sym, timeframe="1d", start=a, end=b); break
        except Exception as e:
            if getattr(e, "code", None) == 429 and att < 2: time.sleep(20); continue
            raise
    est = float(j.get("est_bytes") or 0) / 1e9
    if est > PULL_CAP_GB: raise RuntimeError(f"gamma pull {sym} {a}..{b} estimates {est:.3f} GB, over the {PULL_CAP_GB} GB cap for one update")
    lse_budget.check(est, f"gamma update options 1d {sym} {a}..{b}")
    r = xport.wait(j["job_id"], timeout=300)
    if r.get("status") != "ready":
        _log_pull({"t": datetime.now(UK).strftime("%Y-%m-%d %H:%M"), "sym": sym, "a": a, "b": b, "status": r.get("status"), "gb": 0.0}); return None, 0.0
    xport.download(j["job_id"], p); gb = float(r.get("bytes") or 0) / 1e9
    _log_pull({"t": datetime.now(UK).strftime("%Y-%m-%d %H:%M"), "sym": sym, "a": a, "b": b, "rows": r.get("rows"), "status": "ready", "est_gb": round(est, 5), "gb": round(gb, 5)})
    log(f"  pulled {sym} {a}..{b}: {r.get('rows')} rows, {gb:.4f} GB"); return pd.read_parquet(p), gb


def yahoo_ohlc(sym: str, start: str) -> pd.DataFrame:
    import yfinance as yf
    d = yf.download(sym, start=start, end=(datetime.now(NY) + timedelta(days=2)).strftime("%Y-%m-%d"), auto_adjust=False, progress=False)
    d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]; d = d[["Open", "High", "Low", "Close"]].dropna(); d.index = pd.to_datetime(d.index).tz_localize(None)
    d.columns = ["o", "h", "l", "c"]; return d


def update(now: datetime | None = None, pull=pull_bars, ohlc=yahoo_ohlc, log=print) -> dict:
    """Evening update: pull whatever sessions are new for SPY and QQQ, extend the table. A failure for one symbol is reported, the other still runs."""
    now = now or datetime.now(UK); out = {"added": {}, "gb": 0.0, "notes": [], "last": {}}
    if not os.path.exists(table_path()): seed_from_r15()
    meta = _meta()
    if pull is pull_bars and not lseg_automated_ok():       # opt in: no vendor call at all, the cached table stands (stale after 2 business days, the condor skip fails closed)
        for sym in SYMS: out["added"][sym] = 0; out["last"][sym] = meta.get(sym, "")
        out["notes"].append(f"automated LSEG pull is OFF ({AUTOMATED_ENV}=1 not set): no vendor call made, using the last cached rows, stale after {STALE_BDAYS} business days")
        try:
            lines = open(log_path()).read().splitlines() if os.path.exists(log_path()) else []; day = f"{now:%Y-%m-%d}"
            if not any(f'"status": "skipped_not_opted_in"' in ln and f'"t": "{day}' in ln for ln in lines[-20:]):
                _log_pull({"t": now.strftime("%Y-%m-%d %H:%M"), "status": "skipped_not_opted_in", "gb": 0.0, "last": out["last"], "why": f"{AUTOMATED_ENV} not set; LSEG terms for automated use unresolved"})
        except OSError: pass
        return out
    for sym in SYMS:
        try:
            if sym not in meta or not os.path.exists(state_path(sym)):
                log(f"  {sym}: building the contract state from the cached option files (one time)"); build_state_from_cache(sym, log); meta = _meta()
            n_ny = now.astimezone(NY); done_day = n_ny.date() if (n_ny.weekday() >= 5 or n_ny.hour * 60 + n_ny.minute >= 16 * 60 + 20) else (n_ny - timedelta(days=1)).date()   # never ask for a session that is still trading
            last = pd.Timestamp(meta[sym]); a = (last + pd.Timedelta(days=1)).strftime("%Y-%m-%d"); b = done_day.strftime("%Y-%m-%d")
            if a > b: out["added"][sym] = 0; out["last"][sym] = str(last.date()); continue
            bars, gb = pull(sym, a, b, log); out["gb"] += gb
            if bars is None or not len(bars): out["added"][sym] = 0; out["last"][sym] = str(last.date()); out["notes"].append(f"{sym}: no new option bars for {a}..{b} yet"); continue
            px = ohlc(sym, (last - pd.Timedelta(days=5)).strftime("%Y-%m-%d"))
            rows, st, done = advance_state(sym, bars, px, f"update {now:%Y-%m-%d}")
            if done is None: out["added"][sym] = 0; out["last"][sym] = str(last.date()); out["notes"].append(f"{sym}: bars had no new session with a price"); continue
            st.to_parquet(state_path(sym)); m = _meta(); m[sym] = done; _save_meta(m)
            if rows: _save(pd.concat([load(), pd.DataFrame(rows, columns=COLS)], ignore_index=True))
            out["added"][sym] = len(rows); out["last"][sym] = done
        except Exception as e:
            out["added"][sym] = 0; out["notes"].append(f"{sym}: {type(e).__name__}: {str(e)[:140]}")
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv; cmd = argv[0] if argv else "show"
    if cmd == "seed":
        n = len(seed_from_r15()); print(f"table seeded with {n} rows from the r15 csv files")
        for s in SYMS: print(f"state {s}: last date {build_state_from_cache(s)}")
        return 0
    if cmd == "update":
        r = update(); print(f"gamma update: added {r['added']}, last dates {r['last']}, {r['gb']:.4f} GB pulled" + (f"; notes: {'; '.join(r['notes'])}" if r["notes"] else ""))
        for s in SYMS: print(" ", describe(s))
        return 0
    for s in SYMS: print(describe(s))
    print(noise_band_note()); return 0


if __name__ == "__main__":
    sys.exit(main())
