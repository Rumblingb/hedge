"""Confidence gate: how sure are we that an edge makes money, and is that above 85%?

Two different things people call "confidence":
  1. WIN RATE: the chance a single trade wins. High win rate is NOT the goal (short options win 90% and blow up).
  2. EDGE CONFIDENCE: the chance the edge's true average profit per trade is above zero after costs.
The gate uses (2). For each edge:
  - per trade (active day) returns from algo/data/edges_raw.parquet
  - the backtest mean is haircut by 50% (backtests overstate), its standard error from the sample
  - live paper results, when they exist, are added with full weight
  - P(true mean > 0) from the normal approximation
An edge may trade only if P >= 0.85 AND its BOOK status allows it. Run: python3 -m algo.confidence
"""
from __future__ import annotations
import os, json, math
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "algo", "data")
GATE = 0.85
HAIRCUT = 0.5
# BOOK status (desk/BOOK.md) -> may it trade on paper?
STATUS = {"NOISE_NQ": "PAPER", "ODTE_QQQ": "WATCH", "IBS_QQQ": "CANDIDATE", "BTC_TREND": "CANDIDATE",
          "ON_GLD": "OFF", "ON_SLV": "OFF", "NOISE_ES": "OFF"}
ALLOWED = {"PAPER", "CANDIDATE"}


def ncdf(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def edge_confidence(x: pd.Series, live: pd.Series | None = None):
    x = x.dropna(); x = x[x != 0]
    n = len(x); mu = x.mean() * HAIRCUT; se = x.std() / math.sqrt(n)
    if live is not None and len(live) > 0:
        nl = len(live); w = n / (n + nl)
        mu = w * mu + (1 - w) * live.mean(); se = math.sqrt((w * se) ** 2 + ((1 - w) * live.std() / math.sqrt(nl)) ** 2)
    return {"trades or active days": n, "win rate %": round(100 * (x > 0).mean(), 1),
            "haircut mean / sd": round(mu / x.std(), 4), "P(edge > 0)": round(ncdf(mu / se), 3)}


def table():
    raw = pd.read_parquet(os.path.join(DATA, "edges_raw.parquet"))
    rows = []
    for k in raw:
        if k == "SPY_HOLD": continue
        c = edge_confidence(raw[k])
        c.update({"edge": k, "book status": STATUS.get(k, "?")})
        c["passes 85% gate"] = bool(c["P(edge > 0)"] >= GATE and c["book status"] in ALLOWED)
        rows.append(c)
    return pd.DataFrame(rows).set_index("edge")


def allowed(edge: str) -> bool:
    t = table(); return bool(edge in t.index and t.loc[edge, "passes 85% gate"])


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    t = table(); print(t.to_string())
    json.dump(t.reset_index().to_dict("records"), open(os.path.join(DATA, "confidence.json"), "w"), indent=1)
