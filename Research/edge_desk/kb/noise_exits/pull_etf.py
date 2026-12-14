"""Pull QQQ and SPY 5 minute bars 2021 to now from the LSE vault (small, budget checked). Read only market data."""
import sys, os, pandas as pd
from datetime import timedelta
ROOT = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
sys.path.insert(0, "/Users/brain/lse-edge"); sys.path.insert(0, ROOT)
import lse
from mf.lse_budget import check
print(check(0.05, "QQQ and SPY 5m 2021 to 2026 for the noise exits study"))
for s in ("QQQ", "SPY"):
    cur, out = "2021-01-01T00:00:00", []
    while True:
        rows = lse._get("candles", symbol=s, timeframe="5m", start=cur, end="2026-10-10T00:00:00")
        if not isinstance(rows, list) or not rows: break
        out.extend(rows)
        if len(rows) < 5000: break
        cur = (pd.Timestamp(rows[-1]["ts"]) + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S")
    d = pd.DataFrame(out); d["ts"] = pd.to_datetime(d["ts"], utc=True); d = d.drop_duplicates("ts").sort_values("ts")
    d[["ts", "open", "high", "low", "close", "volume"]].to_parquet(f"{s}_5m.parquet"); print(s, d.shape, d.ts.min(), d.ts.max())
