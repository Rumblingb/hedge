"""Topstep 100K shadow of Rajiv's own trades. Read only: no broker calls, no orders, no keys.

Inputs (either or both):
  * a TopstepX trades export CSV (Trades tab, Export), passed with --csv PATH
  * the Bill trade journal /Users/brain/hedge/.rumbling-hedge/state/trade-journal.jsonl (--journal)

What it does:
  * puts every round trip in a window, using New York time so DST gaps between the UK and
    the US are handled: OPEN = 09:30 to 10:30 ET (14:30 to 15:30 UK most of the year),
    CLOSE = 15:00 to 16:00 ET (20:00 to 21:00 UK), OUTSIDE = anything else
  * rebuilds the Combine path: day P&L, end of day balance, trailing Maximum Loss Limit,
    room left, Daily Loss Limit room, best day against the consistency target
  * writes desk/topstep/trades.csv (all trades, deduplicated) and desk/topstep/SHADOW.md

Rules are the 100K Trading Combine values from Topstep's help pages, read 30 Nov 2026.
They are inputs, not truth: check them against the account if Topstep changes them.

Run: python3 -m algo.topstep_shadow --csv ~/Downloads/trades.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, time
from pathlib import Path
from zoneinfo import ZoneInfo

ET, CT, UK, UTC = (ZoneInfo(z) for z in ("America/New_York", "America/Chicago", "Europe/London", "UTC"))
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "desk" / "topstep"
JOURNAL = Path("/Users/brain/hedge/.rumbling-hedge/state/trade-journal.jsonl")

RULES = {
    "start_balance": 100_000.0,
    "profit_target": 6_000.0,
    "mll": 3_000.0,            # trailing on end of day balance, locks at start balance
    "dll": 2_000.0,            # only if bought at checkout; --no-dll turns the check off
    "best_day_share": 0.55,    # best day at or below 55 percent of the profit target
    "max_minis": 10,           # 10 minis or 100 micros
}
POINT_VALUE = {"NQ": 20, "MNQ": 2, "ES": 50, "MES": 5, "YM": 5, "MYM": 0.5, "RTY": 50, "M2K": 5,
               "GC": 100, "MGC": 10, "CL": 1000, "MCL": 100, "SI": 5000, "SIL": 1000}
MICROS = {"MNQ", "MES", "MYM", "M2K", "MGC", "MCL", "SIL"}
WINDOWS = {"OPEN": (time(9, 30), time(10, 30)), "CLOSE": (time(15, 0), time(16, 0))}


@dataclass
class Trade:
    key: str
    symbol: str
    root: str
    side: str
    size: float
    entry_utc: str
    exit_utc: str
    entry_price: float
    exit_price: float
    pnl: float
    fees: float
    source: str
    entry_uk: str = ""
    exit_uk: str = ""
    window: str = ""
    trading_day: str = ""
    hold_min: float = 0.0
    points: float = 0.0
    mini_equiv: float = 0.0


def root_of(symbol: str) -> str:
    s = symbol.upper().replace("CON.F.US.", "")
    s = s.split(".")[0] if "." in s else s
    m = re.match(r"^(MNQ|MES|MYM|M2K|MGC|MCL|SIL|NQ|ES|YM|RTY|GC|CL|SI)", s)
    return m.group(1) if m else s[:3]


def parse_ts(value: str) -> datetime:
    v = str(value).strip()
    for fmt in ("%m/%d/%Y %H:%M:%S %z", "%m/%d/%Y %I:%M:%S %p %z", "%Y-%m-%d %H:%M:%S%z"):
        try:
            return datetime.strptime(v, fmt).astimezone(UTC)
        except ValueError:
            pass
    d = datetime.fromisoformat(v.replace("Z", "+00:00"))
    if d.tzinfo is None:
        raise ValueError(f"timestamp without a time zone: {v!r}; export with offsets or pass --csv-tz")
    return d.astimezone(UTC)


def window_of(entry: datetime) -> str:
    t = entry.astimezone(ET).time()
    for name, (a, b) in WINDOWS.items():
        if a <= t < b:
            return name
    return "OUTSIDE"


def trading_day_of(exit_: datetime) -> str:
    c = exit_.astimezone(CT)
    d = c.date() + timedelta(days=1) if c.time() >= time(17, 0) else c.date()
    return d.isoformat()


def finish(t: Trade) -> Trade:
    e, x = parse_ts(t.entry_utc), parse_ts(t.exit_utc)
    t.entry_utc, t.exit_utc = e.isoformat(), x.isoformat()
    t.entry_uk, t.exit_uk = e.astimezone(UK).strftime("%Y-%m-%d %H:%M"), x.astimezone(UK).strftime("%H:%M")
    t.window, t.trading_day = window_of(e), trading_day_of(x)
    t.hold_min = round((x - e).total_seconds() / 60, 1)
    sign = 1 if t.side == "LONG" else -1
    t.points = round(sign * (t.exit_price - t.entry_price), 2)
    t.mini_equiv = t.size / 10 if t.root in MICROS else t.size
    return t


def col(row: dict, *names: str):
    low = {k.strip().lower().replace(" ", ""): v for k, v in row.items() if k}
    for n in names:
        v = low.get(n.lower())
        if v not in (None, ""):
            return v
    return None


def num(v) -> float:
    if v in (None, ""):
        return 0.0
    s = str(v).replace("$", "").replace(",", "").strip()
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    return float(s)


def from_csv(path: Path, csv_tz: str | None) -> list[Trade]:
    out = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            sym = col(row, "ContractName", "Contract", "Symbol", "Instrument")
            ent, ext = col(row, "EnteredAt", "EntryTime", "Entered"), col(row, "ExitedAt", "ExitTime", "Exited")
            if not (sym and ent and ext):
                continue
            if csv_tz:
                z = ZoneInfo(csv_tz)
                fix = lambda v: datetime.fromisoformat(str(v).replace("/", "-")).replace(tzinfo=z).isoformat() \
                    if not re.search(r"[+-]\d\d:?\d\d$|Z$", str(v)) else v
                ent, ext = fix(ent), fix(ext)
            side_raw = str(col(row, "Type", "Side", "Direction") or "").upper()
            side = "LONG" if side_raw.startswith(("L", "B")) else "SHORT"
            fees = num(col(row, "Fees")) + num(col(row, "Commissions"))
            tid = col(row, "Id", "TradeId") or f"{sym}-{ent}"
            out.append(finish(Trade(key=f"csv:{tid}", symbol=sym, root=root_of(sym), side=side,
                                    size=num(col(row, "Size", "Qty", "Quantity")), entry_utc=ent, exit_utc=ext,
                                    entry_price=num(col(row, "EntryPrice")), exit_price=num(col(row, "ExitPrice")),
                                    pnl=num(col(row, "PnL", "P&L", "ProfitAndLoss")), fees=fees, source=path.name)))
    return out


def from_journal(path: Path) -> list[Trade]:
    out = []
    if not path.exists():
        return out
    for line in path.read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not all(k in r for k in ("trade_id", "symbol", "direction", "entry_ts", "exit_ts", "pnl_dollars")):
            continue  # older journal shapes without a full round trip
        out.append(finish(Trade(key=f"journal:{r['trade_id']}", symbol=r["symbol"], root=root_of(r["symbol"]),
                                side=r["direction"], size=float(r["size"]), entry_utc=r["entry_ts"],
                                exit_utc=r["exit_ts"], entry_price=float(r["entry_price"]),
                                exit_price=float(r["exit_price"]), pnl=float(r["pnl_dollars"]), fees=0.0,
                                source=f"journal acct {r.get('account_id')}")))
    return out


def combine_path(trades: list[Trade], dll_on: bool) -> list[dict]:
    """Day by day Combine state. P&L is net of fees when the export gives fees."""
    days: dict[str, float] = {}
    for t in trades:
        days[t.trading_day] = days.get(t.trading_day, 0.0) + t.pnl - t.fees
    bal, peak_eod, rows = RULES["start_balance"], RULES["start_balance"], []
    for d in sorted(days):
        floor = min(peak_eod - RULES["mll"], RULES["start_balance"])
        pnl = days[d]
        bal += pnl
        peak_eod = max(peak_eod, bal)
        rows.append({"day": d, "pnl": round(pnl, 2), "eod_balance": round(bal, 2), "mll_floor_today": round(floor, 2),
                     "room_to_mll": round(bal - floor, 2),
                     "dll_breach": bool(dll_on and pnl <= -RULES["dll"]), "mll_breach": bal <= floor})
    return rows


def summarise(trades: list[Trade]) -> dict:
    s = {}
    for w in ("OPEN", "CLOSE", "OUTSIDE"):
        g = [t for t in trades if t.window == w]
        net = [t.pnl - t.fees for t in g]
        wins = [x for x in net if x > 0]
        losses = [x for x in net if x <= 0]
        s[w] = {"trades": len(g), "net": round(sum(net), 2),
                "win_rate": round(len(wins) / len(g), 3) if g else None,
                "avg_win": round(sum(wins) / len(wins), 2) if wins else None,
                "avg_loss": round(sum(losses) / len(losses), 2) if losses else None,
                "avg_hold_min": round(sum(t.hold_min for t in g) / len(g), 1) if g else None,
                "max_mini_equiv": max((t.mini_equiv for t in g), default=0)}
    return s


def write_outputs(trades: list[Trade], dll_on: bool) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUT_DIR / "trades.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(trades[0]).keys()) if trades else ["key"])
        w.writeheader()
        for t in trades:
            w.writerow(asdict(t))
    path, summ = combine_path(trades, dll_on), summarise(trades)
    total = sum(r["pnl"] for r in path)
    best = max((r["pnl"] for r in path), default=0.0)
    cap = RULES["best_day_share"] * RULES["profit_target"]
    L = [f"# Topstep 100K shadow, written {datetime.now(UK):%a %d %b %Y %H:%M} UK", "",
         "Read only. Built from Rajiv's own trades. Nothing here sends an order.", "",
         f"Trades: {len(trades)} from {', '.join(sorted({t.source for t in trades})) or 'none'}.", "",
         "## Combine progress (rules as read 30 Nov 2026)", ""]
    if path:
        last = path[-1]
        L += [f"* Net P&L {total:+,.2f} of the {RULES['profit_target']:,.0f} target ({total / RULES['profit_target']:.0%}).",
              f"* End of day balance {last['eod_balance']:,.2f}. Room to the trailing loss limit {last['room_to_mll']:,.2f}.",
              f"* Best day {best:+,.2f}. Consistency cap {cap:,.0f}: {'OK' if best <= cap else 'OVER, target rises'}.",
              f"* Daily loss limit check {'on' if dll_on else 'off'}: breaches on {sum(r['dll_breach'] for r in path)} days.",
              f"* Trading days {len(path)} (minimum 2).", ""]
    L += ["## By window (New York time, UK times shown for most of the year)", "",
          "| window | trades | net $ | win rate | avg win | avg loss | avg hold min | max size (minis) |",
          "|---|---|---|---|---|---|---|---|"]
    for wname, label in (("OPEN", "OPEN 14:30 to 15:30 UK"), ("CLOSE", "CLOSE 20:00 to 21:00 UK"), ("OUTSIDE", "OUTSIDE")):
        r = summ[wname]
        L.append(f"| {label} | {r['trades']} | {r['net']:+,.2f} | {r['win_rate'] if r['win_rate'] is not None else ''} | "
                 f"{r['avg_win'] or ''} | {r['avg_loss'] or ''} | {r['avg_hold_min'] or ''} | {r['max_mini_equiv']} |")
    L += ["", "## Days", "", "| day | P&L | EOD balance | loss floor | room | flags |", "|---|---|---|---|---|---|"]
    for r in path:
        flags = " ".join(x for x, on in (("DLL", r["dll_breach"]), ("MLL", r["mll_breach"])) if on)
        L.append(f"| {r['day']} | {r['pnl']:+,.2f} | {r['eod_balance']:,.2f} | {r['mll_floor_today']:,.2f} | {r['room_to_mll']:,.2f} | {flags} |")
    L += ["", "## Trades", "", "| entry UK | exit UK | window | contract | side | size | points | net $ | hold min |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t in sorted(trades, key=lambda t: t.entry_utc):
        L.append(f"| {t.entry_uk} | {t.exit_uk} | {t.window} | {t.root} | {t.side} | {t.size:g} | {t.points:+g} | "
                 f"{t.pnl - t.fees:+,.2f} | {t.hold_min} |")
    out = OUT_DIR / "SHADOW.md"
    out.write_text("\n".join(L) + "\n")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", type=Path, action="append", default=[])
    ap.add_argument("--csv-tz", default=None, help="time zone of naive CSV timestamps, e.g. America/Chicago")
    ap.add_argument("--journal", action="store_true", help="also read the Bill trade journal")
    ap.add_argument("--account", default=None, help="keep only journal rows from this account id")
    ap.add_argument("--no-dll", action="store_true", help="the Combine was bought without the Daily Loss Limit")
    a = ap.parse_args(argv)
    trades = [t for p in a.csv for t in from_csv(p, a.csv_tz)]
    if a.journal:
        j = from_journal(JOURNAL)
        if a.account:
            j = [t for t in j if t.source.endswith(str(a.account))]
        trades += j
    seen, uniq = set(), []
    for t in sorted(trades, key=lambda t: t.entry_utc):
        if t.key not in seen:
            seen.add(t.key)
            uniq.append(t)
    out = write_outputs(uniq, dll_on=not a.no_dll)
    print(f"{len(uniq)} trades -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
