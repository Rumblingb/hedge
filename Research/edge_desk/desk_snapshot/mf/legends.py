"""Replicate traders with VERIFIED records, using the rules they published.

Sources (research brief, 24 September 2026): Crabel 1990 book, Williams
"Long-Term Secrets to Short-Term Trading", Unger "Weekly Factor" (S&C Sep 2023),
Raschke/Connors "Street Smarts", Zarattini & Aziz 2023 (5 min ORB) and
Zarattini, Aziz & Barbon 2024 (noise area momentum), Turtle rules (Faith),
Clenow "Following the Trend", Seykota teaching system, Carver EWMAC,
Connors RSI(2), Paul Tudor Jones 200 day rule.

Every parameter is taken from the source. Where the source is vague the choice
is marked [interp] and was fixed BEFORE any result was seen. Nothing is tuned.

INTRADAY (raw LSE NQ.F one minute bars, New York regular session 09:30 to
16:00, flat by 15:55 so every trade is legal at Topstep):
  fills: stop orders fill at the level, or at the bar open if price gapped
  through; stop losses fill one tick worse; entry minute stops count as hit;
  targets never fill in the entry minute; cost COST_PTS per round turn.

DAILY (19 CME markets, 2000 to 2025, close only panel): signals use the
cumulative one contract dollar P&L as the price series, which is roll safe and
works for yield based bond contracts. True range is not available, so ATR and
Turtle N are the average absolute daily dollar move [interp]. Trades enter at
the signal day's close [interp; the sources use next open or stops].
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from mf.replicate import TICK, COST_PTS

RTH0, RTH1, FLAT = 570, 960, 955


# ================================================================ intraday ==
def rth_days(nq: pd.DataFrame):
    r = nq[(nq["mod"] >= RTH0) & (nq["mod"] < RTH1)]
    days, rows = {}, []
    for d, g in r.groupby("et_date", sort=True):
        if len(g) < 300:
            continue
        a = {k: g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")}
        a["mod"] = g["mod"].to_numpy(int)
        days[d] = a
        rows.append((d, a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]))
    daily = pd.DataFrame(rows, columns=["date", "o", "h", "l", "c"]).set_index("date")
    daily["rng"] = daily.h - daily.l
    return days, daily


def _exit_walk(a, k0, side, entry, stop, target=None, check_entry_bar=True,
               review_after=None):
    """Walk from minute k0 (the entry minute). Returns (exit_px, reason, k)."""
    hi, lo, op, cl, md = a["high"], a["low"], a["open"], a["close"], a["mod"]
    m0 = md[k0]
    for k in range(k0, len(md)):
        if md[k] >= FLAT:
            return op[k], "time", k
        first = k == k0
        if stop is not None and (check_entry_bar or not first):
            if side > 0 and lo[k] <= stop:
                return min(stop, op[k] if not first else stop) - TICK, "stop", k
            if side < 0 and hi[k] >= stop:
                return max(stop, op[k] if not first else stop) + TICK, "stop", k
        if target is not None and not first:
            if side > 0 and hi[k] >= target:
                return max(target, op[k]), "target", k
            if side < 0 and lo[k] <= target:
                return min(target, op[k]), "target", k
        if review_after is not None and md[k] - m0 >= review_after:
            # Crabel: a good breakout works quickly. After the review time a
            # losing trade is closed, a winning one has its stop moved to entry.
            if side * (cl[k] - entry) <= 0:
                return cl[k], "review", k
            stop = entry
            review_after = None
    return cl[-1], "eod", len(md) - 1


def _bracket(a, buy, sell, start_mod, end_mod, stop_fn, target_R=None,
             review_after=None):
    """Two resting stop orders; the first one hit is the trade (one per day)."""
    hi, lo, op, md = a["high"], a["low"], a["open"], a["mod"]
    for k in range(len(md)):
        if md[k] < start_mod:
            continue
        if md[k] >= end_mod:
            return None
        hb = buy is not None and hi[k] >= buy
        hs = sell is not None and lo[k] <= sell
        if not (hb or hs):
            continue
        if hb and hs:                      # both in one minute: nearer the open went first
            hb = abs(buy - op[k]) <= abs(op[k] - sell)
            hs = not hb
        side = 1 if hb else -1
        entry = max(buy, op[k]) if side > 0 else min(sell, op[k])
        stop = stop_fn(side, entry)
        tgt = None
        if target_R is not None and stop is not None:
            tgt = entry + side * target_R * abs(entry - stop)
        px, why, kx = _exit_walk(a, k, side, entry, stop, tgt, review_after=review_after)
        return side, entry, stop, px, why, int(md[k])
    return None


def _rec(d, name, res, risk_nominal):
    side, entry, stop, px, why, m = res
    risk = abs(entry - stop) if stop is not None else risk_nominal
    return {"date": d, "method": name, "side": side, "entry": entry, "exit": px,
            "pnl_pts": side * (px - entry) - COST_PTS, "gross_pts": side * (px - entry),
            "risk_pts": max(risk, 2.0), "reason": why, "mod": m}


def _prep(daily: pd.DataFrame) -> pd.DataFrame:
    x = daily.copy()
    near = np.minimum(x.h - x.o, x.o - x.l)
    x["stretch"] = near.rolling(10).mean().shift(1)        # Crabel stretch, prior 10 days
    x["prng"] = x.rng.shift(1)
    x["ph"], x["pl"], x["pc"], x["po"] = x.h.shift(1), x.l.shift(1), x.c.shift(1), x.o.shift(1)
    x["arng10"] = x.rng.rolling(10).mean().shift(1)
    r = x.rng
    x["nr7"] = (r < r.rolling(6).min().shift(1)).shift(1).fillna(False)   # yesterday NR7
    x["nr4"] = (r < r.rolling(3).min().shift(1)).shift(1).fillna(False)
    x["inside"] = ((x.h < x.h.shift(1)) & (x.l > x.l.shift(1))).shift(1).fillna(False)
    # Unger weekly factor: last 5 sessions, known before today's open
    x["o5"] = x.o.shift(5)
    x["h5"] = x.h.rolling(5).max().shift(1)
    x["l5"] = x.l.rolling(5).min().shift(1)
    x["dow"] = pd.to_datetime(x.index).dayofweek
    return x


def crabel_orb(days, daily, skip, setup="all"):
    """Crabel: buy stop at open + stretch, sell stop at open - stretch, the
    opposite order is the stop, exit on the close. Book: move to breakeven
    within about an hour [interp: at 60 minutes close it if losing, else stop
    to entry]. Setups: all days, NR7, NR4, inside day (the prior day)."""
    x = _prep(daily); out = []
    for d, a in days.items():
        if d in skip or d not in x.index:
            continue
        r = x.loc[d]
        if not np.isfinite(r.stretch) or (setup != "all" and not r[setup]):
            continue
        o = a["open"][0]
        b, s = o + r.stretch, o - r.stretch
        res = _bracket(a, b, s, RTH0 + 1, FLAT, lambda side, e: s if side > 0 else b,
                       review_after=60)
        if res:
            out.append(_rec(d, f"Crabel ORB {setup}", res, None))
    return pd.DataFrame(out)


def williams_vb(days, daily, skip, dow=False):
    """Williams S&P volatility breakout: buy at open + 40% of yesterday's range,
    sell at open - 200%. Stop 50% of yesterday's range (his bond version)
    [interp for S&P]. Exit on the close (his bailout exit holds overnight,
    which Topstep does not allow). dow=True: buys Mon to Wed, sells Thu only."""
    x = _prep(daily); out = []
    for d, a in days.items():
        if d in skip or d not in x.index:
            continue
        r = x.loc[d]
        if not np.isfinite(r.prng) or r.prng <= 0:
            continue
        o = a["open"][0]
        b = o + 0.4 * r.prng
        s = o - 2.0 * r.prng
        if dow:
            b = b if r.dow in (0, 1, 2) else None
            s = s if r.dow == 3 else None
            if b is None and s is None:
                continue
        R = r.prng
        res = _bracket(a, b, s, RTH0 + 1, FLAT, lambda side, e: e - side * 0.5 * R)
        if res:
            out.append(_rec(d, "Williams VB" + (" day filter" if dow else ""), res, None))
    return pd.DataFrame(out)


def williams_oops(days, daily, skip):
    """Oops: open gaps below yesterday's low, buy stop at yesterday's low (mirror
    for shorts). Stop 50% of yesterday's range [interp], exit on the close."""
    x = _prep(daily); out = []
    for d, a in days.items():
        if d in skip or d not in x.index:
            continue
        r = x.loc[d]
        o = a["open"][0]
        if not np.isfinite(r.prng):
            continue
        b = r.pl if o < r.pl else None
        s = r.ph if o > r.ph else None
        if b is None and s is None:
            continue
        R = r.prng
        res = _bracket(a, b, s, RTH0 + 1, FLAT, lambda side, e: e - side * 0.5 * R)
        if res:
            out.append(_rec(d, "Williams Oops", res, None))
    return pd.DataFrame(out)


