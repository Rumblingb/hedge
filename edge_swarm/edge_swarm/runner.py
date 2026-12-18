"""Daily runner. python -m edge_swarm.runner --date YYYY-MM-DD [--fetch]
Writes out/intents_DATE.json and out/brief_DATE.md. Signals and levels only. Nothing here sends anything anywhere."""
import argparse
import json
import os
import pandas as pd
from . import data as D, allocator as A, governor as G, journal as J
from .signals import n2, open5, ibs, btc_trend, watch, events
from .timeutil import et_to_uk

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
FETCH = list(ibs.BASKET) + ['BTC-USD', 'IEF', 'EEM', 'VNQ', 'DBC', 'VIX', 'VIX3M']


def last_bd(date):
    return (pd.Timestamp(date) - pd.tseries.offsets.BDay(1)).normalize()


def build(date, fetch=False, journal_root=None):
    date = pd.Timestamp(date).normalize()
    reg = A.load_registry()
    if fetch:
        D.fetch_daily(FETCH)
    asof = date - pd.Timedelta(days=1)                      # broker targets use the last close before this session
    notes = []
    nq_end = D.latest_nq_date()
    if nq_end < date - pd.Timedelta(days=3):
        notes.append('NQ minute data ends %s, so N2 levels use an older prior close. Refresh the data cache before relying on them.' % nq_end.date())
    if date > D.fomc_calendar_end() + pd.Timedelta(days=45):
        notes.append('The FOMC list ends %s. Check the Fed calendar before treating today as a normal signal c day.' % D.fomc_calendar_end().date())
    # W2A vol target on the two NQ prop sleeves, lagged one day, 0.5x to 2x, then floored at 1 MNQ and capped by the registry account rule
    nq_days = pd.DatetimeIndex([x['date'] for x in n2.prep()])
    comb = n2.backtest()[0].reindex(nq_days).fillna(0.0).add(open5.backtest().reindex(nq_days).fillna(0.0), fill_value=0.0)
    vt = reg['prop']['vol_target']
    mult = A.vol_target_multiplier(comb, vt['win'], vt['lo'], vt['hi'], vt['design_end'], as_of=date)
    sz = {i: A.prop_size_mnq(mult, s_['sizing']['start'], s_['sizing']['max']) for i, s_ in A.sleeves(reg).items() if i in ('N2', 'SIGNAL_C')}
    vt_info = dict(multiplier=round(mult, 3), size_mnq=sz, capped_by='registry sizing.max (%s MNQ)' % '/'.join(str(A.sleeves(reg)[i]['sizing']['max']) for i in ('N2', 'SIGNAL_C')))
    prop = [dict(n2.intent(date, sz['N2']), status='LEVELS', vol_mult=round(mult, 3)), dict(open5.intent(date, sz['SIGNAL_C']), vol_mult=round(mult, 3))]
    broker = [dict(ibs.intent(asof), status='SHADOW', size_note=None), dict(btc_trend.intent(asof), status='SHADOW')]
    # broker book sizing from history
    rets = pd.DataFrame({'IBS_BASKET': ibs.backtest(), 'BTC50': btc_trend.backtest()}).dropna()
    tg = A.broker_targets(reg, rets)
    for b in broker:
        b['target'] = tg[b['sleeve']]
    paper = [watch.spy200_intent(asof), watch.gtaa_intent(asof), watch.month_end_intent(asof), watch.pead_intent(asof), watch.condor_intent(asof)]
    paper = [dict(p, account='BROKER_PAPER', status=p.get('status', 'PAPER')) for p in paper]
    ev = events.all_intents(date)
    # governor on history plus any journal outcomes
    pnl = {'N2': n2.backtest()[0], 'SIGNAL_C': open5.backtest(), 'IBS_BASKET': rets.IBS_BASKET, 'BTC50': rets.BTC50}
    for r in J.outcomes(journal_root):
        s = pnl.get(r['sleeve'])
        if s is not None and pd.Timestamp(r['date']) > s.index[-1]:
            pnl[r['sleeve']] = pd.concat([s, pd.Series({pd.Timestamp(r['date']): float(r['pnl'])})])
    book = sum(rets[k] * tg[k]['notional_x'] for k in rets)
    nq_close = pd.Series({x['date']: x['c'][-1] for x in n2.prep()})
    alerts, gstate = G.all_alerts(reg, {k: v[v.index < date] for k, v in pnl.items()}, book[book.index < date], nq_close[nq_close.index < date])
    dead = [s['id'] for s in reg['sleeves'] if s['status'] == 'DEAD']
    return dict(date=str(date.date()), notes=notes, prop=prop, vol_target=vt_info, events=ev, broker=broker, paper=paper, alerts=alerts, governor=gstate, dead=dead,
                safety='Research, paper and shadow only. No orders are placed by this package.')


