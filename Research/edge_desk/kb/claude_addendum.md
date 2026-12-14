## Update 9 Oct 2026: the living desk (read this first)

- **Knowledge base:** `desk/KNOWLEDGE.md`. It holds every method used, every verdict, the prop firm facts, the compounding test, the infrastructure map and the open decisions. Read it before any new research, and update it whenever a verdict changes. The source reports from the cloud rounds (r10 to r21) are in `desk/knowledge/cloud_research/`.
- **Phase now:** research continues, and paper operations run alongside it through `algo/`, the living desk: genie, ladder, intents, shadow book, scoreboard, proof tracker and blackbox. Real money still needs Rajiv's say so.
- **Live state:** `desk/SCOREBOARD.md` (true daily marks), `desk/PROOF.md` (forward trades per edge, trades still needed, kill flags), `desk/EVIDENCE.md`, `desk/HEALTH.md`, then the tail of `STATUS.md` and `desk/HANDOFF.md`.
- **Extra hard rules:**
  - Never create `algo/ARMED`, loosen `algo/guard.py`, or create or edit `algo/data/ladder_human.json`. That file is Rajiv's only.
  - Codex (OpenAI) also works here. Log every change in `desk/HANDOFF.md`, append only, with before and after sha256 values (first 16 hex characters). Never revert Codex repairs, and keep the whole test suite green (`python3 -m pytest -q tests`).
  - `LSEG_AUTOMATED_OK` stays off. Topstep prohibits API orders from a VPS, VPN or remote server.
- **Testing standard:**
  - Freeze the spec and record its sha256. Add a row to `algo/data/tests_ledger.csv`.
  - Use Holm across the family, a placebo, both halves and the last 2 years.
  - Replicate on markets that were never used to find the rule.
  - Prove with forward intents written before entry. Keep replay and forward evidence separate.
- **Current best edges:** IBS (replicates in 12 of 12 markets) and turn of month (soft; TOM_HOLD5_v1 is waiting for forward month ends from 30 Oct 2026). Intraday futures rules are marginal. See `desk/KNOWLEDGE.md` section 2.
- **Routine:** use `/prove-cycle` to push edges toward proof or kill, and `/edge-cycle` for new research.
