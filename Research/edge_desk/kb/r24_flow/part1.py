import json, math, sys
import numpy as np, pandas as pd
from common import *
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

G = build()
D = len(G.days)
out = {}
rng = np.random.default_rng(24)
periods = {'full': np.ones(D, bool), 'last2y': G.last2y}
print('days', D, G.days[0], G.days[-1], 'last2y days', G.last2y.sum())
nrm = {k: 2 * (1 - stats.norm.cdf(k)) for k in (3, 4, 6)}

# ---------- A. distribution
def dist(x):
    x = x[~np.isnan(x)]
    mu, sd = x.mean(), x.std()
    r = dict(n=int(len(x)), mean_bp=mu * 1e4, sd_bp=sd * 1e4, skew=float(stats.skew(x)), ex_kurt=float(stats.kurtosis(x)), zero_share=float((x == 0).mean()))
    for k in (3, 4, 6):
        f = float((np.abs(x - mu) > k * sd).mean())
        r['beyond%d' % k] = f; r['beyond%d_vs_normal_x' % k] = f / nrm[k]; r['beyond%d_normal' % k] = nrm[k]
    return r
A = {}
for pn, pm in periods.items():
    A['RTH_' + pn] = dist(G.R[pm].ravel())
    A['overnight_' + pn] = dist(G.RO[pm].ravel())
    z = (G.R / G.sig)[pm].ravel(); z = z[~np.isnan(z)]
    zr = dict(n=int(len(z)), sd=float(z.std()), skew=float(stats.skew(z)), ex_kurt=float(stats.kurtosis(z)))
    for k in (3, 4, 6):
        f = float((np.abs(z) > k).mean()); zr['beyond%d' % k] = f; zr['beyond%d_vs_normal_x' % k] = f / nrm[k]
    A['RTH_trailing_sigma_z_' + pn] = zr
out['A_distribution'] = A
for k, v in A.items():
    print(k, {a: (round(b, 5) if isinstance(b, float) else b) for a, b in v.items()})

# extremes check (roll artefacts)
flat = np.abs(G.R).ravel(); top = np.argsort(np.nan_to_num(flat))[-8:][::-1]
print('top abs RTH 1m returns:')
for t in top:
    d, m = divmod(t, 390); print(str(G.days[d])[:10], '%02d:%02d' % divmod(570 + m, 60), round(G.R[d, m] * 100, 2), '%')

# ---------- B. ACF
def acf_flat(X, lags, deseas):
    X = np.abs(X) if deseas is not None else X
    if deseas:
        X = X / np.nanmean(X, axis=0, keepdims=True)
    x = X.ravel(); res = {}
    for L in lags:
        a, b = x[:-L], x[L:]; m = ~np.isnan(a) & ~np.isnan(b)
        res[L] = float(np.corrcoef(a[m], b[m])[0, 1])
    return res
B = {}
for pn, pm in periods.items():
    for sn, X in (('RTH', G.R), ('overnight', G.RO)):
        Xp = X[pm]
        B['abs_raw_%s_%s' % (sn, pn)] = acf_flat(Xp, [1, 5, 30, 390], False if False else False) if False else None
        # raw |r|
        x = np.abs(Xp).ravel(); res = {}
        for L in (1, 5, 30, 390):
            a, b = x[:-L], x[L:]; m = ~np.isnan(a) & ~np.isnan(b); res[L] = float(np.corrcoef(a[m], b[m])[0, 1])
        B['abs_raw_%s_%s' % (sn, pn)] = res
        B['abs_deseasonalised_%s_%s' % (sn, pn)] = acf_flat(Xp, [1, 5, 30, 390], True)
        x = Xp.ravel(); res = {}
        for L in (1, 2, 3, 5):
            a, b = x[:-L], x[L:]; m = ~np.isnan(a) & ~np.isnan(b); res[L] = float(np.corrcoef(a[m], b[m])[0, 1]); res['n'] = int(m.sum())
        B['signed_%s_%s' % (sn, pn)] = res
out['B_acf'] = B
for k, v in B.items(): print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})
# signed lag1 by year RTH
yrs = pd.DatetimeIndex(G.days).year.values; by = {}
for y in np.unique(yrs):
    x = G.R[yrs == y]; a, b = x[:, :-1].ravel(), x[:, 1:].ravel(); m = ~np.isnan(a) & ~np.isnan(b)
    by[int(y)] = round(float(np.corrcoef(a[m], b[m])[0, 1]), 4)
