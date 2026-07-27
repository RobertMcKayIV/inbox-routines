# inbox-routines

Claude Code cloud routines that keep Robert's Gmail inbox organized — migrated from the
legacy Notion Custom Agent / Cowork skills (Email Triage Tier 1 & 2, Newsletter Intel,
Life Goals Context Loader). Design rationale: [`docs/DESIGN.md`](docs/DESIGN.md).

## Layout

| File | Role |
|---|---|
| `routines/context.md` | Shared constants: account/alias, label IDs, Notion data sources, rate-limit + autonomy rules, Life Goals gate |
| `routines/triage.md` | **Tier 1** — 3×/day headers-only label-and-archive, cap 40 threads |
| `routines/deep-pass.md` | **Tier 2** — daily drafts + contact enrichment over the `Tier 2 Queue` label, cap 8 threads |
| `routines/intel-digest.md` | **Tier 3** — weekly newsletter signal mining + workstream (literary/job) status digest |

Each scheduled routine's stored prompt should be one line, e.g.:

> Read `routines/triage.md` in this repo and execute it exactly.

## How state works

No timestamps, no run-status flags. All state is Gmail labels:
`Triaged` (Tier 1 done) → `Tier 2 Queue` → `Tier 2 Done`, and `Tier 3 Done` on mined
newsletters. The work queue is always a label search plus a hard per-run cap, so missed
runs and backlogs drain themselves instead of jamming a context window.

## One-time setup (manual, in Gmail settings)

1. Filter `deliveredto:robert@springbranch.partners` → apply label **Springbranch**
   (replaces model logic for alias detection; ForwardEmail forwards the sunset Workspace
   domain into this mailbox).
2. Create auto-archive filters as triage notifications suggest repeat-offender senders.

## Proposed schedules (America/Chicago)

- Triage: 07:00, 12:30, 18:00 daily
- Deep pass: 08:00 daily
- Intel digest: Sunday 17:00
