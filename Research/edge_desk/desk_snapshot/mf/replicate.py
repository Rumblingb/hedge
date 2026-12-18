"""Replicate documented prop firm winners' methods on raw NQ minute data.

Methods come from the Luna case brief (23 September 2026):
  A  JadeCap: NY session liquidity sweep of prior day, Asia or London high/low,
     then a 5 minute structure shift, stop past the sweep, target opposite level
  B  Kane "Lab Model": sweep of the 06:00 to 10:00 candle, NQ vs ES divergence,
     inverse fair value gap entry, target the candle midpoint, breakeven at half
  C  Okala: reaction at NQ prices ending in 20 or 80, fixed 10 point stop,
     half off at +15 then breakeven, rest to the next level
Anything the sources leave vague is marked [interp] and fixed BEFORE testing.

Data: London Strategic Edge NQ.F one minute bars, RAW front month prices
(verified against known prints: 11,948.75 on 10 March 2023). The local NQ file
used for earlier intraday work is back adjusted by up to 2,787 points, which is
harmless for moves inside a session but makes round number levels meaningless,
so it is NOT used here.

Fills are conservative: entry at the next minute's open, one tick slip each
way, commission of an MNQ round turn, and when a stop and a target sit inside
the same minute the stop is assumed to have filled first.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

TICK = 0.25
COST_PTS = 1.22 / 2.0 + 2 * TICK       # MNQ round turn in points, plus a tick each side
NY = "America/New_York"


def load_nq(path="cache/lse/NQ.F_1m_full.parquet") -> pd.DataFrame:
    d = pd.read_parquet(path)
    d.columns = [c.lower() for c in d.columns]
    d["ts"] = pd.to_datetime(d["ts"], utc=True)
    d = d.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)
    et = d["ts"].dt.tz_convert(NY)
    d["et_date"] = et.dt.date
    d["mod"] = et.dt.hour * 60 + et.dt.minute     # minute of day, New York
    return d


def third_friday(y, m):
    t = pd.Timestamp(year=y, month=m, day=1)
    return t + pd.Timedelta(days=(4 - t.dayofweek) % 7 + 14)


def roll_window_days(years) -> set:
    """Days around the quarterly equity roll, when the raw front month series
    jumps between contracts. Prior day levels are unreliable across them."""
    out = set()
    for y in years:
        for m in (3, 6, 9, 12):
            f = third_friday(y, m)
            for k in range(-5, 2):
                out.add((f + pd.Timedelta(days=k)).date())
    return out


def resample(b: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """Aggregate one minute bars to N minute bars on the New York clock."""
    g = (b["mod"] // minutes) * minutes
    agg = b.groupby(g).agg(open=("open", "first"), high=("high", "max"),
                           low=("low", "min"), close=("close", "last"),
                           i_last=("i", "last"))
    agg.index.name = "start_mod"
    return agg.reset_index()


def walk(day1m: pd.DataFrame, start_i: int, side: int, entry: float, stop: float,
         target: float | None, be_at: float | None = None, exit_mod: int = 955):
    """Walk minute bars from start_i. Returns (exit_price, reason, exit_i).
    Stop is checked before target inside the same minute."""
    hi = day1m["high"].to_numpy(); lo = day1m["low"].to_numpy()
    cl = day1m["close"].to_numpy(); md = day1m["mod"].to_numpy()
    s = stop
    for k in range(start_i, len(day1m)):
        if md[k] >= exit_mod:
            return cl[k], "time", k
        if side > 0:
            if lo[k] <= s:
                return s - TICK, ("breakeven" if s >= entry else "stop"), k
            if target is not None and hi[k] >= target:
                return target, "target", k
            if be_at is not None and hi[k] >= be_at:
                s = max(s, entry)
        else:
            if hi[k] >= s:
                return s + TICK, ("breakeven" if s <= entry else "stop"), k
            if target is not None and lo[k] <= target:
                return target, "target", k
            if be_at is not None and lo[k] <= be_at:
                s = min(s, entry)
    return cl[-1], "eod", len(day1m) - 1


def _trade(date, method, side, entry, stop, exit_px, reason, t_mod, extra=None):
    risk = abs(entry - stop)
    pnl = side * (exit_px - entry) - COST_PTS
    r = {"date": date, "method": method, "side": side, "entry": entry, "stop": stop,
         "exit": exit_px, "reason": reason, "entry_mod": t_mod, "risk_pts": risk,
         "pnl_pts": pnl, "R": pnl / risk if risk > 0 else np.nan}
    if extra:
        r.update(extra)
    return r


# ------------------------------------------------------------------- A -----
def method_a(days: dict, prev: dict, asia: dict, lon: dict, skip: set,
             exit_mode: str = "target", max_trades=2, max_losses=2):
    """JadeCap liquidity sweep reversal. [interp] swing reference is the lowest
    low (or highest high) of the three 5 minute bars before the sweep; the
    structure shift must close through it within six bars (30 minutes)."""
    out = []
    for d, b in days.items():
        if d in skip or d not in prev:
            continue
        rth = b[(b["mod"] >= 570) & (b["mod"] < 960)].reset_index(drop=True)
        if len(rth) < 300:
            continue
        rth["i"] = np.arange(len(rth))
        f5 = resample(rth[rth["mod"] < 690], 5)            # signals 09:30 to 11:30
        highs = [x for x in (prev[d][0], asia.get(d, (None, None))[0],
                             lon.get(d, (None, None))[0]) if x is not None]
        lows = [x for x in (prev[d][1], asia.get(d, (None, None))[1],
                            lon.get(d, (None, None))[1]) if x is not None]
        n_tr = n_loss = 0
        busy_until = -1
        for s in range(3, len(f5) - 1):
            if n_tr >= max_trades or n_loss >= max_losses:
                break
            bar = f5.iloc[s]
            for side, levels in ((-1, highs), (1, lows)):
                swept = [L for L in levels if (side < 0 and bar.high >= L + TICK and bar.close < L)
                         or (side > 0 and bar.low <= L - TICK and bar.close > L)]
                if not swept:
                    continue
                ref = (f5.low.iloc[s - 3:s].min() if side < 0 else f5.high.iloc[s - 3:s].max())
                extreme = bar.high if side < 0 else bar.low
                for k in range(s + 1, min(s + 7, len(f5))):
                    kb = f5.iloc[k]
                    extreme = max(extreme, kb.high) if side < 0 else min(extreme, kb.low)
                    if (side < 0 and kb.close < ref) or (side > 0 and kb.close > ref):
                        ei = int(kb.i_last) + 1
                        if ei <= busy_until or ei >= len(rth):
                            break
                        entry = float(rth.open.iloc[ei])
                        stop = extreme + TICK if side < 0 else extreme - TICK
                        risk = abs(entry - stop)
                        if risk < 5 or risk > 80:
                            break
                        tgt = None
                        if exit_mode == "target":
                            opp = [L for L in (lows if side < 0 else highs)
                                   if (side < 0 and L < entry - 2 * risk) or
                                      (side > 0 and L > entry + 2 * risk)]
                            tgt = (max(opp) if side < 0 else min(opp)) if opp else \
                                entry + side * 2 * risk
                        px, why, xi = walk(rth, ei, side, entry, stop, tgt)
                        t = _trade(d, "A" + ("" if exit_mode == "target" else "_close"),
                                   side, entry, stop, px, why, int(rth["mod"].iloc[ei]))
                        out.append(t)
                        n_tr += 1; n_loss += int(t["pnl_pts"] < 0); busy_until = xi
                        break
                if n_tr >= max_trades or n_loss >= max_losses:
                    break
    return pd.DataFrame(out)


# ------------------------------------------------------------------- B -----
def method_b(days: dict, es_days: dict | None, use_smt=True, max_trades=2):
    """Kane Lab Model. [interp] inverse FVG = a 3 minute close through the
    near edge of the most recent same direction three bar gap formed after
    10:00. Stop after the first win."""
    out = []
    for d, b in days.items():
        pre = b[(b["mod"] >= 360) & (b["mod"] < 600)]
        win = b[(b["mod"] >= 600) & (b["mod"] < 960)].reset_index(drop=True)
        if len(pre) < 200 or len(win) < 300:
            continue
        H, L = pre.high.max(), pre.low.min()
        mid = (H + L) / 2
        es_ok = True
        if use_smt:
            if es_days is None or d not in es_days:
                continue
            e = es_days[d]
            epre = e[(e["mod"] >= 360) & (e["mod"] < 600)]
            ewin = e[(e["mod"] >= 600) & (e["mod"] < 780)]
            if len(epre) < 200 or len(ewin) < 100:
                continue
            eH, eL = epre.high.max(), epre.low.min()
            es_hi = ewin.set_index("mod")["high"].cummax()
            es_lo = ewin.set_index("mod")["low"].cummin()
        win["i"] = np.arange(len(win))
        f3 = resample(win[win["mod"] < 780], 3)
        n_tr = 0; won = False; busy = -1
        nq_hi = nq_lo = None
        for k in range(2, len(f3)):
            if n_tr >= max_trades or won:
                break
            bk = f3.iloc[k]
            nq_hi = bk.high if nq_hi is None else max(nq_hi, bk.high)
            nq_lo = bk.low if nq_lo is None else min(nq_lo, bk.low)
            for side in (-1, 1):
                swept = (nq_hi > H) if side < 0 else (nq_lo < L)
                if not swept:
                    continue
                if use_smt:
                    m = int(bk.start_mod) + 2
                    if side < 0:
                        es_now = es_hi[es_hi.index <= m]
                        if len(es_now) == 0 or es_now.iloc[-1] > eH:
                            continue
                    else:
                        es_now = es_lo[es_lo.index <= m]
                        if len(es_now) == 0 or es_now.iloc[-1] < eL:
                            continue
                # most recent same direction FVG before bar k
                edge = None
                for j in range(k - 1, 1, -1):
                    a, c = f3.iloc[j - 2], f3.iloc[j]
                    if side < 0 and a.high < c.low:
                        edge = a.high; break
                    if side > 0 and a.low > c.high:
                        edge = a.low; break
                if edge is None:
                    continue
                if (side < 0 and bk.close < edge) or (side > 0 and bk.close > edge):
                    ei = int(bk.i_last) + 1
                    if ei <= busy or ei >= len(win):
                        continue
                    entry = float(win.open.iloc[ei])
                    stop = (nq_hi + TICK) if side < 0 else (nq_lo - TICK)
                    if (side < 0 and mid >= entry) or (side > 0 and mid <= entry):
                        continue
                    risk = abs(entry - stop)
                    if risk < 4 or risk > 80:
                        continue
                    be = entry + side * abs(mid - entry) / 2
                    px, why, xi = walk(win, ei, side, entry, stop, mid, be_at=be)
                    t = _trade(d, "B" + ("" if use_smt else "_noSMT"), side, entry, stop,
                               px, why, int(win["mod"].iloc[ei]))
                    out.append(t)
                    n_tr += 1; won = t["pnl_pts"] > 0; busy = xi
                    break
    return pd.DataFrame(out)


# ------------------------------------------------------------------- C -----
def method_c(days: dict, max_trades=3, max_losses=2):
    """Okala 80/20. [interp] 3 minute bars stand in for 200 second bars; a touch
    is a bar reaching within 3 points of the level and not more than 5 through
    it; confirmation is the next bar closing back beyond the level and beyond the
    touch bar's extreme. Half off at +15 then breakeven, rest to the next level."""
    out = []
    for d, b in days.items():
        rth = b[(b["mod"] >= 570) & (b["mod"] < 960)].reset_index(drop=True)
        if len(rth) < 300:
            continue
        rth["i"] = np.arange(len(rth))
        f3 = resample(rth[rth["mod"] < 690], 3)
        n_tr = n_loss = 0; busy = -1
        for k in range(1, len(f3) - 1):
            if n_tr >= max_trades or n_loss >= max_losses:
                break
            t0, t1 = f3.iloc[k], f3.iloc[k + 1]
            base = np.floor(t0.close / 100) * 100
            levels = [base - 80, base - 20, base + 20, base + 80, base + 120]
            done = False
            for lv in levels:
                long_ok = (t0.low <= lv + 3 and t0.low >= lv - 5 and
                           t1.close > lv and t1.close > t0.high)
                short_ok = (t0.high >= lv - 3 and t0.high <= lv + 5 and
                            t1.close < lv and t1.close < t0.low)
                for side, ok in ((1, long_ok), (-1, short_ok)):
                    if not ok:
                        continue
                    ei = int(t1.i_last) + 1
                    if ei <= busy or ei >= len(rth):
                        continue
                    entry = float(rth.open.iloc[ei])
                    stop = entry - side * 10
                    nxt = lv + side * (40 if (lv % 100) in (20, -80) and side > 0 else 60) \
                        if False else None
                    # next 20/80 level beyond entry in the trade direction
                    cands = sorted({base + o for o in (-180, -120, -80, -20, 20, 80, 120, 180)})
                    beyond = [x for x in cands if (side > 0 and x > entry + 15) or
                              (side < 0 and x < entry - 15)]
                    runner = (min(beyond) if side > 0 else max(beyond)) if beyond else \
                        entry + side * 30
                    p1, w1, x1 = walk(rth, ei, side, entry, stop, entry + side * 15)
                    if w1 == "target":
                        p2, w2, x2 = walk(rth, x1 + 1, side, entry, entry, runner) \
                            if x1 + 1 < len(rth) else (p1, "eod", x1)
                    else:
                        p2, w2, x2 = p1, w1, x1
                    pnl = 0.5 * side * (p1 - entry) + 0.5 * side * (p2 - entry) - COST_PTS
                    out.append({"date": d, "method": "C", "side": side, "entry": entry,
                                "stop": stop, "exit": p2, "reason": f"{w1}/{w2}",
                                "entry_mod": int(rth["mod"].iloc[ei]), "risk_pts": 10.0,
                                "pnl_pts": pnl, "R": pnl / 10.0})
                    n_tr += 1; n_loss += int(pnl < 0); busy = max(x1, x2); done = True
                    break
                if done:
                    break
    return pd.DataFrame(out)


