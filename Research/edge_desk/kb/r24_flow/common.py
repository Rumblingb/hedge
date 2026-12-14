import numpy as np, pandas as pd, math
BASE = '/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/cache/lse/'
NY = 'America/New_York'


def load():
    a = pd.read_parquet(BASE + 'NQ.F_1m_full.parquet')
    b = pd.read_parquet(BASE + 'NQ.F_1m_ext.parquet')
    d = pd.concat([a, b]).drop_duplicates('ts', keep='last').sort_values('ts').reset_index(drop=True)
    return d


class Grid:
    pass


def build():
    d = load()
    et = d.ts.dt.tz_convert(NY)
    mod = (et.dt.hour * 60 + et.dt.minute).values
    edate = et.dt.tz_localize(None).dt.normalize().values
    G = Grid()
    # ---------- RTH grid
    rth = (mod >= 570) & (mod < 960)
    dd = edate[rth]
    days = np.unique(dd)
    di = np.searchsorted(days, dd)
    ix = mod[rth] - 570
    D = len(days)
    def mk(col):
        A = np.full((D, 390), np.nan); A[di, ix] = d[col].values[rth]; return A
    O, H, L, C, V = mk('open'), mk('high'), mk('low'), mk('close'), mk('volume')
    prevC = np.full(D, np.nan)
    m2 = mod == 569
    d2 = np.searchsorted(days, edate[m2]); ok2 = (d2 < D)
    d2c = np.clip(d2, 0, D - 1); ok2 &= (days[d2c] == edate[m2])
    prevC[d2c[ok2]] = d.close.values[m2][ok2]
    nb = (~np.isnan(C)).sum(1)
    keep = nb >= 300
    days, O, H, L, C, V, prevC = days[keep], O[keep], H[keep], L[keep], C[keep], V[keep], prevC[keep]
    D = len(days)
    lc = np.log(C)
    R = np.full((D, 390), np.nan)
    R[:, 1:] = lc[:, 1:] - lc[:, :-1]
    R[:, 0] = lc[:, 0] - np.log(prevC)
    G.days, G.O, G.H, G.L, G.C, G.V, G.R, G.prevC = days, O, H, L, C, V, R, prevC
    # forward filled flat bars for path logic
    Cf = pd.DataFrame(C).ffill(axis=1).bfill(axis=1).values
    G.Cf = Cf
    G.Of = np.where(np.isnan(O), Cf, O); G.Hf = np.where(np.isnan(H), Cf, H); G.Lf = np.where(np.isnan(L), Cf, L)
    G.Vz = np.where(np.isnan(V), 0.0, V)
    G.sig = pd.DataFrame(R).rolling(20, min_periods=15).std().shift(1).values
    G.vbase = pd.DataFrame(V).rolling(20, min_periods=15).mean().shift(1).values
    rng = np.nanmax(H, 1) - np.nanmin(L, 1)
    G.rng = rng
    G.atr = pd.Series(rng).rolling(20, min_periods=15).mean().shift(1).values
    first_open = np.array([r[~np.isnan(r)][0] if (~np.isnan(r)).any() else np.nan for r in O])
    last_close = np.array([r[~np.isnan(r)][-1] for r in C])
    G.oc = last_close - first_open
    G.day_move = np.abs(G.oc) / G.atr
    G.ph = np.r_[np.nan, np.nanmax(H, 1)[:-1]]   # prior day RTH high
    G.pl = np.r_[np.nan, np.nanmin(L, 1)[:-1]]
    # ---------- overnight grid (all non RTH), date = session it leads into
    ovm = (mod < 570) | (mod >= 960)
    odate = edate.copy()
    odate = np.where(mod >= 960, odate + np.timedelta64(1, 'D'), odate)
    od = odate[ovm]
    oi = np.searchsorted(days, od); oic = np.clip(oi, 0, D - 1); okk = days[oic] == od
    slot = np.where(mod[ovm] >= 960, mod[ovm] - 960, mod[ovm] + 480)
    NS = 1050
    OC = np.full((D, NS), np.nan); OV = np.full((D, NS), np.nan)
    OC[oic[okk], slot[okk]] = d.close.values[ovm][okk]
    OV[oic[okk], slot[okk]] = d.volume.values[ovm][okk]
    RO = np.full((D, NS), np.nan); lo = np.log(OC); RO[:, 1:] = lo[:, 1:] - lo[:, :-1]
    G.OC, G.OV, G.RO = OC, OV, RO
    # overnight high low 18:00-09:29
    nm = ((mod >= 1080) | (mod < 570))
    oh = np.full(D, np.nan); ol = np.full(D, np.nan)
    od2 = odate[nm]; i2 = np.searchsorted(days, od2); i2c = np.clip(i2, 0, D - 1); k2 = days[i2c] == od2
    tmp = pd.DataFrame({'i': i2c[k2], 'h': d.high.values[nm][k2], 'l': d.low.values[nm][k2]}).groupby('i').agg(h=('h', 'max'), l=('l', 'min'))
    oh[tmp.index.values] = tmp.h.values; ol[tmp.index.values] = tmp.l.values
    G.oh, G.ol = oh, ol
    # week ids
    iso = pd.DatetimeIndex(days).isocalendar()
    G.week = (iso.year.values.astype(int) * 100 + iso.week.values.astype(int))
    G.last2y = days >= (days[-1] - np.timedelta64(730, 'D'))
    G.news = news_flags(days)
    del d, et, mod, edate, OC, OV
    import gc; gc.collect()
    return G


