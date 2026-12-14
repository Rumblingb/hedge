import json, os, glob
import numpy as np, pandas as pd
from common import *
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

G = build()
ev = quick_events(G)
HS = [1, 5, 15, 60]
for h in HS:
    ok = ev.m + h <= 389
    c0 = ev.close.values
    c1 = np.full(len(ev), np.nan)
    c1[ok.values] = G.Cf[ev.d.values[ok.values], ev.m.values[ok.values] + h]
    ev['f%d' % h] = ev.dir.values * (c1 / c0 - 1) * 1e4          # signed, bp, positive = continuation
    ev['p%d' % h] = ev.dir.values * (c1 - c0)                      # signed, index points
    ev['raw%d' % h] = (c1 / c0 - 1) * 1e4                          # unsigned up = positive
ev['vg'] = np.where(ev.vr > 3, 'high(>3x)', np.where(ev.vr < 1.5, 'low(<1.5x)', 'mid'))
ev['tb'] = pd.cut(ev.m, [-1, 29, 119, 269, 359, 389], labels=['09:30-10:00', '10:00-11:30', '11:30-14:00', '14:00-15:30', '15:30-16:00']).astype(str)
tol = 2e-4 * ev.close.values
lo, hi = ev.low.values - tol, ev.high.values + tol
d = ev.d.values
def inside(L): return (lo <= L) & (L <= hi)
ev['at_pd'] = inside(G.ph[d]) | inside(G.pl[d])
ev['at_on'] = inside(G.oh[d]) | inside(G.ol[d])
ev['at_round'] = np.floor(hi / 100) >= np.ceil(lo / 100)
ev['at_any'] = ev.at_pd | ev.at_on | ev.at_round
ev['at_pdon'] = ev.at_pd | ev.at_on
# POST HOC: move starts at a level (open within 3bp of prior day / overnight high or low)
t3 = 3e-4 * ev.close.values
def near(L): return np.abs(ev.open.values - L) <= t3
ev['start_at_pdon_POSTHOC'] = near(G.ph[d]) | near(G.pl[d]) | near(G.oh[d]) | near(G.ol[d])
# isolated: no event earlier the same day in the previous 30 minutes
ev = ev.sort_values(['d', 'm']).reset_index(drop=True)
gap = ev.groupby('d').m.diff()
ev['isolated'] = gap.isna() | (gap > 30)
ev['dirname'] = np.where(ev.dir > 0, 'up', 'down')

def cell(sub, h, raw=False):
    r = cluster_t(sub[('raw%d' if raw else 'f%d') % h].values, sub.week.values)
    return r
lines = []
res = {}
def P(s=''):
    print(s); lines.append(s)
def fmt(sub, label):
    row = [label, str(len(sub))]
    rr = {}
    for h in HS:
        r = cell(sub, h)
        rr[h] = r
        row.append('%+.2f (t %+.1f)' % (r['mean'], r['t']) if r['n'] > 2 else 'na')
    hit = (sub['f5'] > 0).sum() / max(sub['f5'].notna().sum(), 1)
    row.append('%.0f%%' % (100 * hit))
    return '| ' + ' | '.join(row) + ' |', rr
HDR = '| split | n | +1m bp | +5m bp | +15m bp | +60m bp | share continuing at +5m |\n|---|---|---|---|---|---|---|'

P('events %d  (full)  %d (last2y)' % (len(ev), ev.last2y.sum()))
P('events per year: ' + str(ev.groupby(ev.date.dt.year).size().to_dict()))
P('vol group counts: ' + str(ev.vg.value_counts().to_dict()))
P('median volume ratio %.2f' % ev.vr.median())
P('events by time bucket: ' + str(ev.tb.value_counts().to_dict()))
P('news known events %d, news events %d' % (ev.newsknown.sum(), (ev.news & ev.newsknown).sum()))
# base rates for key level on all RTH bars (sampled every 7th bar)
Cb, Hb, Lb = G.C[:, ::7], G.H[:, ::7], G.L[:, ::7]
tb_ = 2e-4 * Cb; lob, hib = Lb - tb_, Hb + tb_
dd = np.repeat(np.arange(len(G.days))[:, None], Cb.shape[1], 1)
ins = lambda L: (lob <= L[dd]) & (L[dd] <= hib)
b_pd = ins(G.ph) | ins(G.pl); b_on = ins(G.oh) | ins(G.ol); b_rd = np.floor(hib / 100) >= np.ceil(lob / 100)
okb = ~np.isnan(Cb)
P('key level hit rate, all bars vs quick moves: prior day %.3f vs %.3f ; overnight %.3f vs %.3f ; round100 %.3f vs %.3f' % (
    b_pd[okb].mean(), ev.at_pd.mean(), b_on[okb].mean(), ev.at_on.mean(), b_rd[okb].mean(), ev.at_round.mean()))
