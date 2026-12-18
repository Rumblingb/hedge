"""Rules for the shadow book: calendar, causal indicators and one decision function per edge. Paper and shadow only, no orders.

Each rule is a function fn(ctx) -> list of actions. It sees only data up to the decision time and never a bar after it:
  phase "close": decided on the close of session D (the desk's rule: decide near the close, fill at the close, see algo/shadow_book.py for the cost of that approximation)
  phase "open" : decided from bars completed BEFORE session D, filled at the open of D (BTC, whose daily bar closes at 00:00 UTC)
Actions: enter(sym, side, share, fill, exit_open=..., **meta) and leave(lot, why, fill). `share` is the share of the edge's notional this leg gets.
The rules copy the harness cards and genie conditions they come from (named in each docstring). The suffix test in tests/test_living.py checks that the
decisions for the sessions up to T are identical when the data after T is removed.
"""
from __future__ import annotations
import math
from datetime import date, timedelta
import numpy as np, pandas as pd


# ------------------------------------------------------------------ NYSE calendar (rules, no data feed)
def _nth(y, m, wd, n):
    d = date(y, m, 1); return d + timedelta((wd - d.weekday()) % 7 + 7 * (n - 1))


def _last(y, m, wd):
    d = date(y + (m == 12), m % 12 + 1, 1) - timedelta(1); return d - timedelta((d.weekday() - wd) % 7)


def _obs(d):
    return d - timedelta(1) if d.weekday() == 5 else d + timedelta(1) if d.weekday() == 6 else d


_HOL: dict = {}


def nyse_holidays(y: int) -> set:
    if y not in _HOL:
        from dateutil.easter import easter
        h = {_nth(y, 1, 0, 3), _nth(y, 2, 0, 3), easter(y) - timedelta(2), _last(y, 5, 0), _nth(y, 9, 0, 1), _nth(y, 11, 3, 4), _obs(date(y, 7, 4)), _obs(date(y, 12, 25))}
        if y >= 2022: h.add(_obs(date(y, 6, 19)))
        if date(y, 1, 1).weekday() != 5: h.add(_obs(date(y, 1, 1)))      # a Saturday New Year has no observance
        _HOL[y] = h
    return _HOL[y]


def is_session(d) -> bool:
    d = pd.Timestamp(d).date(); return d.weekday() < 5 and d not in nyse_holidays(d.year)


def next_session(d):
    d = pd.Timestamp(d).date() + timedelta(1)
    while not is_session(d): d += timedelta(1)
    return d


def last_of_month(d) -> bool: return next_session(d).month != pd.Timestamp(d).month
def second_last_of_month(d) -> bool: n = next_session(d); return n.month == pd.Timestamp(d).month and next_session(n).month != n.month
def last_of_week(d) -> bool: return next_session(d).isocalendar()[:2] != pd.Timestamp(d).date().isocalendar()[:2]