def news_dates():
    c = pd.read_parquet(BASE + 'econ_calendar_us.parquet')
    dt = pd.to_datetime(c.datetime, errors='coerce').dt.tz_localize('UTC').dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    ev = c.event.fillna('')
    pay = ev.str.match(r'^Non Farm Payrolls( [A-Z]{3})?$')
    cpi = ev.str.match(r'^(CPI|Inflation Rate MoM|Inflation Rate YoY|Core Inflation Rate MoM|Core Inflation Rate YoY)( [A-Z]{3})?$')
    fomc = ev.str.match(r'^Fed Interest Rate Decision')
    out = {}
    for k, m in [('payroll', pay), ('cpi', cpi), ('fomc', fomc)]:
        out[k] = set(dt[m].dropna().values.astype('datetime64[D]'))
    out['max'] = dt.max()
    return out


def news_flags(days):
    nd = news_dates()
    dd = days.astype('datetime64[D]')
    flag = np.array([(x in nd['payroll']) or (x in nd['cpi']) or (x in nd['fomc']) for x in dd])
    known = days <= np.datetime64(nd['max'].to_datetime64())
    kind = np.array([('P' if x in nd['payroll'] else '') + ('C' if x in nd['cpi'] else '') + ('F' if x in nd['fomc'] else '') for x in dd])
    return pd.DataFrame({'flag': flag, 'known': known, 'kind': kind})


def cluster_t(x, g):
    x = np.asarray(x, float); g = np.asarray(g); m = ~np.isnan(x); x = x[m]; g = g[m]
    n = len(x)
    if n < 3:
        return dict(mean=np.nan, t=np.nan, n=n, G=0, p1=np.nan)
    mu = x.mean()
    s = pd.Series(x - mu).groupby(g).sum()
    Gn = len(s)
    var = (s ** 2).sum() / n ** 2
    if Gn > 1:
        var *= Gn / (Gn - 1)
    se = math.sqrt(var)
    t = mu / se if se > 0 else np.nan
    p1 = 0.5 * math.erfc(t / math.sqrt(2)) if t == t else np.nan
    return dict(mean=mu, t=t, n=n, G=Gn, p1=p1)


def quick_events(G, k=4.0):
    """RTH quick moves. returns DataFrame of events (day index, minute index, ...)."""
    R = G.R
    z = R / G.sig
    m = (np.abs(z) > k) & ~np.isnan(z)
    di, mi = np.nonzero(m)
    ev = pd.DataFrame({'d': di, 'm': mi})
    ev['r'] = R[di, mi]; ev['z'] = z[di, mi]; ev['sig'] = G.sig[di, mi]
    ev['dir'] = np.sign(ev.r)
    ev['vol'] = G.V[di, mi]; ev['vr'] = ev.vol / G.vbase[di, mi]
    ev['date'] = G.days[di]; ev['week'] = G.week[di]
    ev['close'] = G.C[di, mi]; ev['high'] = G.H[di, mi]; ev['low'] = G.L[di, mi]; ev['open'] = G.O[di, mi]
    ev['news'] = G.news.flag.values[di]; ev['newsknown'] = G.news.known.values[di]
    ev['last2y'] = G.last2y[di]
    return ev