def unger_weekly(days, daily, skip, rf=0.8):
    """Unger Weekly Factor: trade only if |open 5 sessions ago - last close| <
    rf x (5 session high - low) [rf 0.8, top of his 0.5 to 0.8 examples].
    Buy stop at yesterday's high, sell stop at yesterday's low, entries from
    the second 5 minute bar, exit on the close, no stop (as published).
    Nominal risk for sizing: half the 10 day average range [interp]."""
    x = _prep(daily); out = []
    for d, a in days.items():
        if d in skip or d not in x.index:
            continue
        r = x.loc[d]
        if not np.isfinite(r.o5) or not np.isfinite(r.arng10):
            continue
        if abs(r.o5 - r.pc) >= rf * (r.h5 - r.l5):
            continue
        res = _bracket(a, r.ph, r.pl, RTH0 + 5, FLAT, lambda side, e: None)
        if res:
            out.append(_rec(d, "Unger weekly factor", res, 0.5 * r.arng10))
    return pd.DataFrame(out)


def raschke_8020(days, daily, skip):
    """Raschke 80-20: yesterday opened in the top 20% of its range and closed in
    the bottom 20%. Today must trade below yesterday's low by 5 to 15 S&P ticks
    [interp: at least 5% of yesterday's range], then a buy stop at yesterday's
    low. Stop one tick under today's low at entry, exit on the close. Mirror
    for shorts."""
    x = _prep(daily); out = []
    for d, a in days.items():
        if d in skip or d not in x.index:
            continue
        r = x.loc[d]
        if not np.isfinite(r.prng) or r.prng <= 0:
            continue
        opos = (r.po - r.pl) / r.prng
        cpos = (r.pc - r.pl) / r.prng
        if opos >= 0.8 and cpos <= 0.2:
            side, lvl = 1, r.pl
        elif opos <= 0.2 and cpos >= 0.8:
            side, lvl = -1, r.ph
        else:
            continue
        thr = 0.05 * r.prng
        hi, lo, op, md = a["high"], a["low"], a["open"], a["mod"]
        armed = False; ext = None
        for k in range(len(md)):
            if md[k] >= FLAT:
                break
            if not armed:
                if (side > 0 and lo[k] <= lvl - thr) or (side < 0 and hi[k] >= lvl + thr):
                    armed = True
                    ext = lo[:k + 1].min() if side > 0 else hi[:k + 1].max()
                continue
            ext = min(ext, lo[k]) if side > 0 else max(ext, hi[k])
            if (side > 0 and hi[k] >= lvl) or (side < 0 and lo[k] <= lvl):
                entry = max(lvl, op[k]) if side > 0 else min(lvl, op[k])
                stop = ext - side * TICK
                px, why, _ = _exit_walk(a, k, side, entry, stop)
                out.append(_rec(d, "Raschke 80-20", (side, entry, stop, px, why, int(md[k])), None))
                break
    return pd.DataFrame(out)


