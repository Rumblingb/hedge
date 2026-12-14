"""Minute bars for the intraday paper rules: London Strategic Edge vault first, Yahoo to fill holes or as the fallback.

Data version lse_vault_v1 (11 Oct 2026, approved by Rajiv). Why: Yahoo NQ=F bars are 10 to 15 minutes delayed and carry bad
candles; the vault is live and matches Yahoo where both exist (1 minute return correlation 0.998, same bar open stamps).
But the vault's NQ.F and ES.F bars have holes on about half of recent sessions, so missing minutes are filled from Yahoo.

Labels written on every outcome so old and new paper results can be told apart:
  lse_vault_v1          vault bars, holes filled from Yahoo where the two agree
  lse_vault_v1_nofill   vault bars only (Yahoo was not available)
  yahoo_delayed         Yahoo only (the vault was not available): the old data version
On a UTC day where the two sources disagree (median gap above 2 points on shared minutes, for example a contract roll) they
are never mixed: that day comes from the source with more bars.

Read only market data. No orders, no broker. The key is loaded from the environment by /Users/brain/lse-edge/lse.py.
"""
from __future__ import annotations
import os, sys
from datetime import datetime, timedelta, timezone
import pandas as pd

UTC = timezone.utc
VAULT, VAULT_NOFILL, YAHOO = "lse_vault_v1", "lse_vault_v1_nofill", "yahoo_delayed"
VAULT_SYMBOL = {"NQ=F": "NQ.F", "ES=F": "ES.F"}
MAX_GAP_PTS = 2.0
COLS = ["Open", "High", "Low", "Close", "Volume"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def vault_minutes(symbol: str, days: int, now: datetime | None = None) -> pd.DataFrame:
    """1 minute bars from the vault for the last `days` days, UTC index, columns Open High Low Close Volume."""
    sys.path.insert(0, "/Users/brain/lse-edge"); sys.path.insert(0, ROOT)
    import lse
    from mf.lse_budget import check
    check(0.01, f"lse_feed {symbol} 1m, {days} days")
    now = now or datetime.now(UTC); cur = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S"); end = (now + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%S"); out = []
    while True:
        rows = lse._get("candles", symbol=symbol, timeframe="1m", start=cur, end=end)
        if not isinstance(rows, list) or not rows: break
        out.extend(rows)
        if len(rows) < 5000: break
        cur = (pd.Timestamp(rows[-1]["ts"]) + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%S")
    if not out: raise ValueError(f"vault returned no 1m bars for {symbol}")
    d = pd.DataFrame(out); d.index = pd.to_datetime(d["ts"], utc=True)
    d = d[~d.index.duplicated()].sort_index().rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"})
    return d[COLS].astype(float)


def _norm(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy(); d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
    if "ts" in d.columns: d.index = pd.to_datetime(d["ts"], utc=True)
    d = d.rename(columns={c: str(c).capitalize() for c in d.columns})
    ix = pd.DatetimeIndex(d.index); d.index = ix.tz_localize("UTC") if ix.tz is None else ix.tz_convert("UTC")
    if "Volume" not in d.columns: d["Volume"] = float("nan")
    return d[~d.index.duplicated()].sort_index()[COLS].dropna(subset=["Open", "High", "Low", "Close"])


def merge(vault: pd.DataFrame | None, yahoo: pd.DataFrame | None) -> tuple:
    """Vault bars first, Yahoo for the minutes the vault lacks. Returns (frame, label, info)."""
    v = _norm(vault) if vault is not None and len(vault) else None; y = _norm(yahoo) if yahoo is not None and len(yahoo) else None
    if v is None and y is None: raise ValueError("no minute data from the vault or from Yahoo")
    if v is None: return y, YAHOO, {"vault_bars": 0, "yahoo_fill": len(y), "days_not_mixed": 0}
    if y is None: return v, VAULT_NOFILL, {"vault_bars": len(v), "yahoo_fill": 0, "days_not_mixed": 0}
    parts, fill, split = [], 0, 0
    for day in sorted(set(v.index.date) | set(y.index.date)):
        a, b = v[v.index.date == day], y[y.index.date == day]; both = a.index.intersection(b.index)
        if len(both) >= 30 and float((a.loc[both, "Close"] - b.loc[both, "Close"]).abs().median()) > MAX_GAP_PTS:
            parts.append(a if len(a) >= len(b) else b); split += 1; continue
        extra = b[~b.index.isin(a.index)]; fill += len(extra); parts.append(pd.concat([a, extra]))
    return pd.concat(parts).sort_index(), VAULT, {"vault_bars": len(v), "yahoo_fill": fill, "days_not_mixed": split}


def minutes(yahoo_symbol: str, days: int, yahoo_fetch, vault_fetch=vault_minutes) -> tuple:
    """(frame, label, info) for one futures symbol. `yahoo_fetch()` is the rule's old Yahoo reader; either source may fail."""
    v = y = None; err = {}
    try: v = vault_fetch(VAULT_SYMBOL[yahoo_symbol], days)
    except Exception as e: err["vault"] = type(e).__name__
    try: y = yahoo_fetch()
    except Exception as e: err["yahoo"] = type(e).__name__
    df, label, info = merge(v, y); info.update(err)
    return df, label, info
