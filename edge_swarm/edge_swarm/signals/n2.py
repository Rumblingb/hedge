"""N2: NQ noise area breakout (r33 core, r38 n2_trades.py BASE variant).
Band = 14 day average absolute move from the open, by minute, around max/min(open, prior close).
Checks every 30 min 10:00 to 15:30 ET. Stop 0.5 band width on a 1 minute close. Flat 15:55 ET."""
from functools import lru_cache
import numpy as np
import pandas as pd
from .. import data as D
from ..timeutil import et_to_uk

CHK = tuple(range(600, 931, 30))
FLAT = 955
MINS = np.arange(570, 960)


@lru_cache(maxsize=1)
def prep():
    d = D.load_nq()
    bad, roll = D.roll_bad_days(d), D.roll_weeks()
    m = (d.index.hour * 60 + d.index.minute).values
    sel = (m >= 570) & (m < 960)
    ds, mm = d[sel], m[sel]
    out = []
    for day, ix in ds.groupby(ds.index.normalize()).indices.items():
        if day.dayofweek >= 5 or len(ix) < 300 or day in roll or day in bad:
            continue
        g = ds.iloc[ix]
        c = g.close.values
        v = g.volume.values
        v = np.where(np.isfinite(v) & (v > 0), v, 1.0)
        tp = (g.high.values + g.low.values + c) / 3
        mod = mm[ix]
        am = np.abs(pd.Series(c, index=mod).reindex(MINS).ffill().to_numpy() / g.open.values[0] - 1.0)
        out.append(dict(date=day, o=g.open.values, c=c, mod=mod, ix={int(k): i for i, k in enumerate(mod)},
                        vw=np.cumsum(tp * v) / np.cumsum(v), am=am))
    return out


def _curve(days, j):
    """14 day average abs move curve, prior close, for day j."""
    return np.nanmean(np.vstack([x['am'] for x in days[j - 14:j]]), axis=0), days[j - 1]['c'][-1]


def sim_day(day, sg, pc):
    """Replays one day. Returns list of (side, entry, exit, pts_net, why, minute_in, minute_out)."""
    o_, c_, ix, vw = day['o'], day['c'], day['ix'], day['vw']
    op = o_[0]
    U0, L0 = max(op, pc), min(op, pc)
    S, recs = None, []

    def close_pos(S, px, why, gi):
        extra = D.STOPX if why == 'stop' else 0.0
        recs.append((S['p'], S['e'], px, (px - D.SLIP - extra) - (S['e'] + D.SLIP) - 2 * D.COMM, why, int(day['mod'][S['g']]), int(day['mod'][gi])))

    def manage(S, a, b):
        for g in range(a, b + 1):
            if S['p'] * c_[g] <= S['so']:
                nx = g + 1 if g + 1 < len(c_) else g
                return S['p'] * o_[nx], nx
        return None

    for c in CHK + (FLAT,):
        ip, io = ix.get(c - 1), ix.get(c)
        if ip is None or io is None:
            continue
        if S is not None:
            r = manage(S, S['sc'], ip)
            if r is None:
                S['sc'] = max(S['sc'], ip + 1)
            else:
                close_pos(S, r[0], 'stop', r[1]); S = None
        px, s_ = c_[ip], sg[c - 1 - 570]
        U, L_, fill = U0 * (1 + s_), L0 * (1 - s_), o_[io]
        if c == FLAT:
            if S is not None:
                close_pos(S, S['p'] * fill, 'time', io)
            break
        if S is not None:
            p = S['p']
            if (p > 0 and px <= max(U, vw[ip])) or (p < 0 and px >= min(L_, vw[ip])):
                close_pos(S, p * fill, 'thesis', io); S = None
        if S is None and (px > U or px < L_):
            p = 1 if px > U else -1
            e = p * fill
            S = dict(p=p, e=e, so=e - 0.5 * s_ * op, g=io, sc=io)
    return recs


def backtest(start=None):
    """Daily net dollars per 1 MNQ (series indexed by date) and trade list."""
    days = prep()
    pnl, trades = {}, []
    for j in range(14, len(days)):
        sg, pc = _curve(days, j)
        r = sim_day(days[j], sg, pc)
        pnl[days[j]['date']] = sum(x[3] for x in r) * D.MNQ_PT
        trades += [(days[j]['date'],) + x for x in r]
    s = pd.Series(pnl)
    return (s[s.index >= start] if start else s), trades


def intent(date, size=1):
    """Levels for the day's checks. Needs only the 14 prior sessions and the prior close.
    Before the open the open price is unknown, so the table is indicative and assumes open = prior close."""
    date = pd.Timestamp(date).normalize()
    days = prep()
    prior = [x for x in days if x['date'] < date]
    if len(prior) < 14:
        return dict(sleeve='N2', status='no_data')
    sg = np.nanmean(np.vstack([x['am'] for x in prior[-14:]]), axis=0)
    pc = prior[-1]['c'][-1]
    today = next((x for x in days if x['date'] == date), None)
    op = today['o'][0] if today is not None else pc
    U0, L0 = max(op, pc), min(op, pc)
    rows = []
    for c in CHK:
        s_ = sg[c - 1 - 570]
        rows.append(dict(check_et='%02d:%02d' % divmod(c, 60), check_uk=et_to_uk(date, c), long_above=round(U0 * (1 + s_), 2),
                         short_below=round(L0 * (1 - s_), 2), stop_distance=round(0.5 * s_ * op, 1)))
    return dict(sleeve='N2', account='PROP', size_mnq=size, open_used=round(float(op), 2), open_is_actual=today is not None,
                prior_close=round(float(pc), 2), checks=rows, flat_et='15:55', flat_uk=et_to_uk(date, FLAT),
                rule='At each check, if the last 1 minute close is above long_above go long, below short_below go short, entry at the next bar open. '
                     'Exit at a check if the close is back inside the band or across VWAP. Stop = stop_distance from entry, on a 1 minute close. Flat at 15:55 ET. '
                     'No trailing, no breakeven. Re enter only at the next check.')