def orb5(days, daily, skip):
    """Zarattini & Aziz 2023: trade in the direction of the first 5 minute bar,
    enter at the 09:35 open, stop at the bar's opposite extreme, target 10R,
    exit on the close. Skip a flat first bar."""
    out = []
    for d, a in days.items():
        if d in skip:
            continue
        md = a["mod"]
        f = md < RTH0 + 5
        if f.sum() < 4:
            continue
        o5, c5 = a["open"][f][0], a["close"][f][-1]
        h5, l5 = a["high"][f].max(), a["low"][f].min()
        if c5 == o5:
            continue
        side = 1 if c5 > o5 else -1
        k = int(np.argmax(~f))
        entry = a["open"][k]
        stop = l5 - TICK if side > 0 else h5 + TICK
        if side * (entry - stop) <= 0:
            continue
        tgt = entry + side * 10 * abs(entry - stop)
        px, why, _ = _exit_walk(a, k, side, entry, stop, tgt)
        out.append(_rec(d, "Zarattini 5 min ORB", (side, entry, stop, px, why, int(md[k])), None))
    return pd.DataFrame(out)


def noise_area(days, daily, skip, lookback=14):
    """Zarattini, Aziz & Barbon 2024. sigma(t) = average over the last 14 days of
    |price at minute t / open - 1|. Upper band max(open, prior close) x (1 +
    sigma), lower band min(open, prior close) x (1 - sigma). Checked every half
    hour from 10:00 to 15:30 on the prior minute's close, filled at the next
    open: go long above the upper band, short below the lower band; a long
    exits below max(upper band, VWAP), a short above min(lower band, VWAP).
    Flat at 15:55. Nominal risk for sizing: sigma x open at entry."""
    grid = np.arange(RTH0, RTH1)
    dates = list(days.keys())
    mv = {}
    for d in dates:
        a = days[d]
        s = pd.Series(a["close"], index=a["mod"]).reindex(grid).ffill()
        mv[d] = np.abs(s.to_numpy() / a["open"][0] - 1.0)
    M = np.vstack([mv[d] for d in dates])
    x = _prep(daily)
    checks = np.arange(600, 931, 30)
    out = []
    for j, d in enumerate(dates):
        if j < lookback or d in skip or d not in x.index:
            continue
        sig = np.nanmean(M[j - lookback:j], axis=0)
        a = days[d]
        o = a["open"][0]; pc = x.loc[d, "pc"]
        if not np.isfinite(pc):
            continue
        up_b, dn_b = max(o, pc), min(o, pc)
        md, op, cl = a["mod"], a["open"], a["close"]
        tp = (a["high"] + a["low"] + cl) / 3
        vw = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
        idx = {m: i for i, m in enumerate(md)}
        pos, entry, e_mod, risk = 0, 0.0, 0, 0.0
        for c in list(checks) + [FLAT]:
            ip = idx.get(c - 1); io = idx.get(c)
            if ip is None or io is None:
                continue
            px, s_ = cl[ip], sig[c - 1 - RTH0]
            U, L = up_b * (1 + s_), dn_b * (1 - s_)
            fill = op[io]
            if c == FLAT:
                if pos:
                    out.append(_rec(d, "Zarattini noise area", (pos, entry, None, fill, "time", e_mod), risk))
                break
            if pos > 0 and px <= max(U, vw[ip]):
                out.append(_rec(d, "Zarattini noise area", (1, entry, None, fill, "trail", e_mod), risk)); pos = 0
            elif pos < 0 and px >= min(L, vw[ip]):
                out.append(_rec(d, "Zarattini noise area", (-1, entry, None, fill, "trail", e_mod), risk)); pos = 0
            if pos == 0:
                if px > U:
                    pos, entry, e_mod, risk = 1, fill, c, s_ * o
                elif px < L:
                    pos, entry, e_mod, risk = -1, fill, c, s_ * o
    return pd.DataFrame(out)


