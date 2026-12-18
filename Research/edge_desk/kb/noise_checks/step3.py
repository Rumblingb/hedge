import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
S = pickle.load(open("/tmp/nc_step2.pkl", "rb")); E, DI = S["E"], S["DI"]
days, daily, skip, dates, M, x = prepare(True)
SETS = [("C30 hold", "C30", 2022), ("C30 full", "C30", 0), ("C15 hold", "C15", 2022), ("C15 full", "C15", 0)]
def sub(k, y): t = E[k]; return t[t.year >= y] if y else t
ORD = {
 "slot": None, "nth": ["first entry of day", "later re-entry"], "sidel": ["long", "short"],
 "gapcls": ["no gap (<0.25 bw)", "gap lower half", "gap bigger"], "gapter": ["T1 small", "T2 mid", "T3 large"],
 "gapdir": ["gap with trade", "gap against trade"], "dtype": ["quiet", "normal", "trend"],
 "trend_dir": ["day closes with trade", "day closes against trade"],
 "volter": ["low vol", "mid vol", "high vol"], "vixter": ["VIX low", "VIX mid", "VIX high"],
 "dow": ["Mon", "Tue", "Wed", "Thu", "Fri"], "month": list(range(1, 13)), "yr": list(range(2016, 2027)),
 "vwapter": ["near VWAP", "mid", "far from VWAP"], "hold": ["<=15m", "16-30m", "31-60m", "1-2h", "2-4h", ">4h"],
 "rel": ["FOMC", "CPI", "NFP", "no big release", "after calendar"]}
TITLE = {"slot": "Entry time (30 minute window, ET; UK is 5 hours ahead)", "nth": "First entry vs later re-entry", "sidel": "Long vs short",
 "gapcls": "Gap size (open vs prior close, in band widths)", "gapter": "Gap size terciles (|gap| in band widths, cutoffs 0.35 and 0.86)",
 "gapdir": "Gap direction vs trade direction", "dtype": "Day type (|open to close| in band widths: quiet <0.5, normal 0.5 to 1.5, trend >1.5; known only at the close)",
 "trend_dir": "Did the day end in the direction of the trade", "volter": "Volatility regime (14 day band width terciles)",
 "vixter": "VIX regime (previous close, terciles: <14.9, 14.9 to 19.3, >19.3)", "dow": "Day of week", "month": "Month of year", "yr": "Year",
 "vwapter": "Distance from VWAP at entry, in band widths in the trade direction (terciles)", "hold": "Holding time",
 "rel": "US release days (calendar: cache/lse/econ_calendar_us.parquet, to 31 Jul 2026)"}
def cell(g, tot):
    if len(g) == 0: return "-"
    return f"{len(g)} / {g.pnl_pts.mean():+.1f} / {g.win.mean()*100:.0f}% / {g.pnl_pts.sum()/tot*100:.0f}%"
md = []
def table(key):
    cats = ORD[key] or sorted(E["C30"][key].unique())
    hdr = "| " + TITLE[key].split(" (")[0] + " | " + " | ".join(n for n, _, _ in SETS) + " |\n|---|" + "---|" * len(SETS)
    lines = [f"**{TITLE[key]}**  (cell = trades / net pts per trade / win rate / share of total net points)\n", hdr]
    tots = [sub(k, y).pnl_pts.sum() for _, k, y in SETS]
    for c in cats:
        lines.append(f"| {c} | " + " | ".join(cell(sub(k, y)[sub(k, y)[key] == c], tt) for (_, k, y), tt in zip(SETS, tots)) + " |")
    md.append("\n".join(lines) + "\n")
for key in ORD: table(key)
# day type occurrence
dd = DI.copy(); dd["yr"] = pd.to_datetime(pd.Series(dd.index, index=dd.index)).dt.year
occ = ["**How often each day type occurs (all days with a band, share of days)**\n", "| Day type | holdout 2022-26 | full 2016-26 |\n|---|---|---|"]
for c in ("quiet", "normal", "trend"):
    occ.append(f"| {c} | {(dd[dd.yr>=2022].dtype==c).mean()*100:.0f}% of {len(dd[dd.yr>=2022])} days | {(dd.dtype==c).mean()*100:.0f}% of {len(dd)} days |")
md.append("\n".join(occ) + "\n")
# concentration
conc = ["**Concentration: how much of the profit comes from the best days**\n", "| Set | days traded | net total pts | best 5% of days (count) share of total | best 10 days share | days with a profit | median day pts |\n|---|---|---|---|---|---|---|"]
for n, k, y in SETS:
    t = sub(k, y); ds = t.groupby("date").pnl_pts.sum().sort_values(ascending=False); kk = int(np.ceil(.05 * len(ds)))
    conc.append(f"| {n} | {len(ds)} | {ds.sum():.0f} | {ds.iloc[:kk].sum()/ds.sum()*100:.0f}% ({kk}) | {ds.iloc[:10].sum()/ds.sum()*100:.0f}% | {(ds>0).mean()*100:.0f}% | {ds.median():+.1f} |")
md.append("\n".join(conc) + "\n")
# MFE / MAE
mm = ["**MFE and MAE per trade, in band widths (bw = band width at entry, sigma x open)**\n",
      "| Set | group | n | median MFE | mean MFE | 75th pct MFE | median MAE | mean MAE | 75th pct MAE | MFE>=1bw | MFE>=2bw |\n|---|---|---|---|---|---|---|---|---|---|---|"]
for n, k, y in SETS:
    t = sub(k, y)
    for g, s in (("winners", t[t.win]), ("losers", t[~t.win]), ("all", t)):
        mm.append(f"| {n} | {g} | {len(s)} | {s.mfe_bw.median():.2f} | {s.mfe_bw.mean():.2f} | {s.mfe_bw.quantile(.75):.2f} | {s.mae_bw.median():.2f} | {s.mae_bw.mean():.2f} | {s.mae_bw.quantile(.75):.2f} | {(s.mfe_bw>=1).mean()*100:.0f}% | {(s.mfe_bw>=2).mean()*100:.0f}% |")
md.append("\n".join(mm) + "\n")
# post hoc exits
ph = ["**POST HOC LEADS ONLY (not tested out of sample, chosen after seeing MFE/MAE): exit ideas, net pts per trade after costs**\n",
      "| Set | baseline (published exit) | trail 1 bw from best price | fixed target 2 bw | trail 1 bw + target 2 bw | baseline total | trail total | target total | both total |\n|---|---|---|---|---|---|---|---|---|"]
PH = {}
for n, k, y in SETS:
    t = sub(k, y).reset_index(drop=True)
    a = posthoc(t, days, trail_bw=1.0); b = posthoc(t, days, target_bw=2.0); c = posthoc(t, days, 1.0, 2.0)
    PH[n] = (a, b, c)
    ph.append(f"| {n} | {t.pnl_pts.mean():+.2f} (win {t.win.mean()*100:.0f}%) | {a.mean():+.2f} (win {(a>0).mean()*100:.0f}%) | {b.mean():+.2f} (win {(b>0).mean()*100:.0f}%) | {c.mean():+.2f} (win {(c>0).mean()*100:.0f}%) | {t.pnl_pts.sum():.0f} | {a.sum():.0f} | {b.sum():.0f} | {c.sum():.0f} |")
md.append("\n".join(ph) + "\n")
open(f"{OUT}/where_tables.md", "w").write("\n".join(md))
print("\n".join(md))
