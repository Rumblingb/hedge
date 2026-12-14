#!/usr/bin/env python3
"""r27 walk forward portfolio test. Research only. Reads the desk marks, writes only into r27_portfolio."""
import os, sys, json, math, hashlib
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
from scipy.stats import norm

ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
OUT = "/Users/brain/data/research/edge_desk_kb/r27_portfolio"
raw = open(OUT + "/spec.json", "rb").read()
print("spec sha256", hashlib.sha256(raw).hexdigest())
spec = json.loads(raw)
LOOK, MINH, RULES = spec["lookback_days"], spec["min_history_days"], spec["rules"]
NR = len(RULES)

S = pd.read_parquet(ROOT + "/algo/data/book_true_series.parquet").sort_index()
dates = S.index
T = len(dates)
inc = np.zeros(NR, int)
for k, c in enumerate(RULES):
    s = S[c]
    first = s.first_valid_index() if c == "NOISE_NQ" else s[s.fillna(0) != 0].index[0]
    inc[k] = dates.get_loc(first)
X = S[RULES].fillna(0.0).values

def px_ret(t):
    d = pd.read_parquet(f"{ROOT}/algo/data/cache/{t}.parquet")["Close"].pct_change()
    return d.reindex(dates)
spy = px_ret("SPY").fillna(0.0)
tlt = px_ret("TLT")
r6040 = 0.6 * spy + 0.4 * tlt  # NaN before TLT exists

ym = dates.year * 100 + dates.month
starts = [i for i in range(T) if i == 0 or ym[i] != ym[i - 1]]
ends = starts[1:] + [T]

# ---------------------------------------------------------------- estimation
def lw_delta(Z):
    """Ledoit Wolf (2004) constant correlation shrinkage intensity."""
    Tn, N = Z.shape
    Z = Z - Z.mean(0)
    Sm = Z.T @ Z / Tn
    sd = np.sqrt(np.diag(Sm)); sd = np.where(sd < 1e-12, 1e-12, sd)
    C = Sm / np.outer(sd, sd)
    rbar = (C.sum() - N) / (N * (N - 1))
    F = rbar * np.outer(sd, sd); np.fill_diagonal(F, np.diag(Sm))
    Y = Z ** 2
    PH = np.einsum("ti,tj->tij", Z, Z)
    PH = ((PH - Sm[None]) ** 2).mean(0)
    pi = PH.sum()
    U = Z ** 2 - np.diag(Sm)[None]
    th = np.einsum("tk,ti,tj->kij", U, Z, Z) / Tn  # theta_{kk,ij}
    rho = np.trace(PH)
    for i in range(N):
        for j in range(N):
            if i != j:
                rho += rbar / 2 * (math.sqrt(Sm[j, j] / Sm[i, i]) * th[i, i, j] + math.sqrt(Sm[i, i] / Sm[j, j]) * th[j, i, j])
    gam = ((F - Sm) ** 2).sum()
    if gam < 1e-18: return 1.0
    return float(np.clip((pi - rho) / gam / Tn, 0, 1))

def estimate(i0, idx):
    N = len(idx)
    wl = [min(LOOK, i0 - inc[k]) for k in idx]
    sig = np.zeros(N); sh = np.zeros(N)
    for a, k in enumerate(idx):
        x = X[i0 - wl[a]:i0, k]; sd = x.std(ddof=1)
        sig[a] = max(sd, 1e-6); sh[a] = x.mean() / sig[a] * math.sqrt(252)
    Cp = np.eye(N)
    for a in range(N):
        for b in range(a + 1, N):
            L = min(wl[a], wl[b])
            c = np.corrcoef(X[i0 - L:i0, idx[a]], X[i0 - L:i0, idx[b]])[0, 1]
            Cp[a, b] = Cp[b, a] = c if np.isfinite(c) else 0.0
    delta = 0.0; Cs = Cp.copy()
    if N >= 2:
        Lc = min(wl); delta = lw_delta(X[i0 - Lc:i0][:, idx])
        rbar = (Cp.sum() - N) / (N * (N - 1))
        Cs = (1 - delta) * Cp + delta * (rbar * (1 - np.eye(N)) + np.eye(N))
        ev, V = np.linalg.eigh(Cs); ev = np.clip(ev, 1e-3, None); Cs = (V * ev) @ V.T
        d = np.sqrt(np.diag(Cs)); Cs = Cs / np.outer(d, d)
    return sig, sh, Cp, Cs, Cs * np.outer(sig, sig), delta