INTRADAY = {
    "Crabel ORB all days": lambda D, X, S: crabel_orb(D, X, S, "all"),
    "Crabel ORB after NR7": lambda D, X, S: crabel_orb(D, X, S, "nr7"),
    "Crabel ORB after NR4": lambda D, X, S: crabel_orb(D, X, S, "nr4"),
    "Crabel ORB after inside day": lambda D, X, S: crabel_orb(D, X, S, "inside"),
    "Williams VB": lambda D, X, S: williams_vb(D, X, S, False),
    "Williams VB day filter": lambda D, X, S: williams_vb(D, X, S, True),
    "Williams Oops": williams_oops,
    "Unger weekly factor": unger_weekly,
    "Raschke 80-20": raschke_8020,
    "Zarattini 5 min ORB": orb5,
    "Zarattini noise area": noise_area,
}



# =================================================================== daily ==
E = 1_000_000.0          # fixed notional capital for daily systems, no compounding


def _series(dP: pd.Series):
    v = dP.notna()
    P = dP.fillna(0).cumsum().where(v.cummax())
    a20 = dP.abs().ewm(alpha=1 / 20, min_periods=20).mean()
    a100 = dP.abs().ewm(alpha=1 / 100, min_periods=60).mean()
    sd = dP.ewm(span=36, min_periods=30).std()
    return P, a20, a100, sd


