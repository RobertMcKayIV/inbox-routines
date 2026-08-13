# email-routine

Claude Code migration of Robert's email triage system (formerly Notion Custom Agent → Cowork skills). Full rationale in [`docs/DESIGN.md`](docs/DESIGN.md).

## Architecture in one paragraph

Gmail labels are the state machine (`in:inbox -label:Triaged` = Tier 1's work list; `Tier 2 Queue`, `Signal`, `Tier 2/3 Done` = queues), so runs are idempotent and missed runs never cause backlog jams. A deterministic `config/sender_rules.json` layer files repeat bulk senders without LLM reasoning and grows itself via a learning loop; native Gmail filters (suggested in `docs/suggested-filters.md`) form a zero-token tier below that. Three scheduled routines split the work by cost: **Tier 1** (4×/day, headers-only label-and-archive), **Tier 2** (daily, full reads + reply drafts + staged Notion enrichment), **Tier 3** (weekly newsletter signal mining + workstream status proposals). A temporary hourly **backlog burner** drains the current unread pile, then self-retires.

## Layout

```
routines/    Routine prompts (paste into the scheduler)
  tier1-triage.md    backlog-burner.md    tier2-deep.md    tier3-intel.md
config/      config.json (caps, label IDs, Notion DS URLs) · sender_rules.json
docs/        DESIGN.md · suggested-filters.md
state/       runs.log · sender_counts.json · pending-confirmations.md  (written by routines)
digests/     Weekly Tier 3 signal digests
```

## Status

Designed and scaffolded 2026-08-13. **Not yet scheduled** — see "Open questions for Robert" at the end of DESIGN.md, then enable: backlog burner first, steady-state routines after the pile is drained.
