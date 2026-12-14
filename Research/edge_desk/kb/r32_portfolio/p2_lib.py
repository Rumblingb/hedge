import sys, json, warnings; warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/r32_portfolio")
import numpy as np, pandas as pd
from engine import run, boot_idx, RULES
OUT = "/Users/brain/data/research/edge_desk_kb/r32_portfolio/"
F = "/Users/brain/data/research/edge_desk_kb/r32_futures/series/"
DLL = {0: 1000.0, 1: 3000.0}; MLL = {0: 2000.0, 1: 4500.0}
cal = pd.read_csv(F + "N2.csv", parse_dates=["date"]).date
cal_pos = {d: i for i, d in enumerate(cal)}
def load(n):
    t = pd.read_parquet(F + f"trades_{n}.parquet"); t["date"] = pd.to_datetime(t["date"])
    t = t.sort_values(["date", "exit_min"]); t["R"] = t.net / (0.5 * t.bw); t["di"] = t.date.map(cal_pos)
    return t
TR = {"N2": load("N2"), "N7": load("N7")}
bw_med = float(TR["N2"][TR["N2"].date >= TR["N2"].date.max() - pd.Timedelta(days=730)].bw.median())
bw_all = float(TR["N2"].bw.median())
print("band median last 2y", bw_med, "all", bw_all)
DESIGN_END = pd.Timestamp("2021-12-31")
design_days = int((cal <= DESIGN_END).sum())
def day_arrays(name, size, risk, stop, edge):
    t = TR[name]; mean_all = t.R.mean()
    shift = {"back": 0.0, "design": 0.0, "zero": mean_all, "half": 0.5 * mean_all}[edge]
    D = design_days if edge == "design" else len(cal)
    c = max(1, int(round(risk / bw_med))); k = bw_med * c
    pnl = np.zeros(D); low = np.zeros(D)
    sub = t[t.di < D]
    for di, g in sub.groupby("di"):
        run_ = 0.0; lo = 0.0
        for r in (g.R.values - shift):
            if stop is not None and run_ <= -stop: break
            run_ += r * k; lo = min(lo, run_)
        pnl[di] = run_; low[di] = lo
    dll = DLL[size]
    pnl = np.maximum(pnl, -dll); low = np.maximum(np.minimum(low, pnl), -dll)
    return pnl, low, c
variants = {"base": ("N2", False), "a_N7": ("N7", False), "b_daily_stop": ("N2", True), "a+b": ("N7", True)}
