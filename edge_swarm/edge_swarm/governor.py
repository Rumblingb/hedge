"""Governor. Produces ALERTS only. It never switches a sleeve off or changes a size. A person decides."""
import math
import numpy as np
import pandas as pd


def health_alert(pnl, exp, sd, window=60, mult=2.0):
    """pnl: P&L per active day, oldest first. Alert if the mean of the last `window` is below exp - mult*sd/sqrt(window)."""
    x = pd.Series(pnl).dropna()
    x = x[x != 0]
    if len(x) < window:
        return dict(alert=False, reason='fewer than %d active days (%d)' % (window, len(x)))
    m, thr = float(x.iloc[-window:].mean()), exp - mult * sd / math.sqrt(window)
    return dict(alert=bool(m < thr), mean_60=round(m, 5), threshold=round(thr, 5), expectation=exp)


def drawdown_alert(returns, alert=0.10, halve=0.15):
    eq = (1 + pd.Series(returns).fillna(0)).cumprod()
    dd = float((eq / eq.cummax() - 1).iloc[-1])
    lvl = 'HALVE' if -dd >= halve else 'ALERT' if -dd >= alert else 'OK'
    msg = {'HALVE': 'Book drawdown at or past %.0f%%. Manual instruction to the user: halve all broker sleeves.' % (halve * 100),
           'ALERT': 'Book drawdown at or past %.0f%%. Review.' % (alert * 100), 'OK': ''}[lvl]
    return dict(level=lvl, drawdown=round(dd, 4), message=msg)


def vol_alert(nq_close, ratio_warn=2.0, p95_hist=1821, p95_ok=1500):
    """NQ 60 day vol against its history. Also the prop scale rule: p95 3m drawdown per MNQ scales roughly with the 250 day vol ratio
    (L1: 1821 USD at history vol, 2920 at 1.59x). This is an approximation, not the L1 bootstrap."""
    r = pd.Series(nq_close).pct_change().dropna()
    hist = r.std()
    v60, v250 = r.iloc[-60:].std() / hist, r.iloc[-250:].std() / hist
    p95 = p95_hist * v250
    return dict(ratio_60d=round(float(v60), 2), ratio_250d=round(float(v250), 2), alert=bool(v60 > ratio_warn),
                message='NQ 60 day vol is %.1fx history: prop sizing warning, stay at 1 MNQ.' % v60 if v60 > ratio_warn else '',
                p95_dd_per_mnq_est=round(float(p95)), scale_allowed=bool(p95 < p95_ok),
                scale_note='No increase above 1 MNQ until the p95 3 month drawdown per MNQ at the 250 day vol is under $%d (estimate now $%d).' % (p95_ok, p95))


def all_alerts(reg, pnl_by_sleeve, book_returns, nq_close):
    g, out = reg['governor'], []
    for s in reg['sleeves']:
        gv = s.get('governor') or {}
        if s['id'] in pnl_by_sleeve and 'health_exp' in gv:
            a = health_alert(pnl_by_sleeve[s['id']], gv['health_exp'], gv['health_sd'], g['health_window'], g['health_se_mult'])
            if a['alert']:
                out.append(dict(rule='a', sleeve=s['id'], message='Rolling 60 trade P&L %s is below %s. Review within 5 trading days. Do not switch off automatically.' % (a['mean_60'], a['threshold'])))
    d = drawdown_alert(book_returns, g['dd_alert'], g['dd_halve'])
    if d['level'] != 'OK':
        out.append(dict(rule='b', sleeve='BROKER_BOOK', message=d['message'], drawdown=d['drawdown']))
    v = vol_alert(nq_close, g['nq_vol_ratio_warn'], reg['prop']['p95_dd_per_mnq_hist'], reg['prop']['p95_dd_scale_ok_below'])
    if v['alert']:
        out.append(dict(rule='c', sleeve='PROP', message=v['message']))
    return out, dict(drawdown=d, nq_vol=v)
