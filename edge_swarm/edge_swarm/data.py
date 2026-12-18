"""Data loaders. Read only, research use. The only network call in the package is fetch_daily(),
and it runs only when the caller passes --fetch (free daily bars through yfinance)."""
import os
from functools import lru_cache
import numpy as np
import pandas as pd

KB = '/Users/brain/data/research/edge_desk_kb/'
LSE = '/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/cache/lse/'
DAILY_DIR = KB + 'r40_uncorr/data/'
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(HERE), 'data_cache')
FOMC_CSV = os.path.join(HERE, 'ref', 'fomc_dates.csv')
SLIP, COMM, STOPX = 0.25, 0.305, 0.25          # NQ points, per side, extra on stop exits (r33 spec)
MNQ_PT = 2.0                                    # dollars per point, one micro contract


@lru_cache(maxsize=1)
def load_nq():
    """NQ 1 minute bars, New York wall clock (naive), same logic as r33 load.py plus volume."""
    ds = [pd.read_parquet(LSE + f + '.parquet') for f in ['NQ.F_1m_full', 'NQ.F_1m_ext', 'NQ.F_1m_ext2']]
    d = pd.concat(ds).drop_duplicates('ts', keep='last').sort_values('ts')
    d['ts'] = pd.to_datetime(d['ts'], utc=True).dt.tz_convert('America/New_York')
    d = d.set_index('ts')[['open', 'high', 'low', 'close', 'volume']].astype('float64')
    d.index = d.index.tz_localize(None)
    return d


def roll_bad_days(d):
    """Calendar dates with an overnight roll jump (r33 core.py rule)."""
    j = d['open'] - d['close'].shift()
    g = d.index.to_series().diff().dt.total_seconds() / 60
    hr = d.index.hour
    bad = (g <= 5) & (hr >= 18) & (hr < 21) & (j.abs() > 12) & (j.abs() / d['close'] > 0.0004)
    return set(d.index[bad.values].normalize())


def roll_weeks():
    out = set()
    for y in range(2014, 2028):
        for m in (3, 6, 9, 12):
            f = pd.Timestamp(y, m, 1)
            f = f + pd.Timedelta(days=(4 - f.dayofweek) % 7) + pd.Timedelta(days=14)
            out.update(f - pd.Timedelta(days=k) for k in range(9))
    return out


def fomc_dates(include_unscheduled=False):
    f = pd.read_csv(FOMC_CSV)
    if not include_unscheduled:
        f = f[~f.note.str.contains('unsched')]
    return set(pd.to_datetime(f.date))


def fomc_calendar_end():
    return max(fomc_dates(True))


def _read_csv(path):
    return pd.read_csv(path, index_col=0, parse_dates=True)


def load_daily(ticker):
    """Daily OHLC from the r40 data folder, extended by the local yfinance cache if --fetch was run."""
    df = _read_csv(DAILY_DIR + ticker + '.csv')
    cp = os.path.join(CACHE, ticker + '.csv')
    if os.path.exists(cp):
        ex = _read_csv(cp)
        df = pd.concat([df, ex[~ex.index.isin(df.index)]]).sort_index()
    return df


def daily_close(tickers, calendar='SPY'):
    """Close matrix aligned to the SPY calendar (same convention as r40)."""
    idx = load_daily(calendar).index
    return pd.DataFrame({t: load_daily(t).Close.reindex(idx) for t in tickers})


def fetch_daily(tickers, start='2024-01-01'):
    """Optional free daily refresh. Writes only into edge_swarm/data_cache. Never called without --fetch."""
    import yfinance as yf
    os.makedirs(CACHE, exist_ok=True)
    got = []
    for t in tickers:
        df = yf.download(t, start=start, auto_adjust=True, progress=False)
        if df is None or df.empty:
            continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.index = pd.to_datetime(df.index).tz_localize(None)
        df[['Open', 'High', 'Low', 'Close', 'Volume']].to_csv(os.path.join(CACHE, t + '.csv'))
        got.append(t)
    return got


def latest_nq_date():
    return load_nq().index[-1].normalize()