# ------------------------------------------------------------------ data and causal indicators
class Panel:
    """Daily bars per symbol. Indicators are causal rolling functions (row i uses rows up to i only)."""
    def __init__(self, frames: dict):
        self.f, self._ind, self._pos = {}, {}, {}
        for s, d in frames.items():
            d = d.copy(); d.index = pd.to_datetime(d.index)
            if d.index.tz is not None: d.index = d.index.tz_localize(None)
            d = d[~d.index.duplicated()].sort_index(); cols = [c for c in ("Open", "High", "Low", "Close") if c in d.columns]
            d = d[cols].dropna(subset=["Close"])
            if "Open" not in d: d["Open"] = d["Close"]
            if "High" not in d: d["High"] = d["Close"]
            if "Low" not in d: d["Low"] = d["Close"]
            self.f[s] = d; self._pos[s] = {t: k for k, t in enumerate(d.index)}

    def pos(self, s, D):
        return self._pos.get(s, {}).get(pd.Timestamp(D).normalize())

    def has(self, s) -> bool: return s in self.f

    def price(self, s, D, which="Close"):
        """Bar price on D, or the last earlier close when the symbol has no bar that day (marking only)."""
        d = self.f[s]; i = self.pos(s, D)
        if i is not None: return float(d[which].iloc[i])
        k = d.index.searchsorted(pd.Timestamp(D).normalize(), side="right") - 1
        return float(d["Close"].iloc[k]) if k >= 0 else float("nan")

    def mark_before(self, s, D):
        """Last close strictly before D (what was known before D opened), NaN when there is none."""
        d = self.f[s]; k = d.index.searchsorted(pd.Timestamp(D).normalize(), side="left") - 1
        return float(d["Close"].iloc[k]) if k >= 0 else float("nan")

    def sessions(self, s="SPY"): return self.f[s].index

    def arr(self, s, name):
        key = (s, name)
        if key not in self._ind: self._ind[key] = self._build(s, name)
        return self._ind[key]

    def _build(self, s, name):
        d = self.f[s]; c = d["Close"]
        if name == "close": return c.to_numpy(float)
        if name == "open": return d["Open"].to_numpy(float)
        if name == "sma200": return c.rolling(200).mean().to_numpy(float)
        if name == "sma100": return c.rolling(100).mean().to_numpy(float)
        if name == "sma5": return c.rolling(5).mean().to_numpy(float)
        if name == "high": return d["High"].to_numpy(float)
        if name == "low": return d["Low"].to_numpy(float)
        if name == "ret1": return c.pct_change().to_numpy(float)
        if name == "min7": return c.rolling(7).min().to_numpy(float)
        if name == "max7": return c.rolling(7).max().to_numpy(float)
        if name == "ibs": return ((c - d["Low"]) / (d["High"] - d["Low"])).to_numpy(float)
        if name == "vol20": return c.pct_change().rolling(20).std().to_numpy(float)       # IBS_MULTI sizing: standard deviation of the last 20 daily returns, known at that close
        if name == "rsi2":           # Connors cards: Wilder, adjust False, zero loss days become NaN
            x = c.diff(); up = x.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-x.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
            return (100 - 100 / (1 + up / dn.replace(0, np.nan))).to_numpy(float)
        if name == "rsi2g":          # genie IBS_QQQ: ewm default adjust
            x = c.diff(); up = x.clip(lower=0).ewm(alpha=0.5).mean(); dn = (-x.clip(upper=0)).ewm(alpha=0.5).mean()
            return (100 - 100 / (1 + up / dn)).to_numpy(float)
        if name == "atr14":          # true range average known at the close of that row
            pc = c.shift(1); tr = pd.concat([d["High"] - d["Low"], (d["High"] - pc).abs(), (d["Low"] - pc).abs()], axis=1).max(axis=1)
            return tr.rolling(14).mean().to_numpy(float)
        raise KeyError(name)

    def gld_sets(self):
        """GLD_DONCHIAN55: the row indices whose open is an entry or an exit of the frozen study engine (algo/gld_donchian.py), computed once per panel. Every decision uses rows before that open only."""
        key = ("gld_sets",)
        if key not in self._ind:
            from algo import gld_donchian as G
            self._ind[key] = G.engine_sets({"o": self.arr("GLD", "open"), "h": self.arr("GLD", "high"), "l": self.arr("GLD", "low"), "c": self.arr("GLD", "close"), "idx": self.f["GLD"].index}) if self.has("GLD") else (set(), set())
        return self._ind[key]

    def tug_scores(self, names):
        """Sum of the last 21 overnight log returns per sector ending at each session's open (card w41_overnight_tug_sector). Rows: sessions with all opens."""
        key = ("tug", tuple(names))
        if key not in self._ind:
            o = pd.DataFrame({s: self.f[s]["Open"] for s in names}).dropna(); c = pd.DataFrame({s: self.f[s]["Close"] for s in names}).reindex(o.index)
            self._ind[key] = np.log(o / c.shift(1)).rolling(21).sum()
        return self._ind[key]

    def pair_logs(self, a, b):
        key = ("pair", a, b)
        if key not in self._ind: self._ind[key] = pd.concat([np.log(self.f[a]["Close"]), np.log(self.f[b]["Close"])], axis=1, keys=["a", "b"]).dropna()
        return self._ind[key]


