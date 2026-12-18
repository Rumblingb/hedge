"""Intraday lab: MANY intraday strategies on the SAME 1 minute data, same fills, same costs, reported side by side. RESEARCH AND PAPER ONLY.
No orders, no broker, no keys, no LSE pull (cached files only). Never creates algo/ARMED.

  python3 -m algo.intraday_lab run [--only ID] [--no-register] [--quick]   run the lab on the cached NQ and ES 1m bars, write desk/intraday_lab/
  python3 -m algo.intraday_lab paper [--date YYYY-MM-DD]                    rebuild one session from Yahoo NQ=F and ES=F 1m bars, journal it (source paper)

Engine rules (one place, applies to every strategy):
  * Bars are 1 minute, US session 09:30 to 16:00 ET (bar 0 is the 09:30 bar, bar 389 the 15:59 bar). Contract roll windows are skipped.
  * A strategy sees bar i only after it CLOSED (on_bar(day, i, pos)) and may return an Order. The order fills at the OPEN of bar i+1.
    A fill never uses the signal bar's own close. Time exits work the same way (signal on bar i, exit at the open of bar i+1).
  * Stop and target are checked on the bars after the fill, and on the fill bar itself. Stop first if a bar touches both. The stop fills at the
    stop price (at the bar open if the bar opens through it). A target needs the bar to trade one tick THROUGH it and fills at the target.
  * Anything still open after the last bar is closed at the 16:00 close.
  * Costs: futures Topstep commission $1.22 per micro round trip ($0.61 per side; $3.78 per full size NQ or ES round trip) plus 1 tick per side (NQ 0.25 x $2, ES 0.25 x $5). ETFs 1bp per side.
    (Until 5 Oct 2026 the lab used $0.74 per micro per side, $1.48 a round trip. Changed on 6 Oct 2026 to the real Topstep figures.)
  * Unit trade = 1 micro contract (futures) or $10,000 of shares (ETFs). "Sized" trades use fixed dollar risk: contracts = RISK_USD / stop distance,
    floored at 1 micro, capped at MAX_MICROS. Without a stop the distance is 25 percent of the 14 day average session range.
  * Gate (same as algo/harness.py): haircut score (a heuristic from the t statistic, not a probability; algo/multitest.py adds the family count, Holm p and deflated Sharpe) >= 0.85, both halves > 0 (the score and halves must hold in dollars AND in bp, because NQ went from 4,500 to 25,000 while a micro stayed $2 a point), placebo p <= 0.10, n >= 20.
    Placebo = same days, same holding time, random side, random entry minute (1500 draws), the r13 method. The overnight test uses a sign flip placebo instead.
"""
from __future__ import annotations
import json, math, os, sys, time, warnings
from datetime import date, datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NY, UK = ZoneInfo("America/New_York"), ZoneInfo("Europe/London")

NB = 390                                   # bars per session
COMM_RT_MICRO, COMM_RT_FULL = 1.22, 3.78    # Topstep commission per round trip: $1.22 per MNQ or MES, $3.78 per NQ or ES (changed from $0.74 per micro per side on 6 Oct 2026)
COMM = COMM_RT_MICRO / 2                   # per micro per side, charged on entry and again on exit
COST_TEXT = f"futures ${COMM_RT_MICRO:.2f} per micro round trip (${COMM:.2f} per side; ${COMM_RT_FULL:.2f} per full size NQ or ES round trip) plus 1 tick per side"
RISK_USD, MAX_MICROS, ETF_UNIT_USD, ETF_MAX_USD, ETF_BP = 250.0, 10, 10_000.0, 100_000.0, 1.0
GATE_P, HAIR, PLACEBO_MAX, MIN_N, TRIALS, MC_TRIALS, MIN_BARS = 0.85, 0.5, 0.10, 20, 1500, 2000, 300
SPEC = {"NQ": dict(kind="future", pv=2.0, tick=0.25, cache="NQ.F_1m_full.parquet", yahoo="NQ=F"),
        "ES": dict(kind="future", pv=5.0, tick=0.25, cache="ES.F_1m_full.parquet", yahoo="ES=F"),
        "SPY": dict(kind="etf", pv=1.0, tick=0.01, daily="SPY.parquet"),
        "QQQ": dict(kind="etf", pv=1.0, tick=0.01, daily="QQQ.parquet")}


def data_dir() -> str:
    from algo import journal
    return journal.data_dir()


