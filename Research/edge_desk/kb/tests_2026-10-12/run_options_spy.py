import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12")
import numpy as np, pandas as pd
import opt_engine as O
from scipy import stats
OUT = "/Users/brain/data/research/edge_desk_kb/tests_2026-10-12/spy/"; ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
b = O.Book("SPY"); dip = O.dip_days(b.px); pd.set_option("display.width", 230); print("SPY option days", len(b.days), b.first.date(), "to", b.last.date()); mid = b.days[len(b.days) // 2]; primary = {}
def summarise(T, col, lab):
    m, t = O.tclu(T[col], T.date); h1, h2 = T[T.date < mid][col].mean(), T[T.date >= mid][col].mean()
    return dict(test=lab, n=len(T), mean=m, t=t, win_pct=(T[col] > 0).mean() * 100, half1=h1, half2=h2, worst=T[col].min())
# ---------------------------------------------------------------- C10 and C7 (one pass over days)
rows = []; seen = set()
for d in b.days:
    e = b.expiry(d)
    if e is None: continue
    sd = b.sd(d, e); S = float(b.c.get(d, np.nan)); ST = b.settle(e)
    if sd is None or not np.isfinite(S) or ST is None: continue
    isdip = bool(dip.get(d, False)); r = dict(date=d, expiry=e, dip=isdip, spot=S, settle=ST, shares_pct=(ST / S - 1) * 100)
    p1 = b.leg(d, e, "P", S - sd); p2 = b.leg(d, e, "P", S - 2 * sd); ca = b.leg(d, e, "C", S); c1 = b.leg(d, e, "C", S + sd)
    if p1: r["short_put_pct"] = (p1[1] - O.Book.cost(p1[1]) - b.payoff("P", p1[0], ST)) / p1[0] * 100
    if p1 and p2 and p1[0] > p2[0]:
        cr = p1[1] - p2[1] - O.Book.cost(p1[1]) - O.Book.cost(p2[1]); w = p1[0] - p2[0]; pnl = cr - (b.payoff("P", p1[0], ST) - b.payoff("P", p2[0], ST))
        if w - cr > 0: r["put_credit_spread_pct_of_risk"] = pnl / (w - cr) * 100
    if ca and c1 and c1[0] > ca[0]:
        db = ca[1] - c1[1] + O.Book.cost(ca[1]) + O.Book.cost(c1[1])
        if db > 0: r["call_debit_spread_pct_of_risk"] = ((b.payoff("C", ca[0], ST) - b.payoff("C", c1[0], ST)) - db) / db * 100
    rows.append(r)
A = pd.DataFrame(rows); A.to_csv(OUT + "OPT_daily_entries.csv", index=False)
def one_per_expiry(T): return T.sort_values("date").groupby("expiry", as_index=False).first()
D = A[A.dip]; N = A[~A.dip]; res = []
sp_d, sp_n = one_per_expiry(D.dropna(subset=["short_put_pct"])), N.dropna(subset=["short_put_pct"])
mn = sp_n.groupby(sp_n.date.dt.strftime("%Y-%m")).short_put_pct.mean(); md = sp_d.groupby(sp_d.date.dt.strftime("%Y-%m")).short_put_pct.mean(); tt, pp = stats.ttest_ind(md, mn, equal_var=False)
print(f"\nC10 sell a 1 sd put, about 30 days, % of strike: dip days n {len(sp_d)} mean {sp_d.short_put_pct.mean():+.3f}% win {100*(sp_d.short_put_pct>0).mean():.0f}% worst {sp_d.short_put_pct.min():+.1f}% | other days n {len(sp_n)} mean {sp_n.short_put_pct.mean():+.3f}% win {100*(sp_n.short_put_pct>0).mean():.0f}% worst {sp_n.short_put_pct.min():+.1f}% | dip minus other (months as units) t {tt:+.2f} p {pp:.3f} | halves dip-other: {sp_d[sp_d.date<mid].short_put_pct.mean()-sp_n[sp_n.date<mid].short_put_pct.mean():+.3f}, {sp_d[sp_d.date>=mid].short_put_pct.mean()-sp_n[sp_n.date>=mid].short_put_pct.mean():+.3f}")
primary["C10"] = pp if tt > 0 else 1.0
for col, lab in (("call_debit_spread_pct_of_risk", "C7a call debit spread on dip days"), ("put_credit_spread_pct_of_risk", "C7b put credit spread on dip days"), ("shares_pct", "shares over the same days (% of price)")):
    T = one_per_expiry(D.dropna(subset=[col])); r = summarise(T, col, lab); res.append(r)
    T2 = one_per_expiry(N.dropna(subset=[col])); r2 = summarise(T2, col, lab.replace("on dip days", "on other days").replace("same days", "other days")); res.append(r2)
C7 = pd.DataFrame(res); C7.to_csv(OUT + "C7_verticals.csv", index=False); print("\nC7 verticals (% of the most that can be lost; one entry per expiry)"); print(C7.round(2).to_string(index=False))
for lab in ("C7a call debit spread on dip days", "C7b put credit spread on dip days"):
    r = C7[C7.test == lab].iloc[0]; primary[lab[:3]] = 2 * (1 - stats.t.cdf(abs(r.t), max(r.n - 1, 1))) if r.t > 0 else 1.0
# ---------------------------------------------------------------- C11 covered call and collar
eq = {"QQQ": [], "covered call": [], "collar": []}; dates = []; d = b.days[0]
while True:
    e = b.expiry(d)
    if e is None: break
    sd = b.sd(d, e); S = float(b.c[d]); ST = b.settle(e)
    if sd is None or ST is None: break
    c1 = b.leg(d, e, "C", S + sd); p1 = b.leg(d, e, "P", S - sd)
    if not c1 or not p1:
        nxt = [x for x in b.days if x > d]
        if not nxt: break
        d = nxt[0]; continue
    cc = (ST - S + c1[1] - O.Book.cost(c1[1]) - b.payoff("C", c1[0], ST)) / S; col = cc + (-p1[1] - O.Book.cost(p1[1]) + b.payoff("P", p1[0], ST)) / S
    eq["QQQ"].append(ST / S - 1); eq["covered call"].append(cc); eq["collar"].append(col); dates.append(d)
    nxt = [x for x in b.days if x >= e]
    if not nxt: break
    d = nxt[0]
E = pd.DataFrame(eq, index=dates); rows = []
for k in E:
    for lab, s in (("all", E[k]), ("first half", E[k][:len(E) // 2]), ("second half", E[k][len(E) // 2:])):
        cur = (1 + s).cumprod(); rows.append(dict(book=k, period=lab, cycles=len(s), total_pct=(cur.iloc[-1] - 1) * 100, sharpe=s.mean() / s.std() * np.sqrt(12), worst_cycle_pct=s.min() * 100, maxdd_pct=(cur / cur.cummax() - 1).min() * 100))
C11 = pd.DataFrame(rows); C11.to_csv(OUT + "C11_covered_call_collar.csv", index=False); print("\nC11 covered call and collar, about monthly cycles"); print(C11.pivot(index="book", columns="period", values=["total_pct", "sharpe", "maxdd_pct"]).round(2).to_string())
# ---------------------------------------------------------------- C8 far options on squeeze days, 3x exit
rvq = b.rv.rolling(252).apply(lambda w: (w[-1] <= np.quantile(w, 0.2)), raw=True); rows = []; last_week = None
for d in b.days:
    wk = (d.isocalendar()[0], d.isocalendar()[1])
    if wk == last_week: continue
    e = b.expiry(d)
    if e is None: continue
    sd = b.sd(d, e); S = float(b.c.get(d, np.nan)); ST = b.settle(e); q = rvq.get(d, np.nan)
    if sd is None or ST is None or not np.isfinite(q): continue
    lc, lp = b.leg(d, e, "C", S + 2 * sd), b.leg(d, e, "P", S - 2 * sd)
    if not lc or not lp: continue
    last_week = wk; paid = 0.0; got = 0.0; hits = 0
    for kind, (K, pr) in (("C", lc), ("P", lp)):
        cst = pr + O.Book.cost(pr); paid += cst; out = None
        for x in [z for z in b.days if d < z < e]:
            m = b.mark(x, e, kind, K)
            if m is not None and m >= 3 * pr: out = m - O.Book.cost(m); hits += 1; break
        got += out if out is not None else b.payoff(kind, K, ST)
    rows.append(dict(date=d, squeeze=bool(q == 1.0), paid=paid, got=got, ret_pct=(got / paid - 1) * 100, pnl_pct_spot=(got - paid) / S * 100, hits=hits))
C8 = pd.DataFrame(rows); C8.to_csv(OUT + "C8_far_options.csv", index=False); print("\nC8 buy the 2 sd call and put, sell a leg at 3 times cost, else hold (return on premium)")
for lab, T in (("squeeze days", C8[C8["squeeze"]]), ("other days", C8[~C8["squeeze"]])):
    if len(T) < 3: print("  ", lab, "n", len(T)); continue
    m, t = O.tclu(T.ret_pct, T.date); print(f"   {lab}: n {len(T)}, mean return on premium {m:+.1f}%, t {t:+.2f}, win {100*(T.ret_pct>0).mean():.0f}%, a leg hit 3x in {100*(T.hits>0).mean():.0f}% of entries, total paid {T.paid.sum():.1f} got {T.got.sum():.1f} (money weighted {100*(T.got.sum()/T.paid.sum()-1):+.1f}%)")
    if lab == "squeeze days": primary["C8"] = 2 * (1 - stats.t.cdf(abs(t), max(len(T) - 1, 1))) if t > 0 else 1.0
# ---------------------------------------------------------------- E4 event wings
cal = pd.read_parquet(ROOT + "/cache/lse/econ_calendar_us.parquet"); cal["d"] = pd.to_datetime(cal["date"]).dt.normalize()
EV = {"CPI": set(cal[cal.event.str.match(r"^(Inflation Rate YoY|Inflation Rate MoM|CPI)\b", case=False, na=False)].d), "PAYROLL": set(cal[cal.event.str.match(r"^Non Farm Payrolls", case=False, na=False)].d), "FED": set(cal[cal.event.str.match(r"^(Fed Interest Rate Decision|FOMC Statement|Interest Rate Decision)", case=False, na=False)].d)}
ret = b.c.pct_change().abs(); rows = []
for kind, ds in EV.items():
    ds = sorted(x for x in ds if x in ret.index)
    for n, ev in enumerate(ds):
        if n < 12 or ev <= b.first or ev > b.last: continue
        i = b.c.index.searchsorted(ev); prev = b.c.index[i - 1]
        if prev not in b.byday: continue
        g = b.byday[prev]; exps = sorted(x for x in g.expiry.unique() if x >= ev)
        if not exps or (exps[0] - ev).days > 7: continue
        e = exps[0]; S = float(b.c[prev]); ST = b.settle(e); lc, lp = b.leg(prev, e, "C", S), b.leg(prev, e, "P", S)
        if ST is None or not lc or not lp or abs(lc[0] - S) / S > 0.01 or abs(lp[0] - S) / S > 0.01: continue
        paid = lc[1] + lp[1] + O.Book.cost(lc[1]) + O.Book.cost(lp[1]); got = b.payoff("C", lc[0], ST) + b.payoff("P", lp[0], ST); hist = ret.loc[ds[n - 12:n]].mean(); days_out = max((e - prev).days, 1)
        rows.append(dict(date=prev, event=kind, expiry=e, days_out=days_out, cost_pct_spot=paid / S * 100, past_move_pct=hist * 100, cheap=bool(paid / S < hist), ret_pct=(got / paid - 1) * 100, pnl_pct_spot=(got - paid) / S * 100))
E4 = pd.DataFrame(rows); E4.to_csv(OUT + "E4_event_wings.csv", index=False); print("\nE4 buy the at the money call and put the day before the event (return on premium)")
for lab, T in (("CHEAP", E4[E4.cheap]), ("costly", E4[~E4.cheap])) + tuple((k, E4[E4.event == k]) for k in EV):
    if len(T) < 3: print("  ", lab, "n", len(T)); continue
    m, t = O.tclu(T.ret_pct, T.date); print(f"   {lab}: n {len(T)}, mean return on premium {m:+.1f}%, t {t:+.2f}, win {100*(T.ret_pct>0).mean():.0f}%, average cost {T.cost_pct_spot.mean():.2f}% of spot, days to expiry {T.days_out.mean():.1f}")
    if lab == "CHEAP": primary["E4"] = 2 * (1 - stats.t.cdf(abs(t), max(len(T) - 1, 1))) if t > 0 else 1.0
k = list(primary); pv = np.array([primary[x] for x in k]); o = np.argsort(pv); adj = np.empty(len(pv)); mx = 0
for r_, i in enumerate(o): mx = max(mx, min(1, pv[i] * (len(pv) - r_))); adj[i] = mx
print("\nPrimary p values and Holm:", {a: (round(float(p), 4), round(float(h), 4)) for a, p, h in zip(k, pv, adj)})
