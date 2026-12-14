"""Flow lab: who is forced to buy or sell, and when, and can we stand with them.

Each signal is a hypothesis about a crowd that must trade: dealers hedging
options, leveraged ETFs rebalancing into the close, pensions rebalancing at
month end, month start inflows, traders stopped out after a big gap, short
term traders chasing a volume burst. Every rule and threshold is fixed here
BEFORE any result is seen. Thresholds marked [interp] are our choices.

Data: raw LSE NQ.F one minute bars, New York clock. Every intraday trade is
flat by 15:55 (Topstep legal) unless marked BROKER ONLY. Entries fill at the
open of the entry minute, exits at the open of the exit minute, cost COST_PTS
per round turn. Nominal risk for comparing across years = 10 day average
regular session range x sqrt(hold minutes / 390).
"""
from __future__ import annotations
from math import erf, sqrt
import numpy as np
import pandas as pd
from mf.replicate import COST_PTS

RTH0, FLAT = 570, 955


def day_arrays(nq: pd.DataFrame) -> dict:
    out = {}
    for d, g in nq.groupby("et_date", sort=True):
        out[d] = {"mod": g["mod"].to_numpy(int), "open": g.open.to_numpy(float),
                  "high": g.high.to_numpy(float), "low": g.low.to_numpy(float),
                  "close": g.close.to_numpy(float), "volume": g.volume.to_numpy(float)}
    return out


def idx_at(a, m, tol=5):
    k = int(np.searchsorted(a["mod"], m))
    if k < len(a["mod"]) and a["mod"][k] - m <= tol:
        return k
    return None


def px_at(a, m):
    k = idx_at(a, m)
    return None if k is None else a["open"][k]


def daily_frame(days: dict) -> pd.DataFrame:
    rows = []
    for d, a in days.items():
        r = (a["mod"] >= RTH0) & (a["mod"] < 960)
        if r.sum() < 300 or px_at(a, RTH0) is None:
            continue
        on = a["mod"] < RTH0
        rows.append({"date": d, "o": px_at(a, RTH0), "h": a["high"][r].max(), "l": a["low"][r].min(),
                     "c": a["close"][r][-1], "vol": a["volume"][r].sum(),
                     "on_vol": a["volume"][on].sum(), "p0300": px_at(a, 180)})
    x = pd.DataFrame(rows).set_index("date")
    x["rng"] = x.h - x.l
    x["arng10"] = x.rng.rolling(10).mean().shift(1)
    x["pc"] = x.c.shift(1)
    x["avol20"] = x.vol.rolling(20).mean().shift(1)
    x["ph"], x["pl"], x["prng"], x["pvol"] = x.h.shift(1), x.l.shift(1), x.rng.shift(1), x.vol.shift(1)
    x["arng10_prev"] = x.arng10.shift(1)
    return x


def _t(d, name, side, entry, exit_, risk, m, extra=None):
    r = {"date": d, "method": name, "side": int(side), "entry": entry, "exit": exit_,
         "gross_pts": side * (exit_ - entry), "pnl_pts": side * (exit_ - entry) - COST_PTS,
         "risk_pts": max(risk, 2.0), "mod": m}
    if extra:
        r.update(extra)
    return r


def _risk(x, d, minutes):
    return x.loc[d, "arng10"] * sqrt(minutes / 390.0)


def _ok(x, d, skip):
    return d in x.index and d not in skip and np.isfinite(x.loc[d, "arng10"]) and np.isfinite(x.loc[d, "pc"])


# ---------------------------------------------------------------- signals --
def intraday_momentum(days, x, skip):
    """Gao, Han, Li, Zhou (2018): the first half hour return, measured from the
    prior close, predicts the last half hour. Trade 15:25 to 15:55."""
    out = []
    for d, a in days.items():
        if not _ok(x, d, skip):
            continue
        p10, e, q = px_at(a, 600), px_at(a, 925), px_at(a, FLAT)
        if None in (p10, e, q):
            continue
        s = np.sign(p10 - x.loc[d, "pc"])
        if s:
            out.append(_t(d, "Intraday momentum (first 30 min to last 30)", s, e, q, _risk(x, d, 30), 925))
    return pd.DataFrame(out)


def late_day_hedging(days, x, skip, big_only=False):
    """Leveraged ETF rebalancing and dealer gamma hedging (Cheng and Madhavan;
    Baltussen, Da, Lammers, Martens 2021): funds must trade in the direction of
    the day's move near the close, more on big days. Direction = prior close
    to 15:25. big_only: |move| in the top third of the last 60 days [interp]."""
    out, hist = [], []
    for d, a in days.items():
        if not _ok(x, d, skip):
            continue
        e, q = px_at(a, 925), px_at(a, FLAT)
        if None in (e, q):
            continue
        mv = (e - x.loc[d, "pc"]) / x.loc[d, "arng10"]
        thr = np.quantile(np.abs(hist[-60:]), 2 / 3) if len(hist) >= 40 else np.inf
        hist.append(mv)
        if big_only and abs(mv) < thr:
            continue
        if mv != 0:
            out.append(_t(d, "Late day hedging flow" + (", big days" if big_only else ""),
                          np.sign(mv), e, q, _risk(x, d, 30), 925))
    return pd.DataFrame(out)