def _book(pos: np.ndarray, dP: pd.Series, rt: float) -> pd.Series:
    """pos[t] decided at close t earns dP[t+1]; cost half a round turn per contract traded."""
    p = pd.Series(pos, index=dP.index).fillna(0.0)
    gross = p.shift(1).fillna(0.0) * dP.fillna(0.0)
    cost = p.diff().abs().fillna(p.abs()) * rt / 2.0
    return gross - cost


def turtle(dP, rt, sys=2):
    P, a20, _, _ = _series(dP)
    P, N = P.to_numpy(), a20.to_numpy()
    n_in, n_out = (55, 20) if sys == 2 else (20, 10)
    pos = np.zeros(len(P)); cur = 0.0; side = 0; stop = 0.0
    hyp = 0; h_entry = 0.0; h_stop = 0.0; last_win = False
    for t in range(56, len(P)):
        if not (np.isfinite(P[t]) and np.isfinite(N[t]) and N[t] > 0):
            pos[t] = cur; continue
        w_in = P[t - n_in:t]; w_out = P[t - n_out:t]; w55 = P[t - 55:t]
        if np.isnan(w55).any():
            pos[t] = cur; continue
        up, dn = P[t] > w_in.max(), P[t] < w_in.min()
        # exits first
        if side > 0 and (P[t] < w_out.min() or P[t] <= stop):
            side, cur = 0, 0.0
        elif side < 0 and (P[t] > w_out.max() or P[t] >= stop):
            side, cur = 0, 0.0
        if sys == 1:           # hypothetical trade tracker for the skip rule
            if hyp > 0 and (P[t] < w_out.min() or P[t] <= h_stop):
                last_win, hyp = P[t] > h_entry, 0
            elif hyp < 0 and (P[t] > w_out.max() or P[t] >= h_stop):
                last_win, hyp = P[t] < h_entry, 0
            if hyp == 0 and (up or dn):
                hyp = 1 if up else -1
                h_entry, h_stop = P[t], P[t] - hyp * 2 * N[t]
                take = not last_win
            else:
                take = False
            fs_up, fs_dn = P[t] > w55.max(), P[t] < w55.min()
            if side == 0 and (take or fs_up or fs_dn):
                s_ = (1 if up else -1) if take else (1 if fs_up else -1)
                side, cur, stop = s_, s_ * 0.01 * E / N[t], P[t] - s_ * 2 * N[t]
        elif side == 0 and (up or dn):
            side = 1 if up else -1
            cur, stop = side * 0.01 * E / N[t], P[t] - side * 2 * N[t]
        pos[t] = cur
    return _book(pos, dP, rt)


def clenow(dP, rt):
    P, _, a100, _ = _series(dP)
    f, s = P.ewm(span=50).mean().to_numpy(), P.ewm(span=100).mean().to_numpy()
    hi50 = P.rolling(50).max().to_numpy(); lo50 = P.rolling(50).min().to_numpy()
    P, A = P.to_numpy(), a100.to_numpy()
    pos = np.zeros(len(P)); cur = 0.0; side = 0; ext = 0.0
    for t in range(len(P)):
        if not (np.isfinite(P[t]) and np.isfinite(A[t]) and A[t] > 0 and np.isfinite(hi50[t])):
            pos[t] = cur; continue
        if side > 0:
            ext = max(ext, P[t])
            if P[t] < ext - 3 * A[t]:
                side, cur = 0, 0.0
        elif side < 0:
            ext = min(ext, P[t])
            if P[t] > ext + 3 * A[t]:
                side, cur = 0, 0.0
        if side == 0:
            if f[t] > s[t] and P[t] >= hi50[t]:
                side, ext = 1, P[t]
            elif f[t] < s[t] and P[t] <= lo50[t]:
                side, ext = -1, P[t]
            if side:
                cur = side * 0.002 * E / A[t]
        pos[t] = cur
    return _book(pos, dP, rt)


