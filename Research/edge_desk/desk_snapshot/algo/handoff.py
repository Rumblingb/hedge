"""Handoff log between the two agents that edit this folder (Claude and Codex). Append only.

  python3 -m algo.handoff baseline          remember the sha256 of every tracked file now (before you edit)
  python3 -m algo.handoff log AGENT WHY     append one entry to desk/HANDOFF.md listing every tracked file whose hash changed since the baseline
  python3 -m algo.handoff check             compare the Codex apply receipts with the current files (who changed what since)

The log never rewrites an earlier entry. The baseline is only a convenience for the next entry.
"""
from __future__ import annotations
import hashlib, json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE = os.path.join(ROOT, "algo", "data", "handoff_baseline.json")
LOG = os.path.join(ROOT, "desk", "HANDOFF.md")
RECEIPTS = os.path.expanduser("~/Documents/Codex/2026-10-02/hedge-chat-review")
UK = ZoneInfo("Europe/London")
HEADER = ("# Handoff log\n\nAppend only. One entry per working session of an agent (Claude or Codex): date, agent, files changed with sha256 before and after, and why. "
          "Before editing a file, compare its current hash with the last entry here and with the Codex apply receipts "
          "(python3 -m algo.handoff check); if the other agent changed it, merge on top of that version. Never rewrite an earlier entry.\n")
TRACK_DIRS = ("algo", "tests", "desk")
SKIP_PARTS = ("__pycache__", "/data/", "/logs/", "/briefs/", "/runs/", "/journal/", "/shadow/", "/scorecards/", ".legacy-", "handoff_baseline")


def sha(path: str) -> str | None:
    try:
        with open(path, "rb") as f: return hashlib.sha256(f.read()).hexdigest()
    except OSError: return None


def tracked() -> list[str]:
    out = []
    for d in TRACK_DIRS:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
                if not f.endswith((".py", ".md", ".json")) or any(s in "/" + rel for s in SKIP_PARTS): continue
                out.append(rel)
    return sorted(out)


def snapshot() -> dict:
    return {rel: sha(os.path.join(ROOT, rel)) for rel in tracked()}


def baseline() -> int:
    os.makedirs(os.path.dirname(BASELINE), exist_ok=True)
    with open(BASELINE, "w") as f: json.dump({"at": datetime.now(UK).isoformat(timespec="seconds"), "files": snapshot()}, f, indent=0)
    print(f"baseline of {len(snapshot())} files written"); return 0


def log(agent: str, why: str, when: datetime | None = None, extra: dict | None = None) -> str:
    """Append one entry. `extra` maps file to a before hash that overrides the baseline (for a file whose earlier version came from a receipt)."""
    now = when or datetime.now(UK); base = {}
    if os.path.exists(BASELINE):
        with open(BASELINE) as f: base = json.load(f)["files"]
    base = {**base, **(extra or {})}; cur = snapshot(); rows = []
    for rel in sorted(set(base) | set(cur)):
        b, a = base.get(rel), cur.get(rel)
        if b != a: rows.append((rel, b, a))
    fresh = not os.path.exists(LOG)
    with open(LOG, "a") as f:
        if fresh: f.write(HEADER)
        f.write(f"\n## {now:%Y-%m-%d %H:%M} UK, {agent}\n\nWhy: {why}\n\n")
        if rows:
            f.write("| file | sha256 before | sha256 after |\n|---|---|---|\n")
            for rel, b, a in rows: f.write(f"| {rel} | {(b or 'new')[:16]} | {(a or 'removed')[:16]} |\n")
        else: f.write("No tracked file changed since the baseline.\n")
    return LOG


def check() -> int:
    bad = 0
    for name in ("repair-apply-receipt.json", "watcher-apply-receipt.json"):
        p = os.path.join(RECEIPTS, name)
        if not os.path.exists(p): continue
        with open(p) as f: files = json.load(f)["files"]
        for it in files:
            h = sha(os.path.join(ROOT, it["file"])); state = "same as Codex receipt" if h == it["after_sha256"] else "CHANGED since the Codex receipt (merge on top of the current file)"
            if h != it["after_sha256"]: bad += 1
            print(f"{name[:6]} {it['file']}: {state}")
    return 0


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] == "baseline": return baseline()
    if a[0] == "check": return check()
    if a[0] == "log" and len(a) >= 3: print(log(a[1], " ".join(a[2:]))); return 0
    print(__doc__); return 2


if __name__ == "__main__": raise SystemExit(main())
