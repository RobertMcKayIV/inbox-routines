# email-routine

Scheduled Claude Code routines that keep rjmckayiv@gmail.com (incl. forwarded
robert@springbranch.partners mail) triaged, drafted, and mined for signal —
migrated from the Notion/Cowork "Email Triage Tier 1/2 + Newsletters" skills.

## Layout

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Invariants every run loads: labels/IDs, caps, safety rails, state model |
| `routines/tier1-triage.md` | 2–3×/day header-only label-and-archive (cap 50) |
| `routines/tier2-actioning.md` | Daily full-read pass: reply drafts, CRM staging (cap 8) |
| `routines/tier3-newsletters.md` | Weekly newsletter signal + workstream status digest |
| `routines/backlog-blitz.md` | On-demand backlog burn-down (cap 100/run) |
| `rules/senders.yaml` | Deterministic sender→disposition rules; grows automatically |
| `context/priority-context.md` | Cached Life Goals gate block (auto-refreshed weekly) |
| `docs/design.md` | Why it's shaped this way; Cowork post-mortem |
| `logs/` | Dated run reports |

## How it works (short version)

All state is Gmail labels — queues survive missed runs and every run is
idempotent. Fixed per-run caps bound the context window; backlogs drain across
runs instead of jamming one. Determinism lives in `senders.yaml` plus
suggested native Gmail filters; the LLM only judges what rules can't.

## Scheduling (once approved)

Create one scheduled task per routine with a prompt of the form:

> Clone robertmckayiv/email-routine, read CLAUDE.md, then execute
> routines/tier1-triage.md exactly as written.

Proposed cadence: Tier 1 at 8:00/13:00/18:00 ET · Tier 2 at 7:30 ET ·
Tier 3 Sunday 18:00 ET · blitz hourly until the backlog is drained, then delete.
