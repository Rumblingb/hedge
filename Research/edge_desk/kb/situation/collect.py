"""Collectors: plain code, no model. Markets, news headlines, positioning (CFTC, crypto futures, prediction markets, insiders)."""
import json, re, urllib.request, urllib.parse, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
def get(url, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "edge-desk-research rajiv"}), timeout=timeout) as x: return json.loads(x.read())
MKT = {"^VIX": "VIX", "^KS11": "KOSPI", "^N225": "Nikkei", "^HSI": "Hang Seng", "^GDAXI": "DAX", "BZ=F": "Brent", "GC=F": "Gold", "NQ=F": "Nasdaq futures", "ES=F": "S&P futures", "^TNX": "US 10y yield", "DX-Y.NYB": "Dollar index", "BTC-USD": "Bitcoin", "QQQ": "QQQ", "SPY": "SPY", "IWM": "IWM", "SMH": "Semis"}
def markets():
    import yfinance as yf
    d = yf.download(list(MKT), period="1y", auto_adjust=False, progress=False)["Close"]; out = {}
    for k, n in MKT.items():
        s = d[k].dropna()
        if len(s) > 25: out[n] = {"last": round(float(s.iloc[-1]), 2), "date": str(s.index[-1].date()), "day_pct": round(float(s.iloc[-1] / s.iloc[-2] - 1) * 100, 2), "week_pct": round(float(s.iloc[-1] / s.iloc[-6] - 1) * 100, 2), "month_pct": round(float(s.iloc[-1] / s.iloc[-22] - 1) * 100, 2), "rank_1y_pct": round(float((s <= s.iloc[-1]).mean()) * 100)}
    return out
TOPICS = ["Federal Reserve interest rates", "US inflation CPI PPI", "Nasdaq semiconductor AI stocks selloff", "KOSPI Samsung SK hynix", "oil prices OPEC Brent", "Treasury yields bond market", "China economy stimulus", "bitcoin crypto market", "earnings season big tech", "gold price", "stock market today"]
def news(per_topic=6):
    seen, out = set(), []
    for tp in TOPICS:
        try: r = get("http://127.0.0.1:8888/search?" + urllib.parse.urlencode({"q": tp, "format": "json", "categories": "news", "time_range": "day"}))["results"]
        except Exception: r = []
        for x in r[:per_topic]:
            k = re.sub(r"\W+", "", x.get("title", "").lower())[:60]
            if not k or k in seen: continue
            seen.add(k); out.append({"id": f"N{len(out)+1}", "topic": tp, "title": x.get("title", "")[:200], "snippet": (x.get("content") or "")[:240], "source": urllib.parse.urlparse(x.get("url", "")).netloc, "url": x.get("url", ""), "published": x.get("publishedDate")})
    return out
def cot():
    """CFTC weekly positioning. Financial futures (TFF): leveraged funds and asset managers. Commodities (disaggregated): managed money."""
    rows = {}
    spec = [("gpe5-46if", "NASDAQ-100 Consolidated", "lev_money", "asset_mgr"), ("gpe5-46if", "S&P 500 Consolidated", "lev_money", "asset_mgr"), ("gpe5-46if", "UST 10Y NOTE", "lev_money", "asset_mgr"),
            ("gpe5-46if", "VIX FUTURES", "lev_money", "asset_mgr"), ("72hh-3qpy", "CRUDE OIL, LIGHT SWEET-WTI", "m_money", "prod_merc"), ("72hh-3qpy", "GOLD", "m_money", "prod_merc")]
    for ds, name, a, b in spec:
        try:
            q = {"$limit": 160, "$order": "report_date_as_yyyy_mm_dd DESC", "$where": f"upper(contract_market_name) like '{name.upper()}%'"}
            d = get(f"https://publicreporting.cftc.gov/resource/{ds}.json?" + urllib.parse.urlencode(q))
            if not d: continue
            df = pd.DataFrame(d); mk = df.market_and_exchange_names.mode()[0]; df = df[df.market_and_exchange_names == mk].copy()
            def col(prefix, side):
                c = [k for k in df.columns if k.startswith(prefix + "_positions_" + side)]; return pd.to_numeric(df[c[0]], errors="coerce") if c else None
            la, sa, lb, sb, oi = col(a, "long"), col(a, "short"), col(b, "long"), col(b, "short"), pd.to_numeric(df.get("open_interest_all"), errors="coerce")
            if la is None or sa is None: continue
            net = (la - sa).values; netb = (lb - sb).values if lb is not None else None
            def word(x, r):
                if r >= 90: return "net LONG, the most long in 3 years" if x > 0 else "net SHORT, but the least short in 3 years"
                if r <= 10: return "net SHORT, the most short in 3 years" if x < 0 else "net LONG, but the least long in 3 years"
                return ("net LONG" if x > 0 else "net SHORT") + ", middle of its 3 year range"
            rows[name] = {"report_date": df.report_date_as_yyyy_mm_dd.iloc[0][:10], f"{a}_net": int(net[0]), f"{a}_net_change_1w": int(net[0] - net[1]), f"{a}_net_pct_of_oi": round(float(net[0] / oi.iloc[0] * 100), 1),
                          f"{a}_net_rank_3y_pct": round(float((net <= net[0]).mean() * 100)), f"{a}_reading": word(net[0], (net <= net[0]).mean() * 100),
                          **({f"{b}_net": int(netb[0]), f"{b}_net_rank_3y_pct": round(float((netb <= netb[0]).mean() * 100)), f"{b}_reading": word(netb[0], (netb <= netb[0]).mean() * 100)} if netb is not None else {}),
                          "groups": {"lev_money": "leveraged funds (hedge funds)", "asset_mgr": "asset managers", "m_money": "managed money (funds)", "prod_merc": "producers and merchants (hedgers)"}}
        except Exception as e: rows[name] = {"error": type(e).__name__}
    return rows