class Ctx:
    def __init__(self, panel: Panel, D, lots: list, state: dict, gamma=None):
        self.P, self.D, self.lots, self.state, self.gamma = panel, pd.Timestamp(D).normalize(), lots, state, gamma


def enter(sym, side, share, fill="close", exit_open=False, **meta):
    return {"op": "enter", "sym": sym, "side": int(side), "share": float(share), "fill": fill, "exit_open": exit_open, "meta": meta}


def leave(lot, why, fill="close"):
    return {"op": "exit", "lot": lot["id"], "fill": fill, "why": why}


def _lot(lots, sym=None):
    for l in lots:
        if sym is None or l["sym"] == sym: return l
    return None


# ------------------------------------------------------------------ the rules
def r_dip(sym):
    """SPY and IWM overnight dip (cards overnight_dip_spy, g_iwm_overnight_dip, genie _dip): down more than 0.5 percent on the day and above the 200 day average at that close: buy the close, sell the next open."""
    def fn(c):
        i = c.P.pos(sym, c.D)
        if i is None: return []
        r, cl, sma = c.P.arr(sym, "ret1")[i], c.P.arr(sym, "close")[i], c.P.arr(sym, "sma200")[i]
        return [enter(sym, 1, 1.0, "close", exit_open=True, why=f"{sym} {100 * r:+.2f}% on the day, above its 200 day average")] if (r < -0.005 and cl > sma) else []
    return fn


def r_overnight(sym):
    """OVERNIGHT_SPY and OVERNIGHT_QQQ (intraday lab run_overnight_etf): every session buy the close, sell the next open."""
    def fn(c):
        return [enter(sym, 1, 1.0, "close", exit_open=True, why=f"{sym} overnight")] if c.P.pos(sym, c.D) is not None else []
    return fn


def r_ibs_qqq(c):
    """IBS_QQQ (genie): RSI(2) below 10 and IBS below 0.25 at the close: buy; exit at the close once RSI(2) is above 50."""
    s = "QQQ"; i = c.P.pos(s, c.D)
    if i is None: return []
    r2, ibs = c.P.arr(s, "rsi2g")[i], c.P.arr(s, "ibs")[i]; lot = _lot(c.lots, s)
    if lot: return [leave(lot, f"RSI2 {r2:.0f} above 50")] if r2 > 50 else []
    return [enter(s, 1, 1.0, "close", why=f"RSI2 {r2:.1f} below 10 and IBS {ibs:.2f} below 0.25")] if (r2 < 10 and ibs < 0.25) else []


def r_ibs_multi(c):
    """IBS_MULTI (algo/ibs_multi.py, frozen spec): the IBS_QQQ rule unchanged on QQQ SPY IWM DIA EFA EWJ EWG EWU EEM, decided on the close and filled at that close (the IBS_QQQ convention).
    Each leg gets the equal risk share (1/9) x min(1, 0.01 / vol20) of the sleeve, so no ETF is ever more than 1/9 of it. One position per ETF, exit at the close once its RSI(2) is above 50."""
    from algo import ibs_multi as M
    acts = []
    for s in M.SYMBOLS:
        i = c.P.pos(s, c.D)
        if i is None or not c.P.has(s): continue
        r2, ibs = c.P.arr(s, "rsi2g")[i], c.P.arr(s, "ibs")[i]; lot = _lot(c.lots, s)
        if lot:
            if r2 > M.RSI_OUT: acts.append(leave(lot, f"{s} RSI2 {r2:.0f} above 50"))
            continue
        w = M.share(c.P.arr(s, "vol20")[i])
        if r2 < M.RSI_IN and ibs < M.IBS_IN and w > 0: acts.append(enter(s, 1, w, "close", why=f"{s} RSI2 {r2:.1f} below 10 and IBS {ibs:.2f} below 0.25"))
    return acts


