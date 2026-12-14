import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from edge_swarm import allocator as A, governor as G, journal as J            # noqa: E402
from edge_swarm.signals import n2, open5, ibs, btc_trend, watch               # noqa: E402

REF = '/Users/brain/data/research/edge_desk_kb/r41_swarm/L1_portfolio/components_daily.csv'
R38 = '/Users/brain/data/research/edge_desk_kb/r38_news/'
needs_ref = pytest.mark.skipif(not os.path.exists(REF), reason='research CSV not on this machine')


@pytest.fixture(scope='module')
def ref():
    return pd.read_csv(REF, index_col=0, parse_dates=True)


def close(s, ref_col, tol=1e-9):
    s = s.reindex(ref_col.index).fillna(0.0)
    return float((s - ref_col).abs().max()) < tol


# ---- signals reproduce the research numbers -------------------------------------------------
@needs_ref
def test_n2_matches_research_daily_pnl(ref):
    s, trades = n2.backtest()
    assert close(s, ref['N2'], 0.01)
    assert abs(s.sum() - ref['N2'].sum()) < 1.0


@needs_ref
def test_n2_fixed_dates_match_trade_file():
    t = pd.read_csv(R38 + 'n2_trades.csv')
    t = t[t['var'] == 'BASE']
    s, trades = n2.backtest()
    for ds in ['2018-03-15', '2022-06-13', '2025-09-24']:
        d = pd.Timestamp(ds)
        rows = t[t.date == d.toordinal()]
        mine = [x for x in trades if x[0] == d]
        assert len(rows) == len(mine)


@needs_ref
def test_signal_c_close_to_research(ref):
    """Signal c is not an exact reproduction: r38 used r35 session arrays. Total within 6% and day sign agrees on most days."""
    s = open5.backtest(exit_m=959)
    r = ref['SIGC_exFOMC']
    r = r[r != 0]
    s = s[s.index >= r.index[0]]
    assert abs(s.sum() / r.sum() - 1) < 0.06
    both = pd.concat([s, r], axis=1).dropna()
    assert (np.sign(both.iloc[:, 0]) == np.sign(both.iloc[:, 1])).mean() > 0.9


def test_signal_c_setup_fixed_day():
    g = open5.sessions()[pd.Timestamp('2016-07-14')]
    assert open5.setup(g) == (-1, 4589.0, 4590.75)


def test_signal_c_skips_fomc():
    assert open5.intent('2026-12-09')['status'] == 'SKIP_FOMC'
    assert pd.Timestamp('2025-12-10') not in open5.backtest().index          # FOMC decision day


@needs_ref
def test_daily_sleeves_match_research(ref):
    assert close(ibs.backtest(ibs.L1_BASKET), ref['IBS_basket'])
    assert close(btc_trend.backtest(), ref['BTC50'])
    assert close(watch.spy200_backtest(), ref['SPY_MA200'])
    assert close(watch.month_end_backtest(), ref['MONTHEND'])


def test_gtaa_sane():
    g = watch.gtaa_backtest()
    assert 0.5 < g.mean() / g.std() * math.sqrt(252) < 0.95        # L4 reports 0.69


def test_n2_intent_levels():
    i = n2.intent('2026-12-10')
    assert len(i['checks']) == 12 and i['size_mnq'] == 1
    ups = [c['long_above'] for c in i['checks']]
    assert all(c['long_above'] > c['short_below'] for c in i['checks']) and ups[-1] > ups[0]
    assert i['checks'][0]['check_uk'] == '15:00'


def test_ibs_btc_intent_shapes():
    d = ibs.intent('2026-12-09')
    assert set(d['legs']) == set(ibs.BASKET) and all(v['action'] in ('ENTER', 'HOLD', 'EXIT', 'FLAT') for v in d['legs'].values())
    assert isinstance(btc_trend.intent('2026-12-09')['long'], bool)


def test_ibs_positions_rule():
    h = [10, 10, 10, 10, 10, 10, 10, 10]
    l = [0, 0, 0, 0, 0, 0, 0, 0]
    c = [5, 1, 3, 4, 5, 6, 7, 11]            # IBS 0.1 on day 1 -> long, force exit after 5 days
    pos, _ = ibs.positions(h, l, c)
    assert list(pos[:7]) == [0, 1, 1, 1, 1, 1, 0] and pos[7] == 0


# ---- allocator ------------------------------------------------------------------------------
def test_risk_shares_sum_to_one():
    reg = A.load_registry()
    for ids in (['IBS_BASKET', 'BTC50'], ['N2', 'SIGNAL_C', 'IBS_BASKET', 'BTC50']):
        assert abs(sum(A.risk_shares(reg, ids).values()) - 1) < 1e-12


def test_erc_equal_risk_and_sum():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(2000, 4)) * np.array([1, 2, 3, 0.5])
    w = A.erc_weights(x, shrink=1.0)
    S = np.cov(x.T)
    rc = w * (S @ w)
    assert abs(w.sum() - 1) < 1e-9 and rc.max() / rc.min() < 1.001


