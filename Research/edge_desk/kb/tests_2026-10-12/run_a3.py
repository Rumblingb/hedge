import sys, pickle, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"; OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"
t, dser = pickle.load(open("/Users/brain/data/research/edge_desk_kb/noise_exits/keep.pkl", "rb"))[("NQ", "BASE")]
t = t.copy(); t["R"] = (t.gross - 1.11) / t.bw; t["pts"] = t.gross - 1.11
dates = pd.Index(dser.index); R = t.groupby("date").R.sum().reindex(dates, fill_value=0.0); P = t.groupby("date").pts.sum().reindex(dates, fill_value=0.0); N = t.groupby("date").size().reindex(dates, fill_value=0)
c = pd.read_parquet(ROOT + "/cache/lse/econ_calendar_us.parquet"); c["d"] = pd.to_datetime(c["date"]).dt.date
cpi = set(c[c.event.str.match(r"^(Inflation Rate YoY|Inflation Rate MoM|CPI)\b", case=False, na=False)].d); nfp = set(c[c.event.str.match(r"^Non Farm Payrolls", case=False, na=False)].d)
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks"); import core as C
days, daily, skip, dts, M, x = C.prepare(True); d = pd.DataFrame({"o": {k: days[k]["open"][0] for k in dts}, "h": {k: days[k]["high"].max() for k in dts}, "l": {k: days[k]["low"].min() for k in dts}, "c": {k: days[k]["close"][-1] for k in dts}})
d["gap"] = (d.o - d.c.shift(1)).abs(); d["ar"] = (d.h - d.l).rolling(14).mean().shift(1); gapset = set(d.index[d.gap >= 0.5 * d.ar])
cal_end = max(c.d); idx = [k for k in dates if k <= cal_end]; R, P, N = R.loc[idx], P.loc[idx], N.loc[idx]; yr = np.array([k.year for k in idx])
print(f"days {len(idx)} to {cal_end}; CPI days {sum(k in cpi for k in idx)}, payroll days {sum(k in nfp for k in idx)}, gap days {sum(k in gapset for k in idx)}")
rows = []
for name, S in (("CPI", cpi), ("PAYROLL", nfp), ("DATA (either)", cpi | nfp), ("GAP", gapset)):
    m = np.array([k in S for k in idx]); r = dict(set=name, days=int(m.sum()))
    for lab, sel in (("2016-21", yr <= 2021), ("2022+", yr >= 2022), ("all", yr > 0)):
        a, b = R.values[m & sel], R.values[~m & sel]; r[f"R_on_{lab}"] = a.mean(); r[f"R_off_{lab}"] = b.mean()
    a, b = R.values[m], R.values[~m]; tt, p = stats.ttest_ind(a, b, equal_var=False); r.update(gap_all=a.mean() - b.mean(), t=tt, p=p, only_these_days_pts_total=P.values[m].sum(), all_days_pts_total=P.values.sum(), trades_on=int(N.values[m].sum()), pts_per_trade_on=P.values[m].sum() / max(N.values[m].sum(), 1), pts_per_trade_off=P.values[~m].sum() / max(N.values[~m].sum(), 1))
    r["pass"] = bool(r["R_on_2016-21"] > r["R_off_2016-21"] and r["R_on_2022+"] > r["R_off_2022+"] and tt >= 2 and p < 0.0125); rows.append(r)
A = pd.DataFrame(rows); A.to_csv(OUT + "A3_noise_day_filters.csv", index=False); pd.set_option("display.width", 260); print(A.round(3).to_string(index=False))
