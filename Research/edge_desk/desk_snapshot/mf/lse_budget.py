"""London Strategic Edge data budget guard.

The vault allows about 50 GB a month and 15 GB a week. Our own cap is 8 GB a week
and 35 GB a month, leaving 15 GB in reserve. Call check(est_gb) before any pull;
it raises if the pull would cross our cap, and logs every check.

  from mf.lse_budget import check
  check(0.5, "IWM 0DTE option minute bars")
"""
import sys, json, time, os
sys.path.insert(0, "/Users/brain/lse-edge")
import lse

WEEK_CAP_GB, MONTH_CAP_GB = 8.0, 35.0
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "lse_budget_log.jsonl")


def usage_gb():
    u = lse.usage()
    return u["bytes_used_week"] / 1e9, u["bytes_used_month"] / 1e9, u


def check(est_gb: float, what: str = ""):
    wk, mo, raw = usage_gb()
    ok = wk + est_gb <= WEEK_CAP_GB and mo + est_gb <= MONTH_CAP_GB
    rec = {"t": time.strftime("%Y-%m-%d %H:%M:%S"), "what": what, "est_gb": est_gb,
           "week_gb": round(wk, 2), "month_gb": round(mo, 2), "ok": ok}
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "a").write(json.dumps(rec) + "\n")
    if not ok:
        raise RuntimeError(f"LSE budget: {what} needs ~{est_gb} GB; used {wk:.1f}/{WEEK_CAP_GB} GB this week, "
                           f"{mo:.1f}/{MONTH_CAP_GB} GB this month. Wait or cut the pull.")
    return rec


if __name__ == "__main__":
    print(json.dumps(check(0.0, "status")))
