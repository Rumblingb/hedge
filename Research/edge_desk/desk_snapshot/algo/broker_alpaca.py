"""Alpaca PAPER broker adapter. Standard library only. Keys come from the environment only
(ALPACA_API_KEY / ALPACA_SECRET_KEY, or APCA_API_KEY_ID / APCA_API_SECRET_KEY). Never prints keys.

Phase 1 is read only. All write transports and submit refuse even when ARMED
exists. Read calls are limited to the fixed paper and data hosts.
"""
from __future__ import annotations
import json, os, time, urllib.request, urllib.error
from algo.log import write
from algo.brokers.base import OrderRefused

PAPER = "https://paper-api.alpaca.markets"
DATA = "https://data.alpaca.markets"


class NoKeys(RuntimeError):
    pass


def _keys():
    k = os.environ.get("ALPACA_API_KEY") or os.environ.get("APCA_API_KEY_ID")
    s = os.environ.get("ALPACA_SECRET_KEY") or os.environ.get("APCA_API_SECRET_KEY")
    if not k or not s:
        raise NoKeys("Alpaca keys are not in the environment")
    return k, s


class AlpacaPaper:
    def __init__(self):
        self.k, self.s = _keys()
        assert PAPER.startswith("https://paper-api."), "paper only"

    def _req(self, method, path, body=None, base=PAPER):
        if method != "GET" or body is not None:
            raise OrderRefused(["Phase 1 research: Alpaca write transports disabled"])
        if base not in (PAPER, DATA) or not isinstance(path, str) or not path.startswith("/") or path.startswith("//"):
            raise OrderRefused(["Alpaca read host or path not allowed"])
        url = base + path
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "APCA-API-KEY-ID": self.k, "APCA-API-SECRET-KEY": self.s, "Content-Type": "application/json"})
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                out = json.loads(r.read() or b"null"); code = r.status
        except urllib.error.HTTPError as e:
            out = {"error": e.read().decode()[:300]}; code = e.code
        ms = round((time.perf_counter() - t0) * 1000, 1)
        write({"step": "alpaca.http", "method": method, "path": path.split("?")[0], "code": code, "ms": ms})
        if code >= 400:
            raise RuntimeError(f"Alpaca {method} {path.split('?')[0]} -> {code}: {out}")
        return out

    def account(self): return self._req("GET", "/v2/account")
    def clock(self): return self._req("GET", "/v2/clock")
    def positions(self): return self._req("GET", "/v2/positions")
    def orders(self, status="open"):
        """All orders with this status, paged backwards by submitted time (500 per page), not just the first page."""
        out, until, seen = [], None, set()
        for _ in range(200):                                   # hard stop: 100,000 orders
            q = f"/v2/orders?status={status}&limit=500&direction=desc" + (f"&until={until}" if until else "")
            page = self._req("GET", q)
            new = [o for o in page if o["id"] not in seen]
            if not new: break
            out += new; seen.update(o["id"] for o in new)
            if len(page) < 500: break
            until = min(o["submitted_at"] for o in page)
        return out

    def submit(self, symbol, side, qty=None, notional=None, tif="day", type_="market", client_order_id=None):
        raise OrderRefused(["Phase 1 research: Alpaca submit disabled"])

    def latest_trade(self, symbol, feed="iex"):
        return self._req("GET", f"/v2/stocks/{symbol}/trades/latest?feed={feed}", base=DATA)
