import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
NX = "/Users/brain/data/research/edge_desk_kb/noise_exits/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"; sys.path.insert(0, NX); import engine as E
d = E.load([ROOT + "/cache/lse/NQ.F_1m_full.parquet", ROOT + "/cache/lse/NQ.F_1m_ext.parquet"]); days, pc, skip = E.session_days(d, 570, 960)
x = pd.DataFrame({k: (a["open"][0], a["high"].max(), a["low"].min(), a["close"][-1]) for k, a in days.items()}, index=["o", "h", "l", "c"]).T
dl = x.c.diff(); up = dl.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-dl.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean(); rsi = 100 - 100 / (1 + up / dn); ibs = (x.c - x.l) / (x.h - x.l)
sig = ((rsi < 10) & (ibs < 0.25)).shift(1).fillna(False).astype(bool).values; ok = np.array([k not in skip for k in x.index]); oc = (x.c - x.o) / x.o * 1e4; m = (sig & ok).astype(bool); ok = ok.astype(bool)
print(f"signal days {m.sum()}: open to close {oc[m].mean():+.1f} bp | all other days {oc[~m & ok].mean():+.1f} bp ({(~m & ok).sum()} days)")
rng = np.random.default_rng(3); pool = oc[ok].values; sims = np.array([rng.choice(pool, m.sum(), replace=False).mean() for _ in range(20000)]); print("random day sets beating it:", (sims >= oc[m].mean()).mean())
s = oc[m].sort_values(ascending=False); print("drop best 5:", round(s.iloc[5:].mean(), 1), "bp | drop best 10:", round(s.iloc[10:].mean(), 1), "| median", round(s.median(), 1), "| by year sum bp:", oc[m].groupby([k.year for k in oc[m].index]).sum().round(0).to_dict())
t, dser = pickle.load(open(NX + "keep.pkl", "rb"))[("NQ", "BASE")]; nz = (t.gross - 1.11).groupby(t.date).sum().reindex(x.index, fill_value=0.0); pts = (x.c - x.o).where(m, 0.0)
print("correlation of daily points with the noise rule: all days", round(np.corrcoef(nz.values, pts.values)[0, 1], 3), "| on signal days", round(np.corrcoef(nz.values[m], pts.values[m])[0, 1], 3), "| noise rule points on signal days:", round(nz.values[m].mean(), 1), "vs other days", round(nz.values[~m & ok].mean(), 1))
vol = ((x.h - x.l) / x.o * 1e4); print("day range on signal days", round(vol[m].mean()), "bp vs", round(vol[~m & ok].mean()), "bp other days")
