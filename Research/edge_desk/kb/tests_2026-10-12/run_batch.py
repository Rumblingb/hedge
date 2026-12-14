import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, NX); sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/brain"); import engine as E, heat as HT
pd.set_option("display.width", 230)
def tclu(x, key):
    g = pd.Series(np.asarray(x, float)).groupby(np.asarray(key)).agg(["sum", "count"]); m = g["sum"].sum() / g["count"].sum(); res = g["sum"] - m * g["count"]; return m, m / (np.sqrt((res ** 2).sum()) / g["count"].sum() * np.sqrt(len(g) / (len(g) - 1)))
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); a = np.empty(len(p)); mx = 0
    for r, i in enumerate(o): mx = max(mx, min(1, p[i] * (len(p) - r))); a[i] = mx
    return a
from scipy import stats
# ------------------------------------------------------------------ A6
print("A6 dip buying in index futures (points per contract after costs)"); rows = []
for sym, cost in (("NQ", 1.11), ("ES", 0.74)):
    files = [ROOT + f"/cache/lse/{sym}.F_1m_full.parquet", ROOT + f"/cache/lse/{sym}.F_1m_ext.parquet"]; d = E.load(files); days, pc, skip = E.session_days(d, 570, 960)
    x = pd.DataFrame({k: (a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]) for k, a in days.items()}, index=["o", "h", "l", "c"]).T; x.index = pd.to_datetime(list(x.index))
    dl = x.c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (x.c - x.l) / (x.h - x.l)
    sig = ((rsi < 10) & (ibs < 0.25)).values; gapday = np.array([k.date() in skip for k in x.index]); n = len(x); ta, tb = [], []
    for i in np.where(sig)[0]:
        if i + 1 >= n or gapday[i + 1]: continue
        tb.append((x.index[i + 1], x.c.values[i + 1] - x.o.values[i + 1] - cost, x.o.values[i + 1]))
        j = i + 1
        while j < n and not (rsi.values[j] > 50): j += 1
        if j + 1 < n and not gapday[j + 1] and not gapday[i + 1:j + 2].any(): ta.append((x.index[i + 1], x.o.values[j + 1] - x.o.values[i + 1] - cost, x.o.values[i + 1]))
    for lab, tr in (("(a) hold to the rule exit, overnight", ta), ("(b) day session only", tb)):
        T = pd.DataFrame(tr, columns=["date", "pts", "px"]); T["bp"] = T.pts / T.px * 1e4; h = len(T) // 2; m, t = tclu(T.bp, T.date.dt.strftime("%Y-%m"))
        rows.append(dict(market=sym, version=lab, trades=len(T), mean_pts=T.pts.mean(), mean_bp=m, t_month=t, win_pct=(T.pts > 0).mean() * 100, half1_bp=T.bp[:h].mean(), half2_bp=T.bp[h:].mean(), last2y_bp=T.bp[T.date >= "2024-10-10"].mean(), worst_pts=T.pts.min(), passed=bool(T.bp[:h].mean() > 0 and T.bp[h:].mean() > 0 and t >= 2)))
A6 = pd.DataFrame(rows); A6.to_csv(OUT + "A6_ibs_futures.csv", index=False); print(A6.round(2).to_string(index=False))
# ------------------------------------------------------------------ F2, F3
def dl_(syms, start="1990-01-01"):
    d = yf.download(syms, start=start, auto_adjust=True, progress=False)["Close"]; return d if isinstance(d, pd.DataFrame) else d.to_frame(syms)
c = dl_(["UNG", "UGA", "GLD", "CORN", "SPY", "IWM"]); c = c[c["SPY"].notna()]; mret = c.resample("ME").last().pct_change()
def season(series, months, lab):
    s = series.dropna(); inw = s[s.index.month.isin(months)]; out = s[~s.index.month.isin(months)]; yr = pd.DataFrame({"in": inw.groupby(inw.index.year).mean(), "out": out.groupby(out.index.year).mean()}).dropna(); dsp = yr["in"] - yr["out"]
    t = dsp.mean() / (dsp.std(ddof=1) / np.sqrt(len(dsp))); h = len(dsp) // 2
    return dict(claim=lab, years=len(dsp), in_window_pct_month=inw.mean() * 100, other_months_pct=out.mean() * 100, gap_pct=dsp.mean() * 100, t=t, p=2 * (1 - stats.t.cdf(abs(t), len(dsp) - 1)), half1_gap=dsp[:h].mean() * 100, half2_gap=dsp[h:].mean() * 100)
F2 = pd.DataFrame([season(mret["UNG"], [9, 10, 11], "UNG long Sep to Nov"), season(mret["UGA"], [2, 3, 4, 5], "UGA long Feb to May"), season(mret["GLD"], [1, 8, 9], "GLD long Jan, Aug, Sep"), season(mret["CORN"], [10, 11, 12, 1, 2, 3, 4, 5, 6], "CORN long Oct to Jun")])
F2["p_holm"] = holm(F2.p); F2["passed"] = (F2.gap_pct > 0) & (F2.half1_gap > 0) & (F2.half2_gap > 0) & (F2.t >= 2) & (F2.p_holm <= 0.10); F2.to_csv(OUT + "F2_commodity_seasons.csv", index=False); print("\nF2 commodity seasons"); print(F2.round(3).to_string(index=False))
spy = c["SPY"].dropna(); r = spy.pct_change().dropna(); dts = r.index
santa = pd.Series(False, index=dts)
for y in sorted(set(dts.year)):
    dec = dts[(dts.year == y) & (dts.month == 12)][-5:]; jan = dts[(dts.year == y + 1) & (dts.month == 1)][:2]; santa[dec.union(jan)] = True
