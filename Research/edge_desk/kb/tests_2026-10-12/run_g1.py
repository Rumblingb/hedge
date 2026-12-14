import glob, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, yfinance as yf
from scipy import stats
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/"; rows = []
for f in sorted(glob.glob(OUT + "noaa/h_*.txt")):
    L = open(f).read().splitlines(); hdr = [l for l in L if l.startswith("Region|")]
    if not hdr: continue
    dates = hdr[0].split("|")[1:]; conus = [l for l in L if l.split("|")[0].strip().upper() in ("CONUS", "UNITED STATES", "US")]
    if not conus: continue
    v = conus[0].split("|")[1:]; rows += [(pd.Timestamp(d), float(x)) for d, x in zip(dates, v) if x.strip() not in ("", "-999", "-9999")]
h = pd.Series(dict(rows)).sort_index(); print("degree day days:", len(h), h.index.min().date(), h.index.max().date())
w = h.resample("W-FRI").sum(); cnt = h.resample("W-FRI").count(); w = w[cnt == 7]; woy = w.index.isocalendar().week.values; yr = w.index.year
df = pd.DataFrame({"hdd": w.values, "woy": woy, "yr": yr}, index=w.index); anom = []
for i, r in df.iterrows():
    past = df[(df.woy == r.woy) & (df.yr < r.yr)].hdd; anom.append(r.hdd - past.mean() if len(past) >= 5 else np.nan)
df["anom"] = anom
u = yf.download("UNG", start="2007-01-01", auto_adjust=True, progress=False)["Close"]; u = u.iloc[:, 0] if isinstance(u, pd.DataFrame) else u; uw = u.resample("W-FRI").last().pct_change()
df["ret"] = uw.reindex(df.index); df["ret_next"] = uw.shift(-1).reindex(df.index); df = df.dropna(); df = df[df.index.month.isin([11, 12, 1, 2, 3])]; df["winter"] = np.where(df.index.month >= 11, df.index.year, df.index.year - 1)
print("winter weeks:", len(df), "winters:", df.winter.nunique(), df.winter.min(), "to", df.winter.max())
def bywinter(col):
    c = df.groupby("winter").apply(lambda g: stats.spearmanr(g.anom, g[col])[0] if len(g) >= 8 else np.nan).dropna(); t = c.mean() / (c.std(ddof=1) / np.sqrt(len(c))); h_ = len(c) // 2
    return c.mean(), t, c[:h_].mean(), c[h_:].mean(), len(c)
for lab, col in (("T1 same week (context)", "ret"), ("T2 NEXT week (tradable)", "ret_next")):
    m, t, a, b, n = bywinter(col); print(f"{lab}: mean winter correlation {m:+.3f}, t {t:+.2f} over {n} winters, halves {a:+.3f} / {b:+.3f}; pooled Spearman {stats.spearmanr(df.anom, df[col])[0]:+.3f}")
q = pd.qcut(df.anom, 5, labels=["warmest", "warm", "middle", "cold", "coldest"]); t5 = df.groupby(q).agg(weeks=("ret", "size"), same_week_pct=("ret", lambda x: x.mean() * 100), next_week_pct=("ret_next", lambda x: x.mean() * 100)); print(t5.round(2).to_string())
c, wm = df[q == "coldest"].ret_next, df[q == "warmest"].ret_next; print("coldest minus warmest, next week: %+.2f%%, Welch t %.2f" % ((c.mean() - wm.mean()) * 100, stats.ttest_ind(c, wm, equal_var=False)[0])); df.to_csv(OUT + "G1_weather_gas.csv")