def seykota(dP, rt):
    P, a20, _, _ = _series(dP)
    sgn = np.sign(P.ewm(span=15).mean() - P.ewm(span=150).mean()).to_numpy()
    A = a20.to_numpy(); pos = np.zeros(len(sgn)); cur = 0.0; side = 0
    for t in range(150, len(sgn)):
        if np.isfinite(A[t]) and A[t] > 0 and sgn[t] != 0 and sgn[t] != side:
            side = sgn[t]; cur = side * 0.01 * E / (5 * A[t])
        pos[t] = cur
    return _book(pos, dP, rt)


def carver(dP, rt):
    P, _, _, sd = _series(dP)
    fc = []
    for fa, sl, sc in ((16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)):
        raw = (P.ewm(span=fa).mean() - P.ewm(span=sl).mean()) / sd
        fc.append((raw * sc).clip(-20, 20))
    F = (sum(fc) / 3 * 1.1).clip(-20, 20).to_numpy()
    S = sd.to_numpy(); pos = np.zeros(len(F)); cur = 0.0
    for t in range(len(F)):
        if np.isfinite(F[t]) and np.isfinite(S[t]) and S[t] > 0:
            unit = 0.002 * E / S[t]
            tgt = F[t] / 10 * unit
            if abs(tgt - cur) > 0.1 * unit:          # Carver style buffer
                cur = tgt
        pos[t] = cur
    return _book(pos, dP, rt)


def _rsi(x: pd.Series, n=2):
    d = x.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def connors_rsi2(dP, rt):
    P, _, _, sd = _series(dP)
    r2, m200, m5 = _rsi(P).to_numpy(), P.rolling(200).mean().to_numpy(), P.rolling(5).mean().to_numpy()
    Pv, S = P.to_numpy(), sd.to_numpy(); pos = np.zeros(len(Pv)); cur = 0.0
    for t in range(len(Pv)):
        if cur == 0 and np.isfinite(m200[t]) and Pv[t] > m200[t] and r2[t] < 5 and S[t] > 0:
            cur = 0.002 * E / S[t]
        elif cur > 0 and Pv[t] > m5[t]:
            cur = 0.0
        pos[t] = cur
    return _book(pos, dP, rt)


def ptj200(dP, rt, filt=True):
    P, _, _, sd = _series(dP)
    m = P.rolling(200).mean()
    on = (P > m) if filt else P.notna()
    pos = (on.astype(float) * 0.002 * E / sd).where(sd > 0).fillna(0.0)
    # re size only when the size drifts 20% away, to keep costs honest
    p = pos.to_numpy(); cur = 0.0; out = np.zeros(len(p))
    for t in range(len(p)):
        if p[t] == 0 or cur == 0 or abs(p[t] - cur) > 0.2 * abs(cur):
            cur = p[t]
        out[t] = cur
    return _book(out, dP, rt)


PORTFOLIO = {        # run over all 19 markets, P&L summed
    "Turtle System 2 (55/20)": lambda dP, rt: turtle(dP, rt, 2),
    "Turtle System 1 (20/10, skip rule)": lambda dP, rt: turtle(dP, rt, 1),
    "Clenow core trend": clenow,
    "Seykota 15/150 EMA": seykota,
    "Carver EWMAC 16 to 256": carver,
}
EQUITY_ONLY = {      # run on ES, NQ, YM
    "Connors RSI(2)": connors_rsi2,
    "PTJ 200 day filter": ptj200,
    "Always long (benchmark)": lambda dP, rt: ptj200(dP, rt, False),
}
