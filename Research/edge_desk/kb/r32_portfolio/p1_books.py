import sys, json, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.stats import norm, skew as sskew, kurtosis
sys.dont_write_bytecode = True
OUT = "/Users/brain/data/research/edge_desk_kb/r32_portfolio/"
F = "/Users/brain/data/research/edge_desk_kb/r32_futures/series/"
O = "/Users/brain/data/research/edge_desk_kb/r32_options/"
DESK = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/algo/data/book_true_series.parquet"
rng = np.random.default_rng(3201)

def rd(p, col, name):
    d = pd.read_csv(p, parse_dates=["date"]).set_index("date")
    return d

# ---------- sleeves
tr = pd.read_parquet(F + "series/trades_N2.parquet".replace("series/", "")) if False else pd.read_parquet(F + "trades_N2.parquet")
tr["date"] = pd.to_datetime(tr["date"])
price = tr.groupby("date").entry.mean()
def nq(name):
    d = rd(F + name + ".csv", None, name)
    p = price.reindex(d.index).ffill().bfill()
    return d, p
d2, p2 = nq("N2"); d5, _ = nq("N5"); d6, _ = nq("N6")
r_n2 = d2.pnl_points_per_unit / p2
r_n5 = d5.pnl_points_per_unit / p2
u2 = d2.units_held.replace(0, np.nan)
m = ((d5.units_held / u2) * (d6.units_held / u2)).fillna(1.0)
r_n256 = d2.pnl_points_per_unit * m / p2
t3 = rd(F + "T3.csv", None, "T3").pnl_pct_of_notional / 100.0
t3.index = pd.to_datetime(t3.index)
opt = {k: pd.read_csv(O + k + ".csv", parse_dates=["date"]).set_index("date").pnl / 100.0 for k in ["O4", "O5", "O7"]}
desk = pd.read_parquet(DESK); desk.index = pd.to_datetime(desk.index)
etf3_cols = ["IBS_MULTI", "IBS_QQQ", "TURN_OF_MONTH"]
etf12_cols = ["IBS_MULTI", "IBS_QQQ", "TURN_OF_MONTH", "BTC_TREND", "SPY_NEG_GAMMA_5D", "SPY_OVERNIGHT_DIP", "IWM_OVERNIGHT_DIP", "monday_rebound_qqq", "GLD_DONCHIAN55", "OVERNIGHT_QQQ", "tlt_monthend_lastday", "NOISE_NQ"]

# ---------- tools
def norm_sleeve(r, target=0.10, minn=126, cap=6.0):
    r = r.dropna()
    sd = r.expanding(minn).std().shift(1) * np.sqrt(252)
    k = (target / sd).clip(upper=cap)
    return (r * k).dropna()

def erc(S, iters=300):
    n = S.shape[0]; w = 1 / np.sqrt(np.diag(S)); w /= w.sum()
    for _ in range(iters):
        w0 = w.copy()
        for i in range(n):
            a = S[i, i]; c = S[i] @ w - a * w[i]
            w[i] = (-c + np.sqrt(c * c + 4 * a / n)) / (2 * a)
        if np.abs(w - w0).max() < 1e-12: break
    return w / w.sum()

def shrunk_cov(R, shrink=0.4):
    vol = R.std().values; C = R.corr(min_periods=60).fillna(0).values.copy(); np.fill_diagonal(C, 1)
    n = len(vol)
    rho = (C.sum() - n) / (n * (n - 1)) if n > 1 else 0
    T = np.full((n, n), rho); np.fill_diagonal(T, 1)
    C = (1 - shrink) * C + shrink * T
    ev, V = np.linalg.eigh((C + C.T) / 2); C = (V * np.clip(ev, 1e-6, None)) @ V.T
    d = np.sqrt(np.diag(C)); C = C / np.outer(d, d)
    return C * np.outer(vol, vol), C

