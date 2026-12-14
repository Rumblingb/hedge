---
description: Push every paper and watch edge toward proof or kill, using the desk's own evidence
---

Run one proof cycle on the Edge Desk. Research and paper only. Follow CLAUDE.md hard rules.

1. Read `desk/KNOWLEDGE.md` (sections 2 to 5), `desk/PROOF.md`, `desk/SCOREBOARD.md`, `desk/HEALTH.md`, `desk/EVIDENCE.md`, and the tail of `desk/HANDOFF.md`.
2. Check that forward evidence is accruing. Each PAPER or WATCH rule should have fresh intents for the last session (algo/data/intents*). If a rule wrote nothing, find out why and fix it. Say plainly if the blackbox is not scheduled.
3. Act on kill flags in PROOF.md. A rule whose forward mean, after 30 or more trades, sits below zero by more than one standard error is demoted through `algo/ladder.py` (never through ladder_human.json), with the reason written down.
4. Pick the edge with the best ratio of evidence still needed to cost of getting it. Speed its proof with an honest method that does not move the goalposts:
   - out of market replication (the frozen rule on markets never used to find it);
   - a preregistration in `desk/prereg/` with its success and kill criteria;
   - a desk replay (labelled REPLAY_ONLY);
   - more independent markets for the same frozen rule, to raise the forward trade rate.
   Never retune a frozen rule. A changed rule is a new rule, with a new hash and a new ledger row.
5. Run `python3 -m pytest -q tests`. It must stay green.
6. Update `desk/KNOWLEDGE.md` (sections 2 and 5) if any verdict changed. Append to `STATUS.md` and `desk/HANDOFF.md` (files changed, sha256 before and after).
7. Finish with a short plain English summary for Rajiv in UK time: what moved, what was killed, and what he needs to decide.