# --------------------------------------------------------------- helpers ---
def day_maps(d: pd.DataFrame):
    """Per day frames plus the reference levels each method needs."""
    days = {k: g.reset_index(drop=True) for k, g in d.groupby("et_date")}
    keys = sorted(days)
    prev, asia, lon = {}, {}, {}
    last_rth = None
    for i, k in enumerate(keys):
        g = days[k]
        if last_rth is not None:
            prev[k] = last_rth
        r = g[(g["mod"] >= 570) & (g["mod"] < 960)]
        if len(r) > 300:
            last_rth = (r.high.max(), r.low.min())
        ln = g[(g["mod"] >= 120) & (g["mod"] < 300)]
        if len(ln) > 100:
            lon[k] = (ln.high.max(), ln.low.min())
        if i > 0:
            pg = days[keys[i - 1]]
            a = pg[(pg["mod"] >= 1200)]
            if len(a) > 100:
                asia[k] = (a.high.max(), a.low.min())
    return days, prev, asia, lon


def random_direction(trades: pd.DataFrame, days: dict, n_seeds=40, seed=0) -> np.ndarray:
    """Zero skill control: same entry minute and same stop distance, direction
    by coin flip, target at the same R multiple the real trade aimed for.
    Returns the mean points per trade for each seed."""
    rng = np.random.default_rng(seed)
    res = []
    rows = trades.to_dict("records")
    for _ in range(n_seeds):
        tot = []
        for r in rows:
            b = days[r["date"]]
            b = b.reset_index(drop=True)
            idx = np.searchsorted(b["mod"].to_numpy(), r["entry_mod"])
            if idx >= len(b):
                continue
            side = rng.choice([-1, 1])
            entry = float(b.open.iloc[idx]); risk = r["risk_pts"]
            stop = entry - side * risk
            tgt = entry + side * 2 * risk
            px, why, _ = walk(b, idx, side, entry, stop, tgt)
            tot.append(side * (px - entry) - COST_PTS)
        res.append(np.mean(tot) if tot else np.nan)
    return np.array(res)
