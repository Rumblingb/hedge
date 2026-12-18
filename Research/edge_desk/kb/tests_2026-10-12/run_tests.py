import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/brain"); import heat as HT
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"
def tclu(x, key):
    g = pd.Series(np.asarray(x, float)).groupby(np.asarray(key)).agg(["sum", "count"]); m = g["sum"].sum() / g["count"].sum()
    res = g["sum"] - m * g["count"]; se = np.sqrt((res ** 2).sum()) / g["count"].sum() * np.sqrt(len(g) / (len(g) - 1)); return m, m / se, len(g)
# ---------------------------------------------------------------- T-A
t = pd.read_parquet("/Users/brain/lse-edge/options/cache/trades_itm.parquet"); p = t[t.kind == "P"].copy()
p["short_net"] = -p.pnl_gross - p.costs; p["shares"] = -p.bench; p["vs_shares"] = p.short_net - p.shares
px = HT.prices(); H = HT.heat(px)["QQQ"]; hprev = H.shift(1); p["heat_prev"] = pd.to_datetime(p.date).map(hprev); p["up"] = p.heat_prev == 4
print("T-A: SELL QQQ puts, hold 2 to 3 sessions. Dollars per contract. Entry dates:", p.date.nunique(), "| UP days share:", round(p.groupby("date").up.first().mean() * 100), "%")
rows = []
for lab, sub in [("0.55", p[p.target == .55]), ("0.70", p[p.target == .70]), ("0.80", p[p.target == .80]), ("0.90", p[p.target == .90]), ("deep 0.80+0.90", p[p.target >= .80])]:
    for cond, s in (("UP", sub[sub.up]), ("not UP", sub[~sub.up]), ("all", sub)):
        if len(s) < 5: continue
        m, tt, n = tclu(s.short_net, s.date); mb, tb, _ = tclu(s.vs_shares, s.date)
        rows.append(dict(put_delta=lab, days=cond, trades=len(s), dates=n, win_pct=(s.short_net > 0).mean() * 100, mean_net=m, t=tt, shares_same_delta=s.shares.mean(), vs_shares=mb, t_vs_shares=tb, worst=s.short_net.min(), premium_kept_pct=100 * s.short_net.sum() / s.outlay.sum(), median_contracts_behind_mark=s.vol_in.median()))
A = pd.DataFrame(rows); A.to_csv(OUT + "TA_deep_itm_put_selling.csv", index=False); pd.set_option("display.width", 250); print(A.round(2).to_string(index=False))
d = p[p.target >= .80]; u, n_ = d[d.up], d[~d.up]; diff = u.short_net.mean() - n_.short_net.mean(); print(f"deep puts, UP minus not UP: {diff:+.1f} dollars a trade")
# ---------------------------------------------------------------- T-B
import yfinance as yf
S = "SPY QQQ IWM DIA EFA EEM XLK XLF XLE".split(); raw = yf.download(S, start="2005-01-01", auto_adjust=True, progress=False)
rowsB = []; allr = {h: [] for h in ("rule", 21, 126, 756)}
for s in S:
    o, h, l, c = (raw[k][s].dropna() for k in ("Open", "High", "Low", "Close")); o, h, l = o.reindex(c.index), h.reindex(c.index), l.reindex(c.index)
    dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=1 / 2, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=1 / 2, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn)
    ibs = (c - l) / (h - l).replace(0, np.nan); sig = (rsi < 10) & (ibs < 0.25); idx = np.where(sig.values)[0]; ov = o.values; n = len(c)
    ex_i = np.full(n, -1); nxt = -1
    for i in range(n - 1, -1, -1):
        if rsi.values[i] > 50: nxt = i
        ex_i[i] = nxt
    for hold in ("rule", 21, 126, 756):
        if hold != "rule": base = pd.Series(ov[hold + 1:] / ov[1:n - hold] - 1); bmean = base.mean()
        last_month = None
        for i in idx:
            if i + 1 >= n or c.index[i] < pd.Timestamp("2006-01-01"): continue
            if hold == "rule":
                j = ex_i[i + 1] if i + 1 < n else -1
                if j < 0 or j + 1 >= n: continue
                r = ov[j + 1] / ov[i + 1] - 1 - 4e-4; k = j - i; ex = r - (ov[1 + k:] / ov[1:n - k] - 1).mean() if k > 0 else np.nan
            else:
                mth = (c.index[i].year, c.index[i].month)
                if mth == last_month or i + 1 + hold >= n: continue
                last_month = mth; r = ov[i + 1 + hold] / ov[i + 1] - 1 - 4e-4; ex = r - bmean
            allr[hold].append((s, c.index[i], r, ex))
for hold, v in allr.items():
    x = pd.DataFrame(v, columns=["asset", "date", "ret", "excess"]).dropna(); key = x.date.dt.strftime("%Y-%m") if hold in ("rule", 21) else (x.date.dt.year.astype(str) if hold == 126 else (x.date.dt.year // 3).astype(str))
    m, tt, ng = tclu(x.excess, key); h2 = x[x.date >= "2016-07-01"]; h1 = x[x.date < "2016-07-01"]
    rowsB.append(dict(hold=hold, entries=len(x), clusters=ng, mean_ret_pct=x.ret.mean() * 100, excess_pct=m * 100, t=tt, win_pct=(x.ret > 0).mean() * 100, excess_first_half=h1.excess.mean() * 100, excess_second_half=h2.excess.mean() * 100, worst_pct=x.ret.min() * 100)); x.to_csv(OUT + f"TB_entries_{hold}.csv", index=False)
B = pd.DataFrame(rowsB); B.to_csv(OUT + "TB_dip_buy_holds.csv", index=False); print("\nT-B: dip entry, return minus the same asset's average over the same hold"); print(B.round(2).to_string(index=False))
