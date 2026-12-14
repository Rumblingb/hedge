"""Jev (TypeSafe System One) replay on cached NQ and ES minute bars. Shadow and read only: no order, no broker.

Lives outside the desk because the desk folder refuses agent edits. Uses the desk's own algo.jev_battery (states, battery,
ask, normalise) with two in-memory changes: the question builder matches typesafe-sdk 0.7.4, and outputs go to this folder.
Bars come from the local cache (cache/lse/*_1m_ext.parquet), so no vault pull and no data budget is used.
Run:  zsh -c 'python3 run_replay.py 2026-07-27 2026-10-09'
"""
import os, sys, time, json
import pandas as pd
DESK = "/Users/brain/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DESK)
from algo import jev_battery as J

def sdk_questions(sdk):
    out = {}
    for q in J.BATTERY["questions"]:
        if q["kind"] == "choice": out[q["id"]] = sdk.Choice(instructions=q["text"], criteria={o: None for o in q["options"]})
        elif q["kind"] == "noul": out[q["id"]] = sdk.Noul(instructions=q["text"])
        else: out[q["id"]] = sdk.Score(instructions=q["text"], criteria=[q["legend"][str(i)] for i in range(q["min"], q["max"] + 1)])
    return out

J._sdk_questions = sdk_questions
J.JEV_DIR = HERE                       # decisions.jsonl lands here, not in the desk
J._log = lambda rec: None              # no writes to the desk's logs

def bars(inst):
    d = pd.read_parquet(f"{DESK}/cache/lse/{inst}.F_1m_ext.parquet")
    d.index = pd.to_datetime(d["ts"], utc=True)
    d = d[~d.index.duplicated()].sort_index().rename(columns={"open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"})
    return d[["Open", "High", "Low", "Close", "Volume"]].astype(float)

if __name__ == "__main__":
    start, end = sys.argv[1], sys.argv[2]; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    B = {i: bars(i) for i in ("NQ", "ES")}
    states = J.replay_states(start, end, B, mx); tokens, cost = J.estimate_cost(states)
    print(f"{len(states)} states, about {tokens} input tokens, estimated ${cost:.4f}", flush=True)
    done = {d["id"] for d in J.load_decisions()}; asked = held = 0; t0 = time.time()
    for s in states:
        if J.decision_id(s) in done: continue
        r = J.ask(s, deadline_s=3.0, mode="replay"); asked += 1
        if r is None: print("ask returned None (no key or no sdk): stopping"); break
        held += bool(r["hold"])
        if asked % 100 == 0: print(f"asked {asked}, held {held}, {time.time()-t0:.0f}s", flush=True)
        if asked >= 20 and held == asked: print("every call held: stopping", r.get("reason")); break
        time.sleep(0.1)
    print(f"done: asked {asked}, held {held}, {time.time()-t0:.0f}s")
