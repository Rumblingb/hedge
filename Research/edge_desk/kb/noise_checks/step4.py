import sys, pickle
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/noise_checks")
from core import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
S = pickle.load(open("/tmp/nc_step2.pkl", "rb")); E, DI = S["E"], S["DI"]
S1 = pickle.load(open("/tmp/nc_step1.pkl", "rb")); T = S1["T"]
days, daily, skip, dates, M, x = prepare(True)
t30, t5 = T["C30"], T["C5"]
d30 = t30[t30.year >= 2022].groupby("date").pnl_pts.sum().sort_values()
d5 = t5.groupby("date").pnl_pts.sum()
best, worst = list(d30.index[::-1][:4]), list(d30.index[:4])
n = len(d30); qs = [0.35, 0.45, 0.55, 0.65]
typ = [d30.index[int(q * (n - 1))] for q in qs]
sel = [(d, "best") for d in best] + [(d, "worst") for d in worst] + [(d, "typical") for d in typ]
UP, DN, WK = "#6b7a8c", "#2f3a48", "#1d4ed8"
files = []
for d, lab in sel:
    a = days[d]; j = dates.index(d)
    sig = np.nanmean(M[j - 14:j], axis=0)
    o = a["open"][0]; pc = x.loc[d, "pc"]; ub, db = max(o, pc), min(o, pc)
    md = a["mod"]
    tp = (a["high"] + a["low"] + a["close"]) / 3
    vw = np.cumsum(tp * a["volume"]) / np.maximum(np.cumsum(a["volume"]), 1)
    fig, ax = plt.subplots(figsize=(12, 7), dpi=100)
    for ck in range(570, 960, 5):
        m = (md >= ck) & (md < ck + 5)
        if m.sum() == 0: continue
        oo, hh, ll, cc = a["open"][m][0], a["high"][m].max(), a["low"][m].min(), a["close"][m][-1]
        col = UP if cc >= oo else DN
        ax.vlines(ck + 2, ll, hh, color=col, lw=0.8, zorder=2)
        ax.bar(ck + 2, max(abs(cc - oo), 0.25), 3.4, bottom=min(oo, cc), color=col, zorder=3)
    grid = np.arange(RTH0, RTH1)
    ax.step(grid, ub * (1 + sig), where="post", color="#c2410c", lw=1.4, ls="--", label="upper band", zorder=4)
    ax.step(grid, db * (1 - sig), where="post", color="#c2410c", lw=1.4, ls="-.", label="lower band", zorder=4)
    ax.plot(md, vw, color="#b8860b", lw=1.5, label="VWAP", zorder=4)
    for c in VARIANTS["C30"]: ax.axvline(c, color="#cbd5e1", lw=0.8, zorder=1)
    ax.axvline(FLAT, color="#cbd5e1", lw=0.8, ls=":", zorder=1)
    def mark(t, col_long, col_short, col_x, size, z, off):
        for r in t[t.date == d].itertuples():
            ax.scatter(r.e_mod + off, r.entry, marker="^" if r.side > 0 else "v", s=size, c=col_long if r.side > 0 else col_short,
                       edgecolors="white", linewidths=0.6, zorder=z)
            ax.scatter(r.x_mod + off, r.exit, marker="x", s=size * 0.9, c=col_x, linewidths=2, zorder=z)
    mark(t5, WK, WK, WK, 70, 6, 1.5)
    mark(t30, "#16a34a", "#dc2626", "black", 130, 7, 0)
    p30 = d30.get(d, np.nan); p5 = d5.get(d, 0.0)
    di = DI.loc[d]
    ax.set_title(f"{d}   {di['dtype']} day   gap {di.gap_bw:+.2f} band widths   C30 {p30:+.1f} pts   C5 {p5:+.1f} pts", fontsize=13)
    ticks = list(range(600, 961, 60))
    ax.set_xticks(ticks); ax.set_xticklabels([f"{m//60}:{m%60:02d}" for m in ticks])
    ax.set_xlabel("New York time (UK is 5 hours ahead). Light lines: C30 check times. 5 minute candles, RTH only.")
    ax.set_ylabel("NQ points"); ax.set_xlim(565, 962)
    lo = min(a["low"].min(), (db * (1 - sig)).min()) - 5; hi = max(a["high"].max(), (ub * (1 + sig)).max()) + 5
    ax.set_ylim(lo, hi); ax.grid(False)
    hnd = [Line2D([], [], color="#c2410c", ls="--", label="upper band"), Line2D([], [], color="#c2410c", ls="-.", label="lower band"),
           Line2D([], [], color="#b8860b", label="VWAP"),
           Line2D([], [], marker="^", color="w", markerfacecolor="#16a34a", ms=10, label="C30 long entry"),
           Line2D([], [], marker="v", color="w", markerfacecolor="#dc2626", ms=10, label="C30 short entry"),
           Line2D([], [], marker="x", color="black", ls="", ms=8, label="C30 exit"),
           Line2D([], [], marker="^", color="w", markerfacecolor=WK, ms=8, label="C5 entry (blue, ^ long, v short)"),
           Line2D([], [], marker="x", color=WK, ls="", ms=7, label="C5 exit")]
    ax.legend(handles=hnd, loc="best", fontsize=8, ncol=2, framealpha=0.9)
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
    fn = f"{d}_{lab}_C30{p30:+.0f}.png"
    fig.tight_layout(); fig.savefig(f"{OUT}/{fn}"); plt.close(fig); files.append(fn)
    print(fn)
# summary
fig, ax = plt.subplots(figsize=(12, 7), dpi=100)
cols = {"C30": "#0f172a", "C30_off": "#94a3b8", "C15": "#16a34a", "C10": "#d97706", "C5": "#1d4ed8"}
for k, t in T.items():
    s = t.groupby(pd.to_datetime(t.date)).pnl_pts.sum().cumsum()
    ax.plot(s.index, s.values, color=cols[k], lw=2.2 if k == "C30" else 1.6, label=f"{k}  ({s.iloc[-1]:+.0f})")
    ax.annotate(k, (s.index[-1], s.iloc[-1]), xytext=(5, 0), textcoords="offset points", fontsize=9, color=cols[k], va="center")
ax.axvline(pd.Timestamp("2022-01-01"), color="#cbd5e1", ls="--"); ax.text(pd.Timestamp("2022-02-01"), ax.get_ylim()[0] + 100, "holdout starts", fontsize=9, color="#64748b")
ax.set_title("Cumulative net points per NQ contract, noise area breakout, by check interval (after costs)", fontsize=13)
ax.set_ylabel("cumulative points"); ax.legend(loc="upper left", fontsize=10, frameon=False)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.tight_layout(); fig.savefig(f"{OUT}/summary_cumulative_points.png"); plt.close(fig)
files.append("summary_cumulative_points.png")
open(f"{OUT}/chart_files.txt", "w").write("\n".join(files))
