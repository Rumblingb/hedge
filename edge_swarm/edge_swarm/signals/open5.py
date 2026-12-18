"""Signal c (r36): the 09:25 to 09:30 ET pre open candle (P5) and the 09:30 to 09:35 first candle (F5) agree.
Enter in the F5 direction at the 09:35 ET close (14:35 UK). Stop = other side of F5. Flat 15:55 ET. Skip FOMC days."""
from functools import lru_cache
import numpy as np
import pandas as pd
from .. import data as D
from ..timeutil import et_to_uk


@lru_cache(maxsize=1)
def sessions():
    d = D.load_nq()
    m = d.index.hour * 60 + d.index.minute
    d = d[(m >= 565) & (m < 960)].copy()
    d['m'] = d.index.hour * 60 + d.index.minute
    return {pd.Timestamp(k): g for k, g in d.groupby(d.index.date)}


def setup(g):
    """From the P5 and F5 candles return (side, entry, stop) or None."""
    p, f = g[g.m < 570], g[(g.m >= 570) & (g.m < 575)]
    if len(p) < 4 or len(f) < 5:
        return None
    pd_ = np.sign(p.close.iloc[-1] - p.open.iloc[0])
    fd = np.sign(f.close.iloc[-1] - f.open.iloc[0])
    if fd == 0 or pd_ != fd:
        return None
    return int(fd), float(f.close.iloc[-1]), float(f.low.min() if fd > 0 else f.high.max())


def day_pnl(g, exit_m=955):
    """Net points for the day, or None if no trade or day rejected.
    exit_m 955 is the live rule (flat 15:55 ET). exit_m 959 matches the r38 trade file that L1 used (close of the last RTH bar).
    Stops fill at the bar open if that is worse (r38). Trades with under 0.5 points of risk are skipped (r38)."""
    r = g[(g.m >= 575) & (g.m <= exit_m)]
    if len(r) < 300 or ((g.open - g.close.shift()).abs() > 40).any():
        return None
    s = setup(g)
    if s is None or abs(s[1] - s[2]) < 0.5:
        return None
    fd, e, st = s
    o_s, l_s, st_s = r.open.values * fd, (r.low.values if fd > 0 else -r.high.values), st * fd
    h = np.nonzero(l_s <= st_s)[0]
    x = (min(o_s[h[0]], st_s) - e * fd - D.STOPX) if len(h) else (r.close.iloc[-1] - e) * fd
    return x - 2 * (D.SLIP + D.COMM)


def backtest(skip_fomc=True, exit_m=955):
    fo = D.fomc_dates() if skip_fomc else set()
    out = {k: day_pnl(g, exit_m) for k, g in sessions().items() if k not in fo}
    s = pd.Series({k: v * D.MNQ_PT for k, v in out.items() if v is not None})
    return s.sort_index()


def intent(date, size=1):
    date = pd.Timestamp(date).normalize()
    fomc = date in D.fomc_dates(True)
    base = dict(sleeve='SIGNAL_C', account='PROP', size_mnq=size, window_uk='%s to %s' % (et_to_uk(date, 570), et_to_uk(date, 575)),
                entry_uk=et_to_uk(date, 575), flat_uk=et_to_uk(date, 955),
                rule='Compare the 14:25 to 14:30 UK candle (P5) with the 14:30 to 14:35 UK candle (F5). If both close in the same direction, '
                     'go that way at 14:35 UK. Stop at the other end of the F5 range. Flat 20:55 UK. No trailing, no breakeven.')
    if fomc:
        return dict(base, status='SKIP_FOMC', direction=0)
    g = sessions().get(date)
    s = setup(g) if g is not None else None
    if g is None or g.m.max() < 574:
        return dict(base, status='PENDING', direction=None)
    if s is None:
        return dict(base, status='NO_TRADE', direction=0)
    return dict(base, status='TRADE', direction=s[0], entry=round(s[1], 2), stop=round(s[2], 2), risk_points=round(abs(s[1] - s[2]), 2))