out['B_lag1_RTH_by_year'] = by; print('lag1 by year', by)

# ---------- C. profile by minute of day (ET)
prof = {}
for pn, pm in periods.items():
    vol = np.full(1440, np.nan); sd = np.full(1440, np.nan); cov = np.full(1440, np.nan)
    for i in range(390):
        mm = 570 + i
        vol[mm] = np.nanmean(G.V[pm][:, i]); sd[mm] = np.sqrt(np.nanmean(G.R[pm][:, i] ** 2)) * 1e4; cov[mm] = (~np.isnan(G.V[pm][:, i])).mean()
    for s in range(1050):
        mm = (s + 960) % 1440
        col = G.OV[pm][:, s]
        if np.isnan(col).all():
            continue
        vol[mm] = np.nanmean(col); sd[mm] = np.sqrt(np.nanmean(G.RO[pm][:, s] ** 2)) * 1e4; cov[mm] = (~np.isnan(col)).mean()
    prof[pn] = dict(vol=vol, sd=sd, cov=cov)
order = list(range(1080, 1440)) + list(range(0, 1020))
def hhmm(m): return '%02d:%02d' % divmod(int(m), 60)
tbl = {}
for pn in periods:
    p = prof[pn]
    t = {}
    for lab, mm in [('18:00', 1080), ('03:00', 180), ('08:30', 510), ('09:30', 570), ('10:00', 600), ('12:00', 720), ('15:59', 959), ('16:00', 960)]:
        t[lab] = dict(vol=None if np.isnan(p['vol'][mm]) else round(float(p['vol'][mm]), 1), sd_bp=None if np.isnan(p['sd'][mm]) else round(float(p['sd'][mm]), 3))
    rth = np.arange(570, 960)
    t['RTH_vol_peak'] = hhmm(rth[np.nanargmax(p['vol'][rth])]); t['RTH_sd_peak'] = hhmm(rth[np.nanargmax(p['sd'][rth])])
    t['RTH_vol_trough'] = hhmm(rth[np.nanargmin(p['vol'][rth])]); t['RTH_sd_trough'] = hhmm(rth[np.nanargmin(p['sd'][rth])])
    mid = np.arange(660, 840)
    t['ratio_open30_vs_midday_vol'] = round(float(np.nanmean(p['vol'][570:600]) / np.nanmean(p['vol'][mid])), 2)
    t['ratio_open30_vs_midday_sd'] = round(float(np.nanmean(p['sd'][570:600]) / np.nanmean(p['sd'][mid])), 2)
    t['ratio_close30_vs_midday_vol'] = round(float(np.nanmean(p['vol'][930:960]) / np.nanmean(p['vol'][mid])), 2)
    t['ratio_close30_vs_midday_sd'] = round(float(np.nanmean(p['sd'][930:960]) / np.nanmean(p['sd'][mid])), 2)
    t['overnight_vol_share_of_RTH_avg_per_min'] = round(float(np.nanmean(p['vol'][list(range(1080, 1440)) + list(range(0, 570))]) / np.nanmean(p['vol'][570:960])), 3)
    t['overnight_sd_vs_RTH_sd'] = round(float(np.nanmean(p['sd'][list(range(1080, 1440)) + list(range(0, 570))]) / np.nanmean(p['sd'][570:960])), 3)
    t['coverage_RTH'] = round(float(np.nanmean(p['cov'][570:960])), 4)
    t['coverage_overnight_18_to_0929'] = round(float(np.nanmean(p['cov'][list(range(1080, 1440)) + list(range(0, 570))])), 4)
    tbl[pn] = t
out['C_profile'] = tbl
for k, v in tbl.items(): print('profile', k, v)

# chart
fig, ax = plt.subplots(2, 1, figsize=(12, 7.5), sharex=True)
xs = np.arange(len(order))
def sm(a, w=5): return pd.Series(a).rolling(w, center=True, min_periods=1).mean().values
p = prof['last2y']; pf = prof['full']
v = sm(p['vol'][order]); s = sm(p['sd'][order]); sf = sm(pf['sd'][order])
ax[0].plot(xs, v, color='#1f77b4', lw=1.4); ax[0].set_ylabel('mean contracts per minute'); ax[0].set_title('NQ futures: volume and volatility by minute of day (ET), last 2 years, 5 minute smoothing')
ax[1].plot(xs, s, color='#d55e00', lw=1.4, label='last 2 years'); ax[1].plot(xs, sf, color='#888888', lw=1.0, ls='--', label='full period (2016 to 2026)')
ax[1].set_ylabel('1 minute return, root mean square (basis points)'); ax[1].legend(loc='upper right', frameon=False)
r0 = order.index(570); r1 = order.index(959)
for a in ax:
    a.axvspan(r0, r1, color='#cccccc', alpha=0.25, lw=0); a.grid(alpha=0.2)