def brief(r):
    L = ['# Edge swarm brief for %s (UK times)' % r['date'], '', r['safety'], '']
    L += ['Notes: ' + n for n in r['notes']] + ([''] if r['notes'] else [])
    L += ['## Alerts', ''] + (['* Rule %s, %s: %s' % (a['rule'], a['sleeve'], a['message']) for a in r['alerts']] or ['* None.']) + ['']
    N = r['prop'][0]
    V = r['vol_target']
    L += ['## Vol target (NQ prop sleeves, W2A, 20 day, lagged one day, 0.5x to 2x)', '',
          'Multiplier today: %.2fx. Resulting size: N2 %s MNQ, signal c %s MNQ (floor 1 MNQ, capped by %s).' % (V['multiplier'], V['size_mnq']['N2'], V['size_mnq']['SIGNAL_C'], V['capped_by']), '']
    L += ['## Prop (Topstep 100K, manual, sizes above)', '', '### N2 checks (prior close %s, open %s%s)' % (N['prior_close'], N['open_used'], '' if N['open_is_actual'] else ', not yet known, so indicative'),
          '', '| check UK | long above | short below | stop distance |', '|---|---|---|---|']
    L += ['| %s | %s | %s | %s |' % (c['check_uk'], c['long_above'], c['short_below'], c['stop_distance']) for c in N['checks']]
    L += ['', 'Exit at a check if back inside the band or across VWAP. Stop on a 1 minute close. Flat %s UK. Levels move with the real open.' % N['flat_uk'], '']
    C = r['prop'][1]
    L += ['### Signal c', '', 'Status %s. Window %s UK, entry %s UK, flat %s UK.' % (C['status'], C['window_uk'], C['entry_uk'], C['flat_uk'])]
    if C['status'] == 'TRADE':
        L.append('Direction %s, entry %s, stop %s (risk %s points).' % (C['direction'], C['entry'], C['stop'], C['risk_points']))
    L += ['Rule: ' + C['rule'], '', 'Scale rule: ' + r['governor']['nq_vol']['scale_note'], '', '## Broker targets (shadow, per GBP 10,000 at 13.5% vol)', '']
    for b in r['broker']:
        t = b['target']
        if b['sleeve'] == 'IBS_BASKET':
            st = ', '.join('%s %s' % (k, v['action']) for k, v in b['legs'].items())
            L.append('* IBS basket: %s. When on: %.2fx, GBP %s total across the legs. Risk share %.0f%%.' % (st, t['notional_x'], t['gbp_when_on'], t['risk_share'] * 100))
        else:
            L.append('* BTC 50: %s (close %s, 50 day MA %s). When on: %.2fx, GBP %s. Risk share %.0f%%.' % ('LONG' if b['long'] else 'FLAT', b['close'], b['ma50'], t['notional_x'], t['gbp_when_on'], t['risk_share'] * 100))
    L += ['', '## Watch sleeves (paper only)', '']
    for p in r['paper']:
        L.append('* %s: %s' % (p['sleeve'], '; '.join('%s %s' % (k, v) for k, v in p.items() if k not in ('sleeve', 'account', 'status'))))
    L += ['', '## Event sleeves (WATCH_PAPER, NQ, minimum size)', '']
    for e in r['events']:
        L.append('* %s: %s%s' % (e['sleeve'], e['status'], '' if e['status'] == 'NO_EVENT' else '. ' + e.get('rule', '')))
    L += ['', 'Dead, not runnable: ' + ', '.join(r['dead']) + '.', '']
    return '\n'.join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', required=True)
    ap.add_argument('--fetch', action='store_true', help='refresh free daily data through yfinance (the only network call)')
    ap.add_argument('--no-journal', action='store_true')
    a = ap.parse_args(argv)
    r = build(a.date, a.fetch)
    os.makedirs(OUT, exist_ok=True)
    json.dump(r, open(os.path.join(OUT, 'intents_%s.json' % r['date']), 'w'), indent=1, default=str)
    txt = brief(r)
    open(os.path.join(OUT, 'brief_%s.md' % r['date']), 'w').write(txt)
    if not a.no_journal:
        J.log_intents(r['date'], r['prop'] + r['broker'] + r['paper'] + [e for e in r['events'] if e['status'] != 'NO_EVENT'])
    print(txt)


if __name__ == '__main__':
    main()
