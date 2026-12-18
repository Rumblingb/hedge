import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
import yfinance as yf
S = pickle.load(open("/tmp/nc_step1.pkl", "rb")); T, DI = S["T"], S["DI"]
days, daily, skip, dates, M, x = prepare(True)
DI = DI.copy(); DI.index = pd.Index(DI.index)
for c in ("o", "pc", "c", "sig_end", "sig_open"): DI[c] = DI[c].astype(float)
DI["bwd"] = DI.sig_end * DI.o
DI["ratio"] = (DI.c - DI.o).abs() / DI.bwd
DI["dtype"] = pd.cut(DI.ratio, [-1, 0.5, 1.5, 99], labels=["quiet", "normal", "trend"]).astype(str)
DI["gap_bw"] = (DI.o - DI.pc) / DI.bwd
DI["agap"] = DI.gap_bw.abs()
q = DI.agap.quantile([1 / 3, 2 / 3]).values
DI["gapcls"] = np.where(DI.agap < 0.25, "no gap (<0.25 bw)", np.where(DI.agap < q[1], "gap lower half", "gap bigger"))
DI["gapter"] = pd.cut(DI.agap, [-1, q[0], q[1], 99], labels=["T1 small", "T2 mid", "T3 large"]).astype(str)
qv = DI.sig_end.quantile([1 / 3, 2 / 3]).values
DI["volter"] = pd.cut(DI.sig_end, [-1, qv[0], qv[1], 9], labels=["low vol", "mid vol", "high vol"]).astype(str)
# VIX, previous day close
vp = f"{OUT}/vix_daily.csv"
try:
    v = yf.download("^VIX", start="2016-01-01", progress=False, auto_adjust=False)
    v = v["Close"].iloc[:, 0] if hasattr(v["Close"], "columns") else v["Close"]
    v.rename("vix").to_csv(vp)
except Exception as e:
    print("vix fail", e)
vix = pd.read_csv(vp, index_col=0, parse_dates=True).vix
dd = pd.to_datetime(pd.Series(DI.index, index=DI.index))
DI["vix"] = [vix[vix.index < d].iloc[-1] if (vix.index < d).any() else np.nan for d in dd]
qx = DI.vix.quantile([1 / 3, 2 / 3]).values
DI["vixter"] = pd.cut(DI.vix, [0, qx[0], qx[1], 999], labels=["VIX low", "VIX mid", "VIX high"]).astype(str)
print("cutoffs: gap terciles (bw)", q.round(3), "sig_end", (qv * 100).round(3), "vix", qx.round(1), "VIX low,mid,high ranges")
# releases
ec = pd.read_parquet("cache/lse/econ_calendar_us.parquet"); ec["date"] = pd.to_datetime(ec.date).dt.normalize()
def dset(p): return set(ec[ec.event.str.contains(p, na=False, regex=True)].date.dt.date)
FOMC, CPI, NFP = dset("^Fed Interest Rate Decision"), dset("^Core Inflation Rate MoM"), dset("^Non Farm Payrolls")
CALEND = ec.date.max().date()
def tag(d):
    if d > CALEND: return "after calendar"
    return "FOMC" if d in FOMC else "CPI" if d in CPI else "NFP" if d in NFP else "no big release"

def enrich(t):
    t = t.copy(); t = t.join(DI[["o", "pc", "c", "bwd", "ratio", "dtype", "gap_bw", "gapcls", "gapter", "volter", "vixter", "sig_end"]], on="date")
    dtm = pd.to_datetime(t.date)
    t["slot"] = [f"{(m // 30) * 30 // 60:02d}:{(m // 30) * 30 % 60:02d}" for m in t.e_mod]
    t["nth"] = np.where(t.groupby("date").cumcount() == 0, "first entry of day", "later re-entry")
    t["sidel"] = np.where(t.side > 0, "long", "short")
    t["gapdir"] = np.where(np.sign(t.gap_bw * t.side) > 0, "gap with trade", "gap against trade")
    t["dow"] = dtm.dt.day_name().str[:3]; t["month"] = dtm.dt.month; t["yr"] = t.year
    t["vwapd"] = t.side * (t.epx - t.evw) / t.bw
    hold = t.x_mod - t.e_mod
    t["hold"] = pd.cut(hold, [-1, 15, 30, 60, 120, 240, 999], labels=["<=15m", "16-30m", "31-60m", "1-2h", "2-4h", ">4h"]).astype(str)
    t["rel"] = [tag(d) for d in t.date]
    t["mfe_bw"] = t.mfe_pts / t.bw; t["mae_bw"] = t.mae_pts / t.bw
    t["win"] = t.pnl_pts > 0
    t["trend_dir"] = np.where(np.sign((t.c - t.o) * t.side) > 0, "day closes with trade", "day closes against trade")
    return t
E = {k: enrich(T[k]) for k in ("C30", "C15", "C5")}
for k in E:
    t = E[k]; lab = pd.qcut(t.vwapd, 3, labels=["near VWAP", "mid", "far from VWAP"], duplicates="drop")
    E[k]["vwapter"] = lab.astype(str)
pickle.dump(dict(E=E, DI=DI), open("/tmp/nc_step2.pkl", "wb"))
print("saved")
