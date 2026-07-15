# Backlog burndown (manual, run once — or after any long outage)

Purpose: clear an accumulated inbox backlog (currently ~200 unread threads reaching back
weeks) so the scheduled Tier 1 cadence can hold steady state. This is Tier 1 logic in a
loop with checkpoints — nothing here is unique except the loop and the bigger budget.

Robert triggers this manually and has thereby approved the scope (this replaces the old
">30 threads → pause and confirm" guardrail for this run).

## Procedure

1. Load `routines/_conventions.md`, priority context, `context/auto-archive-senders.md`.
2. Loop:
   - Fetch `in:inbox -label:Label_123`, 50 threads, `THREAD_VIEW_MINIMAL`.
   - Classify + label via 2 subagents of 25, exactly per `routines/tier1-triage.md`
     Step 2 (subagents apply labels themselves, sequential Gmail writes, return tallies).
   - Keep only the running tally in the orchestrator — discard thread metadata between
     iterations. This is what keeps the context flat no matter the backlog size.
   - Repeat until the queue is empty or **400 threads** processed this session.
3. On any 429: pause per conventions, resume the loop.
4. Final summary: totals per label, everything queued for Tier 2 (itemized), recruiters,
   family, spam, auto-archive candidates. Notify — always, for this run.

Expectations for the current backlog: the large majority will be Newsletters / Marketing /
FYI archives; expect a handful of Reply threads (family threads from Barbara are in
there) and a meaningful Tier 2 queue on first run. Suggest Robert schedule his first
Tier 2 run for the same evening.