def r_btc_trend(c):
    """BTC_TREND (genie): long while the last COMPLETED daily close is above its 100 day average, else flat. Decided from bars before D, filled at the open of D (00:00 UTC)."""
    s = "BTC-USD"; i = c.P.pos(s, c.D)
    if i is None or i < 101: return []
    cl, sma = c.P.arr(s, "close")[i - 1], c.P.arr(s, "sma100")[i - 1]; lot = _lot(c.lots, s)
    if lot: return [leave(lot, "last complete close below the 100 day average", "open")] if cl <= sma else []
    return [enter(s, 1, 1.0, "open", why="last complete close above the 100 day average")] if cl > sma else []


def r_tom(c):
    """TURN_OF_MONTH and tom_spy (card tom_spy): last session of the month with SPY above its 200 day average: buy the close, sell the close of the 3rd session after."""
    s = "SPY"; i = c.P.pos(s, c.D)
    if i is None: return []
    lot = _lot(c.lots, s)
    if lot: return [leave(lot, "3rd session of the new month")] if i - lot["meta"]["i0"] >= 3 else []
    if last_of_month(c.D) and c.P.arr(s, "close")[i] > c.P.arr(s, "sma200")[i]: return [enter(s, 1, 1.0, "close", i0=i, why="last session of the month, SPY above its 200 day average")]
    return []


def r_tlt_monthend(c):
    """tlt_monthend_lastday (card): buy TLT at the close of the session before the last session of the month, sell at the close of the last session."""
    s = "TLT"; i = c.P.pos(s, c.D)
    if i is None: return []
    lot = _lot(c.lots, s)
    if lot: return [leave(lot, "last session of the month")] if i - lot["meta"]["i0"] >= 1 else []
    return [enter(s, 1, 1.0, "close", i0=i, why="session before the last of the month")] if second_last_of_month(c.D) else []


def r_monday(c):
    """monday_rebound_qqq (card): Monday down more than 0.5 percent: buy the close, sell the next session close."""
    s = "QQQ"; i = c.P.pos(s, c.D)
    if i is None: return []
    lot = _lot(c.lots, s)
    if lot: return [leave(lot, "next session close")] if i - lot["meta"]["i0"] >= 1 else []
    r = c.P.arr(s, "ret1")[i]
    return [enter(s, 1, 1.0, "close", i0=i, why=f"Monday {100 * r:+.2f}%")] if (c.D.weekday() == 0 and r < -0.005) else []


def r_connors(kind):
    """bk_connors_rsi2 / cumrsi / double7 (cards, Connors and Alvarez 2008) on SPY and QQQ, each leg half the edge notional, one position per symbol."""
    maxh = {"rsi2": 20, "cumrsi": 20, "double7": 30}[kind]
    def fn(c):
        acts = []
        for s in ("SPY", "QQQ"):
            i = c.P.pos(s, c.D)
            if i is None: continue
            cl, up = c.P.arr(s, "close")[i], c.P.arr(s, "close")[i] > c.P.arr(s, "sma200")[i]; r2 = c.P.arr(s, "rsi2"); lot = _lot(c.lots, s)
            if lot:
                held = i - lot["meta"]["i0"]
                out = (cl > c.P.arr(s, "sma5")[i]) if kind == "rsi2" else (r2[i] > 65) if kind == "cumrsi" else (cl >= c.P.arr(s, "max7")[i])
                if out or held >= maxh: acts.append(leave(lot, "exit rule hit" if out else f"{maxh} session limit"))
                continue
            go = (r2[i] < 10 and up) if kind == "rsi2" else ((r2[i] + r2[i - 1]) < 35 and up) if kind == "cumrsi" else (cl <= c.P.arr(s, "min7")[i] and up)
            if go: acts.append(enter(s, 1, 0.5, "close", i0=i, why=f"{kind} entry on {s}"))
        return acts
    return fn


def r_gamma5(c):
    """SPY_NEG_GAMMA_5D (r15): SPY gamma proxy negative at this close: buy the close, sell 5 sessions later. Overlapping entries are allowed at a fifth of the notional each (at most 5 open)."""
    s = "SPY"; i = c.P.pos(s, c.D)
    if i is None: return []
    acts = [leave(l, "5 sessions held") for l in c.lots if i - l["meta"]["i0"] >= 5]
    n_open = len(c.lots) - len(acts)
    sign = c.gamma("SPY", c.D) if c.gamma else None
    if sign == "neg" and n_open < 5: acts.append(enter(s, 1, 0.2, "close", i0=i, why="SPY gamma negative at the close (overlaps the dip edges)"))
    return acts


