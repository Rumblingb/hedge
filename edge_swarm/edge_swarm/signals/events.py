"""Event sleeves (round 49, W2B). WATCH_PAPER only. Each function is pure: it takes a date and returns today's intent as a dict.
Nothing here reads prices from the network or sends anything. Times are shown in UK (London) time.

NFP_FADE15       NQ, NFP days. Fade the first 15 minutes after 08:30 ET, exit 10:30 ET. Size 1 MNQ.
OPEX_MONDAY_LONG NQ, the Monday after the third Friday of the month. Long at the open 09:30 ET, flat 16:00 ET. Minimum size.
PRE_FOMC_DRIFT   NQ, long from 14:00 ET the session before a scheduled FOMC decision to 13:55 ET on decision day. Minimum size.
"""
import os
import pandas as pd
from .. import data as D
from ..timeutil import et_to_uk

REF = os.path.join(D.HERE, 'ref')
NFP_CSV = os.path.join(REF, 'nfp_dates.csv')
SIZE_MNQ = {'NFP_FADE15': 1, 'OPEX_MONDAY_LONG': 1, 'PRE_FOMC_DRIFT': 1}      # minimum size for all three while on paper
_HOL = None


def _ts(d):
    return pd.Timestamp(d).normalize()


def nfp_dates():
    """NFP release dates (scheduled, from the research econ calendar). The file ends on 2026-07-02, see nfp_calendar_end()."""
    return set(pd.to_datetime(pd.read_csv(NFP_CSV).date))


def nfp_calendar_end():
    return max(nfp_dates())


def third_friday(year, month):
    d = pd.Timestamp(year, month, 1)
    d = d + pd.Timedelta(days=(4 - d.dayofweek) % 7)
    return d + pd.Timedelta(days=14)


def _holidays():
    global _HOL
    if _HOL is None:
        from pandas.tseries.holiday import USFederalHolidayCalendar
        _HOL = set(USFederalHolidayCalendar().holidays('2014-01-01', '2030-12-31'))
    return _HOL


def is_us_holiday(date):
    """US federal holidays. An approximation of the exchange calendar (it misses Good Friday)."""
    return _ts(date) in _holidays()


def opex_monday(year, month):
    """The Monday after the third Friday of the month, or None if that Monday is a US federal holiday."""
    m = third_friday(year, month) + pd.Timedelta(days=3)
    return None if is_us_holiday(m) else m


def opex_monday_dates(first_year=2016, last_year=2027):
    out = [opex_monday(y, m) for y in range(first_year, last_year + 1) for m in range(1, 13)]
    return {d for d in out if d is not None}


def fomc_dates():
    return D.fomc_dates(False)


def _prev_session(date):
    d = _ts(date) - pd.Timedelta(days=1)
    while d.dayofweek >= 5 or is_us_holiday(d):
        d -= pd.Timedelta(days=1)
    return d


def _next_session(date):
    d = _ts(date) + pd.Timedelta(days=1)
    while d.dayofweek >= 5 or is_us_holiday(d):
        d += pd.Timedelta(days=1)
    return d


def pre_fomc_entry_dates():
    """Session dates on which the pre FOMC long is entered (14:00 ET), as {entry_date: fomc_day}. Applies the research filters:
    no gap of more than 4 calendar days, and neither day inside a quarterly roll week."""
    roll = D.roll_weeks()
    out = {}
    for f in fomc_dates():
        p = _prev_session(f)
        if (f - p).days > 4 or f in roll or p in roll:
            continue
        out[p] = f
    return out


def _base(sleeve, date):
    return dict(sleeve=sleeve, account='PROP_PAPER', status='NONE', size_mnq=SIZE_MNQ[sleeve], date=str(_ts(date).date()))


def nfp_fade15_intent(date, close_0829=None, close_0844=None):
    """NFP day: reaction = close of the 08:44 ET bar minus close of the 08:29 ET bar (13:44 minus 13:29 UK). Fade it:
    enter against the move at the 08:45 ET open (13:45 UK), exit at 10:30 ET (15:30 UK). Pass the two closes once known."""
    date = _ts(date)
    b = _base('NFP_FADE15', date)
    if date not in nfp_dates():
        late = date > nfp_calendar_end() + pd.Timedelta(days=45)
        return dict(b, status='NO_EVENT', stale_calendar=bool(late), direction=0)
    b.update(window_uk='%s to %s' % (et_to_uk(date, 8 * 60 + 30), et_to_uk(date, 8 * 60 + 45)), entry_uk=et_to_uk(date, 8 * 60 + 45),
             exit_uk=et_to_uk(date, 10 * 60 + 30), rule='Reaction = close of the 13:44 UK bar minus the close of the 13:29 UK bar. Trade against it at the '
             '13:45 UK open. Exit at 15:30 UK. NFP days only. No stop in the research.')
    if close_0829 is None or close_0844 is None:
        return dict(b, status='PENDING', direction=None)
    r = float(close_0844) - float(close_0829)
    d = -1 if r > 0 else 1 if r < 0 else 0
    return dict(b, status='TRADE' if d else 'NO_TRADE', direction=d, reaction_points=round(r, 2))


def opex_monday_long_intent(date):
    date = _ts(date)
    b = _base('OPEX_MONDAY_LONG', date)
    if date.dayofweek != 0 or date != opex_monday(date.year, date.month):
        return dict(b, status='NO_EVENT', direction=0)
    return dict(b, status='TRADE', direction=1, entry_uk=et_to_uk(date, 570), flat_uk=et_to_uk(date, 960),
                rule='Long at the 09:30 ET open (14:30 UK), flat at the 16:00 ET close (21:00 UK). Fragile: minimum size only.')


def pre_fomc_drift_intent(date):
    date = _ts(date)
    b = _base('PRE_FOMC_DRIFT', date)
    ent = pre_fomc_entry_dates()
    if date in ent:
        return dict(b, status='ENTER_LONG', direction=1, fomc_day=str(ent[date].date()), entry_uk=et_to_uk(date, 14 * 60),
                    rule='Long at 14:00 ET (%s UK) today, exit at the 13:55 ET open (%s UK) on the FOMC day.' % (et_to_uk(date, 14 * 60), et_to_uk(date, 13 * 60 + 55)))
    if date in ent.values():
        return dict(b, status='EXIT_LONG', direction=0, exit_uk=et_to_uk(date, 13 * 60 + 55), rule='Exit any pre FOMC long at the 13:55 ET open before the decision.')
    return dict(b, status='NO_EVENT', direction=0)


def all_intents(date, close_0829=None, close_0844=None):
    return [nfp_fade15_intent(date, close_0829, close_0844), opex_monday_long_intent(date), pre_fomc_drift_intent(date)]
