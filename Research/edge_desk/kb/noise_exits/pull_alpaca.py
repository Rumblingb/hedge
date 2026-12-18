"""Pull 5 minute bars from Alpaca's market data API (read only). Keys from the environment, never printed."""
import os, sys, json, time, urllib.request, urllib.parse, pandas as pd
K, S = os.environ["APCA_API_KEY_ID"], os.environ["APCA_API_SECRET_KEY"]; OUT = "/Users/brain/data/research/edge_desk_kb/noise_exits/alpaca_bars/"
def pull(sym, start="2021-01-04T00:00:00Z", end="2026-10-10T00:00:00Z", feed="sip"):
    rows, tok = [], None
    while True:
        q = dict(timeframe="5Min", start=start, end=end, limit=10000, adjustment="split", feed=feed)
        if tok: q["page_token"] = tok
        req = urllib.request.Request(f"https://data.alpaca.markets/v2/stocks/{sym}/bars?" + urllib.parse.urlencode(q), headers={"APCA-API-KEY-ID": K, "APCA-API-SECRET-KEY": S})
        for attempt in range(5):
            try: d = json.loads(urllib.request.urlopen(req, timeout=60).read()); break
            except Exception as e:
                if attempt == 4: raise
                time.sleep(3 + 5 * attempt)
        rows += d.get("bars") or []; tok = d.get("next_page_token")
        if not tok: break
        time.sleep(0.35)
    x = pd.DataFrame(rows).rename(columns={"t": "ts", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"}); x["ts"] = pd.to_datetime(x["ts"], utc=True)
    x[["ts", "open", "high", "low", "close", "volume"]].to_parquet(OUT + f"{sym}_5m.parquet"); return len(x), x.ts.min(), x.ts.max()
for s in sys.argv[1:]:
    if os.path.exists(OUT + f"{s}_5m.parquet"): print(s, "cached"); continue
    try: print(s, *pull(s), flush=True)
    except Exception as e: print(s, "FAILED", type(e).__name__, str(e)[:150], flush=True)
