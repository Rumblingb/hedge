"""End to end check of dipday.tick with a fake clock and a fake broker. No network. Run: python3 test_dipday.py"""
import os, sys, json, tempfile, importlib
from datetime import datetime, date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("APCA_API_KEY_ID", "test"); os.environ.setdefault("APCA_API_SECRET_KEY", "test")
import dipday as D
tmp = tempfile.mkdtemp(); D.LEDGER, D.STATE, D.LOG, D.SHEET_DIR = [os.path.join(tmp, x) for x in ("ledger.csv", "state.json", "runner.log", "sheets")]
NOW = {"t": None}
class FakeDT(datetime):
    @classmethod
    def now(cls, tz=None): return NOW["t"].astimezone(tz) if tz else NOW["t"]
D.datetime = FakeDT
SESS = {"2026-10-16", "2026-10-19"}; orders = {}
def bars(sym):   # a falling week so QQQ signals on 16 Oct; 19 Oct bar has open 700, close 707
    b = [(date(2026, 10, d), 720 - 3 * i, 722 - 3 * i, 712 - 3 * i, 714 - 3 * i) for i, d in enumerate((5, 6, 7, 8, 9, 12, 13, 14, 15))] + [(date(2026, 10, 16), 690, 691, 685, 686)]
    if NOW["t"].date() >= date(2026, 10, 19): b.append((date(2026, 10, 19), 700, 709, 699, 707))
    return b if sym == "QQQ" else [(x[0], 100, 101, 99, 100.9) for x in b]
def fake_req(method, base, path, params=None, body=None):
    if path == "/v2/clock": return {"is_open": False, "next_open": "x"}
    if path == "/v2/calendar":
        s, e = params["start"], params["end"]; return [{"date": d} for d in sorted(SESS) if s <= d <= e]
    if path == "/v2/account": return {"equity": "100000"}
    if path.startswith("/v2/stocks/"): sym = path.split("/")[3]; return {"bars": [{"t": f"{x[0]}T04:00:00Z", "o": x[1], "h": x[2], "l": x[3], "c": x[4]} for x in bars(sym)]}
    if path == "/v2/orders" and method == "POST":
        cid = body["client_order_id"]; fill = 700.4 if body["side"] == "buy" else 706.8
        orders[cid] = {"client_order_id": cid, "status": "filled", "filled_qty": body["qty"], "filled_avg_price": str(fill), "side": body["side"], "time_in_force": body["time_in_force"]}; return orders[cid]
    if path == "/v2/orders:by_client_order_id": return orders.get(params["client_order_id"], {"status": "new", "filled_qty": "0"})
    raise AssertionError(path)
D.req = fake_req
from zoneinfo import ZoneInfo; NY = ZoneInfo("America/New_York")
def at(y, mo, d, h, mi): NOW["t"] = datetime(y, mo, d, h, mi, tzinfo=NY); D.tick()
at(2026, 10, 16, 16, 25); r = D.ledger_rows(); assert len(r) == 1 and r[0]["fund"] == "QQQ" and r[0]["status"] == "entry_sent" and r[0]["entry_id"], r
assert orders[r[0]["entry_id"]]["time_in_force"] == "day"
at(2026, 10, 19, 15, 50); r = D.ledger_rows(); assert r[0]["status"] == "exit_sent" and r[0]["exit_id"], r
at(2026, 10, 19, 16, 15); r = D.ledger_rows(); assert r[0]["status"] == "closed", r
assert abs(float(r[0]["entry_slip_bp"]) - (700.4 / 700 - 1) * 1e4) < 0.1 and abs(float(r[0]["exit_slip_bp"]) - (706.8 / 707 - 1) * 1e4) < 0.1
assert float(r[0]["pnl_usd"]) > 0 and json.load(open(D.STATE))["paused"] is False
at(2026, 10, 19, 16, 30); assert len(D.ledger_rows()) == 1   # a second tick the same evening sends nothing new (signals for 19 Oct: no new signal expected beyond QQQ re-check)
print("PASS: signal -> entry order (day) -> 15:50 exit (day) -> reconciled and closed;", r[0]["ret_bp"], "bp, $", r[0]["pnl_usd"])
