"""Forward evidence journal. Plain CSV, append only. Intents are written before the session, outcomes after."""
import csv
import json
import os

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'journal')
INTENTS, OUTCOMES = 'intents.csv', 'outcomes.csv'


def _append(name, header, rows, root=None):
    root = root or DIR
    os.makedirs(root, exist_ok=True)
    p = os.path.join(root, name)
    new = not os.path.exists(p)
    with open(p, 'a', newline='') as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)
    return p


def _read(name, root=None):
    p = os.path.join(root or DIR, name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def log_intents(date, intents, root=None):
    """Appends one row per sleeve unless that date and sleeve is already logged (so reruns do not duplicate)."""
    have = {(r['date'], r['sleeve']) for r in _read(INTENTS, root)}
    rows = [[str(date)[:10], i.get('sleeve'), i.get('account', ''), i.get('status', ''), json.dumps(i, default=str)] for i in intents
            if (str(date)[:10], i.get('sleeve')) not in have]
    return _append(INTENTS, ['date', 'sleeve', 'account', 'status', 'intent_json'], rows, root) if rows else None


def log_outcome(date, sleeve, pnl, unit, note='', root=None):
    have = {(r['date'], r['sleeve']) for r in _read(OUTCOMES, root)}
    if (str(date)[:10], sleeve) in have:
        return None
    return _append(OUTCOMES, ['date', 'sleeve', 'pnl', 'unit', 'note'], [[str(date)[:10], sleeve, pnl, unit, note]], root)


def outcomes(root=None):
    return _read(OUTCOMES, root)