P()
P('## Main table: all quick moves, by volume group')
P(HDR)
main = {}
for pn, mask in (('full', np.ones(len(ev), bool)), ('last2y', ev.last2y.values)):
    for g in ['high(>3x)', 'mid', 'low(<1.5x)', 'all']:
        sub = ev[mask & ((ev.vg == g) | (g == 'all'))]
        s, rr = fmt(sub, '%s | %s' % (pn, g)); P(s)
        main['%s|%s' % (pn, g)] = {str(h): rr[h] for h in HS}
P()
P('## Isolated events only (no event in prior 30 minutes)')
P(HDR)
for pn, mask in (('full', np.ones(len(ev), bool)), ('last2y', ev.last2y.values)):
    for g in ['high(>3x)', 'low(<1.5x)']:
        s, _ = fmt(ev[mask & (ev.vg == g) & ev.isolated], '%s | %s | isolated' % (pn, g)); P(s)
P()
P('## Splits within high volume and low volume groups (full period)')
splits = []
for g in ['high(>3x)', 'low(<1.5x)']:
    sg = ev[ev.vg == g]
    for tb in ['09:30-10:00', '10:00-11:30', '11:30-14:00', '14:00-15:30', '15:30-16:00']:
        splits.append((g, 'time ' + tb, sg[sg.tb == tb]))
    splits += [(g, 'at any key level', sg[sg.at_any]), (g, 'not at any key level', sg[~sg.at_any]),
               (g, 'at prior day or overnight level', sg[sg.at_pdon]), (g, 'not at prior day or overnight level', sg[~sg.at_pdon]),
               (g, 'at round 100', sg[sg.at_round]), (g, 'not at round 100', sg[~sg.at_round]),
               (g, 'POST HOC move starts at prior day/overnight level', sg[sg.start_at_pdon_POSTHOC]),
               (g, 'POST HOC move does not start at level', sg[~sg.start_at_pdon_POSTHOC]),
               (g, 'news day', sg[sg.news & sg.newsknown]), (g, 'not news day', sg[~sg.news & sg.newsknown]),
               (g, 'up move', sg[sg.dir > 0]), (g, 'down move', sg[sg.dir < 0])]
P(HDR)
split_res = {}
for g, lab, sub in splits:
    s, rr = fmt(sub, '%s | %s' % (g, lab)); P(s)
    split_res['%s|%s' % (g, lab)] = {str(h): rr[h] for h in HS}
P()
P('## Direction, raw (not signed) forward return, high volume group full period: up vs down moves')
for g in ['high(>3x)', 'low(<1.5x)']:
    for dn in ['up', 'down']:
        sub = ev[(ev.vg == g) & (ev.dirname == dn)]
        P('%s %s n=%d ' % (g, dn, len(sub)) + ' '.join('h%d %+.2f(t %+.1f)' % (h, cell(sub, h, True)['mean'], cell(sub, h, True)['t']) for h in HS))
P()
P('## Time of day for all quick moves (all volume), full period')
P(HDR)
for tb in ['09:30-10:00', '10:00-11:30', '11:30-14:00', '14:00-15:30', '15:30-16:00']:
    s, _ = fmt(ev[ev.tb == tb], 'all | time ' + tb); P(s)

# ---------- chart
fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
cols = {'high(>3x)': '#1f77b4', 'mid': '#999999', 'low(<1.5x)': '#d55e00'}
for ax, (pn, mask) in zip(axs, (('Full period 2016 to 2026', np.ones(len(ev), bool)), ('Last 2 years', ev.last2y.values))):
    w = 0.26
    for i, g in enumerate(['high(>3x)', 'mid', 'low(<1.5x)']):
        sub = ev[mask & (ev.vg == g)]
        mu = []; ci = []
        for h in HS:
            r = cell(sub, h)
            mu.append(r['mean']); ci.append(1.96 * abs(r['mean'] / r['t']) if r['t'] == r['t'] and r['t'] != 0 else 0)
        ax.bar(np.arange(4) + (i - 1) * w, mu, w, yerr=ci, color=cols[g], label='%s volume, n=%d' % (g.split('(')[0], len(sub)), capsize=2, error_kw=dict(lw=0.8))
    ax.axhline(0, color='k', lw=0.6); ax.set_xticks(range(4)); ax.set_xticklabels(['+1 min', '+5 min', '+15 min', '+60 min'])
    ax.set_title(pn); ax.grid(axis='y', alpha=0.25); ax.legend(frameon=False, fontsize=8, loc='upper left')
axs[0].set_ylabel('continuation after a 4 sigma 1 minute move (basis points)\npositive = move kept going, bars show 95% interval clustered by week')
fig.suptitle('NQ futures quick moves (RTH): forward return in the direction of the move, by volume on the move', fontsize=10)
plt.tight_layout(); plt.savefig('/Users/brain/data/research/edge_desk_kb/r24_flow/chart_quick_move_by_volume.png', dpi=90); plt.close()