def crypto():
    out = {}
    for s in ("BTCUSDT", "ETHUSDT"):
        try:
            p = get(f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={s}"); oi = get(f"https://fapi.binance.com/futures/data/openInterestHist?symbol={s}&period=1d&limit=8")
            top = get(f"https://fapi.binance.com/futures/data/topLongShortPositionRatio?symbol={s}&period=1d&limit=8"); glob = get(f"https://fapi.binance.com/futures/data/globalLongShortAccountRatio?symbol={s}&period=1d&limit=8")
            o = [float(x["sumOpenInterestValue"]) for x in oi]
            out[s] = {"funding_rate_8h_pct": round(float(p["lastFundingRate"]) * 100, 4), "open_interest_usd_bn": round(o[-1] / 1e9, 2), "open_interest_change_7d_pct": round((o[-1] / o[0] - 1) * 100, 1),
                      "top_traders_long_short": float(top[-1]["longShortRatio"]), "top_traders_long_short_7d_ago": float(top[0]["longShortRatio"]), "all_accounts_long_short": float(glob[-1]["longShortRatio"])}
        except Exception as e: out[s] = {"error": type(e).__name__}
    return out
def prediction_markets():
    out = []
    try:
        for kw in ("Fed", "recession", "rate cut", "inflation"):
            d = get("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode({"limit": 100, "active": "true", "closed": "false", "order": "volume24hr", "ascending": "false"}))
            for m in d:
                q = m.get("question", "")
                if kw.lower() in q.lower() and q not in [x["question"] for x in out]:
                    try: pr = json.loads(m.get("outcomePrices") or "[]"); oc = json.loads(m.get("outcomes") or "[]")
                    except Exception: pr, oc = [], []
                    out.append({"question": q[:160], "odds": dict(zip(oc, [round(float(x), 3) for x in pr])), "volume_24h": round(float(m.get("volume24hr") or 0)), "ends": (m.get("endDate") or "")[:10]})
            if len(out) >= 10: break
    except Exception as e: out.append({"error": type(e).__name__})
    return out[:10]
def insiders():
    p = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program/desk/INSIDER_FEED.md"
    try: return open(p).read()[:2500]
    except Exception: return "insider feed not available"

RSS = {"CNBC top news": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "CNBC markets": "https://www.cnbc.com/id/15839069/device/rss/rss.html", "CNBC economy": "https://www.cnbc.com/id/20910258/device/rss/rss.html",
       "Yahoo Finance": "https://finance.yahoo.com/news/rssindex", "MarketWatch top": "https://feeds.content.dowjones.io/public/rss/mw_topstories", "Federal Reserve press": "https://www.federalreserve.gov/feeds/press_all.xml",
       "Investing.com news": "https://www.investing.com/rss/news_25.rss", "CoinDesk": "https://www.coindesk.com/arc/outboundfeeds/rss/"}
FIN = re.compile(r"stock|market|fed|rate|inflation|cpi|yield|bond|treasury|oil|opec|gold|bitcoin|crypto|nasdaq|s&p|dow|kospi|nikkei|chip|semiconductor|nvidia|ai |earnings|tariff|china|dollar|recession|jobs|payroll|bank|trade|economy|investor|selloff|rally|futures|volatil", re.I)
def rss(max_age_h=36, per_feed=25):
    import xml.etree.ElementTree as ET
    from email.utils import parsedate_to_datetime
    from datetime import datetime, timezone, timedelta
    out, now = [], datetime.now(timezone.utc)
    for src, url in RSS.items():
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 edge-desk-research"}), timeout=15) as x: root = ET.fromstring(x.read())
        except Exception: continue
        for it in root.iter("item"):
            t = (it.findtext("title") or "").strip(); d = it.findtext("pubDate") or ""
            try: age = (now - parsedate_to_datetime(d)).total_seconds() / 3600
            except Exception: age = 0
            if t and age <= max_age_h: out.append({"title": t[:200], "snippet": re.sub("<[^>]+>", "", it.findtext("description") or "")[:240], "source": src, "url": it.findtext("link") or "", "published": d})
            if sum(1 for o in out if o["source"] == src) >= per_feed: break
    return out
def all_news(limit=70):
    items = rss() + news(); seen, keep = set(), []
    for x in items:
        k = re.sub(r"\W+", "", x["title"].lower())[:60]
        if k in seen or not FIN.search(x["title"] + " " + x.get("snippet", "")): continue
        seen.add(k); keep.append(x)
    for i, x in enumerate(keep[:limit]): x["id"] = f"N{i+1}"
    return keep[:limit]
