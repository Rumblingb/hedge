# Edge Desk: how to use it

The desk is a Claude Code project with a standing goal. Everything it needs is in this folder.

## Start it by hand
Open Terminal and run:

    cd ~/Documents/Codex/2026-09-17/go-x20/outputs/multi-market-program
    claude

Then type one of:
- `/edge-cycle` run a full research cycle (picks the top queue item, tests it, attacks it, records it)
- `/edge-test <idea>` test one idea you have in mind
- `/edge-brief <focus>` market brief for the next US session in UK time
- `/edge-status` short status of the book, queue and background jobs
- `/edge-daily premarket|close|weekly` daily operations (Phase 2, switched off for now)

## Run it without watching
    desk/run_research.sh                 one research cycle, uses your claude.ai login
    desk/run_research.sh cycle 4         force queue item 4
    desk/run_research.sh brief
    desk/run_research.sh cycle "" --api --budget 20   use the paid API key, capped at $20

Output goes to `desk/runs/` (raw log) and `desk/journal/` (the readable write up).
Put a run in the background with: `nohup desk/run_research.sh >/dev/null 2>&1 &`

## Files
- `CLAUDE.md` (folder root): standing instructions and hard rules, loaded every session
- `desk/GOAL.md`: the goal and the three phases
- `desk/BOOK.md`: edges that work, with numbers and kill switches
- `desk/DEAD-ENDS.md`: what failed, so it is not retested
- `desk/QUEUE.md`: ranked research list
- `desk/PROTOCOL.md`: the evidence standard and data traps
- `.claude/agents/`: quant-analyst, skeptic-pm, data-engineer, market-scout
- `.claude/commands/`: the slash commands above
- `.claude/settings.json`: what the agent may and may not do

## Switching on daily running (later)
When you are happy with Phase 1 results, say so. Then:
1. Change "Current phase" in `CLAUDE.md` and `desk/GOAL.md` to Phase 2.
2. Register the schedule through Hermes (or load `desk/ops/com.rajiv.edgedesk.research.plist`
   with `launchctl load`), and add a row to Shared-Brain LOOPS.md.
Nothing is scheduled today.

## Safety
The agent cannot place orders, read keys or `.env` files, touch the hedge folder, delete files,
use launchctl or cron, or fetch Reddit. It uses your claude.ai login by default so it does not
spend API money unless you pass `--api`.
