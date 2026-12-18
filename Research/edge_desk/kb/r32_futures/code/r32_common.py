"""Shared statistics for the r32 futures study. Research only."""
import math, itertools
import numpy as np, pandas as pd
from math import erf, sqrt

def ncdf(x): return 0.5 * (1 + erf(x / sqrt(2)))
def nppf(p):
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if ncdf(mid) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def cluster_t(x, keys):
    x = np.asarray(x, float); n = len(x)
    if n < 5: return dict(mean=float('nan'), se=float('nan'), t=float('nan'), p1=float('nan'))
    m = x.mean(); d = x - m
    s = pd.Series(d).groupby(np.asarray(keys)).sum().to_numpy()
    se = math.sqrt((s ** 2).sum()) / n
    t = m / se if se > 0 else float('nan')
    return dict(mean=float(m), se=float(se), t=float(t), p1=float(1 - ncdf(t)) if t == t else float('nan'))

def block_boot_ci(x, block=5, n=2000, seed=7):
    x = np.asarray(x, float); T = len(x); rng = np.random.default_rng(seed)
    nb = int(math.ceil(T / block))
    starts = rng.integers(0, T, size=(n, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n, -1)[:, :T] % T
    means = x[idx].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]

def sharpe_daily(x):
    x = np.asarray(x, float); s = x.std(ddof=1)
    return float(x.mean() / s) if s > 0 else float('nan')

def skew_kurt(x):
    x = np.asarray(x, float); m = x.mean(); s = x.std()
    if s == 0: return 0.0, 3.0
    z = (x - m) / s
    return float((z ** 3).mean()), float((z ** 4).mean())

def top5_share(x):
    x = np.sort(np.asarray(x, float))[::-1]; k = max(1, int(round(len(x) * 0.05))); tot = x.sum()
    return float(x[:k].sum() / tot) if tot > 0 else float('nan')

def max_dd(equity):
    eq = np.asarray(equity, float); peak = np.maximum.accumulate(eq)
    return float(((eq - peak) / peak).min()), float((eq - peak).min())

def deflated_sharpe(sr_hat, T, skew, kurt, sr_all):
    N = len(sr_all)
    if N < 2: return float('nan'), 0.0
    V = float(np.var(sr_all, ddof=1)); g = 0.5772156649
    sr0 = math.sqrt(V) * ((1 - g) * nppf(1 - 1.0 / N) + g * nppf(1 - 1.0 / (N * math.e)))
    den = math.sqrt(max(1e-12, 1 - skew * sr_hat + (kurt - 1) / 4 * sr_hat ** 2))
    z = (sr_hat - sr0) * math.sqrt(T - 1) / den
    return float(ncdf(z)), float(sr0)

def pbo_cscv(M, blocks=10):
    T, S = M.shape; L = T // blocks; M = M[:L * blocks]
    parts = [M[i * L:(i + 1) * L] for i in range(blocks)]
    logits = []
    def sr(A):
        s = A.std(axis=0, ddof=1); return np.where(s > 0, A.mean(axis=0) / np.where(s > 0, s, 1), -9)
    for comb in itertools.combinations(range(blocks), blocks // 2):
        rest = [i for i in range(blocks) if i not in comb]
        IS = np.vstack([parts[i] for i in comb]); OOS = np.vstack([parts[i] for i in rest])
        best = int(np.argmax(sr(IS))); o = sr(OOS)
        rank = (o <= o[best]).sum(); w = rank / (S + 1.0)
        logits.append(math.log(w / (1 - w)))
    logits = np.array(logits)
    return float((logits <= 0).mean()), len(logits)

def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1]); m = len(items); out = {}; run = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, (m - i) * p); run = max(run, adj); out[k] = run
    return out

def summarize_series(s, keyfun, split_dates, notional_fn=None, ann=252):
    """s: pd.Series of daily pnl indexed by date. split_dates: dict label->(start,end). Returns dict."""
    x = s.to_numpy(float); idx = s.index
    out = {}
    out['days'] = len(x); out['mean_day'] = float(x.mean())
    out['sharpe_ann'] = sharpe_daily(x) * math.sqrt(ann)
    ct = cluster_t(x, keyfun(idx)); out.update({'t': ct['t'], 'p1': ct['p1'], 'se': ct['se']})
    out['skew'], out['kurt'] = skew_kurt(x)
    out['top5_share'] = top5_share(x); out['worst_day'] = float(x.min()); out['best_day'] = float(x.max())
    out['boot_ci'] = block_boot_ci(x)
    for lab, (a, b) in split_dates.items():
        m = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b))
        if m.sum() > 20:
            c = cluster_t(x[m], keyfun(idx[m])); out[f'mean_{lab}'] = c['mean']; out[f't_{lab}'] = c['t']; out[f'days_{lab}'] = int(m.sum())
    return out
