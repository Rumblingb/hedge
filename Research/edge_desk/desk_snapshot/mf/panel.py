"""Daily futures panel for a medium frequency book, 2000 to 2025.

Source: hedge/data/free/30yr-cross-asset-market-data.csv (Yahoo front month and
index series). Every market below is a CME Group product that Topstep lists, so
the universe matches the constraint, even though Topstep itself cannot hold it
overnight.

KNOWN DATA DEFECTS AND HOW THEY ARE HANDLED
  1  Front month series are NOT back adjusted. When the front contract rolls,
     the series jumps to the next contract's price, and that jump is not a
     return anyone earned. Days whose move exceeds 4 trailing standard
     deviations are zeroed in the P&L series and counted. A raw variant is kept
     so any result that depends on this choice can be seen.
  2  The equity series are CASH indices. A future earns the index price return
     plus dividends minus the cash rate, so the index return is adjusted by
     (dividend yield minus T bill yield) per day.
  3  "Soybeans" in the source file is soybean OIL (ZL), priced in cents per
     pound. It is labelled ZL here.
  4  The Nasdaq column is the Composite, not the Nasdaq 100. Returns are
     used as an NQ proxy; correlation between the two is very high but not 1.
  5  Treasury futures are synthesised from the yield series:
       daily excess return = (yield minus bill) / 252 minus duration x change in yield
     This ignores the cheapest to deliver switch and the futures basis.
  6  FX series are spot. Futures also earn the interest rate gap, which is not
     in this file, so FX carry is not modelled.
"""
from __future__ import annotations
import os
from dataclasses import dataclass
import numpy as np
import pandas as pd

SRC = "/Users/brain/hedge/data/free/30yr-cross-asset-market-data.csv"


@dataclass(frozen=True)
class Spec:
    sym: str
    col: str
    sector: str
    mult: float            # USD per 1.0 price unit, FULL contract
    micro_mult: float | None   # USD per 1.0 price unit, MICRO contract, if one exists
    rt_cost: float         # round turn per full contract incl. one tick slip, USD
    rt_cost_micro: float | None
    kind: str = "price"    # price | yield
    duration: float = 0.0  # for synthetic bond futures
    div_yield: float = 0.0  # for equity index futures


# multipliers from CME contract specs; costs = commission + fees + one tick
SPECS = [
    Spec("ES", "S&P500", "equity", 50, 5, 3.78 + 12.5, 1.22 + 1.25, div_yield=0.018),
    Spec("NQ", "Nasdaq", "equity", 20, 2, 3.78 + 5.0, 1.22 + 0.50, div_yield=0.008),
    Spec("YM", "Dow Jones", "equity", 5, 0.5, 3.78 + 5.0, 1.22 + 0.50, div_yield=0.020),
    Spec("GC", "Gold", "metal", 100, 10, 4.32 + 10.0, 1.92 + 1.0),
    Spec("SI", "Silver", "metal", 5000, 1000, 4.32 + 25.0, 1.92 + 5.0),
    Spec("HG", "Copper", "metal", 25000, 2500, 4.32 + 12.5, 1.92 + 1.25),
    Spec("PL", "Platinum", "metal", 50, None, 4.32 + 5.0, None),
    Spec("CL", "Crude Oil-WTI", "energy", 1000, 100, 4.02 + 10.0, 1.52 + 1.0),
    Spec("NG", "Natural Gas", "energy", 10000, 1000, 4.02 + 10.0, 1.52 + 1.0),
    Spec("HO", "Heating Oil", "energy", 42000, None, 4.02 + 4.2, None),
    Spec("ZC", "Corn", "ag", 50, 5, 4.20 + 12.5, 1.70 + 1.25),
    Spec("ZL", "Soybeans", "ag", 600, 60, 4.20 + 6.0, 1.70 + 0.6),
    Spec("ZW", "Wheat", "ag", 50, 5, 4.20 + 12.5, 1.70 + 1.25),
    Spec("LE", "Live Cattle", "ag", 400, None, 4.20 + 10.0, None),
    Spec("6E", "Euro Currency Index", "fx", 1250, 125, 4.22 + 6.25, 1.72 + 1.25),
    Spec("6J", "Japanese Yen", "fx", 1250, 125, 4.22 + 6.25, 1.72 + 1.25),
    Spec("ZF", "T-Note 5 Years", "rates", 100000, None, 3.50 + 7.8, None, "yield", 4.2),
    Spec("ZN", "T-Note 10 Years", "rates", 100000, None, 3.50 + 15.6, None, "yield", 6.5),
    Spec("ZB", "T-Bond 30 Years", "rates", 100000, None, 3.50 + 31.25, None, "yield", 13.0),
]
BY = {s.sym: s for s in SPECS}


