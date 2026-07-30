# Architecture

Why the workflow has the shape it has. Written during the 2026-07-30 migration from
Notion Cowork; grounded in live recon of the actual inbox that day.

## The problems being solved

The Cowork version failed for identifiable, structural reasons:

1. **Missed runs.** Cowork schedules ran on the laptop; laptop off → no run. Backlogs
   piled up, and the next run tried to swallow the pile in one context window and died
   partway. Root cause: *scheduling tied to a device* and *no cap on work per run*.
2. **Ephemeral state.** `last_run_date` lived in a Notion page table; the Tier 1 →
   Tier 2 handoff (`gate_passed` list) lived in a chat message. Interrupted run = lost
   handoff. Root cause: *state stored in the conversation instead of somewhere durable*.
3. **Token burn.** Every classification decision, even "USPS Informed Delivery → FYI,
   archive" for the 400th time, was an LLM judgment. Root cause: *no determinism ladder* —
   nothing learned ever became a rule.
4. **Interactivity assumptions.** Multi-select polls, "confirm and I'll write it" — fine
   in a live chat, impossible in a scheduled run. Tier 2 was therefore never scheduled at
   all, so drafts only got written when Robert remembered to ask.

Recon numbers (2026-07-30): one Gmail account (Workspace sunset; ForwardEmail forwards
`robert@springbranch.partners` in, and a Gmail filter already applies the `Springbranch`
label deterministically). ~35 threads/day arrive. ~805 unread threads backlogged. All
legacy labels exist, including unused `Tier 2 Done`, `Tier 3 Done`, and a vestigial
`Tier 2 Queue`.

## Decisions

### 1. Multiple small Routines, not one mega-routine

Considered: (a) one routine that does everything with subagents; (b) one routine per
tier; (c) tiers folded into fewer, richer runs.

Chose **(b) — four schedules** (one temporary):

| Routine | Cadence | Budget per run | Interaction with limits |
|---|---|---|---|
| Tier 1 triage | ~3x/day | ≤60 threads, headers only | Tiny: no full reads, mostly rule hits |
| Tier 2 deep | 1x/day | ≤15 threads, full reads in subagents | Bounded; subagents keep main context flat |
| Tier 3 intel | 1x/week | ≤12 newsletters + workstream queries | Bounded |
| Backlog burndown | manual/temporary | ≤75 threads | Deleted once drained |

Rationale: a run that can't exceed its budget can't blow its context window; missed-run
recovery is just "the cursor is older, process up to the cap, the next run continues."
Cloud scheduling removes the laptop dependency entirely. One mega-routine would re-create
the failure mode we're escaping: any one stage overrunning starves the rest.

### 2. State lives in git; per-thread workflow state lives in Gmail labels

Considered: Notion page (status quo), a Notion database, repo files, Gmail labels only.

Chose **repo files for run-level state** (`state/state.json`: cursors, run status,
backlog cursor) because commits are atomic, versioned, auditable, and the repo is cloned
into every session by construction — the legacy "if you can't load instructions, abort"
failure mode disappears.

Chose **Gmail labels for per-thread state** (`Tier 2 Queue`, `Tier 2 Done`,
`Tier 3 Done`) because labels travel with the thread, survive anything that happens to
the repo, are idempotent to re-apply, and are visible/correctable by Robert in the Gmail
UI. The `gate_passed` handoff is no longer a chat message: Tier 1 applies `Tier 2 Queue`,
Tier 2 searches for it. A crashed run loses nothing — the queue is re-derivable with one
search. `state/queue-annotations.json` carries only the *metadata* labels can't (which
goal triggered the gate), and it's advisory, not load-bearing.

### 3. A determinism ladder, so marginal cost falls over time

Three rungs, cheapest first:

1. **Gmail native filters** — zero tokens, run even when no routine does. Already in
   place for Springbranch labeling. Tier 1 emits *filter suggestions* (with exact
   criteria) for the heaviest repeat senders; Robert clicks to create them.