def hrp(R):
    S, C = shrunk_cov(R, 0.0)
    n = len(S)
    if n == 1: return np.array([1.0])
    dist = np.sqrt(0.5 * (1 - C)); 
    iu = np.triu_indices(n, 1)
    order = list(leaves_list(linkage(dist[iu], "single")))
    w = pd.Series(1.0, index=order)
    items = [order]
    def cvar(idx):
        sub = S[np.ix_(idx, idx)]; ivp = 1 / np.diag(sub); ivp /= ivp.sum()
        return ivp @ sub @ ivp
    while items:
        items = [i[j:k] for i in items for j, k in ((0, len(i) // 2), (len(i) // 2, len(i))) if len(i) > 1]
        for i in range(0, len(items), 2):
            a, b = items[i], items[i + 1]
            va, vb = cvar(a), cvar(b); al = 1 - va / (va + vb)
            w[a] *= al; w[b] *= 1 - al
    return w.sort_index().values

def walk(R, how, window=756, minn=252):
    """R: DataFrame of normalised sleeve returns; monthly refit; returns book return series and weights history."""
    R = R.sort_index(); idx = R.index
    months = idx.to_period("M"); firsts = [i for i in range(len(idx)) if i == 0 or months[i] != months[i - 1]]
    W = pd.DataFrame(np.nan, index=idx, columns=R.columns)
    for i in firsts:
        past = R.iloc[max(0, i - window):i]
        avail = [c for c in R.columns if past[c].notna().sum() >= minn and past[c].std() > 1e-9]
        if not avail: continue
        P = past[avail].dropna(how="all").fillna(0.0)
        if how == "equal": w = np.ones(len(avail)) / len(avail)
        elif how == "erc": w = erc(shrunk_cov(P)[0])
        elif how == "hrp": w = hrp(P)
        W.iloc[i, [R.columns.get_loc(c) for c in avail]] = w
    W = W.ffill()
    book = (R.fillna(0.0) * W.fillna(0.0)).sum(axis=1)
    ok = W.notna().any(axis=1); book = book[ok]
    return book, W[ok]

def met(r, trials=1, label=""):
    r = r.dropna(); n = len(r)
    mu, sd = r.mean() * 252, r.std() * np.sqrt(252)
    eq = (1 + r).cumprod(); yrs = n / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    dd = (eq / eq.cummax() - 1).min()
    dn = np.sqrt((np.minimum(r, 0) ** 2).mean()) * np.sqrt(252)
    mo = (1 + r).resample("ME").prod() - 1
    sh = mu / sd if sd > 0 else np.nan
    h = n // 2
    sh1 = r.iloc[:h].mean() / r.iloc[:h].std() * np.sqrt(252); sh2 = r.iloc[h:].mean() / r.iloc[h:].std() * np.sqrt(252)
    l2 = r[r.index >= r.index[-1] - pd.Timedelta(days=730)]
    eq2 = (1 + l2).cumprod(); c2 = eq2.iloc[-1] ** (252 / len(l2)) - 1
    sh_d = l2.mean() / l2.std() * np.sqrt(252)
    # deflated Sharpe (daily units)
    sr = r.mean() / r.std(); g3 = sskew(r); g4 = kurtosis(r, fisher=False)
    sr0 = np.sqrt(1 / max(n - 1, 1)) * ((1 - 0.5772) * norm.ppf(1 - 1 / max(trials, 2)) + 0.5772 * norm.ppf(1 - 1 / (max(trials, 2) * np.e))) if trials > 1 else 0.0
    z = (sr - sr0) * np.sqrt(n - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    dsr = norm.cdf(z)
    # block bootstrap Sharpe CI
    a = r.values; B = 20; nb = int(np.ceil(n / B)); shs = []
    for _ in range(1000):
        st = rng.integers(0, n - B, nb); x = np.concatenate([a[s:s + B] for s in st])[:n]
        shs.append(x.mean() / x.std() * np.sqrt(252))
    lo, hi = np.percentile(shs, [2.5, 97.5])
    return dict(book=label, start=str(r.index[0].date()), end=str(r.index[-1].date()), CAGR=cagr, vol=sd, Sharpe=sh, Sortino=mu / dn if dn > 0 else np.nan,
                skew=sskew(r), maxDD=dd, Calmar=cagr / abs(dd) if dd < 0 else np.nan, worst_day=r.min(), worst_month=mo.min(), pos_months=(mo > 0).mean(),
                Sh_half1=sh1, Sh_half2=sh2, CAGR_l2y=c2, Sharpe_l2y=sh_d, DSR=dsr, Sh_lo=lo, Sh_hi=hi)

def governor(dd, start=0.10, zero_at=0.25, floor=0.25):
    if dd <= start: return 1.0
    return max(floor, 1 - (dd - start) / (zero_at - start) * (1 - floor))

def vt_gov(r, target=0.10, look=126, cap=4.0, gov=True):
    r = r.dropna(); sd = r.rolling(look, min_periods=60).std().shift(1) * np.sqrt(252)
    k = (target / sd).clip(upper=cap)
    out = []; eq = 1.0; pk = 1.0
    for d in r.index:
        kk = k.get(d, np.nan)
        if np.isnan(kk): continue
        g = governor(1 - eq / pk) if gov else 1.0
        x = r[d] * kk * g; eq *= 1 + x; pk = max(pk, eq); out.append((d, x))
    return pd.Series(dict(out))

# ---------- sleeves normalised
S = {"N2": norm_sleeve(r_n2), "N5": norm_sleeve(r_n5), "N256": norm_sleeve(r_n256), "T3": norm_sleeve(t3[t3.index >= "2017-04-01"]),
     "O4": norm_sleeve(opt["O4"], minn=126), "O5": norm_sleeve(opt["O5"], minn=126), "O7": opt["O7"]}
# options: O4 and O5 are mostly zero days; drop lead zero days before first trade for the vol clock
for k in ("O4", "O5"):
    raw = opt[k]; first = raw[raw != 0].index[0]; S[k] = norm_sleeve(raw[raw.index >= first])
etf3 = desk[etf3_cols].dropna(); etf12 = desk[etf12_cols]
etf12 = etf12[etf12.index >= "2000-01-01"]
etf3 = etf3[etf3.index >= "2000-01-01"]
NS = {c: norm_sleeve(etf3[c]) for c in etf3_cols}
NS12 = {c: norm_sleeve(etf12[c].dropna()) for c in etf12_cols}

books = {}; weights_log = {}
def add(name, ser): books[name] = ser
add("B_PROP N2", S["N2"]); add("B_PROP N2+N5", S["N5"]); add("B_PROP N2+N5+N6", S["N256"])
R_fut = pd.DataFrame({"N2": S["N2"], "T3": S["T3"]}); R_fut = R_fut.dropna(subset=["T3"])
add("B_FUT N2+T3", walk(R_fut, "equal", minn=40)[0])
R_opt = pd.DataFrame({"O4": S["O4"], "O5": S["O5"]}).dropna(how="all")
bo, wo = walk(R_opt, "equal", minn=40); add("B_OPT O4+O5", bo)
for h in (0.25, 0.5):
    o7 = opt["O7"].reindex(bo.index).fillna(0.0)
    add(f"B_OPT O4+O5 + O7 hedge {h}", bo + h * o7)
R_etf3 = pd.DataFrame(NS); b3, w3 = walk(R_etf3, "erc"); add("B_ETF 3 rules RP", b3)
R_etf12 = pd.DataFrame(NS12); b12, w12 = walk(R_etf12, "erc"); add("B_ETF 12 rules RP", b12)
sl = {"N2": S["N2"], "T3": S["T3"], "O4": S["O4"], "O5": S["O5"], "ETF3": b3 * 1.0}
R_all = pd.DataFrame(sl); R_all = R_all[R_all.index >= "2020-01-02"]
bE, wE = walk(R_all, "erc"); bH, wH = walk(R_all, "hrp")
add("B_ALL ERC", bE); add("B_ALL HRP", bH)
bF = vt_gov(bE, 0.10, gov=True); add("B_ALL ERC + 10% vol target + governor", bF)
add("B_ALL ERC + 10% vol target no governor", vt_gov(bE, 0.10, gov=False))
weights_log["ERC_last"] = wE.iloc[-1].round(3).to_dict(); weights_log["HRP_last"] = wH.iloc[-1].round(3).to_dict()
weights_log["ERC_mean"] = wE.mean().round(3).to_dict(); weights_log["HRP_mean"] = wH.mean().round(3).to_dict()
weights_log["ETF3_last"] = w3.iloc[-1].round(3).to_dict()
weights_log["ETF12_last"] = w12.iloc[-1].round(3).to_dict()

trials = len(books)
rows = [met(v, trials, k) for k, v in books.items()]
T = pd.DataFrame(rows)
# gain from combining (sleeve avg Sharpe on same window)
def avg_sleeve_sh(cols, R, ser):
    x = R[cols].reindex(ser.index).dropna(how="all")
    return np.mean([x[c].mean() / x[c].std() * np.sqrt(252) for c in cols])
gain = {}
for nm, cols, R, key in [("B_FUT N2+T3", ["N2", "T3"], R_fut, "B_FUT N2+T3"), ("B_OPT O4+O5", ["O4", "O5"], R_opt, "B_OPT O4+O5"),
                         ("B_ALL ERC", list(R_all.columns), R_all, "B_ALL ERC"), ("B_ALL HRP", list(R_all.columns), R_all, "B_ALL HRP"),
                         ("B_ETF 3 rules RP", etf3_cols, R_etf3, "B_ETF 3 rules RP"), ("B_ETF 12 rules RP", etf12_cols, R_etf12, "B_ETF 12 rules RP")]:
    a = avg_sleeve_sh(cols, R, books[key]); b = books[key].mean() / books[key].std() * np.sqrt(252)
    gain[nm] = (a, b)
T["avg_sleeve_Sharpe"] = T.book.map(lambda x: gain.get(x, (np.nan, np.nan))[0])
T.to_csv(OUT + "p1_books.csv", index=False)
# correlation matrices
cm = {"B_ALL sleeves (2020+)": R_all.corr(), "B_FUT": R_fut.corr(), "B_OPT": R_opt.corr(), "ETF3 rules": R_etf3.dropna().corr(),
      "ETF12 rules": R_etf12.dropna(how="all").corr()}
with open(OUT + "p1_corr.txt", "w") as f:
    for k, v in cm.items(): f.write(k + "\n" + v.round(2).to_string() + "\n\n")
json.dump(weights_log, open(OUT + "p1_weights.json", "w"), indent=1)
pd.DataFrame(books).to_csv(OUT + "p1_book_daily.csv")

# tail hedge: Calmar compare
# ---------- Kelly on B_ALL ERC base (10% vol sleeve-level), use vt (no governor) book for a stable 10% vol
base = vt_gov(bE, 0.10, gov=False)
a = base.values; n = len(a); Bk = 20; yrs5 = 5 * 252
fgrid = np.arange(0.25, 30.01, 0.25)
def kelly_f(x):
    g = [np.mean(np.log1p(np.clip(f * x, -0.99, None))) for f in fgrid]
    return fgrid[int(np.argmax(g))]
def maxdd(x, f):
    eq = np.cumprod(1 + np.clip(f * x, -0.99, None)); return (eq / np.maximum.accumulate(eq) - 1).min(), eq[-1] ** (252 / len(x)) - 1
paths = []
for _ in range(1000):
    nb = int(np.ceil(yrs5 / Bk)); st = rng.integers(0, n - Bk, nb)
    paths.append(np.concatenate([a[s:s + Bk] for s in st])[:yrs5])
res = {}
for lab, haircut in (("backtest", 1.0), ("half Sharpe", 0.5)):
    P = [p - p.mean() + haircut * p.mean() for p in paths]
    fk = np.array([kelly_f(p) for p in P])
    full = np.median(fk)
    out = {"Kelly leverage p5/median/p95": [float(np.percentile(fk, 5)), float(full), float(np.percentile(fk, 95))]}
    for nm, fr in (("full", 1.0), ("half", 0.5), ("quarter", 0.25)):
        f = full * fr
        dds, cg = zip(*[maxdd(p, f) for p in P])
        out[nm] = dict(lev=float(f), vol=float(f * 0.10), dd_med=float(np.median(dds)), dd_p95=float(np.percentile(dds, 5)), cagr_med=float(np.median(cg)), cagr_p5=float(np.percentile(cg, 5)))
    res[lab] = out
json.dump(res, open(OUT + "p1_kelly.json", "w"), indent=1)
# monthly returns of base for Part 3
mret = (1 + base).resample("ME").prod() - 1
mret.to_csv(OUT + "p1_ball_monthly.csv")
base.to_csv(OUT + "p1_ball_daily_10vol.csv")
# chart
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 4.5))
for k in ["B_PROP N2", "B_FUT N2+T3", "B_OPT O4+O5", "B_ETF 3 rules RP", "B_ALL ERC", "B_ALL ERC + 10% vol target + governor"]:
    s = books[k]; s = s[s.index >= "2020-01-02"]; ax.plot((1 + s).cumprod(), label=k)
ax.set_yscale("log"); ax.legend(fontsize=7); ax.set_title("Cumulative return of the books from Jan 2020 (log scale, sleeves at 10% vol)")
fig.tight_layout(); fig.savefig(OUT + "books_cumulative.png", dpi=90)
pd.set_option("display.width", 250)
print(T[["book", "start", "CAGR", "vol", "Sharpe", "Sortino", "skew", "maxDD", "Calmar", "CAGR_l2y", "Sharpe_l2y", "DSR", "Sh_lo", "Sh_hi", "avg_sleeve_Sharpe"]].round(3).to_string())
print(json.dumps(res, indent=1)); print(weights_log)
for k, v in cm.items(): print(k); print(v.round(2))
