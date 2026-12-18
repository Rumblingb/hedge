import sys; sys.dont_write_bytecode = True
import pandas as pd, numpy as np
C = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/cache/lse/"
F = "/Users/brain/data/research/edge_desk_kb/r32_futures/series/"
fr = []
for f in ("NQ.F_1m_full", "NQ.F_1m_ext"):
    d = pd.read_parquet(C + f + ".parquet", columns=["ts", "high", "low"])
    print(f, len(d), d.ts.dtype, d.ts.iloc[0], d.ts.iloc[-1], flush=True)
    fr.append(d)
d = pd.concat(fr).drop_duplicates("ts").sort_values("ts").reset_index(drop=True); del fr
ts = pd.DatetimeIndex(d.ts)
if ts.tz is None: ts = ts.tz_localize("UTC")
et = ts.tz_convert("America/New_York")
d["date"] = et.normalize().tz_localize(None); d["mod"] = et.hour * 60 + et.minute
d = d[(d["mod"] >= 540) & (d["mod"] <= 960)]
g = {k: (v["mod"].values, v["high"].values, v["low"].values) for k, v in d.groupby("date")}
for n in ("N2", "N7"):
    t = pd.read_parquet(F + f"trades_{n}.parquet"); t["date"] = pd.to_datetime(t["date"]); mae = np.full(len(t), np.nan)
    for i, r in enumerate(t.itertuples()):
        x = g.get(r.date)
        if x is None: continue
        m = (x[0] >= r.entry_min) & (x[0] <= r.exit_min)
        if not m.any(): continue
        mae[i] = (r.entry - x[2][m].min()) if r.side == 1 else (x[1][m].max() - r.entry)
    t["mae"] = np.maximum(mae, 0.0)
    ok = t.mae.notna(); print(n, "coverage", ok.mean(), "mae/bw median", (t.mae / t.bw).median(), "violations", ((t.mae + 1e-9) < (-t.gross).clip(lower=0) - 1.0)[ok].mean())
    t.to_parquet(f"/Users/brain/data/research/edge_desk_kb/r32_portfolio/trades_{n}_mae.parquet", index=False)