def cache_dir() -> str: return os.environ.get("LAB_CACHE_DIR") or os.path.join(ROOT, "cache", "lse")
def daily_dir() -> str: return os.environ.get("LAB_DAILY_DIR") or os.path.join(ROOT, "algo", "data", "cache")
def ncdf(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def roll_days() -> set:
    """Days inside a quarterly contract roll window (same list the r13 research skipped)."""
    try:
        sys.path.insert(0, ROOT)
        from mf import replicate as R
        return {pd.Timestamp(x).date() for x in R.roll_window_days(range(2016, 2028))}
    except Exception:
        return set()


# ------------------------------------------------------------------ data
class Data:
    """Dense 1m arrays (days x 390) for one instrument, US session only. NaN where no trade printed."""
    def __init__(self, name, dates, o, h, l, c, v, roll=None):
        self.name, self.spec = name, SPEC[name]
        self.dates, self.o, self.h, self.l, self.c, self.v = pd.DatetimeIndex(dates), o, h, l, c, v
        self.D = len(self.dates)
        self.nbars = np.isfinite(c).sum(1)
        self.roll = np.zeros(self.D, bool) if roll is None else roll
        self.ok = (self.nbars >= MIN_BARS) & ~self.roll
        self._cache: dict = {}
        cf = pd.DataFrame(c).ffill(axis=1)
        self.cf = cf.to_numpy()                                  # close forward filled inside the day
        self.day_close = self.cf[:, -1]
        with np.errstate(all="ignore"):
            self.rh, self.rl = np.nanmax(np.where(np.isfinite(c), h, np.nan), 1), np.nanmin(np.where(np.isfinite(c), l, np.nan), 1)
        first = np.argmax(np.isfinite(o), axis=1)
        self.day_open = np.where(np.isfinite(o).any(1), o[np.arange(self.D), first], np.nan)
        self.prev_close = np.r_[np.nan, self.day_close[:-1]]
        tp = (h + l + c) / 3.0
        vol = np.where(np.isfinite(c), np.where(np.isfinite(v) & (v > 0), v, 1.0), 0.0)
        cv = np.cumsum(vol, 1)
        with np.errstate(all="ignore"):
            self.vwap = np.where(cv > 0, np.cumsum(np.where(np.isfinite(c), tp * vol, 0.0), 1) / cv, np.nan)
            rng = np.where(self.ok, self.rh - self.rl, np.nan)
            self.avg_range14 = pd.Series(rng).shift(1).rolling(14, min_periods=5).mean().to_numpy()
            cfb = pd.DataFrame(c).ffill(axis=1).bfill(axis=1).to_numpy()
            self.absmove = np.abs(cfb / self.day_open[:, None] - 1)
        self.nr7 = np.zeros(self.D, bool); self.inside = np.zeros(self.D, bool)
        for d in range(8, self.D):
            w = rng[d - 7:d]
            if np.isfinite(w).all() and w[-1] <= w.min(): self.nr7[d] = True
            if self.ok[d - 1] and self.ok[d - 2] and self.rh[d - 1] < self.rh[d - 2] and self.rl[d - 1] > self.rl[d - 2]: self.inside[d] = True

    @classmethod
    def from_frame(cls, name, df: pd.DataFrame, roll_set=None):
        """df: columns ts (UTC, or a UTC/any tz aware index), open, high, low, close, volume. Keeps 09:30 to 16:00 ET, Monday to Friday."""
        df = df.copy(); df.columns = [str(c).lower() for c in df.columns]
        ts = pd.DatetimeIndex(pd.to_datetime(df["ts"], utc=True)) if "ts" in df.columns else pd.DatetimeIndex(df.index)
        ts = ts.tz_localize("UTC") if ts.tz is None else ts
        et = ts.tz_convert(NY); mod = np.asarray(et.hour * 60 + et.minute - 570)
        keep = (mod >= 0) & (mod < NB) & (np.asarray(et.dayofweek) < 5)
        vals = {k: np.asarray(df[k], float)[keep] for k in ("open", "high", "low", "close")}
        vols = np.asarray(df["volume"], float)[keep] if "volume" in df.columns else np.full(int(keep.sum()), np.nan)
        day = np.asarray(et.tz_localize(None).normalize().values)[keep]; mod = mod[keep]
        order = np.argsort(ts.asi8[keep], kind="stable"); day, mod = day[order], mod[order]
        vals = {k: a[order] for k, a in vals.items()}; vols = vols[order]
        udays, inv = np.unique(day, return_inverse=True); D = len(udays)
        arr = {}
        for k in ("open", "high", "low", "close"):
            a = np.full((D, NB), np.nan); a[inv, mod] = vals[k]; arr[k] = a
        v = np.full((D, NB), np.nan); v[inv, mod] = vols
        dts = pd.DatetimeIndex(udays)
        rs = roll_days() if roll_set is None else roll_set
        roll = np.array([t.date() in rs for t in dts])
        return cls(name, dts, arr["open"], arr["high"], arr["low"], arr["close"], v, roll)


def load_futures(name: str) -> Data:
    p = os.path.join(cache_dir(), SPEC[name]["cache"])
    return Data.from_frame(name, pd.read_parquet(p, columns=["ts", "open", "high", "low", "close", "volume"]))


# ------------------------------------------------------------------ orders, strategies, engine
class Order:
    """side +1 long, -1 short, 0 flat. stop is a price. target_r is a multiple of the fill to stop distance. risk_pts is for sizing only."""
    __slots__ = ("side", "stop", "target_r", "risk_pts")
    def __init__(self, side, stop=None, target_r=None, risk_pts=None): self.side, self.stop, self.target_r, self.risk_pts = side, stop, target_r, risk_pts


class DayView:
    """One session as plain python lists (fast). d is the row in data."""
    def __init__(self, data: Data, d: int):
        self.data, self.d = data, d
        self.o, self.h, self.l, self.c, self.vwap = (a[d].tolist() for a in (data.o, data.h, data.l, data.c, data.vwap))
        self.date = data.dates[d]


class Strategy:
    """Small class with params. Override wants_day, start_day and on_bar. id is unique per parameter set."""
    id = "BASE"; label = "base"; instruments = ("NQ", "ES"); params: dict = {}
    def wants_day(self, data: Data, d: int) -> bool: return True
    def start_day(self, day: DayView): pass
    def on_bar(self, day: DayView, i: int, pos: int): return None
    def run(self, data: Data) -> pd.DataFrame: return run_bars(self, data)


TRADE_COLS = ["d", "side", "e", "x", "entry", "exit", "risk_pts", "why"]


def run_bars(st: Strategy, data: Data) -> pd.DataFrame:
    rows = []; tick = data.spec["tick"]
    for d in range(data.D):
        if not data.ok[d] or not st.wants_day(data, d): continue
        day = DayView(data, d); st.start_day(day); o, h, l, c = day.o, day.h, day.l, day.c
        pos, entry, stop, target, e_i, risk, pending = 0, 0.0, None, None, 0, None, None
        last_c, last_i = None, 0

        def close(x_i, px, why):
            rows.append((d, pos, e_i, x_i, entry, px, risk, why))
        for i in range(NB):
            oi = o[i]
            if oi != oi: continue                                      # no trade printed in this minute
            if pending is not None:                                    # fills at this bar's open
                od, pending = pending, None
                if pos != 0 and od.side != pos: close(i, oi, "signal"); pos = 0
                if od.side != 0 and pos == 0:
                    pos, entry, e_i, stop = od.side, oi, i, od.stop
                    target = None if od.target_r is None or stop is None else entry + pos * od.target_r * abs(entry - stop)
                    risk = abs(entry - stop) if stop is not None else od.risk_pts
            if pos != 0:
                hi, lo = h[i], l[i]
                if pos > 0:
                    if stop is not None and lo <= stop: close(i + 1, min(stop, oi), "stop"); pos = 0
                    elif target is not None and hi >= target + tick: close(i + 1, target, "target"); pos = 0
                else:
                    if stop is not None and hi >= stop: close(i + 1, max(stop, oi), "stop"); pos = 0
                    elif target is not None and lo <= target - tick: close(i + 1, target, "target"); pos = 0
            if c[i] == c[i]: last_c, last_i = c[i], i
            if i < NB - 1: pending = st.on_bar(day, i, pos)
        if pos != 0 and last_c is not None: close(NB, last_c, "close")
    return pd.DataFrame(rows, columns=TRADE_COLS)


# ---- the strategies
class ORB(Strategy):
    """Opening range breakout. Range = first `or_bars` minutes. Enter when a 1m bar closes beyond the range, stop at the other side.
    r = target in R (fill to stop) or None. Exit at bar `exit_bar` open. One trade a day. sides: long or both."""
    def __init__(self, sides="long", r=1.0, or_bars=30, exit_bar=360, last_entry=330, instruments=("NQ", "ES"), quiet_only=False, sid=None):
        self.sides, self.r, self.or_bars, self.exit_bar, self.last_entry, self.instruments, self.quiet_only = sides, r, or_bars, exit_bar, last_entry, instruments, quiet_only
        self.id = sid or f"ORB_{'LONG' if sides == 'long' else 'LS'}_{'NOTGT' if r is None else format(r, 'g') + 'R'}"
        self.params = dict(sides=sides, r=r, or_bars=or_bars, exit_bar=exit_bar, last_entry=last_entry, quiet_only=quiet_only)
        hh, mm = divmod(570 + exit_bar, 60)
        self.label = f"ORB {'long only' if sides == 'long' else 'long and short'}, {or_bars} min range, " + ("no target" if r is None else f"{r:g}R target") + f", exit {hh}:{mm:02d} ET"

    def wants_day(self, data, d):
        if not self.quiet_only: return True
        if d < 11 or not (data.ok[d - 1] and data.ok[d - 2]): return False
        return bool(data.nr7[d] or data.inside[d])

    def start_day(self, day):
        hh, ll = [x for x in day.h[:self.or_bars] if x == x], [x for x in day.l[:self.or_bars] if x == x]
        self.good = len(hh) >= int(0.8 * self.or_bars); self.hi, self.lo = (max(hh), min(ll)) if self.good else (0, 0); self.used = False

    def on_bar(self, day, i, pos):
        if not self.good: return None
        if pos != 0:
            return Order(0) if i + 1 >= self.exit_bar else None
        if self.used or i < self.or_bars or i > self.last_entry: return None
        c = day.c[i]
        if c != c: return None
        if c > self.hi and self.hi > self.lo: self.used = True; return Order(1, stop=self.lo, target_r=self.r)
        if self.sides != "long" and c < self.lo and self.hi > self.lo: self.used = True; return Order(-1, stop=self.hi, target_r=self.r)
        return None


class VwapFlip(Strategy):
    """Long when a 1m bar closes above the session VWAP, short when it closes below. Always in the market after the first signal,
    flipping at each cross. Flat at the close. Signals from bar `start_bar` (bar 0 is one print, VWAP is meaningless)."""
    id = "VWAP_1M"; label = "VWAP 1 minute flip, 09:31 to 16:00 ET, flat at the close"; params = dict(start_bar=1, last_bar=388)
    def __init__(self, start_bar=1, last_bar=388): self.start_bar, self.last_bar = start_bar, last_bar
    def on_bar(self, day, i, pos):
        if i < self.start_bar or i > self.last_bar: return None
        c, v = day.c[i], day.vwap[i]
        if c != c or v != v: return None
        if c > v and pos <= 0: return Order(1)
        if c < v and pos >= 0: return Order(-1)
        return None


class NoiseBand(Strategy):
    """The NQ noise band as run in run_r13_index.py: checks every `spacing` minutes from 10:00 to 15:30 ET. Bands = max/min(open, prior close)
    x (1 +/- mean |move| at that minute over the last 14 sessions). Long above the upper band, short below the lower, exit when price is back
    inside the band or through VWAP, flat at the close."""
    id = "NOISE_BAND"; label = "NQ noise band, 30 minute checks, 14 day sigma, flat at the close"; instruments = ("NQ", "ES")
    def __init__(self, spacing=30, lookback=14): self.spacing, self.lookback = spacing, lookback; self.params = dict(spacing=spacing, lookback=lookback)

    def _prep(self, data):
        c = data._cache.get("noise")
        if c is None:
            valid = np.where(data.nbars >= int(0.8 * NB))[0]; pos = {int(d): k for k, d in enumerate(valid)}; data._cache["noise"] = c = (valid, pos)
        return c

    def wants_day(self, data, d):
        valid, pos = self._prep(data); k = pos.get(d)
        return k is not None and k >= max(self.lookback, 20) and data.nbars[d] >= int(0.8 * NB) and bool(data.ok[d])

    def start_day(self, day):
        data, d = day.data, day.d; valid, pos = self._prep(data); k = pos[d]
        self.sig = np.nanmean(data.absmove[valid[k - self.lookback:k]], axis=0).tolist()
        o, pc = data.day_open[d], data.day_close[valid[k - 1]]
        self.U, self.L, self.o = max(o, pc), min(o, pc), o

    def on_bar(self, day, i, pos):
        c = i + 1
        if c % self.spacing or c < self.spacing or c > NB - self.spacing: return None       # checks at 10:00 ... 15:30
        px, s = day.c[i], self.sig[i]
        if px != px or s != s: return None
        U, L, vw = self.U * (1 + s), self.L * (1 - s), day.vwap[i]
        want_exit = (pos > 0 and px <= max(U, vw)) or (pos < 0 and px >= min(L, vw))
        new = 1 if px > U else -1 if px < L else 0
        if pos != 0 and want_exit and new == pos: return None        # r13 would exit and re-enter at once, here it simply stays in
        if new != 0 and (pos == 0 or want_exit): return Order(new, risk_pts=s * self.o)
        if want_exit: return Order(0)
        return None


class Overnight(Strategy):
    """Long at the 16:00 ET close, out at the next session's 09:30 open. NOT Topstep legal (it holds past 15:10 CT). Futures use the 1m bars,
    ETFs use daily open and close."""
    id = "OVERNIGHT"; label = "Overnight: long 16:00 ET close to next 09:30 ET open"; instruments = ("NQ", "ES", "SPY", "QQQ"); params: dict = {}
    def run(self, data: Data) -> pd.DataFrame:
        if data.spec["kind"] == "future":
            first = np.argmax(np.isfinite(data.o), axis=1); op = data.day_open; rows = []
            for d in range(data.D - 1):
                if not (data.ok[d] and data.ok[d + 1]) or data.roll[d + 1]: continue
                en, ex = data.day_close[d], op[d + 1]
                if np.isfinite(en) and np.isfinite(ex): rows.append((d, 1, NB, NB, en, ex, np.nan, "overnight"))
            return pd.DataFrame(rows, columns=TRADE_COLS)
        raise ValueError("use run_overnight_etf for ETFs")


def run_overnight_etf(name: str) -> tuple[pd.DataFrame, Data]:
    """Daily ETF overnight trades as a frame shaped like intraday trades. d indexes the daily table kept on the returned pseudo Data."""
    df = pd.read_parquet(os.path.join(daily_dir(), SPEC[name]["daily"])); df.index = pd.to_datetime(df.index); df = df.sort_index().dropna(subset=["Open", "Close"])
    D = len(df); z = np.full((D, NB), np.nan)
    data = Data.__new__(Data); data.name, data.spec, data.dates, data.D = name, SPEC[name], df.index, D
    data.o, data.h, data.l, data.c, data.v = z, z, z, z, z
    data.roll, data.ok, data.nbars, data._cache = np.zeros(D, bool), np.ones(D, bool), np.full(D, NB), {}
    data.day_close, data.day_open = df["Close"].to_numpy(float), df["Open"].to_numpy(float)
    data.avg_range14 = pd.Series((df["High"] - df["Low"]).to_numpy(float)).shift(1).rolling(14, min_periods=5).mean().to_numpy()
    data.daily = df
    rows = [(d, 1, NB, NB, data.day_close[d], data.day_open[d + 1], np.nan, "overnight") for d in range(D - 1)]
    return pd.DataFrame(rows, columns=TRADE_COLS), data


# ------------------------------------------------------------------ pricing and statistics
def cost_side_unit(spec, entry=None):
    """Cost of one side for one unit (1 micro, or $10k of shares)."""
    return COMM + spec["tick"] * spec["pv"] if spec["kind"] == "future" else ETF_BP * 1e-4 * ETF_UNIT_USD


def unit_pnl(spec, side, en, ex):
    """Net $ of one unit trade after costs. Works on scalars and arrays."""
    en, ex = np.asarray(en, float), np.asarray(ex, float)
    if spec["kind"] == "future":
        return side * (ex - en) * spec["pv"] - 2 * (COMM + spec["tick"] * spec["pv"])
    q = ETF_UNIT_USD / en
    return side * (ex - en) * q - ETF_BP * 1e-4 * (en + ex) * q


def price_trades(tr: pd.DataFrame, data: Data) -> pd.DataFrame:
    """Add dates, gross, cost, net for one unit, the fixed risk multiplier and bp columns."""
    df = tr.copy(); sp = data.spec
    for k in ("date", "gross", "cost", "net", "scale", "net_sized", "bp", "cost_bp", "notional"): df[k] = pd.Series(dtype=float)
    if df.empty: return df
    d = df.d.to_numpy(int); side, en, ex = df.side.to_numpy(float), df.entry.to_numpy(float), df.exit.to_numpy(float)
    df["date"] = data.dates[d]
    risk = df.risk_pts.to_numpy(float); fb = 0.25 * data.avg_range14[d]
    risk = np.where(np.isfinite(risk) & (risk > 0), risk, np.where(np.isfinite(fb) & (fb > 0), fb, en * 0.005))
    if sp["kind"] == "future":
        df["gross"] = side * (ex - en) * sp["pv"]; df["cost"] = 2 * (COMM + sp["tick"] * sp["pv"]); df["notional"] = en * sp["pv"]
        df["scale"] = np.clip(np.floor(RISK_USD / (risk * sp["pv"])), 1, MAX_MICROS)
    else:
        q = ETF_UNIT_USD / en; df["gross"] = side * (ex - en) * q; df["cost"] = ETF_BP * 1e-4 * (en + ex) * q; df["notional"] = ETF_UNIT_USD
        shares = np.maximum(np.floor(np.minimum(RISK_USD / risk, ETF_MAX_USD / en)), 1); df["scale"] = shares / q
    df["net"] = df.gross - df.cost; df["net_sized"] = df.net * df.scale
    df["bp"] = df.net / df.notional * 1e4; df["cost_bp"] = df.cost / df.notional * 1e4
    return df


def clustered_t(x: np.ndarray, keys) -> tuple[float, float]:
    n, m = len(x), x.mean(); g = pd.Series(x - m).groupby(np.asarray(keys)).sum()
    if len(g) < 2: return float("nan"), float("nan")
    se = math.sqrt(float((g ** 2).sum())) / n
    return (m / se if se > 0 else float("nan")), se


def max_drawdown(x: np.ndarray) -> float:
    cum = np.cumsum(x); peak = np.maximum.accumulate(np.maximum(cum, 0)); return float((peak - cum).max()) if len(x) else 0.0


def daily_series(df: pd.DataFrame, col="net") -> pd.Series:
    return df.groupby("date")[col].sum() if len(df) else pd.Series(dtype=float)


def placebo_intraday(df: pd.DataFrame, data: Data, rng) -> tuple[float, float]:
    """(mean of the trades used, p) with random entry minutes: same day, same holding time in bars, random side, same costs.
    The side is random because a breakout trade only happens on days that already went its way, so a same side placebo on the same day would just collect that day's drift."""
    n = len(df); idx = np.arange(n) if n <= 6000 else np.sort(rng.choice(n, 6000, replace=False)); sub = df.iloc[idx]
    tot, used, cache, sp = np.zeros(TRIALS), 0, {}, data.spec
    for d, side, e, x in zip(sub.d.to_numpy(int), sub.side.to_numpy(int), sub.e.to_numpy(int), sub.x.to_numpy(int)):
        h = int(x - e)
        if h <= 0 or h > NB - 1: continue
        V = cache.get(d)
        if V is None: V = cache[d] = np.append(pd.Series(data.o[d]).ffill().bfill().to_numpy(), data.day_close[d])
        es = np.arange(1, NB - h + 1); pe, px = V[es], V[es + h]; ok = np.isfinite(pe) & np.isfinite(px)
        if not ok.any(): continue
        pos_, neg_ = unit_pnl(sp, 1, pe[ok], px[ok]), unit_pnl(sp, -1, pe[ok], px[ok]); k = rng.integers(len(pos_), size=TRIALS)
        tot += np.where(rng.random(TRIALS) < 0.5, pos_[k], neg_[k]); used += 1
    if used == 0: return float("nan"), 1.0
    plc = tot / used; actual = float(sub.net.mean()); return actual, float((plc >= actual).mean())


def placebo_sign(df: pd.DataFrame, rng) -> tuple[float, float]:
    """Sign flip test for the overnight trades: random long or short on the same nights, same costs."""
    g, c = df.gross.to_numpy(float), df.cost.to_numpy(float); actual = float((g - c).mean())
    signs = np.where(rng.random((TRIALS, len(g))) < 0.5, -1.0, 1.0); plc = (signs * g[None, :] - c[None, :]).mean(1)
    return actual, float((plc >= actual).mean())


def mc_drawdown(x: np.ndarray, rng) -> dict:
    """Shuffle the order of the sized trades (daily totals when there are more than 4000 trades). Drawdown in dollars."""
    if len(x) < 5: return {"mc_dd50": None, "mc_dd95": None, "mc_p2000": None}
    m = np.tile(x, (MC_TRIALS, 1)); m = rng.permuted(m, axis=1); cum = np.cumsum(m, axis=1)
    peak = np.maximum.accumulate(np.maximum(cum, 0), axis=1); dd = (peak - cum).max(axis=1)
    return {"mc_dd50": round(float(np.percentile(dd, 50)), 0), "mc_dd95": round(float(np.percentile(dd, 95)), 0), "mc_p2000": round(float((dd > 2000).mean()), 3)}


def evaluate(st: Strategy, inst: str, tr: pd.DataFrame, data: Data, noise: pd.Series | None = None, seed: int = 7, sign_test: bool = False) -> dict:
    """The lab protocol for one strategy on one instrument. tr = raw trades from the engine."""
    row = {"id": st.id, "inst": inst, "label": st.label, "n": int(len(tr))}
    df = price_trades(tr, data)
    if len(df) < 2:
        row.update(gate="fail:n", reasons=["n"], verdict=f"FAIL {st.id} {inst}: only {len(df)} trades"); return row
    df = df.sort_values(["date", "e"], kind="stable").reset_index(drop=True); net = df.net.to_numpy(float); n = len(net)
    rng = np.random.default_rng(seed); sessions = int(data.ok.sum()) if inst in ("NQ", "ES") else max(int(data.D - 1), 1)
    keys = df.date.dt.to_period("W").astype(str).values; t, se = clustered_t(net, keys); mean = float(net.mean())
    p_usd = ncdf(HAIR * mean / se) if se and se > 0 else 0.5
    bp = df.bp.to_numpy(float); t_bp, se_bp = clustered_t(bp, keys); p_bp = ncdf(HAIR * float(bp.mean()) / se_bp) if se_bp and se_bp > 0 else 0.5
    p = min(p_usd, p_bp)                                            # dollars AND bp: NQ went from 4,500 to 25,000 while a micro stayed $2 a point
    half = n // 2; h1, h2 = float(net[:half].mean()), float(net[half:].mean()); hb1, hb2 = float(bp[:half].mean()), float(bp[half:].mean())
    pm, pp = placebo_sign(df, rng) if sign_test else placebo_intraday(df, data, rng)
    alld = data.dates[data.ok] if inst in ("NQ", "ES") else data.dates[:-1]
    dsz = daily_series(df, "net_sized").reindex(alld).fillna(0.0).to_numpy(float); dun = daily_series(df, "net")
    sharpe = float(dsz.mean() / dsz.std(ddof=1) * math.sqrt(252)) if dsz.std(ddof=1) > 0 else 0.0
    mcx = df.net_sized.to_numpy(float) if n <= 4000 else dsz
    corr = None
    if noise is not None and st.id != "NOISE_BAND":
        u = dun.index.union(noise.index); a, b = dun.reindex(u).fillna(0.0), noise.reindex(u).fillna(0.0)
        corr = round(float(np.corrcoef(a, b)[0, 1]), 3) if a.std() > 0 and b.std() > 0 else None
    gross_abs = float(df.gross.abs().sum()); reasons = []
    if n < MIN_N: reasons.append("n")
    if p < GATE_P: reasons.append("P")
    if not (h1 > 0 and h2 > 0 and hb1 > 0 and hb2 > 0): reasons.append("halves")
    if pp > PLACEBO_MAX: reasons.append("placebo")
    row.update(dict(h1_bp=round(hb1, 2), h2_bp=round(hb2, 2), P_usd=round(p_usd, 3), P_bp=round(p_bp, 3),
        tpd=round(n / sessions, 3), win=round(float((net > 0).mean()), 3), net=round(mean, 2), gross_trade=round(float(df.gross.mean()), 2), cost_trade=round(float(df.cost.mean()), 2),
        net_day=round(float(dsz.mean()), 2), sharpe=round(sharpe, 2), maxdd=round(max_drawdown(dsz), 0), h1=round(h1, 2), h2=round(h2, 2), t_wk=round(t, 2), P=round(p, 3),
        placebo_p=round(pp, 3), corr_noise=corr, mean_bp=round(float(bp.mean()), 2), sd_bp=round(float(bp.std(ddof=1)), 2), cost_bp=round(float(df.cost_bp.mean()), 2),
        first=str(df.date.iloc[0].date()), last=str(df.date.iloc[-1].date()), stops=int((df.why == "stop").sum()), targets=int((df.why == "target").sum()),
        gate="PASS" if not reasons else "fail:" + ",".join(reasons), reasons=reasons, **mc_drawdown(mcx, rng)))
    row["verdict"] = (f"{'PASS' if not reasons else 'FAIL'} {st.id} {inst}: n {n}, {row['tpd']} a day, net ${mean:+.2f} per trade after costs, ${row['net_day']:+.2f} a day at ${RISK_USD:.0f} risk, "
                      f"Sharpe {row['sharpe']}, max DD ${row['maxdd']:.0f}, halves {h1:+.2f} and {h2:+.2f}, haircut score {p:.3f}, placebo p {pp:.3f}."
                      + ("" if not reasons else " Failed: " + ", ".join(reasons) + "."))
    return row


# ------------------------------------------------------------------ the lab run
def es_quiet_orb() -> ORB:
    s = ORB("both", None, or_bars=30, exit_bar=385, last_entry=270, instruments=("ES", "NQ"), quiet_only=True, sid="ES_QUIET_ORB")
    s.label = "Quiet day ORB (run_r13_index S4): prior day NR7 or inside, 30 min range, both ways, stop other side, exit 15:55 ET"; return s


def lineup() -> list[Strategy]:
    return [ORB("long", 1.0), ORB("long", 2.0), ORB("both", 1.0), ORB("both", 2.0), VwapFlip(), NoiseBand(), es_quiet_orb(), Overnight()]


def edge_id(st: Strategy, inst: str) -> str: return f"{st.id}_{inst}"
def run_dir() -> str:
    d = os.path.join(data_dir(), "intraday_lab") if os.environ.get("LIVING_DATA_DIR") else os.path.join(ROOT, "desk", "intraday_lab")
    os.makedirs(d, exist_ok=True); return d


def run_one(st: Strategy, inst: str, D: dict, noise) -> tuple[dict, pd.DataFrame]:
    if inst in ("SPY", "QQQ"): tr, data = run_overnight_etf(inst)
    else: data = D[inst]; tr = st.run(data)
    row = evaluate(st, inst, tr, data, noise=noise, sign_test=isinstance(st, Overnight)); row["edge"] = edge_id(st, inst)
    return row, (price_trades(tr, data) if len(tr) else tr)


def run_lab(only: str | None = None, register: bool = True, data: dict | None = None, log=print) -> list[dict]:
    t0 = time.time(); D = data or {k: load_futures(k) for k in ("NQ", "ES")}
    log(f"[{time.time() - t0:.0f}s] data: " + ", ".join(f"{k} {v.D} sessions {v.dates[0].date()} to {v.dates[-1].date()}, {int(v.ok.sum())} usable" for k, v in D.items()))
    noise = None; res = []; order = sorted(lineup(), key=lambda s: s.id != "NOISE_BAND")           # noise band first, everything is compared to it
    for st in order:
        for inst in st.instruments:
            if inst not in D and inst not in ("SPY", "QQQ"): continue
            if only and only not in (st.id, edge_id(st, inst)): continue
            row, priced = run_one(st, inst, D, noise); res.append(row)
            if st.id == "NOISE_BAND" and inst == "NQ" and len(priced): noise = daily_series(priced, "net")
            log(f"[{time.time() - t0:.0f}s] {row['verdict']}")
    if not res: return res
    for r in res:
        r["run_uk"] = datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S")
    json.dump(res, open(os.path.join(data_dir(), "intraday_lab_results.json"), "w"), indent=1, default=str)
    write_report(res); _ledger(res)
    if register: r_ = register_ladder(res); [log(x) for x in r_]
    return res


def _ledger(res):
    try:
        from algo import harness
        for r in res:
            bp = r.get("mean_bp")
            harness._ledger_add(f"lab:{r['edge']}", r["edge"], {"n": r["n"], "mean_bp": bp, "t_clustered": r.get("t_wk"), "p_haircut": r.get("P"), "placebo_p": r.get("placebo_p"),
                                                               "half1_bp": r.get("h1_bp"), "half2_bp": r.get("h2_bp"), "gate_pass": r.get("gate") == "PASS", "reasons": r.get("reasons", [])})
    except Exception as e:
        print(f"ledger skipped: {type(e).__name__}: {e}")


def register_ladder(res) -> list[str]:
    """Passing strategies become TESTED (backtest mean and sd in bp per unit trade). The ES quiet day ORB goes on as WATCH whatever the verdict.
    The noise band is NOISE_NQ (already on the ladder, run by the live desk) and overnight on futures is reference only."""
    from algo import ladder
    out = []
    for r in res:
        if r["id"] == "NOISE_BAND" or r.get("mean_bp") is None or (r["id"] == "OVERNIGHT" and r["inst"] in ("NQ", "ES")): continue
        note = f"intraday lab, n {r['n']}, net ${r['net']:+.2f} per unit trade, haircut score {r['P']}, placebo p {r['placebo_p']}"
        if r["edge"] == "ES_QUIET_ORB_ES": out.append(f"{r['edge']}: {ladder.register_watch(r['edge'], r['gate'] == 'PASS', r['mean_bp'], r['sd_bp'], note)}")
        elif r["gate"] == "PASS": out.append(f"{r['edge']}: {ladder.register_tested(r['edge'], True, r['mean_bp'], r['sd_bp'], note)}")
        else: out.append(f"{r['edge']}: {ladder.register_tested(r['edge'], False, 0, 0, '')}")
    return out


def write_report(res, path=None) -> str:
    f = lambda x, fmt="{:+.2f}": "" if x is None else fmt.format(x)
    L = [f"# Intraday lab, {datetime.now(UK):%a %d %b %Y %H:%M} UK", "",
         f"Same data, same fills (next bar open), same costs for every row. Futures: $1.22 per micro round trip ($0.61 per side) plus 1 tick per side. ETFs: 1bp per side. "
         f"Net per trade is for 1 micro (ETFs $10,000). Per day is at fixed ${RISK_USD:.0f} risk per trade ({MAX_MICROS} micro cap). Gate: haircut score >= {GATE_P}, both halves above zero, placebo p <= {PLACEBO_MAX}, n >= {MIN_N}. "
         f"{len(res)} variants were tried in this run, so treat every haircut score (a heuristic from the t statistic, not a probability) as optimistic: the family wise count and the Holm and deflated Sharpe adjustments are in desk/EVIDENCE.md.", "",
         "| strategy | inst | n | per day | net $ per trade | $ per day | Sharpe | max DD $ | haircut score | halves $ | placebo p | corr to noise | MC DD 95% $ | verdict |", "|" + "---|" * 14]
    for r in res:
        if "P" not in r: L.append(f"| {r['id']} | {r['inst']} | {r['n']} |  |  |  |  |  |  |  |  |  |  | fail:n |"); continue
        L.append(f"| {r['id']} | {r['inst']} | {r['n']} | {r['tpd']} | {r['net']:+.2f} | {r['net_day']:+.2f} | {r['sharpe']} | {r['maxdd']:.0f} | {r['P']} | {r['h1']:+.1f} / {r['h2']:+.1f} | {r['placebo_p']} | {f(r['corr_noise'], '{:+.2f}')} | {f(r['mc_dd95'], '{:.0f}')} | {r['gate']} |")
    L += ["", "## Cost drag", "", "| strategy | inst | gross $ per trade | cost $ per trade | trades per day | stops | targets |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['id']} | {r['inst']} | {r['gross_trade']:+.2f} | {r['cost_trade']:.2f} | {r['tpd']} | {r['stops']} | {r['targets']} |" for r in res if "P" in r]
    L += ["", "## Verdicts", ""] + [f"* {r['verdict']}" for r in res]
    L += ["", "Notes: the noise band skips its own correlation. Overnight holds past 15:10 CT, so it is NOT Topstep legal; SPY and QQQ overnight use daily open and close for the Alpaca sleeve. "
          "SPY and QQQ 1 minute bars are not in the cache (Yahoo only keeps 7 days), so the intraday ETF versions were skipped. Paper only, no orders."]
    p = path or os.path.join(run_dir(), f"lab_{datetime.now(UK):%Y%m%d}.md"); open(p, "w").write("\n".join(L) + "\n"); return p


# ------------------------------------------------------------------ paper journal from Yahoo bars
PAPER_SKIP = ("NOISE_BAND", "OVERNIGHT")        # the noise band has the live desk journal, overnight futures is reference only, ETF overnight has its own routine below


def _flat(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy(); d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]; return d


DATA_SOURCE = {}   # inst -> label of the data really used by fetch_1m(); an injected fetch (tests) is labelled yahoo_delayed


def fetch_1m(inst: str, now: datetime | None = None) -> pd.DataFrame:
    """Data version lse_vault_v1 (11 Oct 2026): vault NQ.F or ES.F 1m bars for the last 4 weeks, holes filled from Yahoo, Yahoo alone if the vault fails (algo/lse_feed.py).
    Tests replace this function."""
    from algo import lse_feed
    df, label, info = lse_feed.minutes(SPEC[inst]["yahoo"], 28, lambda: fetch_1m_yahoo(inst, now)); DATA_SOURCE[inst] = label
    return pd.DataFrame({"ts": df.index, "open": df["Open"].to_numpy(float), "high": df["High"].to_numpy(float), "low": df["Low"].to_numpy(float),
                         "close": df["Close"].to_numpy(float), "volume": df["Volume"].to_numpy(float)}).reset_index(drop=True)


def fetch_1m_yahoo(inst: str, now: datetime | None = None) -> pd.DataFrame:
    """Yahoo NQ=F or ES=F 1m bars for about the last 4 weeks (Yahoo allows 7 days per request)."""
    import yfinance as yf
    end = pd.Timestamp(now or datetime.now(ZoneInfo("UTC"))).tz_convert("UTC").normalize() + pd.Timedelta(days=1); frames = []
    for _ in range(4):
        start = end - pd.Timedelta(days=7)
        d = yf.download(SPEC[inst]["yahoo"], start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), interval="1m", progress=False, auto_adjust=False)
        if d is not None and len(d):
            d = _flat(d); idx = pd.DatetimeIndex(d.index); idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
            frames.append(pd.DataFrame({"ts": idx, "open": d["Open"].to_numpy(float), "high": d["High"].to_numpy(float), "low": d["Low"].to_numpy(float),
                                        "close": d["Close"].to_numpy(float), "volume": d["Volume"].to_numpy(float)}))
        end = start
    if not frames: raise ValueError(f"no Yahoo 1m data for {inst}")
    return pd.concat(frames).drop_duplicates("ts").sort_values("ts").reset_index(drop=True)