def _raw() -> pd.DataFrame:
    """Weekdays only.

    DEFECT FIXED: the source carries crypto, so it has Saturday and Sunday rows
    that are blank for every futures market. Differencing across them made every
    Monday's previous price a blank Sunday, so every Monday P&L was dropped. That
    erased all weekend gap risk from every backtest, which is the single risk a
    12 to 15 day holder cannot avoid. It is also why 20 April 2020 vanished while
    the next day's rebound counted.
    """
    d = pd.read_csv(SRC, parse_dates=["Date"]).set_index("Date").sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d[d.index.dayofweek < 5]


def build(contango_haircut: float = 0.04, start="2000-01-01", end="2025-12-31"):
    """Return (px, pnl_full, ret, aux, info).

    px        price level per market (yield for rates)
    pnl_full  daily USD P&L of ONE full contract held long
    ret       the same P&L as a fraction of the prior day's contract notional

    DEFECTS FIXED 23 September 2026
      * The first version zeroed every day beyond 4 trailing sigma as a
        "roll jump". That discarded genuine crash days (2008, April 2020) and
        inflated long only crude to +21 percent a year. Typical contango roll
        jumps in crude are SMALLER than one daily sigma, so a size filter can
        never find them. No outlier is removed now.
      * The first version dropped non positive prices, which silently deleted
        20 April 2020 when WTI settled at minus 37.63. P&L now comes from
        price DIFFERENCES in dollars, so that day costs a long holder what it
        really cost.

    HOW ROLL YIELD IS HANDLED. An unadjusted front month series moves like
    spot, because the roll jump adds back the roll yield the holder actually
    paid. So futures excess return = spot like return minus financing minus
    extra roll cost. Every commodity return has the T bill yield deducted, and
    energy and live cattle, which sit in contango most of the time, have an
    extra `contango_haircut` a year deducted. This is an assumption, stated,
    with a switch to test sensitivity. Shorts gain what longs lose.
    """
    raw = _raw()
    bill = raw["T-Bill 13 Week"].ffill() / 100.0
    px, pnl, ret, info = {}, {}, {}, []
    for s in SPECS:
        x = raw[s.col].astype(float)
        if s.kind == "yield":
            y = x.ffill() / 100.0
            r = (y.shift(1) - bill.shift(1)) / 252.0 - s.duration * y.diff()
            p_usd = r * s.mult
            level = y
        else:
            # difference against the LAST TRADED price, never against a blank row
            xs = x.dropna()
            prev = xs.shift(1).reindex(x.index)
            p_usd = (x - prev) * s.mult
            notional = (prev.abs() * s.mult).replace(0, np.nan)
            drag = 0.0
            if s.sector == "equity":
                drag = (bill.shift(1) - s.div_yield) / 252.0
            elif s.sector in ("metal", "energy", "ag"):
                drag = bill.shift(1) / 252.0
                if s.sym in ("CL", "HO", "NG", "LE"):
                    drag = drag + contango_haircut / 252.0
            p_usd = p_usd - drag * notional
            r = p_usd / notional
            level = x
        px[s.sym], pnl[s.sym], ret[s.sym] = level, p_usd, r
        info.append({"sym": s.sym, "sector": s.sector,
                     "first": level.first_valid_index(), "n": int(level.notna().sum()),
                     "neg_price_days": int((level <= 0).sum()) if s.kind == "price" else 0,
                     "ann_vol_pct": float(r.std() * np.sqrt(252) * 100),
                     "usd_vol_per_contract_day": float(p_usd.std())})
    px, pnl, ret = (pd.DataFrame(v).loc[start:end] for v in (px, pnl, ret))
    aux = pd.DataFrame({
        "vix": raw["CBOE Volitility"], "bill": bill * 100,
        "y5": raw["T-Note 5 Years"], "y10": raw["T-Note 10 Years"],
        "y30": raw["T-Bond 30 Years"], "dxy": raw["US Dollar"],
        "spx": raw["S&P500"]}).loc[start:end].ffill()
    return px, pnl, ret, aux, pd.DataFrame(info)


def load_cot(path: str) -> pd.DataFrame:
    """COT with the publication lag applied.

    Positions are as of Tuesday, released Friday 15:30 Eastern. The first
    session that can act on them is the next Monday, so each row is stamped
    `usable` = report date + 6 calendar days. Anything using COT must join on
    `usable`, never on the report date.
    """
    c = pd.read_parquet(path)
    c["date"] = pd.to_datetime(c["date"])
    c["usable"] = c["date"] + pd.Timedelta(days=6)
    return c.sort_values(["symbol", "date"])
