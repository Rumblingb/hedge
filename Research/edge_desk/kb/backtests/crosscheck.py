"""1 year and 5 year backtests of the noise breakout, run twice: my engine (noise_exits/engine.py) and the open source
backtesting.py framework as an independent execution engine on the same bars and the same bands. Research only, no orders.
Run with the scratch venv python (backtesting.py is installed there, not system wide)."""
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_exits")
from engine import *
from backtesting import Backtest, Strategy
OUT = "/Users/brain/data/research/edge_desk_kb/backtests/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; LSE = ROOT + "/cache/lse/"
S0, S1, BAR, CHECKS, FLAT = 570, 960, 5, list(range(600, 931, 30)), 955

def to5(d):
    """1 minute futures bars to 5 minute bars."""
    g = d.set_index("ts").resample("5min", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna(subset=["open"]).reset_index()
    et = g["ts"].dt.tz_convert("America/New_York"); g["et_date"] = et.dt.date; g["mod"] = et.dt.hour * 60 + et.dt.minute
    return g

def frame(days, dates, M, pc, skip, lookback=14):
    """One row per session bar with the band, VWAP and flags the rule needs, so a second engine can trade the same signals."""
    rows = []
    for j, d in enumerate(dates):
        a = days[d]; n = len(a["mod"]); p = pc.get(d, np.nan); ok = j >= lookback and d not in skip and np.isfinite(p)
        U = np.full(n, np.nan); L = np.full(n, np.nan); chk = np.zeros(n, bool); flt = np.zeros(n, bool)
        vol = np.nan_to_num(a["volume"]); tp = (a["high"] + a["low"] + a["close"]) / 3; vw = np.cumsum(tp * vol) / np.maximum(np.cumsum(vol), 1e-9)
        if ok:
            sig = np.nanmean(M[j - lookback:j], axis=0); o = a["open"][0]; idx = {m: i for i, m in enumerate(a["mod"])}
            for c in CHECKS + [FLAT]:
                ip, io = idx.get(c - BAR), idx.get(c)
                if ip is None or io is None: continue
                if c == FLAT: flt[ip] = True; break
                s_ = sig[(c - BAR - S0) // BAR]; U[ip] = max(o, p) * (1 + s_); L[ip] = min(o, p) * (1 - s_); chk[ip] = True
        ts = pd.Timestamp(d) + pd.to_timedelta(a["mod"], unit="m")
        rows.append(pd.DataFrame({"Open": a["open"], "High": a["high"], "Low": a["low"], "Close": a["close"], "Volume": vol, "U": U, "L": L, "VW": vw, "chk": chk, "flt": flt}, index=ts))
    return pd.concat(rows)

class Noise(Strategy):
    def init(self): pass
    def next(self):
        d = self.data; px = d.Close[-1]; long_, short_ = self.position.is_long, self.position.is_short
        if d.flt[-1]:
            if self.position: self.position.close()
            return
        if not d.chk[-1]: return
        flat = not self.position
        if long_ and px <= max(d.U[-1], d.VW[-1]): self.position.close(); flat = True
        elif short_ and px >= min(d.L[-1], d.VW[-1]): self.position.close(); flat = True
        if flat:
            if px > d.U[-1]: self.buy(size=1)
            elif px < d.L[-1]: self.sell(size=1)

def stats(pnl_by_day, n_tr, wins, label, unit):
    x = pnl_by_day; c = x.cumsum(); dd = (c - c.cummax().clip(lower=0)).min(); sh = x.mean() / x.std(ddof=1) * np.sqrt(252) if x.std() > 0 else np.nan
    pos, neg = x[x > 0].sum(), -x[x < 0].sum()
    return dict(window=label, trades=n_tr, win_pct=round(wins * 100, 1), net=round(x.sum(), 2), unit=unit, per_trade=round(x.sum() / max(n_tr, 1), 3), daily_sharpe=round(sh, 2), max_dd=round(dd, 2), pf_days=round(pos / neg, 2) if neg > 0 else np.nan, best5pct_days_share=round(x.sort_values(ascending=False)[:max(1, int(0.05 * (x != 0).sum()))].sum() / x.sum(), 2) if x.sum() > 0 else np.nan)

END = pd.Timestamp("2026-10-09"); WIN = {"1 year": END - pd.DateOffset(years=1), "5 years": END - pd.DateOffset(years=5), "all data": pd.Timestamp("2000-01-01")}
MK = {"QQQ (Alpaca), 5m bars": dict(d=load([NX + "QQQ_5m.parquet"]), cost_side=lambda px: px * 1e-4, unit="USD per share", bp=True),
      "NQ futures, 5m bars from 1m": dict(d=to5(load([LSE + "NQ.F_1m_full.parquet", LSE + "NQ.F_1m_ext.parquet"])), cost_side=lambda px: 0.555, unit="points per contract", bp=False)}
rows, cmp_rows = [], []
for name, m in MK.items():
    days, pc, skip = session_days(m["d"], S0, S1, BAR); dates, M = noise_matrix(days, S0, S1, BAR)
    t = run(days, dates, M, pc, skip, S0, CHECKS, FLAT, bar=BAR); t["cost"] = [m["cost_side"](a) + m["cost_side"](b) for a, b in zip(t.entry, t.exit)]; t["net"] = t.gross - t.cost
    F = frame(days, dates, M, pc, skip); F.to_parquet(OUT + f"frame_{name.split()[0]}.parquet")
    for lab, start in WIN.items():
        w = t[pd.to_datetime(t.date) > start]; alld = [d for d in dates if pd.Timestamp(d) > start]
        mine = w.net.groupby(w.date).sum().reindex(alld, fill_value=0.0); r = stats(mine, len(w), (w.net > 0).mean(), lab, m["unit"]); r.update(market=name, engine="mine", first=str(alld[0]), last=str(alld[-1]))
        if m["bp"]: r["net_pct_of_price"] = round((w.net / w.entry).sum() * 100, 1)
        rows.append(r)
        f = F[F.index > start + pd.Timedelta(days=1)]
        bt = Backtest(f, Noise, cash=10_000_000, commission=(lambda size, price, cs=m["cost_side"]: abs(size) * cs(price)), trade_on_close=False, hedging=False, exclusive_orders=False, finalize_trades=True)
        st = bt.run(); tr = st["_trades"]; tr["date"] = tr.EntryTime.dt.date
        theirs = tr.PnL.groupby(tr.date).sum().reindex(alld, fill_value=0.0); r2 = stats(theirs, len(tr), (tr.PnL > 0).mean(), lab, m["unit"]); r2.update(market=name, engine="backtesting.py", first=str(alld[0]), last=str(alld[-1])); rows.append(r2)
        j = pd.DataFrame({"mine": mine, "theirs": theirs}); cmp_rows.append(dict(market=name, window=lab, trades_mine=len(w), trades_bt=len(tr), net_mine=round(mine.sum(), 2), net_bt=round(theirs.sum(), 2), days_differ=int((np.abs(j.mine - j.theirs) > 1e-6).sum()), daily_corr=round(j.mine.corr(j.theirs), 5)))
        if lab == "5 years": tr.to_csv(OUT + f"bt_trades_{name.split()[0]}_5y.csv", index=False); w.to_csv(OUT + f"my_trades_{name.split()[0]}_5y.csv", index=False)
    yr = t.assign(y=pd.to_datetime(t.date).dt.year).groupby("y").net.agg(["count", "sum", "mean"]).round(2); yr.to_csv(OUT + f"by_year_{name.split()[0]}.csv"); print(name, "by year\n", yr.to_string())
R = pd.DataFrame(rows); R.to_csv(OUT + "backtests.csv", index=False); C = pd.DataFrame(cmp_rows); C.to_csv(OUT + "engine_compare.csv", index=False)
pd.set_option("display.width", 260); print(R[["market", "window", "engine", "first", "last", "trades", "win_pct", "net", "per_trade", "daily_sharpe", "max_dd", "best5pct_days_share"] + (["net_pct_of_price"] if "net_pct_of_price" in R else [])].to_string(index=False)); print(C.to_string(index=False))