def fetch_daily(sym: str) -> pd.DataFrame:
    import yfinance as yf
    d = _flat(yf.download(sym, period="1mo", auto_adjust=False, progress=False)).dropna(subset=["Open", "Close"]); d.index = pd.to_datetime(d.index).tz_localize(None); return d


def complete_days(data: Data, now: datetime) -> list:
    n = now.astimezone(NY); out = []
    for d in range(data.D):
        day = data.dates[d]
        if data.nbars[d] >= 385 and (day.date() < n.date() or n.time() >= datetime(2000, 1, 1, 16, 5).time()) and day.date() <= n.date(): out.append(d)
    return out


def paper(target: date | None = None, now: datetime | None = None, fetch=None, keep_days: int = 3, fetch_d=None) -> dict:
    """Rebuild the latest complete session(s) from Yahoo 1m bars with the lab engine and journal the trades as source paper.
    Only strategies on the ladder (TESTED, WATCH or PAPER) are journalled. Deduped on edge, date and symbol, so a rerun changes nothing.
    Several trades in one day are summed into one row (sides and prices of the first entry and last exit)."""
    from algo import ladder, journal
    now = now or datetime.now(UK); L = ladder.load()["edges"]; out = {"rows": 0, "days": [], "notes": []}
    todo = [(st, inst) for st in lineup() if st.id not in PAPER_SKIP for inst in st.instruments if inst in ("NQ", "ES")
            and L.get(edge_id(st, inst), {}).get("stage") in ("TESTED", "WATCH", "PAPER")]
    for inst in sorted({i for _, i in todo}):
        try: data = Data.from_frame(inst, (fetch or fetch_1m)(inst))
        except Exception as e: out["notes"].append(f"{inst}: no bars ({type(e).__name__}: {str(e)[:60]})"); continue
        cd = complete_days(data, now)
        days = [d for d in cd if data.dates[d].date() == target] if target else cd[-keep_days:]
        out["days"] += [str(data.dates[d].date()) for d in days]
        for st, i in [x for x in todo if x[1] == inst]:
            px = price_trades(st.run(data), data)
            for d in days:
                g = px[px.d == d]
                if g.empty: continue
                a, z = g.iloc[0], g.iloc[-1]
                out["rows"] += bool(journal.record_settled(edge_id(st, inst), str(data.dates[d].date()), inst, "long" if a.side > 0 else "short", a.entry, 0, round(float(g.cost_bp.sum()), 2),
                                                           {"lab": "intraday", "trades": int(len(g)), "data": "yahoo_delayed" if fetch else DATA_SOURCE.get(inst, "yahoo_delayed")}, str(data.dates[d].date()), z.exit, float(g.bp.sum()), source="paper"))
    out["rows"] += paper_overnight_etf(now, fetch_d or fetch_daily, L)
    return out


