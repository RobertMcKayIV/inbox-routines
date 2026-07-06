# inbox-routines

Cloud-native rebuild of Robert's email triage system (formerly Notion Custom
Agent → Cowork skills). Three scheduled Routines, state kept entirely in Gmail
labels, hard per-run caps so runs stay cheap and never jam.

- `shared/context.md` — accounts, label IDs, senders, Life Goals gate, safety rails. **Every run loads this first.**
- `shared/labels.json` — machine-readable label-name → ID map.
- `routines/tier1-triage.md` — header-only label & archive pass (3×/day).
- `routines/tier2-actioning.md` — full reads, reply drafts, CRM enrichment, Reply/Follow Up hygiene (daily).
- `routines/tier3-signal.md` — newsletter signal mining + literary/job workstream status (weekly).
- `docs/ARCHITECTURE.md` — design rationale and migration notes.

## Setting up the schedules (one-time, in claude.ai)

Create three Routines pointed at this repo/environment:

| Routine | Suggested schedule | Prompt |
|---|---|---|
| Email Triage — Tier 1 | ~8am, ~1pm, ~6pm daily | `Read shared/context.md and routines/tier1-triage.md in this repo, then execute the Tier 1 triage run exactly as specified.` |
| Email Triage — Tier 2 | ~7am daily | `Read shared/context.md and routines/tier2-actioning.md in this repo, then execute the Tier 2 run exactly as specified.` |
| Email Signal — Tier 3 | Sunday ~7pm weekly | `Read shared/context.md and routines/tier3-signal.md in this repo, then execute the Tier 3 run exactly as specified.` |

## Zero-token wins (one-time, in Gmail settings)

1. **Springbranch filter:** matches `to:(robert@springbranch.partners)` →
   apply label `Springbranch`, never send to spam. (ForwardEmail-forwarded
   mail keeps the original To header.)
2. Accept the auto-filter suggestions Tier 1 emits for recurring bulk senders
   (e.g. `from:donotreply@evconnect.com` → apply Marketing/FYI + skip inbox).
   Each accepted filter permanently shrinks the triage queue.

## Changing behavior

Edit the runbook files (or ask Claude to) — git history is the audit trail.
Goal changes need no edits anywhere: the Life Goals gate queries Notion live
every run.
