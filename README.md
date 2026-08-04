# inbox-routines

Claude Code migration of the Notion/Cowork email triage system for rjmckayiv@gmail.com
(which also receives robert@springbranch.partners via ForwardEmail).

This repo is the **single source of truth** for the scheduled email routines. Each
scheduled run clones this repo fresh, reads its routine spec, and commits state back.

## Layout

| Path | Purpose |
|---|---|
| `docs/DESIGN.md` | Migration rationale, architecture decisions, open questions |
| `routines/tier1-triage.md` | Fast label-and-archive pass (scheduled ~3x/day) |
| `routines/tier2-deep.md` | Full-read pass: drafts, contact enrichment, Touchpoints (daily) |
| `routines/tier3-intel.md` | Newsletter signal mining + workstream status tracking (weekly) |
| `routines/backlog-burndown.md` | On-demand chunked cleanup of the historical backlog |
| `rules/senders.yaml` | Deterministic sender→action rules, applied before any model judgment |
| `state/*.json` | Per-tier run state (last run, counters, pending approvals) |
| `state/priority-context.md` | Cached Life Goals Priority Context Block (dated) |
| `digests/` | Archived Tier 3 digests, one file per run |

## How the tiers hand off

Handoff is done **through Gmail labels, not chat context**:

- Tier 1 marks every processed thread `Triaged` and queues deep work with `Tier 2 Queue`.
- Tier 2 consumes `Tier 2 Queue`, marks `Tier 2 Done`.
- Tier 3 consumes `Newsletters` threads without `Tier 3 Done`, plus workstream searches.

Because the queue lives in Gmail and run state lives in git, no run depends on a prior
session's context window, and an interrupted run resumes safely.

## Editing behavior

Classification behavior lives in `rules/senders.yaml` (deterministic) and the routine
specs (judgment). To change how a sender is handled, edit the rules file — no prompt
changes needed. Routines may append *proposed* rules; they never delete or loosen
existing ones on their own.