def r_gld_donchian55(c):
    """GLD_DONCHIAN55 (outputs/robust/breakouts_prereg.json B1|N=55|k=2, sha256 da12a6cd62aa3c31): the close above the highest high of the previous 55 days buys the NEXT open; a close below the
    highest high since entry minus 2 x ATR14 sells the next open. Decided from bars before D, filled at the open of D. A trade already running when the book started is not joined (no lot, so no exit)."""
    s = "GLD"; i = c.P.pos(s, c.D)
    if i is None: return []
    ent, ext = c.P.gld_sets(); lot = _lot(c.lots, s)
    if lot: return [leave(lot, "last close below the 2 ATR chandelier level", "open")] if i in ext else []
    return [enter(s, 1, 1.0, "open", i0=i, why="last close above the 55 day high")] if i in ent else []


SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU"]


def r_tug(c):
    """w41_overnight_tug_sector (card): at the last session of each week pick the 3 sectors with the highest 21 night overnight return sum, hold each overnight for the next 5 nights."""
    sc = c.P.tug_scores(SECTORS)
    if c.D not in sc.index: return []
    st = c.state
    if last_of_week(c.D):
        row = sc.loc[c.D]
        if not row.isna().any(): st["basket"], st["left"] = [str(x) for x in row.nlargest(3).index], 5
    acts = []
    if st.get("left", 0) > 0 and st.get("basket"):
        for s in st["basket"]: acts.append(enter(s, 1, 1 / 3, "close", exit_open=True, why="overnight tug basket"))
        st["left"] -= 1
    return acts


def r_pairs(c):
    """bk_chan_pairs_ewa_ewc (card, Chan): spread of log EWA on log EWC with a 252 day OLS hedge ratio, z score over a half life window, enter both legs at the close when |z| > 2,
    exit when |z| < 0.5, at |z| > 4 or after 3 half lives. Hedge ratio and window are frozen at entry. Leg A is the unit notional, leg B is beta times it."""
    A, B = "EWA", "EWC"; df = c.P.pair_logs(A, B)
    if c.D not in df.index: return []
    j = df.index.get_loc(c.D)
    if j < 252: return []
    av, bv = df.a.values, df.b.values; lots = c.lots
    if lots:
        m = lots[0]["meta"]; i0 = m["i0"]
        xs, ys = bv[j - 251:j + 1], av[j - 251:j + 1]; sps = ys - (m["alpha"] + m["beta"] * xs); L = m["L"]
        zj = (sps[-1] - sps[-L:].mean()) / sps[-L:].std(ddof=1)
        if abs(zj) < 0.5 or abs(zj) > 4 or j - i0 >= m["maxh"]: return [leave(l, f"spread z {zj:.2f}" if abs(zj) < 0.5 or abs(zj) > 4 else "3 half lives") for l in lots]
        return []
    x, y = bv[j - 251:j + 1], av[j - 251:j + 1]
    beta = np.cov(x, y)[0, 1] / np.var(x, ddof=1); alpha = y.mean() - beta * x.mean(); sp = y - (alpha + beta * x)
    lag, dlt = sp[:-1] - sp.mean(), np.diff(sp); k = (lag * (dlt - dlt.mean())).sum() / (lag ** 2).sum()
    if not (-1 < k < 0) or not (0.3 < beta < 3): return []
    hl = -np.log(2) / np.log(1 + k); L = int(min(60, max(10, round(hl)))); z = (sp[-1] - sp[-L:].mean()) / sp[-L:].std(ddof=1)
    if abs(z) <= 2: return []
    side = -1 if z > 0 else 1; maxh = int(min(60, max(5, 3 * hl))); meta = dict(i0=j, alpha=float(alpha), beta=float(beta), L=L, maxh=maxh, why=f"EWA/EWC spread z {z:+.2f}")
    return [enter(A, side, 1.0, "close", **meta), enter(B, -side, float(beta), "close", **meta)]