ax[0].text((r0 + r1) / 2, np.nanmax(v) * 0.95, 'RTH 09:30 to 16:00', ha='center', fontsize=9)
ticks = [order.index(m) for m in (1080, 1260, 0, 180, 360, 480, 570, 720, 840, 959) if m in order]
ax[1].set_xticks(ticks); ax[1].set_xticklabels([hhmm(order[t]) for t in ticks]); ax[1].set_xlabel('Eastern time clock, the 17:00 to 18:00 break is removed')
plt.tight_layout(); plt.savefig('/Users/brain/data/research/edge_desk_kb/r24_flow/chart_profile_minute_of_day.png', dpi=90); plt.close()

# ---------- D. variance ratios
logC = np.log(G.Cf)
r1 = np.diff(logC, axis=1)
qs = [5, 15, 60]
def day_sums(r1m):
    cs = np.concatenate([np.zeros((D, 1)), np.cumsum(r1m, axis=1)], axis=1)
    S = {1: (r1m ** 2).sum(1)}
    for q in qs:
        rq = cs[:, q:] - cs[:, :-q]; S[q] = (rq ** 2).sum(1)
    return S
N = {1: 389, 5: 390 - 5, 15: 390 - 15, 60: 390 - 60}
S_obs = day_sums(r1)
dm = G.day_move
groups = {
    'all': np.ones(D, bool),
    'quiet(<0.25 ATR)': dm < 0.25,
    'middle': (dm >= 0.25) & (dm < 0.75),
    'trend(>=0.75 ATR)': dm >= 0.75,
    'news(payroll/CPI/FOMC)': G.news.flag.values & G.news.known.values,
    'non_news': (~G.news.flag.values) & G.news.known.values,
}
def vr(S, mask):
    s1 = S[1][mask].sum() / (N[1] * mask.sum())
    return {q: (S[q][mask].sum() / (N[q] * mask.sum())) / (q * s1) for q in qs}
NP = 200
null = {pn: {g: {q: [] for q in qs} for g in groups} for pn in periods}
for it in range(NP):
    Sp = day_sums(rng.permuted(r1, axis=1))
    for pn, pm in periods.items():
        for g, gm in groups.items():
            m = gm & pm
            if m.sum() < 5: continue
            v_ = vr(Sp, m)
            for q in qs: null[pn][g][q].append(v_[q])
VR = {}
for pn, pm in periods.items():
    for g, gm in groups.items():
        m = gm & pm
        if m.sum() < 5: continue
        o = vr(S_obs, m)
        # week bootstrap
        wk = G.week[m]; dfw = pd.DataFrame({'w': wk, 'n': 1, **{'s%d' % k: S_obs[k][m] for k in [1] + qs}}).groupby('w').sum()
        W = dfw.values; nw = len(W)
        cnt = rng.multinomial(nw, np.ones(nw) / nw, size=1000)
        tot = cnt @ W; nd = tot[:, 0]
        row = dict(days=int(m.sum()), weeks=int(nw))
        for qi, q in enumerate(qs):
            s1 = tot[:, 1] / (N[1] * nd); sq = tot[:, 2 + qi] / (N[q] * nd)
            b = sq / (q * s1)
            nu = float(np.mean(null[pn][g][q]))
            row['VR%d' % q] = round(float(o[q]), 3); row['VR%d_ci' % q] = [round(float(np.percentile(b, 2.5)), 3), round(float(np.percentile(b, 97.5)), 3)]
            row['VR%d_shuffle_null' % q] = round(nu, 3); row['VR%d_over_null' % q] = round(float(o[q]) / nu, 3)
        VR['%s | %s' % (pn, g)] = row
out['D_variance_ratio'] = VR
for k, v in VR.items(): print('VR', k, v)
out['D_day_counts'] = {k: int(v.sum()) for k, v in groups.items()}
out['news_counts'] = G.news.groupby('kind').size().to_dict()
json.dump(out, open('/Users/brain/data/research/edge_desk_kb/r24_flow/results_part1.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('done')
