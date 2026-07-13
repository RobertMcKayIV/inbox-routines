# email-routine

Scheduled email triage for Robert McKay's Gmail (`rjmckayiv@gmail.com`, which also
receives `robert@springbranch.partners` via ForwardEmail). Migrated from Notion
Cowork custom-agent instructions to Claude Code scheduled routines.

## Architecture at a glance

Three independent scheduled routines, each running in a fresh cloud session:

| Routine | File | Cadence | Budget | What it does |
|---|---|---|---|---|
| Triage | `routines/triage.md` | 3×/day | ≤150 threads, headers only | Label, archive, queue for deeper passes |
| Deep pass | `routines/deep-pass.md` | 1×/day | ≤10 threads, full reads | Draft replies, contact enrichment proposals |
| Intel digest | `routines/intel-digest.md` | weekly | ≤15 newsletters + workstream | Goal-mapped signal extraction, submission status tracking |

Core design decisions (full rationale in `docs/design.md`):

1. **State = Gmail labels.** No timestamps, no run-status flags. Triage queries
   `in:inbox -label:Triaged`; the queue for the deep pass is the `Tier 2 Queue`
   label; the intel queue is the `Signal` label. Idempotent, self-healing after
   missed runs, inspectable in the Gmail UI.
2. **Hard caps per run.** A run never grows with backlog size — it takes at most
   its budget and exits cleanly. Backlogs drain across runs instead of jamming
   a single context window.
3. **Deterministic before generative.** `config/rules.yaml` maps known senders to
   labels with zero reasoning. Repeat senders get promoted into rules (git commit)
   and, for the heaviest, into native Gmail filters (suggested via notification,
   created manually — zero tokens forever).
4. **Safe by construction.** The Gmail connector has no send tool — replies are
   drafts only. Notion DB creates/status changes are staged as proposals in the
   notification; only Touchpoints on exact-email matches auto-write.
5. **Priorities cached in-repo.** `context/priorities.md` holds the Life Goals
   Priority Context Block; refreshed from Notion when >7 days old, used as
   fallback when Notion is slow/down (observed: SQL endpoint timeouts).

## Repo map

```
routines/          One file per scheduled routine — the run instructions
config/labels.yaml Canonical Gmail label names → IDs (verified 2026-07-13)
config/rules.yaml  Deterministic sender → label rules, applied before reasoning
config/settings.yaml Caps, addresses, notification policy
context/priorities.md Cached Priority Context Block from Notion Life Goals
docs/design.md     Migration rationale, options considered, open questions
docs/setup.md      Schedule creation, recommended Gmail filters, backlog plan
```

## Scheduling

Each routine is scheduled as: *"Read and execute `routines/<name>.md` from
robertmckayiv/email-routine."* See `docs/setup.md` for suggested times.
