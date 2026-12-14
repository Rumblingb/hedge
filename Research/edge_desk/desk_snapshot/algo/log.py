"""Structured step logging for the living algo.

Every step writes one JSON line to algo/logs/YYYYMMDD.jsonl with start, end, duration (ms),
status and a short summary. Use:

    from algo.log import step
    with step("edges.build", n_edges=7) as s:
        ...
        s["rows"] = len(df)          # anything added to s is logged
"""
from __future__ import annotations
import json, os, time, traceback, contextlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
LOGDIR = os.path.join(HERE, "logs")
UK = ZoneInfo("Europe/London")


def _path():
    os.makedirs(LOGDIR, exist_ok=True)
    return os.path.join(LOGDIR, datetime.now(UK).strftime("%Y%m%d") + ".jsonl")


def write(rec: dict):
    rec.setdefault("uk_time", datetime.now(UK).strftime("%Y-%m-%d %H:%M:%S"))
    with open(_path(), "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")


@contextlib.contextmanager
def step(name: str, **info):
    s = dict(info)
    t0 = time.perf_counter()
    rec = {"step": name, "start_utc": datetime.now(timezone.utc).isoformat()}
    try:
        yield s
        rec["status"] = "ok"
    except Exception as e:
        rec["status"] = "error"
        rec["error"] = f"{type(e).__name__}: {e}"
        rec["trace"] = traceback.format_exc()[-800:]
        raise
    finally:
        rec["ms"] = round((time.perf_counter() - t0) * 1000, 1)
        rec.update(s)
        write(rec)