# ---------- one second
files = sorted(glob.glob('/Volumes/Seagate Expansion Drive/lse-options/candles1s/NQ.F_1s_*.parquet'))
fdates = {os.path.basename(f)[8:18]: f for f in files}
evs = ev[ev.date.dt.strftime('%Y-%m-%d').isin(fdates.keys())].copy()
P(); P('## One second bars: events on days with 1s data: %d of %d events, %d days' % (len(evs), len(ev), evs.date.nunique()))
recs = []
for ds, grp in evs.groupby(evs.date.dt.strftime('%Y-%m-%d')):
    s = pd.read_parquet(fdates[ds], columns=['ts', 'close']).set_index('ts').close
    for _, e in grp.iterrows():
        t0 = (pd.Timestamp(ds + ' 09:30', tz=NY) + pd.Timedelta(minutes=int(e.m))).tz_convert('UTC')
        idx = pd.date_range(t0, periods=130, freq='1s')
        seg = s.reindex(idx)
        if np.isnan(seg.values[:60]).all(): continue
        ref = G.C[int(e.d), int(e.m) - 1] if e.m > 0 else G.prevC[int(e.d)]
        if np.isnan(ref): continue
        pre = s[:t0 - pd.Timedelta(seconds=1)]
        seg = seg.copy()
        if np.isnan(seg.values[0]) and len(pre): seg.iloc[0] = pre.iloc[-1]
        seg = seg.ffill().values
        if np.isnan(seg).any(): continue
        rmin = np.log(seg[59] / ref); r10 = np.log(seg[9] / ref)
        recs.append(dict(date=ds, week=e.week, vg=e.vg, dir=e.dir, z=e.z, sig=e.sig, rmin=rmin, share=(r10 / rmin) if rmin != 0 else np.nan,
                         x10=e.dir * r10 / e.sig, fwdA=e.dir * (seg[69] / seg[9] - 1) * 1e4, fwdB=e.f1 if False else np.nan,
                         fwdC=e.dir * (seg[129] / seg[59] - 1) * 1e4, fwdD=e.dir * (seg[129] / seg[9] - 1) * 1e4))
        recs[-1]['fwdB'] = e.f1
S = pd.DataFrame(recs)
S['share_c'] = S.share.clip(-1, 2)
S['front'] = np.where(S.share >= 0.5, 'front loaded (first 10s >= 50% of move)', np.where(S.share >= 0.2, 'middle (20% to 50%)', 'back loaded (<20%)'))
P('usable events %d ; mean share of the move in the first 10s %.2f (uniform would be 0.17); median %.2f' % (len(S), S.share_c.mean(), S.share_c.median()))
P('| group | n | next 60s after second 10, bp | next minute (m+1), bp | following minute after event minute, 60s, bp |\n|---|---|---|---|---|')
oneres = {}
def row(sub, lab):
    a, b, c = cluster_t(sub.fwdA.values, sub.week.values), cluster_t(sub.fwdB.values, sub.week.values), cluster_t(sub.fwdC.values, sub.week.values)
    P('| %s | %d | %+.2f (t %+.1f) | %+.2f (t %+.1f) | %+.2f (t %+.1f) |' % (lab, len(sub), a['mean'], a['t'], b['mean'], b['t'], c['mean'], c['t']))
    oneres[lab] = dict(n=len(sub), A=a, B=b, C=c)
row(S, 'all events')
for g in ['front loaded (first 10s >= 50% of move)', 'middle (20% to 50%)', 'back loaded (<20%)']:
    row(S[S.front == g], g)
for g in ['high(>3x)', 'mid', 'low(<1.5x)']:
    row(S[S.vg == g], 'volume ' + g)
for g in ['high(>3x)', 'low(<1.5x)']:
    for fr in ['front loaded (first 10s >= 50% of move)', 'back loaded (<20%)']:
        row(S[(S.vg == g) & (S.front == fr)], g + ' & ' + fr.split(' (')[0])
for c in ['fwdA', 'fwdB', 'fwdC']:
    ok = S[['share_c', c]].dropna()
    sr = stats.spearmanr(ok.share_c, ok[c]); ok2 = S[['x10', c]].dropna(); sr2 = stats.spearmanr(ok2.x10, ok2[c])
    P('Spearman of first-10s share vs %s: rho %+.3f p %.3f ; first-10s move in sigma units vs %s: rho %+.3f p %.3f ; n %d' % (c, sr[0], sr[1], c, sr2[0], sr2[1], len(ok)))
    oneres['spearman_' + c] = dict(share_rho=float(sr[0]), share_p=float(sr[1]), x10_rho=float(sr2[0]), x10_p=float(sr2[1]))
P('(A = next 60 seconds after second 10 of the event minute, B = return of the next minute bar, C = 60 seconds after the event minute closes; all signed so positive means the move kept going)')
json.dump(dict(main=main, splits=split_res, one_second=oneres), open('/Users/brain/data/research/edge_desk_kb/r24_flow/results_part2.json', 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o), indent=1)
open('/Users/brain/data/research/edge_desk_kb/r24_flow/part2_tables.md', 'w').write('\n'.join(lines))
print('done')