2. **`config/rules.json`** — sender/domain → disposition, applied mechanically at the
   top of every triage pass, no judgment. The learning loop is concrete: Tier 1 counts
   sender frequencies in `state/sender_stats.json`; a sender archived ≥3 times with a
   consistent disposition is auto-promoted to a rule (reversible, reported in the run
   notification). Rules never auto-promote to `Reply`/`Action` — only to passive
   dispositions (FYI/Marketing/Newsletters + archive).
3. **LLM judgment** — only for senders no rule covers, and only from headers + snippet
   in Tier 1. Full reads are exclusively Tier 2/3, exclusively for threads that earned it.

At ~35 threads/day, expect rung 1+2 to absorb the majority within a few weeks, leaving
LLM judgment for the handful of genuinely novel senders daily.

### 4. Autonomy-safe approval model (replaces chat confirmation)

The old skills assumed a human in the loop mid-run. The replacement:

- **Replies**: agent creates **Gmail drafts, never sends**. The Drafts folder *is* the
  review queue. (Unchanged from legacy, and it already fits autonomy.)
- **Notion writes**: exact-match Touchpoints are logged automatically (the legacy Tier 2
  already allowed this). Everything else — new People/Orgs, fuzzy matches, workstream
  status updates — is **staged** in `state/pending-approvals.json` and surfaced in the
  notification. Robert reviews by opening a session on this repo and running
  `routines/approvals.md`.
- **Stale-Reply triage**: the old multi-select poll becomes a section in the Tier 1
  notification listing stale Reply threads; Robert asks for drafts on the ones he wants.
- **Notifications are the UI.** Each routine notifies only when there's something worth
  attention (new Reply items, staged approvals, flagged workstream events, failures).
  Quiet runs stay silent.

### 5. Rate limiting by construction, not by playbook

The legacy runbook carried a 429-recovery playbook because it fired big batches. Here,
MCP Gmail calls are sequential single requests, per-run caps bound total call volume
(worst case ~150 calls for a capped Tier 1 run), and runs are spread across the day.
The prompts keep the two legacy invariants that still matter: never parallelize Gmail
mutations, and on a 429, wait and resume sequentially.

### 6. What stays in Notion

- **Life Goals** — queried live each run (one SQL query, compact Priority Context
  Block, hard gate semantics unchanged from the Context Loader skill). Never cached
  across days; goal status is live data.
- **People / Organizations / Touchpoints / Literary Agents / Job Applications** —
  remain the CRM of record. Data-source IDs are pinned in `config/settings.json`.
- The old instruction pages become historical documentation.

## Failure modes and how they're handled

| Failure | Handling |
|---|---|
| Run dies mid-pass | `run_status: in_progress` detected next run; cursor was not advanced; labels are idempotent; re-process |
| Push conflict (overlapping runs) | Pull-rebase before push; state merges are line-disjoint by design (per-routine keys); retry with backoff |
| Notion unreachable | Tier 1 falls back to rules + classification *without* gate enrichment (no `Tier 2 Queue` labels), flags in notification; Tier 2/3 abort and notify |
| Gmail 429 | Wait for reset, resume sequentially; caps make this rare |
| Backlog re-accumulates | Any Tier 1 run seeing >150 inbox threads newer than cursor caps out, notifies, and recommends re-enabling burndown |

## Future ideas (not built)

- **Gmail History API delta sync** instead of date-cursor search, if an MCP tool for it
  appears — exact incremental processing.
- **Auto-created Gmail filters** if filter-management tooling becomes available; today
  filter creation is manual-with-suggested-criteria.
- **Weekly self-tune**: a monthly routine that reviews `sender_stats.json` and label
  corrections Robert made by hand (label removed/changed since the agent applied it) and
  proposes rule updates — the Learning Loop from the legacy monolith, made cheap.
- **Newsletter unsubscribe sweep**: senders with 10+ archived sends and zero gate passes
  are unsubscribe candidates; propose a quarterly list.
