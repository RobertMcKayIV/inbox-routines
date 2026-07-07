# email-routine

Scheduled email triage for rjmckayiv@gmail.com (which also receives robert@springbranch.partners
via ForwardEmail), migrated from Notion/Cowork custom-agent instructions to Claude Code Routines.

**This repo is the source of truth.** The legacy Notion instruction pages (Organize Email Inboxes,
Email Triage Tier 1/2, Newsletters Signal, Life Goals Context Loader) are superseded by the
runbooks here. Edit the runbooks, not the Notion pages.

## Architecture

Three independent Routines, each a scheduled Claude Code session whose prompt is a one-liner
pointing at a runbook in this repo. All pipeline state lives in **Gmail labels** — there is no
`last_run_date`, no state file, no cross-session memory. A missed run costs nothing: the next
run picks up exactly where the labels say things stand.

| Routine | Runbook | Cadence | Job |
|---|---|---|---|
| Triage | `runbooks/tier1-triage.md` | 4×/day | Header-only label + archive; queue high-signal threads |
| Action | `runbooks/tier2-action.md` | daily, morning | Full reads, reply drafts, enrichment proposals, digest |
| Intel | `runbooks/tier3-intel.md` | weekly, Sunday | Newsletter signal mining + workstream status updates |

State labels (all exist in Gmail already):

- `Triaged` — Tier 1 has seen this thread. Queue: `in:inbox -label:Triaged`. New inbound
  messages on a triaged thread don't carry the label, so the thread resurfaces automatically.
- `Tier 2 Queue` / `Tier 2 Done` — durable handoff to the Action pass (replaces the old
  ephemeral `gate_passed` chat list, which died with the session).
- `Signal` / `Tier 3 Done` — durable handoff of gate-passed newsletters to the Intel pass.
- `Archived by Notion Agent` — audit marker on anything a routine archives (kept under its
  legacy name for continuity).

Category labels are unchanged from the original system: `Reply`, `Follow Up`, `Action`, `FYI`,
`Marketing`, `Newsletters`, `Springbranch`.

## Why this shape

The Cowork version failed two ways: scheduled runs skipped when the laptop was off (cloud
Routines fix that), and backlogs then blew up the context window of the next run. Every runbook
therefore has a **hard per-run cap** — a backlog never makes a run bigger, only makes more runs
do work. Tier 1 never reads a thread body; Tier 2/3 read bodies only for capped, pre-filtered
queues, and Tier 3 fans out to subagents so the orchestrator's context stays flat.

Deterministic beats clever: `config/senders.yaml` maps known bulk senders straight to a
label+archive action with zero judgment, and the highest-volume offenders should graduate to
real Gmail filters (zero tokens — see `docs/migration-notes.md` for the proposed list).

## Setup

Create three Routines at claude.ai/code against this repo, prompts:

1. **Triage** — `Read runbooks/tier1-triage.md and execute it.` — schedule 06:17, 10:17, 14:17,
   18:17 America/New_York (off-hour minutes on purpose).
2. **Action** — `Read runbooks/tier2-action.md and execute it.` — daily 06:47.
3. **Intel** — `Read runbooks/tier3-intel.md and execute it.` — Sundays 17:23.

Each Routine needs the Gmail and Notion connectors enabled. `runbooks/shared.md` holds the
conventions all three follow (rate limiting, notification policy, tool quirks).
