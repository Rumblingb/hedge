"""Daily option test engine for QQQ (last trade prices, no quotes). Research only. Rules are in PREREG.md."""
import glob, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
C = "/Users/brain/lse-edge/options/cache/earn1d/"
def load(sym="QQQ"):
    fs = sorted(glob.glob(C + f"{sym}_1d*.parquet")); d = pd.concat([pd.read_parquet(f, columns=["ts", "expiry", "opt_type", "strike", "close", "volume"]) for f in fs]).drop_duplicates(["ts", "expiry", "opt_type", "strike"])
    d["date"] = pd.to_datetime(d.ts).dt.tz_localize(None).dt.normalize(); d["expiry"] = pd.to_datetime(d.expiry); d["dte"] = (d.expiry - d.date).dt.days
    return d[["date", "expiry", "opt_type", "strike", "close", "volume", "dte"]]
class Book:
    def __init__(self, sym="QQQ"):
        self.o = load(sym); px = yf.download(sym, start="2020-01-01", auto_adjust=False, progress=False); px.columns = [c[0] if isinstance(c, tuple) else c for c in px.columns]
        self.px = px; self.c = px["Close"]; self.rv = np.log(self.c).diff().rolling(20).std() * np.sqrt(252)
        self.byday = {k: g for k, g in self.o[(self.o.dte >= 1) & (self.o.dte <= 45)].groupby("date")}; self.days = sorted(self.byday); self.first, self.last = self.days[0], self.days[-1]
        self.series = None
    def expiry(self, day, lo=25, hi=40, target=30):
        g = self.byday.get(day)
        if g is None: return None
        e = g[(g.dte >= lo) & (g.dte <= hi)]
        if e.empty: return None
        ex = e.groupby("expiry").volume.sum(); cand = pd.Series({k: abs((k - day).days - target) for k in ex.index[ex > 0]})
        return cand.idxmin() if len(cand) else None
    def leg(self, day, exp, kind, target_strike, minvol=10):
        g = self.byday.get(day)
        if g is None: return None
        q = g[(g.expiry == exp) & (g.opt_type == kind) & (g.volume >= minvol) & (g.close > 0)]
        if q.empty: return None
        r = q.iloc[(q.strike - target_strike).abs().values.argmin()]
        return float(r.strike), float(r.close)
    def sd(self, day, exp):
        s, v = self.c.get(day), self.rv.get(day)
        return None if s is None or v is None or not np.isfinite(v) else float(s * v * np.sqrt(max((exp - day).days, 1) / 365.0))
    def settle(self, exp):
        i = self.c.index.searchsorted(exp)
        if i >= len(self.c): return None
        d = self.c.index[i]
        return float(self.c.iloc[i]) if (d - exp).days <= 3 else None
    @staticmethod
    def cost(p): return max(0.02, 0.02 * p)
    def payoff(self, kind, strike, S): return max(S - strike, 0.0) if kind == "C" else max(strike - S, 0.0)
    def mark(self, day, exp, kind, strike):
        g = self.byday.get(day)
        if g is None: return None
        q = g[(g.expiry == exp) & (g.opt_type == kind) & (g.strike == strike) & (g.volume > 0)]
        return float(q.close.iloc[0]) if len(q) else None
def dip_days(px):
    c, h, l = px["Close"], px["High"], px["Low"]; dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (c - l) / (h - l)
    return (rsi < 10) & (ibs < 0.25)
def tclu(x, dates):
    x = np.asarray(x, float); k = pd.to_datetime(list(dates)).strftime("%Y-%m"); g = pd.Series(x).groupby(np.asarray(k)).agg(["sum", "count"]); m = g["sum"].sum() / g["count"].sum()
    if len(g) < 3: return m, np.nan
    res = g["sum"] - m * g["count"]; return m, m / (np.sqrt((res ** 2).sum()) / g["count"].sum() * np.sqrt(len(g) / (len(g) - 1)))