def daycmp(mask, lab, key):
    a, b = r[mask], r[~mask]; g = pd.DataFrame({"in": a.groupby(key[mask]).mean(), "out": b.groupby(key[~mask]).mean()}).dropna(); dsp = g["in"] - g["out"]; t = dsp.mean() / (dsp.std(ddof=1) / np.sqrt(len(dsp))); h = len(dsp) // 2
    return dict(claim=lab, years=len(dsp), in_pct=a.mean() * 100, out_pct=b.mean() * 100, gap_pct=dsp.mean() * 100, t=t, p=2 * (1 - stats.t.cdf(abs(t), len(dsp) - 1)), half1_gap=dsp[:h].mean() * 100, half2_gap=dsp[h:].mean() * 100)
sp_m = mret["SPY"].dropna(); rel = (mret["IWM"] - mret["SPY"]).dropna(); syear = np.where(santa.index.month == 1, santa.index.year - 1, santa.index.year)
F3 = pd.DataFrame([{**season(sp_m, [11, 12, 1, 2, 3, 4], "SPY Nov to Apr vs May to Oct (monthly)")}, {**daycmp(santa.values, "SPY Santa window vs other days (daily)", syear)}, {**season(rel, [1], "IWM minus SPY in January")}, {**season(sp_m, [9], "SPY September vs other months")}])
F3["gap"] = F3.gap_pct; F3["p_holm"] = holm(F3.p); F3["passed"] = (np.sign(F3.half1_gap) == np.sign(F3.half2_gap)) & (F3.t.abs() >= 2) & (F3.p_holm <= 0.10); F3.to_csv(OUT + "F3_calendar.csv", index=False); print("\nF3 calendar claims"); print(F3[["claim", "years", "gap_pct", "t", "p", "p_holm", "half1_gap", "half2_gap", "passed"]].round(3).to_string(index=False))
# ------------------------------------------------------------------ D8
px = HT.prices(); px = px[px.index >= "2007-01-01"]; lr = np.log(px).diff()
def vr(s, q):
    s = s.dropna(); 
    if len(s) < 300: return np.nan
    return (s.rolling(q).sum().dropna().var() / q) / s.var()
mid = px.index[len(px) // 2]; rows = []
for a in px.columns:
    s = lr[a]; rows.append(dict(asset=a, group=HT.GROUP[a], vr5_all=vr(s, 5), vr20_all=vr(s, 20), vr5_h1=vr(s[s.index < mid], 5), vr5_h2=vr(s[s.index >= mid], 5), vr20_h1=vr(s[s.index < mid], 20), vr20_h2=vr(s[s.index >= mid], 20)))
D8 = pd.DataFrame(rows); D8["mean_reverting"] = (D8.vr5_h1 < 0.9) & (D8.vr5_h2 < 0.9); D8["trending"] = (D8.vr20_h1 > 1.1) & (D8.vr20_h2 > 1.1); D8.sort_values("vr5_all").to_csv(OUT + "D8_variance_ratio_map.csv", index=False)
print("\nD8 mean reversion map. Mean reverting in both halves (5 day ratio under 0.9):", ", ".join(D8.asset[D8.mean_reverting]) or "none"); print("   Trending in both halves (20 day ratio over 1.1):", ", ".join(D8.asset[D8.trending]) or "none"); print(D8.sort_values("vr5_all")[["asset", "group", "vr5_all", "vr5_h1", "vr5_h2", "vr20_all"]].round(2).head(12).to_string(index=False)); print("   by group, 5 day ratio:", D8.groupby("group").vr5_all.mean().round(2).to_dict())
# ------------------------------------------------------------------ D6
U2 = "EWJ EWG EWU EWC EWA EWZ EWW EWY EWT EWH EWS EWP EWI EWQ EWL EWD FXI XHB XRT XME KRE KBE IBB ITB OIH XOP SOXX IYT IYR".split()
p2 = dl_(U2 + ["SPY"], start="2005-01-01"); p2 = p2[p2["SPY"].notna()][U2]; p2 = p2[p2.index >= "2006-01-01"]; H2 = HT.heat(p2); ret = p2.pct_change(); ew = ret.mean(1); start = pd.Timestamp("2007-03-01"); mid2 = pd.Timestamp("2016-12-31"); rows = []
for lab, rr in (("Equal weight hold (29 funds)", ew), ("HEAT, every 6 months", HT.portfolio(p2, H2, 6)[0]), ("HEAT, monthly (for reference)", HT.portfolio(p2, H2, 1)[0])):
    rr = rr[rr.index >= start]
    for per, sub in (("all", rr), ("2007 to 2016", rr[rr.index <= mid2]), ("2017 to now", rr[rr.index > mid2])): rows.append(dict(period=per, **HT.stats(sub, lab)))
D6 = pd.DataFrame(rows); D6.to_csv(OUT + "D6_heat_fresh_universe.csv", index=False); print("\nD6 heat on a fresh universe"); print(D6.pivot(index="book", columns="period", values=["cagr_pct", "sharpe", "maxdd_pct"]).round(2).to_string())