def erc(Sig):
    N = len(Sig)
    if N == 1: return np.ones(1)
    w = 1 / np.sqrt(np.diag(Sig)); w = w / w.sum() / np.sqrt(np.diag(Sig)).mean()
    for _ in range(2000):
        wo = w.copy()
        for i in range(N):
            c = Sig[i] @ w - Sig[i, i] * w[i]
            w[i] = (-c + math.sqrt(c * c + 4 * Sig[i, i] / N)) / (2 * Sig[i, i])
        if np.abs(w - wo).max() < 1e-11 * w.max(): break
    return w / w.sum()

def cvar(Sig, c):
    sub = Sig[np.ix_(c, c)]; iv = 1 / np.diag(sub); iv = iv / iv.sum()
    return float(iv @ sub @ iv)

def hrp(Sig, C):
    N = len(Sig)
    if N == 1: return np.ones(1)
    dist = np.sqrt(np.clip(0.5 * (1 - C), 0, None)); np.fill_diagonal(dist, 0)
    order = [int(i) for i in leaves_list(linkage(squareform(dist, checks=False), "single"))]
    w = pd.Series(1.0, index=order); items = [order]
    while items:
        items = [i[j:k] for i in items for j, k in ((0, len(i) // 2), (len(i) // 2, len(i))) if len(i) > 1]
        for p in range(0, len(items), 2):
            a, b = items[p], items[p + 1]; va, vb = cvar(Sig, a), cvar(Sig, b); al = 1 - va / (va + vb)
            w[a] *= al; w[b] *= 1 - al
    w = w.sort_index().values
    return w / w.sum()

def rc_eff(w, Sig):
    m = Sig @ w; tot = w @ m
    if tot <= 0: return float("nan")
    rc = w * m / tot
    return float(1 / (rc ** 2).sum())

def governor(dd, start=0.10, zero_at=0.25, floor=0.25):
    if dd <= start: return 1.0
    return max(floor, 1 - (dd - start) / (zero_at - start) * (1 - floor))

def walk(use, methods=("P0", "P1", "P2", "P3", "P4"), keep=False):
    """Walk forward weights. use: indices of rules allowed. Returns daily returns per method (+P5, P5x via P2) and diagnostics."""
    use = list(use)
    rets = {m: np.zeros(T) for m in methods}
    W = {m: [] for m in methods}; diag = []
    scale_rec = []; base5 = np.zeros(T); base5x = np.zeros(T); scales = []
    first_eval = None; W5 = []
    for mi, (s, e) in enumerate(zip(starts, ends)):
        idx = [k for k in use if s - inc[k] >= MINH]
        if len(idx) < 3: continue
        if first_eval is None: first_eval = s
        sig, sh, Cp, Cs, Sig, delta = estimate(s, idx)
        N = len(idx); ws = {}
        if "P0" in methods: ws["P0"] = np.ones(N) / N
        if "P1" in methods: ws["P1"] = (1 / sig) / (1 / sig).sum()
        w2 = erc(Sig)
        if "P2" in methods: ws["P2"] = w2
        if "P3" in methods: ws["P3"] = hrp(Sig, Cs)
        if "P4" in methods:
            g = np.where(sh > 0.3)[0]
            if len(g) >= 2:
                w4 = np.zeros(N); w4[g] = erc(Sig[np.ix_(g, g)]); ws["P4"] = w4
            else: ws["P4"] = w2
        for m in methods:
            full = np.zeros(NR); full[idx] = ws[m]
            rets[m][s:e] = X[s:e] @ full
            W[m].append((dates[s], full))
        fullw2 = np.zeros(NR); fullw2[idx] = w2
        pvol = math.sqrt(w2 @ Sig @ w2 * 252)
        sc = 0.10 / pvol
        scales.append((dates[s], pvol, sc))
        W5.append((dates[s], fullw2 * min(2.0, sc)))
        base5[s:e] = X[s:e] @ fullw2 * min(2.0, sc)
        base5x[s:e] = X[s:e] @ fullw2 * min(10.0, sc)
        if keep:
            offm = Cp[np.triu_indices(N, 1)]
            row = {"date": dates[s], "N": N, "delta": delta, "avgcorr_raw": float(offm.mean()) if N > 1 else np.nan}
            for m in methods:
                wm = ws[m]; act = wm > 0.005
                Cm = Cp[np.ix_(act, act)]
                row["effN_" + m] = rc_eff(wm, Sig)
                row["avgcorr_" + m] = float((Cm.sum() - act.sum()) / max(act.sum() * (act.sum() - 1), 1)) if act.sum() > 1 else np.nan
                row["nact_" + m] = int(act.sum())
            diag.append(row)
    def gov_run(base):
        eq = 1.0; pk = 1.0; out = np.zeros(T); gs = np.ones(T)
        for t in range(T):
            g = governor(max(0.0, 1 - eq / pk)); gs[t] = g
            r = g * base[t]; out[t] = r; eq *= 1 + r; pk = max(pk, eq)
        return out, gs
    r5, g5 = gov_run(base5); r5x, g5x = gov_run(base5x)
    rets["P5"] = r5; rets["P5x"] = r5x
    ser = {m: pd.Series(v, index=dates) for m, v in rets.items()}
    W["P5"] = W5
    return ser, W, diag, scales, first_eval, g5


# ---------------------------------------------------------------- metrics
def metrics(r):
    r = r.dropna()
    n = len(r)
    if n < 30: return None
    eq = (1 + r).cumprod(); yrs = n / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1 if eq.iloc[-1] > 0 else -1.0
    sd = r.std(ddof=1); vol = sd * math.sqrt(252)
    sharpe = r.mean() / sd * math.sqrt(252) if sd > 0 else float("nan")
    dsd = math.sqrt((np.minimum(r, 0) ** 2).mean()) * math.sqrt(252)
    sortino = r.mean() * 252 / dsd if dsd > 0 else float("nan")
    pk = np.maximum.accumulate(np.maximum(eq.values, 1.0)); mdd = float((eq.values / pk - 1).min())
    mm = (1 + r).groupby([r.index.year, r.index.month]).prod() - 1
    nz = r[r != 0]
    return dict(n=n, start=str(r.index[0].date()), cagr=cagr, vol=vol, sharpe=sharpe, sortino=sortino, maxdd=mdd,
                calmar=(cagr / abs(mdd) if mdd < 0 else float("nan")), worst_day=float(r.min()), worst_month=float(mm.min()),
                pos_months=float((mm > 0).mean()), up_days=float((nz > 0).mean()) if len(nz) else float("nan"))

def slice_m(r, a=None, b=None):
    r = r.loc[a:b] if (a or b) else r
    return metrics(r)

def dsr(sr_d, T_, skw, kur, V, N):
    g = 0.5772156649
    sr0 = math.sqrt(V) * ((1 - g) * norm.ppf(1 - 1 / N) + g * norm.ppf(1 - 1 / (N * math.e)))
    den = math.sqrt(max(1e-12, 1 - skw * sr_d + (kur - 1) / 4 * sr_d ** 2))
    return float(norm.cdf((sr_d - sr0) * math.sqrt(T_ - 1) / den)), sr0 * math.sqrt(252)

# ---------------------------------------------------------------- run
ALL = list(range(NR))
ser, W, diag, scales, first_eval, g5 = walk(ALL, keep=True)
ev0 = dates[first_eval]
print("evaluation starts", ev0.date(), "T", T)
METH = ["P0", "P1", "P2", "P3", "P4", "P5"]
win = lambda s: s.loc[ev0:]
P = {m: win(ser[m]) for m in METH + ["P5x"]}
SPYw = win(spy); B6040 = win(r6040)
singles = {}
for k, c in enumerate(RULES):
    st = max(first_eval, inc[k]); singles[c] = pd.Series(X[:, k], index=dates).iloc[st:]
mid = P["P0"].index[len(P["P0"]) // 2]
last2 = P["P0"].index[-504]
print("half split", mid.date(), "last2y from", last2.date())

series_all = {**{m: P[m] for m in METH + ["P5x"]}, "SPY": SPYw, "60/40": B6040, **{"rule:" + c: v for c, v in singles.items()}}
M = {}
for name, r in series_all.items():
    r = r.dropna()
    d = metrics(r)
    d["h1"] = metrics(r.loc[:mid - pd.Timedelta(days=1)]) if r.index[0] < mid else None
    d["h2"] = metrics(r.loc[mid:])
    d["l2"] = metrics(r.loc[last2:])
    M[name] = d

# turnover (annual one way) from monthly target weights
def turnover(Wl):
    if len(Wl) < 2: return float("nan")
    tot = 0.0
    for (d0, w0), (d1, w1) in zip(Wl[:-1], Wl[1:]): tot += np.abs(w1 - w0).sum() / 2
    return tot / (len(Wl) - 1) * 12
TO = {m: turnover(W[m]) for m in METH}
dg = pd.DataFrame(diag).set_index("date")
EFFN = {m: float(dg["effN_" + m].mean()) for m in ["P0", "P1", "P2", "P3", "P4"]}; EFFN["P5"] = EFFN["P2"]
AVGC = {m: float(dg["avgcorr_" + m].mean()) for m in ["P0", "P1", "P2", "P3", "P4"]}; AVGC["P5"] = AVGC["P2"]
# deflated Sharpe
sr_d = {m: P[m].mean() / P[m].std(ddof=1) for m in METH}
V6 = float(np.var(list(sr_d.values()), ddof=1))
DSR = {}
for m in METH:
    r = P[m]; skw = float(r.skew()); kur = float(r.kurt() + 3)
    DSR[m] = dsr(sr_d[m], len(r), skw, kur, V6, 6)
sr_rules = [singles[c].mean() / singles[c].std(ddof=1) for c in RULES]
V50 = float(np.var(sr_rules, ddof=1))
DSR50 = {m: dsr(sr_d[m], len(P[m]), float(P[m].skew()), float(P[m].kurt() + 3), V50, 50) for m in METH}
# scale facts
sc = pd.DataFrame(scales, columns=["date", "pvol", "scale"]).set_index("date")
cap_share = float((sc["scale"] > 2).mean())
gov_share = float((pd.Series(g5, index=dates).loc[ev0:] < 1).mean())

# rolling 1y correlation with SPY
roll = pd.DataFrame({m: P[m].rolling(252).corr(SPYw) for m in METH})
roll["60/40"] = B6040.rolling(252).corr(SPYw)
roll.iloc[::5].round(3).to_csv(OUT + "/rolling_corr_spy_1y_every5d.csv")
RC = {c: dict(latest=float(roll[c].dropna().iloc[-1]), mean=float(roll[c].mean()), mn=float(roll[c].min()), mx=float(roll[c].max()),
              full=float(P[c].corr(SPYw)) if c in P else float(B6040.corr(SPYw))) for c in roll.columns}

# rule correlation matrix (pairwise, each pair over days after both have started) and diversification
Cfull = np.eye(NR)
for a in range(NR):
    for b in range(a + 1, NR):
        st = max(inc[a], inc[b], first_eval - 252 if False else 0)
        c = np.corrcoef(X[st:, a], X[st:, b])[0, 1]; Cfull[a, b] = Cfull[b, a] = c
avg_c_full = float((Cfull.sum() - NR) / (NR * (NR - 1)))
avg_other = {RULES[a]: float((Cfull[a].sum() - 1) / (NR - 1)) for a in range(NR)}
corr_spy = {RULES[a]: float(np.corrcoef(X[inc[a]:, a], spy.values[inc[a]:])[0, 1]) for a in range(NR)}
loo = {}
LW0 = pd.Timestamp("2003-01-02")   # window where every leave one out portfolio has at least 3 rules, so no gap pollutes the comparison
base = metrics(P["P2"].loc[LW0:])
for k, c in enumerate(RULES):
    use = [j for j in ALL if j != k]
    s2, W2, d2, _, fe2, _ = walk(use, methods=("P2",), keep=True)
    r = s2["P2"].loc[LW0:]; m_ = metrics(r)
    ef = float(pd.DataFrame(d2).set_index("date")["effN_P2"].loc[LW0:].mean()) if len(d2) else float("nan")
    loo[c] = dict(sharpe=m_["sharpe"], d_sharpe=m_["sharpe"] - base["sharpe"], maxdd=m_["maxdd"], d_maxdd=m_["maxdd"] - base["maxdd"], effN=ef)
effN_base = float(dg["effN_P2"].loc[LW0:].mean())
loo_base = base
print("done core; writing outputs")

# ---------------------------------------------------------------- vol matched table (ex post constant scale to 10% vol, comparison only)
VM = {}
for name, r in series_all.items():
    r = r.dropna(); sd = r.std(ddof=1) * math.sqrt(252)
    if sd <= 0: continue
    m_ = metrics(r * (0.10 / sd)); VM[name] = m_
# common window since TLT exists
cw0 = B6040.dropna().index[0]
CW = {n: metrics(series_all[n].loc[cw0:]) for n in METH + ["SPY", "60/40"]}

json.dump(dict(M=M, TO=TO, EFFN=EFFN, AVGC=AVGC, DSR=DSR, DSR50=DSR50, V6=V6, V50=V50, RC=RC, avg_c_full=avg_c_full, avg_other=avg_other, corr_spy=corr_spy,
               loo=loo, effN_base=effN_base, cap_share=cap_share, gov_share=gov_share, ev0=str(ev0.date()), mid=str(mid.date()), last2=str(last2.date()),
               VM=VM, CW=CW, cw0=str(cw0.date()), spec_sha=hashlib.sha256(raw).hexdigest(),
               mean_delta=float(dg["delta"].mean()), n_rules_end=int(dg["N"].iloc[-1]), p5_pvol_mean=float(sc["pvol"].mean())), open(OUT + "/results.json", "w"), indent=1, default=str)
daily = pd.DataFrame({**{m: P[m] for m in METH + ["P5x"]}, "SPY": SPYw, "60_40": B6040}).round(6)
daily.to_csv(OUT + "/daily_returns.csv")
for m in ["P2", "P3", "P5"]:
    pd.DataFrame([w for d, w in W[m]], index=[d for d, w in W[m]], columns=RULES).round(4).to_csv(OUT + f"/weights_{m}.csv")
pd.DataFrame(Cfull, index=RULES, columns=RULES).round(3).to_csv(OUT + "/rule_corr.csv")
dg.round(4).to_csv(OUT + "/monthly_diagnostics.csv")

# ---------------------------------------------------------------- charts
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), dpi=100)
cols = {"P0": "#8c8c8c", "P1": "#c49a00", "P2": "#1f77b4", "P3": "#2ca02c", "P4": "#9467bd", "P5": "#d62728", "SPY": "#000000", "60/40": "#ff7f0e"}
for n in METH + ["SPY", "60/40"]:
    r = series_all[n].dropna()
    ax[0].plot(((1 + r).cumprod()).index, (1 + r).cumprod(), color=cols[n], lw=1.6 if n in ("P5", "SPY") else 1.0, label=n, ls="--" if n == "60/40" else "-")
    sd = r.std(ddof=1) * math.sqrt(252); r2 = r * 0.10 / sd
    ax[1].plot(r2.index, (1 + r2).cumprod(), color=cols[n], lw=1.6 if n in ("P5", "SPY") else 1.0, label=n, ls="--" if n == "60/40" else "-")
ax[0].set_title("As specified (weights sum to 1)", fontsize=10); ax[1].set_title("Each scaled to 10% vol (ex post, for comparison)", fontsize=10)
for a_ in ax: a_.set_yscale("log"); a_.grid(alpha=.3); a_.set_ylabel("growth of 1 (log)")
ax[1].legend(ncol=2, fontsize=8); fig.suptitle("Walk forward cumulative return, P0 to P5 vs SPY and 60/40 (backtest marks, net of desk costs)", fontsize=10)
fig.tight_layout(); fig.savefig(OUT + "/cum_return_P0_P5.png"); plt.close(fig)
fig, a_ = plt.subplots(figsize=(7.2, 6), dpi=100)
im = a_.imshow(Cfull, cmap="RdBu_r", vmin=-1, vmax=1)
a_.set_xticks(range(NR)); a_.set_yticks(range(NR)); a_.set_xticklabels(RULES, rotation=60, ha="right", fontsize=7); a_.set_yticklabels(RULES, fontsize=7)
for i in range(NR):
    for j in range(NR): a_.text(j, i, f"{Cfull[i, j]:.2f}", ha="center", va="center", fontsize=6)
a_.set_title("Daily return correlation between rules (full history)", fontsize=10); fig.colorbar(im, shrink=.8)
fig.tight_layout(); fig.savefig(OUT + "/rule_corr_heatmap.png"); plt.close(fig)
print("all written")

# ---------------------------------------------------------------- extras
EX = {}
yr = {n: ((1 + series_all[n].dropna()).groupby(series_all[n].dropna().index.year).prod() - 1) for n in ["P0", "P2", "P5", "P5x", "SPY", "60/40"]}
EX["yearly"] = pd.DataFrame(yr).round(4).to_dict()
EX["loo_base"] = dict(sharpe=base["sharpe"], maxdd=base["maxdd"], effN=effN_base)
import numpy.linalg as la
def capm(r, b):
    d = pd.concat([r, b], axis=1).dropna(); y = d.iloc[:, 0].values; x = d.iloc[:, 1].values
    A = np.c_[np.ones(len(x)), x]; coef, *_ = la.lstsq(A, y, rcond=None); res = y - A @ coef
    s2 = res @ res / (len(y) - 2); cov = s2 * la.inv(A.T @ A)
    return dict(beta=float(coef[1]), alpha_ann=float(coef[0] * 252), alpha_t=float(coef[0] / math.sqrt(cov[0, 0])),
                resid_sharpe=float(res.mean() / res.std(ddof=1) * math.sqrt(252) + coef[0] / res.std(ddof=1) * math.sqrt(252) * 0))
EX["capm"] = {m: capm(P[m], SPYw) for m in ["P0", "P2", "P5", "P5x"]}
# both active correlation
act = X != 0; vals = []
for a in range(NR):
    for b in range(a + 1, NR):
        m_ = act[:, a] & act[:, b]
        if m_.sum() > 100: vals.append(np.corrcoef(X[m_, a], X[m_, b])[0, 1])
EX["both_active_corr_mean"] = float(np.mean(vals)); EX["n_pairs_both_active"] = len(vals)
EX["active_share"] = {RULES[k]: float(act[inc[k]:, k].mean()) for k in range(NR)}
wp2 = pd.DataFrame([w for d, w in W["P2"]], index=[d for d, w in W["P2"]], columns=RULES)
EX["p2_weight_last"] = wp2.iloc[-1].round(4).to_dict(); EX["p2_weight_mean_since_2017"] = wp2.loc["2017-09":].mean().round(4).to_dict()
wp5 = pd.DataFrame([w for d, w in W["P5"]], index=[d for d, w in W["P5"]], columns=RULES)
EX["p5_weight_sum"] = float(wp5.sum(axis=1).mean()); EX["p2_vol_forecast_mean"] = float(sc["pvol"].mean())
EX["p5x_scale_mean"] = float(sc["scale"].clip(upper=10).mean()); EX["p5x_scale_max"] = float(sc["scale"].clip(upper=10).max())
stress = {"dotcom 2000-03 to 2002-10": ("2000-03-01", "2002-10-31"), "2008": ("2008-01-01", "2008-12-31"), "2020 Feb-Mar": ("2020-02-15", "2020-03-31"), "2022": ("2022-01-01", "2022-12-31")}
EX["stress"] = {k: {n: float((1 + series_all[n].loc[a:b].dropna()).prod() - 1) for n in ["P0", "P2", "P5", "P5x", "SPY", "60/40"] if len(series_all[n].loc[a:b].dropna())} for k, (a, b) in stress.items()}
EX["dsr500"] = {m: dsr(sr_d[m], len(P[m]), float(P[m].skew()), float(P[m].kurt() + 3), V50, 500) for m in METH}
EX["skew_kurt"] = {m: [float(P[m].skew()), float(P[m].kurt())] for m in METH}
EX["lag1_autocorr"] = {m: float(P[m].autocorr(1)) for m in METH}
# block bootstrap of Sharpe (monthly blocks of 21 days) for P2 and P5x, 1000 draws
rng = np.random.default_rng(27)
def boot(r, n=1000, B=21):
    v = r.values; L = len(v); nb = L // B; out = []
    for _ in range(n):
        st = rng.integers(0, L - B, nb); x = np.concatenate([v[s:s + B] for s in st]); out.append(x.mean() / x.std(ddof=1) * math.sqrt(252))
    return [float(np.percentile(out, q)) for q in (5, 50, 95)]
EX["boot_sharpe_5_50_95"] = {m: boot(P[m]) for m in ["P0", "P2", "P5x"]}
json.dump(EX, open(OUT + "/extras.json", "w"), indent=1, default=str)
# refresh results with the fixed leave one out numbers
R_ = json.load(open(OUT + "/results.json")); R_["loo"] = loo; R_["effN_base"] = effN_base; R_["loo_base"] = base
json.dump(R_, open(OUT + "/results.json", "w"), indent=1, default=str)
print("extras written")