def _Phi(z):
    return 0.5 * (1.0 + np.vectorize(erf)(z / sqrt(2.0)))


def order_flow(days, x, skip, contrarian=False):
    """Bulk volume classification (Easley, Lopez de Prado, O'Hara 2012): each
    minute's volume is split into buys and sells by how far price moved in
    units of one minute volatility. At each half hour 10:00 to 15:00, the last
    30 minutes' net buying share is compared with its own recent history; when
    it is in the top or bottom 20% of the last ~60 days, trade the next 30
    minutes WITH the crowd (or against it if contrarian)."""
    out, hist = [], []
    prev_sig = None
    for d, a in days.items():
        md, cl, v = a["mod"], a["close"], a["volume"]
        r = (md >= RTH0) & (md < 960)
        if r.sum() < 300:
            prev_sig = None; continue
        dcl = np.diff(cl[r])
        sig1 = prev_sig
        prev_sig = np.std(dcl) if len(dcl) > 100 else None
        if sig1 is None or sig1 <= 0 or not _ok(x, d, skip):
            continue
        for c in range(600, 901, 30):
            k0, k1, k2 = idx_at(a, c - 30), idx_at(a, c), idx_at(a, c + 30)
            if None in (k0, k1, k2) or k1 - k0 < 20:
                continue
            z = (cl[k0 + 1:k1] - cl[k0:k1 - 1]) / sig1
            vv = v[k0 + 1:k1]
            if vv.sum() <= 0:
                continue
            imb = float((vv * (2 * _Phi(z) - 1)).sum() / vv.sum())
            lo, hi = (np.quantile(hist[-600:], [0.2, 0.8]) if len(hist) >= 300 else (-np.inf, np.inf))
            hist.append(imb)
            if lo < imb < hi:
                continue
            s = np.sign(imb) * (-1 if contrarian else 1)
            out.append(_t(d, "Order flow " + ("fade" if contrarian else "follow"), s,
                          a["open"][k1], a["open"][k2], _risk(x, d, 30), c, {"imb": imb}))
    return pd.DataFrame(out)


def volume_burst(days, x, skip):
    """A 30 minute window with at least twice its usual volume (same clock
    window, last 20 days) and a move of at least one nominal 30 minute range:
    follow it for 30 minutes [interp thresholds]."""
    out = []
    slot_hist = {}
    for d, a in days.items():
        v = a["volume"]
        ok = _ok(x, d, skip)
        for c in range(600, 901, 30):
            k0, k1, k2 = idx_at(a, c - 30), idx_at(a, c), idx_at(a, c + 30)
            if None in (k0, k1, k2):
                continue
            vol = v[k0:k1].sum()
            h = slot_hist.setdefault(c, [])
            base = np.mean(h[-20:]) if len(h) >= 15 else None
            h.append(vol)
            if not ok or base is None or base <= 0:
                continue
            mv = a["open"][k1] - a["open"][k0]
            if vol >= 2 * base and abs(mv) >= _risk(x, d, 30):
                out.append(_t(d, "Volume burst follow", np.sign(mv), a["open"][k1], a["open"][k2],
                              _risk(x, d, 30), c))
    return pd.DataFrame(out)


def opening_drive(days, x, skip):
    """First 30 minutes on 1.5x normal volume and a move of at least a quarter
    of the average day's range: follow from 10:00 to 15:55 [interp]."""
    out, h = [], []
    for d, a in days.items():
        k0, k1 = idx_at(a, RTH0), idx_at(a, 600)
        if None in (k0, k1):
            continue
        vol = a["volume"][k0:k1].sum()
        base = np.mean(h[-20:]) if len(h) >= 15 else None
        h.append(vol)
        if base is None or not _ok(x, d, skip):
            continue
        mv = a["open"][k1] - a["open"][k0]
        q = px_at(a, FLAT)
        if q is not None and vol >= 1.5 * base and abs(mv) >= 0.25 * x.loc[d, "arng10"]:
            out.append(_t(d, "Opening drive follow", np.sign(mv), a["open"][k1], q, _risk(x, d, 355), 600))
    return pd.DataFrame(out)


def gap_fade(days, x, skip):
    """Gaps of at least 30% of the average range are faded at 09:31; target the
    prior close, otherwise out at 12:00 [interp]."""
    out = []
    for d, a in days.items():
        if not _ok(x, d, skip):
            continue
        o, pc = x.loc[d, "o"], x.loc[d, "pc"]
        g = o - pc
        if abs(g) < 0.3 * x.loc[d, "arng10"]:
            continue
        k, kx = idx_at(a, RTH0 + 1), idx_at(a, 720)
        if None in (k, kx):
            continue
        s = -np.sign(g); e = a["open"][k]; ex = a["open"][kx]; why = "time"
        for j in range(k, kx):
            if (s > 0 and a["high"][j] >= pc) or (s < 0 and a["low"][j] <= pc):
                ex, why = pc, "filled"; break
        out.append(_t(d, "Gap fade to prior close", s, e, ex, _risk(x, d, 150), 571, {"why": why}))
    return pd.DataFrame(out)