def test_broker_target_hits_vol():
    rng = np.random.default_rng(2)
    r = pd.DataFrame({'IBS_BASKET': rng.normal(0, 0.007, 3000), 'BTC50': rng.normal(0, 0.03, 3000)})
    t = A.broker_targets(A.load_registry(), r)
    n = np.array([t['IBS_BASKET']['notional_x'], t['BTC50']['notional_x']])
    vol = math.sqrt(n @ (r.cov().values * 252) @ n)
    assert abs(vol - 0.135) < 0.002 and abs(t['IBS_BASKET']['risk_share'] + t['BTC50']['risk_share'] - 1) < 1e-3


# ---- governor -------------------------------------------------------------------------------
def test_health_alert():
    good = pd.Series([30.0, -10.0] * 40)
    bad = pd.Series([-300.0, 100.0] * 40)
    assert not G.health_alert(good, 23.77, 202.65)['alert']
    assert G.health_alert(bad, 23.77, 202.65)['alert']
    assert 'fewer' in G.health_alert([1, 2, 3], 1, 1)['reason']


def test_drawdown_alert_levels():
    mk = lambda dd: [0.0, 0.1, -dd]
    assert G.drawdown_alert(mk(0.05))['level'] == 'OK'
    assert G.drawdown_alert(mk(0.11))['level'] == 'ALERT'
    h = G.drawdown_alert(mk(0.16))
    assert h['level'] == 'HALVE' and 'halve' in h['message']


def test_vol_alert_and_scale_rule():
    rng = np.random.default_rng(3)
    calm = pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.01, 1500)))
    wild = pd.concat([calm, pd.Series(calm.iloc[-1] * np.cumprod(1 + rng.normal(0, 0.03, 80)))], ignore_index=True)
    assert not G.vol_alert(calm)['alert'] and G.vol_alert(wild)['alert']
    assert not G.vol_alert(wild)['scale_allowed']


def test_governor_never_switches():
    reg = A.load_registry()
    assert reg['governor']['auto_switch'] is False
    out, _ = G.all_alerts(reg, {'N2': pd.Series([-500.0, 50.0] * 40)}, pd.Series([0.0, -0.2]), pd.Series(np.linspace(100, 101, 300)))
    assert {a['rule'] for a in out} >= {'a', 'b'} and all(set(a) <= {'rule', 'sleeve', 'message', 'drawdown'} for a in out)


def test_journal_roundtrip(tmp_path):
    J.log_intents('2026-12-10', [{'sleeve': 'N2', 'account': 'PROP', 'status': 'LEVELS'}], str(tmp_path))
    J.log_intents('2026-12-10', [{'sleeve': 'N2'}], str(tmp_path))                    # no duplicate
    J.log_outcome('2026-12-10', 'N2', 12.5, 'usd_per_mnq', root=str(tmp_path))
    assert len(open(tmp_path / 'intents.csv').readlines()) == 2 and J.outcomes(str(tmp_path))[0]['pnl'] == '12.5'


def test_registry_complete():
    reg = json.load(open(os.path.join(ROOT, 'registry.json')))
    st = {s['id']: s['status'] for s in reg['sleeves']}
    assert st['N2'] == st['SIGNAL_C'] == 'ACTIVE_PROP' and st['BTC50'] == st['IBS_BASKET'] == 'ACTIVE_BROKER_SHADOW'
    assert sum(v == 'DEAD' for v in st.values()) >= 3 and sum(v == 'WATCH_PAPER' for v in st.values()) >= 5
    assert all({'id', 'status', 'account', 'rules', 'source_report', 'expected', 'sizing', 'governor'} <= set(s) for s in reg['sleeves'])


# ---- SAFETY ---------------------------------------------------------------------------------
def test_safety_no_broker_sdk_or_order_words():
    banned_imports = r'^\s*(import|from)\s+(alpaca|alpaca_trade_api|ib_insync|ibapi|ccxt|projectx|tsxapi4py|tradingview|binance|kraken|requests|urllib|httpx|aiohttp|socket|websocket|websockets|ftplib|smtplib)\b'
    words = ['submit_order', 'place_order', 'create_order', 'cancel_order', 'modify_order', 'replace_order', 'send_order', 'new_order', 'market_order', 'limit_order']
    pkg = os.path.join(ROOT, 'edge_swarm')
    hits = []
    for dp, _, fs in os.walk(pkg):
        for f in fs:
            if f.endswith('.py'):
                for n, line in enumerate(open(os.path.join(dp, f)), 1):
                    if re.search(banned_imports, line) or any(w in line.lower() for w in words):
                        hits.append('%s:%d %s' % (f, n, line.strip()))
    assert not hits, hits


def test_safety_only_yfinance_network_and_behind_fetch():
    src = open(os.path.join(ROOT, 'edge_swarm', 'data.py')).read()
    assert src.count('import yfinance') == 1 and src.index('import yfinance') > src.index('def fetch_daily')
    run = open(os.path.join(ROOT, 'edge_swarm', 'runner.py')).read()
    assert 'if fetch:' in run and '--fetch' in run
