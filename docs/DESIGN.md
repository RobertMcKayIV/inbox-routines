# Email Workflow Migration — Design

**Date:** 2026-08-04
**Migrating from:** Notion Custom Agent (legacy monolith) → Cowork staged skills (Tier 1 / Tier 2 / Tier 3 + Life Goals Context Loader)
**Migrating to:** Claude Code scheduled routines running in cloud sessions, backed by this repo.

## Why the Cowork version broke

1. **Scheduled runs required the laptop to be on.** Missed runs piled up unread mail,
   and the next run tried to swallow the whole backlog in one context window — the
   exact "context sprawl" failure the legacy agent had.
2. **Handoff between tiers was ephemeral.** The `gate_passed` list lived only in the
   chat post-run summary; if Tier 2 didn't run in the same session, the handoff was lost.
3. **Run state lived in a Notion page table** (`last_run_date`, `run_status`), which cost
   a fetch + an update every run and could silently desync.

## What changes here

### 1. Cloud scheduling removes the pile-up cause

Claude Code routines run in ephemeral cloud containers on schedule regardless of any
device being on. Runs fire reliably, so windows stay small. Even so, every routine has a
**hard per-run cap** and rolls leftovers to the next run — backlog can never blow a
single context window again.

### 2. Gmail labels are the queue; git is the state store

- **Queue:** Tier 1 applies `Triaged` to every processed thread and `Tier 2 Queue` to
  threads needing deep work. Tier 2's input query is simply `label:"Tier 2 Queue"`.
  Tier 3's input is `label:Newsletters -label:"Tier 3 Done" newer_than:7d` plus
  workstream searches. The queue is durable, idempotent, and visible in Gmail itself.
- **State:** `state/*.json` is committed to `main` at the end of each run (pull
  --rebase before writing to handle rare overlap). `last_run` becomes informational;
  correctness comes from labels, not timestamps.
- **Checkpoint labels beat timestamps.** `in:inbox -label:Triaged` is exactly "the
  untriaged inbox" — immune to clock drift, aborted runs, and missed schedules. A
  secondary query catches new messages arriving on already-Triaged threads.

### 3. A deterministic layer before any model judgment

`rules/senders.yaml` maps known senders/domains to actions. In the observed inbox,
well over half of daily volume is repeat bulk senders (political fundraising blasts,
bank alerts, LinkedIn, eBay, Substack, etc.). Rule-matched threads are classified with
zero inference — the model only reads headers of *unknown* senders.

The learning loop makes this compound: any unknown sender seen 3+ times in a run with
a consistent classification gets a **proposed rule appended** (marked `proposed: true`)
and committed. Robert can promote or delete proposals by editing the file.

The end state for the worst offenders is **native Gmail filters** (zero tokens
forever). The Gmail MCP can't create filters, so Tier 1 accumulates a candidate list in
`state/tier1.json` and surfaces it periodically for Robert to create manually.

### 4. The Life Goals gate moves out of Tier 1 entirely

In the Cowork design, Tier 1 loaded the Priority Context Block to gate-check
newsletters and Action items. But both gate outcomes for a newsletter end in
*archive* — the gate only decided flagging, and Tier 3 re-derives its own queue from
the `Newsletters` label anyway. So Tier 1 now needs **no Notion access at all**:
fewer tokens, fewer failure modes, faster runs. The gate lives only in Tier 2
(enrichment decisions) and Tier 3 (signal extraction), each of which loads it with a
single Life Goals query and caches a dated copy to `state/priority-context.md` as a
fallback if Notion is unreachable.

### 5. Context is managed by subagents, not by hope

Tier 2 and Tier 3 are the passes that read full bodies — historically the overflow
risk. Each full-body read now happens inside a **subagent** that returns a compact
structured summary (~200 tokens) to the orchestrating session. The orchestrator's
context grows linearly in *summaries*, not bodies. Subagents run sequentially
(batches of ≤5 threads each) to respect Gmail's per-user concurrency limits.

### 6. Autonomy model for unattended runs

Cowork Tier 2 assumed Robert was in the chat to approve things. Routines run
unattended, so the review surface changes:

| Action | Cowork behavior | Routine behavior |
|---|---|---|
| Reply drafts | Present in chat for review | **Create Gmail drafts** (never send) — the Drafts folder *is* the review queue |
| Touchpoints (exact People match) | Confirm first | **Auto-log** — low-risk, reversible, exact-match only |
| Fill blank Email/LinkedIn on existing People | Confirm first | **Auto-fill blanks only**, never overwrite |
| New People/Org records | Confirm first | **Staged** in `state/pending-approvals.json` + surfaced in notification; no writes |
| Workstream status updates (agents/jobs) | Confirm first | **Staged + notified**; flagged items (full request, interview, offer) push immediately |
| Sending mail, deleting, marking spam on judgment calls | — | Never autonomous; spam only for unambiguous phishing |

Notifications follow "quiet when empty": a run that only labels bulk mail sends
nothing. Pushes fire for family mail, recruiter outreach, drafts ready for review,
staged approvals, workstream flags, forwarding-health alerts, and run failures.

### 7. Forwarding health check (new)

The inbox shows bounces addressed to `fe-bounces.springbranch.partners` — evidence
that the ForwardEmail hop can fail. Tier 1 explicitly watches for
`mailer-daemon`/ForwardEmail bounce senders and pushes an alert when seen, since a
silent forwarding failure means professional mail loss.

## Schedule (proposed)

| Routine | Cadence | Suggested times (ET) | Cap/run |
|---|---|---|---|
| Tier 1 triage | 3x/day | 7:00, 12:30, 17:30 | 60 threads |
| Tier 2 deep pass | 1x/day | 6:00 | 25 threads |
| Tier 3 intel | Weekly Mon | 6:30 | 20 newsletters + workstream |
| Backlog burn-down | On demand | — | 50 threads/run |

Times are staggered so no two routines overlap (avoids both Gmail concurrency and
git state races). Each schedule's stored prompt is one line — *"Read
routines/<name>.md in this repo and execute it exactly"* — so behavior changes are
repo commits, not schedule edits.

## Cost envelope (rough)

- Tier 1: headers only, rules-first. Typical run touches 15–40 threads, most
  rule-matched. Small session, no Notion calls.
- Tier 2: queue is typically 5–15 threads/day; each costs one subagent full read.
- Tier 3: weekly; ~10–20 gate-passed newsletters via subagents + a handful of Notion
  queries.

Gmail API safety: all label/archive operations sequential, ≤5 ops between short
pauses, single account, modest page sizes (≤50). This is far below the observed 429
threshold from the Cowork era, which was driven by parallel calls.

## Alternatives considered

- **One mega-routine:** rejected — recreates the context-sprawl monolith and couples
  failure modes; the tiers have genuinely different cadences and risk profiles.
- **Make.com scenarios for the deterministic layer:** viable (Make MCP is connected)
  — a scenario could apply sender rules and archive bulk mail with zero Claude
  tokens. Deferred: adds a second system to maintain; native Gmail filters achieve
  the same for the heaviest senders with less machinery. Revisit if Tier 1 volume
  stays high after filters land.
- **Keeping instructions in Notion:** rejected for the routines themselves — fetching
  instruction pages every run costs tokens and adds a failure dependency. Notion
  remains canonical for *live data* (Life Goals, People, Orgs, Touchpoints, Literary
  Agents, Job Applications). The Cowork skill pages should be marked as superseded
  with a pointer here.

## Historical backlog (~900 unread, ~23.5k threads sitting in inbox)

Handled by `routines/backlog-burndown.md`, run on demand (or temporarily scheduled
hourly until drained): oldest-first chunks of 50, rules + coarse header judgment
only, nothing queued to Tier 2 except unmistakable Reply threads. **Open decision
for Robert:** whether to bulk-archive inbox threads older than 90 days without
individual triage (fast, searchable afterwards, but no labels applied).

## Open questions for Robert

1. Approve the proposed schedules above? (Creating them is one command once approved.)
2. Backlog: full triage of everything, or bulk-archive >90d and triage the rest?
3. Tier 2 autonomy: comfortable with auto-logged Touchpoints on exact matches, or
   stage those too?
4. The `Archived by Notion Agent` label is kept for continuity; rename to
   `Archived by Agent`?
5. Native Gmail filters: first candidates are the political fundraising blasts
   (`e.abdulformichigan.com`, `e.zohranfornyc.com`), LinkedIn/eBay notifications, and
   bank alert senders — create these?