def paper_overnight_etf(now: datetime, fetch_d, L) -> int:
    """SPY and QQQ overnight (only when registered on the ladder): last close to next open, from Yahoo daily bars. Latest 3 finished pairs, deduped."""
    from algo import journal
    n, ny = 0, now.astimezone(NY)
    for inst in ("SPY", "QQQ"):
        eid = f"OVERNIGHT_{inst}"
        if L.get(eid, {}).get("stage") not in ("TESTED", "WATCH", "PAPER"): continue
        try: df = fetch_d(inst).sort_index()
        except Exception: continue
        for k in range(max(len(df) - 4, 0), len(df) - 1):
            day, nxt = df.index[k], df.index[k + 1]
            if nxt.date() > ny.date() or (nxt.date() == ny.date() and ny.time() < datetime(2000, 1, 1, 9, 45).time()): continue
            en, ex = float(df["Close"].iloc[k]), float(df["Open"].iloc[k + 1]); net = float(unit_pnl(SPEC[inst], 1, en, ex))
            n += bool(journal.record_settled(eid, str(day.date()), inst, "long", en, 1, round(2 * ETF_BP, 2), {"lab": "overnight"}, str(nxt.date()), ex, net / ETF_UNIT_USD * 1e4, source="paper"))
    return n


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in ("run", "paper"): raise SystemExit("usage: python3 -m algo.intraday_lab run [--only ID] [--no-register] | paper [--date YYYY-MM-DD]")
    if argv[0] == "run":
        only = argv[argv.index("--only") + 1] if "--only" in argv else None
        res = run_lab(only=only, register="--no-register" not in argv)
        print(f"report written to {run_dir()}"); return 0 if res else 1
    tgt = date.fromisoformat(argv[argv.index("--date") + 1]) if "--date" in argv else None
    r = paper(target=tgt); print(f"intraday paper journal: {r['rows']} new rows, sessions {', '.join(r['days']) or 'none'}" + (f"; {'; '.join(r['notes'])}" if r["notes"] else "")); return 0


if __name__ == "__main__":
    sys.exit(main())