def london_handoff(days, x, skip):
    """London session move (03:00 to 09:30) of at least 20% of the average
    range: follow it from 09:31 to 10:30 [interp]."""
    out = []
    for d, a in days.items():
        if not _ok(x, d, skip) or not np.isfinite(x.loc[d, "p0300"] or np.nan):
            continue
        mv = x.loc[d, "o"] - x.loc[d, "p0300"]
        k, kx = idx_at(a, RTH0 + 1), idx_at(a, 630)
        if None in (k, kx) or abs(mv) < 0.2 * x.loc[d, "arng10"]:
            continue
        out.append(_t(d, "London move follow into NY open", np.sign(mv), a["open"][k], a["open"][kx],
                      _risk(x, d, 59), 571))
    return pd.DataFrame(out)


def calendar_days(days, x, skip, name, day_side: dict, m0=RTH0 + 1, m1=FLAT):
    """Trade the listed dates with the given side from m0 to m1."""
    out = []
    for d, s in day_side.items():
        if d not in days or not _ok(x, d, skip):
            continue
        a = days[d]
        e, q = px_at(a, m0), px_at(a, m1)
        if None in (e, q):
            continue
        out.append(_t(d, name, s, e, q, _risk(x, d, m1 - m0), m0))
    return pd.DataFrame(out)


def all_days_window(days, x, skip, m0=RTH0 + 1, m1=FLAT):
    """Long every day in the same window: the baseline a calendar effect must beat."""
    return calendar_days(days, x, skip, "baseline", {d: 1 for d in x.index}, m0, m1)


def calendar_sets(x: pd.DataFrame, fomc: set):
    idx = pd.to_datetime(pd.Index(x.index))
    s = pd.Series(idx, index=x.index)
    ym = idx.to_period("M")
    pos = s.groupby(ym).cumcount().to_numpy()
    rev = s.iloc[::-1].groupby(ym[::-1]).cumcount().iloc[::-1].to_numpy()
    third_fri = {}
    for p in ym.unique():
        t = pd.Timestamp(p.start_time)
        third_fri[p] = t + pd.Timedelta(days=(4 - t.dayofweek) % 7 + 14)
    opex_week, after_week = {}, {}
    for d, p in zip(idx, ym):
        f = third_fri[p]
        if f - pd.Timedelta(days=4) <= d <= f:
            opex_week[d.date()] = 1
        elif f + pd.Timedelta(days=3) <= d <= f + pd.Timedelta(days=7):
            after_week[d.date()] = -1
    tom = {d: 1 for d, p_, r_ in zip(x.index, pos, rev) if p_ <= 2 or r_ == 0}
    # month end rebalance: last 2 days, against the month to date move [pensions sell winners]
    mtd = {}
    me = x.c.groupby(ym).last()
    for d, p, r_, cc in zip(x.index, ym, rev, x.pc):
        base = me.get(p - 1, np.nan)
        if r_ <= 1 and np.isfinite(cc) and np.isfinite(base) and base > 0:
            mtd[d] = -int(np.sign(cc / base - 1)) or 1
    fomc_days = {d: 1 for d in x.index if d in fomc}
    return {"Turn of month (last day + first 3), long": tom,
            "OPEX week long, week after short": {**opex_week, **after_week},
            "Month end rebalance, against month to date": mtd,
            "Pre FOMC drift, long 09:31 to 13:55": fomc_days}


def capitulation(days, x, skip):
    """Yesterday: range at least 1.5x average, volume at least 1.5x average,
    close in the bottom 10% of the range (sellers exhausted) -> long today
    09:31 to 15:55. Mirror for a blow off top [interp thresholds]."""
    out = []
    for d, a in days.items():
        if not _ok(x, d, skip):
            continue
        r = x.loc[d]
        if not (np.isfinite(r.prng) and np.isfinite(r.arng10_prev) and np.isfinite(r.avol20)):
            continue
        if r.prng < 1.5 * r.arng10_prev or r.pvol < 1.5 * r.avol20:
            continue
        loc = (r.pc - r.pl) / r.prng
        s = 1 if loc <= 0.1 else (-1 if loc >= 0.9 else 0)
        e, q = px_at(a, RTH0 + 1), px_at(a, FLAT)
        if s and None not in (e, q):
            out.append(_t(d, "Capitulation reversal next day", s, e, q, _risk(x, d, 384), 571))
    return pd.DataFrame(out)


def overnight_vs_day(x, skip):
    """BROKER ONLY: hold from the 16:00 close to the next 09:30 open, vs the
    regular session. The overnight leg cannot be held at Topstep."""
    rows = []
    for d in x.index:
        if not _ok(x, d, skip):
            continue
        r = x.loc[d]
        rows.append(_t(d, "Overnight hold (broker only)", 1, r.pc, r.o, r.arng10 * 0.6, 0))
        rows.append(_t(d, "Regular session hold", 1, r.o, r.c, r.arng10, 570))
    return pd.DataFrame(rows)
