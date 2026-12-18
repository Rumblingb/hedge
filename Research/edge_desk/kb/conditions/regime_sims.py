"""How our rules behaved historically in conditions like today's (exploratory slices, not new rules): VIX at 20 or more and jumping,
a big drop in Korea or Japan the session before, Fridays, and big down weeks. Research only."""
import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; sys.path.insert(0, NX)
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; t = t.copy(); t["R"] = (t.gross - 1.11) / t.bw
dates = pd.to_datetime(list(dser.index)); noiseR = t.groupby("date").R.sum().reindex(dser.index, fill_value=0.0); noiseR.index = dates
m = yf.download(["^VIX", "^KS11", "^N225", "QQQ", "SPY", "IWM"], start="2000-01-01", auto_adjust=False, progress=False)
V = m["Close"]["^VIX"]; vchg = V.pct_change(); ks = m["Close"]["^KS11"].pct_change(); nk = m["Close"]["^N225"].pct_change()
asia = pd.concat([ks, nk], axis=1).min(axis=1)            # worst of Korea and Japan on that calendar date (they close before New York opens)
def cond(idx):
    idx = pd.DatetimeIndex(idx); vprev = V.shift(1).reindex(idx, method="ffill"); vjump = vchg.shift(1).reindex(idx, method="ffill"); a = asia.reindex(idx)   # VIX known at the prior close; Asia known the same morning
    wk = m["Close"]["QQQ"].pct_change(5).shift(1).reindex(idx, method="ffill")
    return {"all days": np.ones(len(idx), bool), "VIX 20 or more (prior close)": (vprev >= 20).values, "VIX jumped 15% or more the day before": (vjump >= 0.15).values,
            "Korea or Japan down 3% or more that morning": (a <= -0.03).values, "Korea or Japan down 5% or more that morning": (a <= -0.05).values,
            "Friday": (idx.dayofweek == 4), "QQQ down 4% or more over the prior 5 days": (wk <= -0.04).values,
            "LIKE TODAY: VIX 17+ jumping, Asia down 3%+, QQQ week -4%": ((vprev >= 17) & (a <= -0.03) & (wk <= -0.04)).values}
rows = []
C = cond(noiseR.index)
for k, msk in C.items():
    s = noiseR[msk]; rows.append(dict(rule="NQ noise breakout (R a day)", condition=k, days=int(msk.sum()), mean=s.mean(), hit_days_pct=(s > 0).mean() * 100 if len(s) else np.nan, worst=s.min() if len(s) else np.nan))
o, h, l, c = (m[k]["QQQ"] for k in ("Open", "High", "Low", "Close"))
for sym in ("QQQ", "SPY", "IWM"):
    o, h, l, c = (m[k][sym].dropna() for k in ("Open", "High", "Low", "Close")); dl = c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (c - l) / (h - l)
    sig = ((rsi < 10) & (ibs < 0.25)).shift(1).fillna(False).astype(bool); oc = ((c / o - 1) * 1e4 - 2)[sig]; oc = oc[oc.index >= "2001-01-01"]; Cd = cond(oc.index)
    for k, msk in Cd.items():
        s = oc[msk]; rows.append(dict(rule=f"Dip day {sym} (bp a trade)", condition=k, days=int(msk.sum()), mean=s.mean() if len(s) else np.nan, hit_days_pct=(s > 0).mean() * 100 if len(s) else np.nan, worst=s.min() if len(s) else np.nan))
R = pd.DataFrame(rows); R.to_csv("regime_sims.csv", index=False); pd.set_option("display.width", 220); print(R.round(3).to_string(index=False))
print("\nToday:", "VIX prior close", round(V.dropna().iloc[-2], 2), "| VIX now", round(V.dropna().iloc[-1], 2), "| Korea last", round(ks.dropna().iloc[-1] * 100, 2), "% | Japan last", round(nk.dropna().iloc[-1] * 100, 2), "% | QQQ 5 days", round(m['Close']['QQQ'].pct_change(5).dropna().iloc[-1] * 100, 2), "%")
