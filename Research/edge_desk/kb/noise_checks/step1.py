import sys, pickle, time
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
t0 = time.time()
# ---- reproduction check on the same data the legends run used (full file only)
days, daily, skip, dates, M, x = prepare(with_ext=False)
t, _ = run_variant(days, dates, M, x, skip, VARIANTS["C30"])
pub = pd.read_csv("outputs/legends/intraday_Zarattini_noise_area.csv")
t["year"] = pd.to_datetime(t.date).dt.year
repro = dict(n_mine=len(t), n_pub=len(pub), pnl_diff=float(abs(t.pnl_pts.sum() - pub.pnl_pts.sum())),
             hold_mean_mine=float(t[t.year >= 2022].pnl_pts.mean()), hold_mean_pub=float(pub[pub.year >= 2022].pnl_pts.mean()),
             hold_n_mine=int((t.year >= 2022).sum()), hold_n_pub=int((pub.year >= 2022).sum()))
print("REPRO", repro, flush=True)
# ---- main study on full + extension
days, daily, skip, dates, M, x = prepare(with_ext=True)
print("days", len(days), min(days), max(days), f"{time.time()-t0:.0f}s", flush=True)
T, DI = {}, None
for k, ch in VARIANTS.items():
    t, di = run_variant(days, dates, M, x, skip, ch)
    t["year"] = pd.to_datetime(t.date).dt.year
    t = t.sort_values(["date", "e_mod"]).reset_index(drop=True)
    mf_, ma_ = mfe_mae(t, days)
    t["mfe_pts"], t["mae_pts"] = mf_, ma_
    T[k] = t; DI = di
    t.drop(columns=["ie", "ix"]).round(3).to_csv(f"{OUT}/trades_{k}.csv", index=False)
    print(k, len(t), f"{time.time()-t0:.0f}s", flush=True)
pickle.dump(dict(T=T, DI=DI, repro=repro), open("/tmp/nc_step1.pkl", "wb"))
# trades have ie/ix for later steps: rebuild days in later scripts
print("done", flush=True)