# name -> spec. phase decides when the rule runs; cost_bp is the card cost per side (explicit fee); symbols the rule trades.
RULES = {
    "IBS_QQQ": dict(fn=r_ibs_qqq, phase="close", cost_bp=1.0, symbols=["QQQ"]),
    "IBS_MULTI": dict(fn=r_ibs_multi, phase="close", cost_bp=2.0, symbols=["QQQ", "SPY", "IWM", "DIA", "EFA", "EWJ", "EWG", "EWU", "EEM"]),      # the spec's 2 bp a side; the book adds its own slippage on top
    "BTC_TREND": dict(fn=r_btc_trend, phase="open", cost_bp=1.0, symbols=["BTC-USD"]),
    "SPY_OVERNIGHT_DIP": dict(fn=r_dip("SPY"), phase="close", cost_bp=1.0, symbols=["SPY"]),
    "IWM_OVERNIGHT_DIP": dict(fn=r_dip("IWM"), phase="close", cost_bp=1.0, symbols=["IWM"]),
    "TURN_OF_MONTH": dict(fn=r_tom, phase="close", cost_bp=1.0, symbols=["SPY"]),
    "OVERNIGHT_QQQ": dict(fn=r_overnight("QQQ"), phase="close", cost_bp=1.0, symbols=["QQQ"]),
    "OVERNIGHT_SPY": dict(fn=r_overnight("SPY"), phase="close", cost_bp=1.0, symbols=["SPY"]),
    "monday_rebound_qqq": dict(fn=r_monday, phase="close", cost_bp=1.0, symbols=["QQQ"]),
    "tlt_monthend_lastday": dict(fn=r_tlt_monthend, phase="close", cost_bp=1.0, symbols=["TLT"]),
    "bk_connors_rsi2": dict(fn=r_connors("rsi2"), phase="close", cost_bp=1.0, symbols=["SPY", "QQQ"]),
    "bk_connors_cumrsi": dict(fn=r_connors("cumrsi"), phase="close", cost_bp=1.0, symbols=["SPY", "QQQ"]),
    "bk_connors_double7": dict(fn=r_connors("double7"), phase="close", cost_bp=1.0, symbols=["SPY", "QQQ"]),
    "bk_chan_pairs_ewa_ewc": dict(fn=r_pairs, phase="close", cost_bp=2.0, symbols=["EWA", "EWC"], atomic=True),
    "w41_overnight_tug_sector": dict(fn=r_tug, phase="close", cost_bp=1.0, symbols=SECTORS),
    "SPY_NEG_GAMMA_5D": dict(fn=r_gamma5, phase="close", cost_bp=1.0, symbols=["SPY"]),
    "GLD_DONCHIAN55": dict(fn=r_gld_donchian55, phase="open", cost_bp=1.0, symbols=["GLD"]),
}
# the same rule under another ladder name: counted once in the book (TURN_OF_MONTH = tom_spy, SPY_OVERNIGHT_DIP = overnight_dip_spy)
ALIAS = {"tom_spy": "TURN_OF_MONTH", "overnight_dip_spy": "SPY_OVERNIGHT_DIP"}
# edges that belong to the prop firm sleeve (NQ and ES futures intraday), never in the shadow book
PROP = {"NOISE_NQ", "ORB_LONG_1R_NQ", "ES_QUIET_ORB_NQ", "ES_QUIET_ORB_ES", "NQ_PDH_PDL_BREAK", "NQ_ORB15_2R"}
# per side slippage in basis points (spread and impact beyond the card cost). BTC includes the delay between the 00:00 UTC bar and the desk's open leg.
SLIP_BP = {"SPY": 0.5, "QQQ": 0.5, "GLD": 0.5, "IWM": 1.0, "TLT": 1.0, "EWA": 3.0, "EWC": 3.0, "BTC-USD": 10.0, **{s: 2.0 for s in SECTORS}}
PROXY_BP = 1.0      # fills at the close use a decision taken near the close (about 15:50 ET); the close print is not known then, so 1bp extra per side
