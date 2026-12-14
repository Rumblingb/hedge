"""Brain v0: 'heat' from weekly then daily candles, and the pre registered test of whether it pays (PREREG.md).
Research only, no orders. Run: python3 heat.py scan   (today's table)   |   python3 heat.py test   (the backtest)"""
import sys, os, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
U = {"Shares": "SPY QQQ IWM DIA EFA EEM", "Sectors": "XLK XLF XLE XLV XLI XLY XLP XLU XLB", "Bonds": "TLT IEF LQD HYG TIP", "Commodities": "GLD SLV USO UNG DBA DBC",
     "Currencies": "UUP FXE FXY", "Property": "VNQ", "Crypto": "BTC-USD ETH-USD", "Miners and themes": "GDX SMH XBI"}
SYMS = [s for v in U.values() for s in v.split()]; GROUP = {s: g for g, v in U.items() for s in v.split()}

def prices(refresh=False):
    p = f"{HERE}/prices.parquet"
    if os.path.exists(p) and not refresh: d = pd.read_parquet(p); return d[d["SPY"].notna()]   # New York trading days only
    import yfinance as yf
    d = yf.download(SYMS, start="2005-01-01", auto_adjust=True, progress=False)["Close"]
    d = d[d.index.dayofweek < 5].dropna(how="all"); d.to_parquet(p); return d[d["SPY"].notna()]   # holidays left gaps that blanked the averages

def heat(px):
    """0 to 4 per asset per day, from data up to that day's close only."""
    w = px.resample("W-FRI").last(); wk = ((w > w.rolling(30).mean()).astype(int) + (w.pct_change(26) > 0).astype(int)).where(w.rolling(30).mean().notna())
    wk = wk.shift(1).reindex(px.index, method="ffill")          # last COMPLETED week, so a Monday never sees Friday's future close
    dy = ((px > px.rolling(50).mean()).astype(int) + (px.pct_change(20) > 0).astype(int)).where(px.rolling(50).mean().notna())
    return (wk + dy).where(px.notna())

def stats(r, label):
    r = r.dropna(); c = (1 + r).cumprod(); yrs = len(r) / 252
    return dict(book=label, cagr_pct=(c.iloc[-1] ** (1 / yrs) - 1) * 100, vol_pct=r.std() * np.sqrt(252) * 100, sharpe=r.mean() / r.std() * np.sqrt(252), maxdd_pct=(c / c.cummax() - 1).min() * 100)

def portfolio(px, H, step):
    """Hold every HOT asset at 1/N each, cash otherwise. Decide at a rebalance day's close, trade the next close. 5bp a side."""
    ret = px.pct_change(); me = pd.Series(px.index, index=px.index).groupby([px.index.year, px.index.month]).last().values[::step]
    w = pd.DataFrame(np.nan, index=px.index, columns=px.columns); n = len(px.columns)
    for d in me: w.loc[d] = (H.loc[d] == 4).astype(float) / n
    w = w.ffill().fillna(0.0); held = w.shift(2)                 # decided at close t, traded at close t+1, earns from t+2
    cost = (w.diff().abs().sum(1) * 5e-4).shift(2).fillna(0.0)
    return (held * ret).sum(1) - cost, w

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"; px = prices(refresh=(mode == "scan" or "--refresh" in sys.argv)); H = heat(px)
    if mode == "scan":
        last = px.index[-1]; h = H.loc[last]; t = pd.DataFrame({"group": pd.Series(GROUP), "heat": h, "heat_4wk_ago": H.iloc[-21], "ret_1w_pct": px.pct_change(5).loc[last] * 100, "ret_1m_pct": px.pct_change(21).loc[last] * 100,
                          "ret_6m_pct": px.pct_change(126).loc[last] * 100, "vs_30wk_avg_pct": (px.loc[last] / px.resample("W-FRI").last().rolling(30).mean().iloc[-2] - 1) * 100}).dropna(subset=["heat"])
        t["change"] = t.heat - t.heat_4wk_ago; t = t.sort_values(["heat", "ret_1m_pct"], ascending=False); t.round(1).to_csv(f"{HERE}/heat_today.csv")
        print(f"Heat table, data to {last.date()} ({len(t)} assets)"); print(t.round(1).to_string())
        print("\nGaining heat (score up 2 or more in 4 weeks):", ", ".join(t.index[t.change >= 2]) or "none"); print("Losing heat (down 2 or more):", ", ".join(t.index[t.change <= -2]) or "none")
        print("By group, average heat:", t.groupby("group").heat.mean().round(1).sort_values(ascending=False).to_dict())
    else:
        px = px[px.index >= "2006-01-01"]; H = H.loc[px.index]; me = pd.Series(px.index, index=px.index).groupby([px.index.year, px.index.month]).last().values
        print("T1 timing: forward return minus the asset's own average, HOT (4) against the rest")
        for hz, step in ((21, 1), (126, 6), (756, 36)):
            f = px.shift(-hz) / px - 1; dates = [d for d in me[::step] if d >= pd.Timestamp("2007-01-01")]; fx = f.loc[dates]; ex = fx - f.loc[me].mean()   # own average over all month ends
            hot = H.loc[dates] == 4; rest = (H.loc[dates] < 4) & H.loc[dates].notna()
            per = pd.DataFrame({"hot": ex.where(hot).mean(1), "rest": ex.where(rest).mean(1)}).dropna(); dsp = per.hot - per.rest
            t = dsp.mean() / (dsp.std(ddof=1) / np.sqrt(len(dsp))) if len(dsp) > 2 else np.nan
            print(f"  {hz:>3} days: {len(dsp)} dates, HOT {per.hot.mean()*100:+.2f}%, rest {per.rest.mean()*100:+.2f}%, gap {dsp.mean()*100:+.2f}%, t {t:+.2f}, HOT share of asset-dates {hot.sum().sum()/ (hot.sum().sum()+rest.sum().sum())*100:.0f}%")
        ret = px.pct_change(); ew = ret.where(px.notna()).mean(1); rows = []; start = pd.Timestamp("2007-03-01"); mid = pd.Timestamp("2016-12-31"); l2 = px.index[-1] - pd.Timedelta(days=730)
        books = {"Equal weight hold, all assets": ew, "SPY hold": ret["SPY"]}
        for step, lab in ((1, "HEAT, monthly"), (6, "HEAT, every 6 months"), (36, "HEAT, every 3 years")): books[lab], W = portfolio(px, H, step); books[lab + " (turnover a year x)"] = None if step != 1 else None
        for lab, r in books.items():
            if r is None: continue
            r = r[r.index >= start]
            for per_, sub in (("all", r), ("2007 to 2016", r[r.index <= mid]), ("2017 to now", r[r.index > mid]), ("last 2 years", r[r.index >= l2])): rows.append(dict(period=per_, **stats(sub, lab)))
        R = pd.DataFrame(rows); R.to_csv(f"{HERE}/heat_test.csv", index=False); pd.set_option("display.width", 200)
        print("\nT2 and T3 portfolios (5bp a side, 34 slots, cash earns nothing)"); print(R.pivot(index="book", columns="period", values=["cagr_pct", "sharpe", "maxdd_pct"]).round(2).to_string())
        r, W = portfolio(px, H, 1); print(f"\nHEAT monthly: average share invested {W.sum(1)[W.index>=start].mean()*100:.0f}%, turnover {W.diff().abs().sum(1)[W.index>=start].sum()/((px.index[-1]-start).days/365.25):.1f}x a year")
