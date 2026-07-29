# Email Triage Migration — Design

Migrating the Notion/Cowork email workflow (Tier 1 triage → Tier 2 deep pass →
Tier 3 newsletter/workstream intel, gated by Life Goals) to cloud-scheduled
Claude Code routines running against this repo.

Source instruction sets (Notion, kept as human-readable docs of record):

- Legacy monolith: "Organize Email Inboxes" custom agent (`35c01712…`)
- Email Triage — Tier 1 (`37201712…8135…`)
- Email Triage — Tier 2 (`37201712…8108…`)
- Email Newsletters — Signal & Workstream Intelligence (`37201712…81de…`)
- Life Goals Context Loader (`37201712…8149…`)

## What actually went wrong before

1. **Scheduling was tied to a laptop.** Cowork runs skipped when the machine
   was off; the backlog compounded, and the next run blew its context window
   trying to catch up. The failure mode was *bursty catch-up*, not steady-state
   volume.
2. **State was ephemeral.** `last_run_date` lived in a Notion page table and
   the Tier 1 → Tier 2 handoff (`gate_passed`) lived in a chat message. An
   interrupted run left ambiguous state; a new session had no queue.
3. **Everything was model-inference.** Even `venmo@venmo.com` cost tokens every
   run. The legacy agent's own title admits it: "prone to context sprawl; use
   more deterministic scripts to cut tokens."
4. **Tier 3 never ran** because Tiers 1–2 consumed the budget.
5. **Interactive approval steps** (multi-select polls, "reply-all?" questions)
   assumed a human in the chat. A scheduled run has no one to ask.

## What changed since those docs were written

- **One account now.** The Google Workspace account is sunset;
  robert@springbranch.partners forwards via ForwardEmail into
  rjmckayiv@gmail.com. All dual-account logic (cross-account rate-limit
  interleaving, per-account sequential passes) is dead weight — deleted.
- **Cloud execution.** These routines run in ephemeral cloud containers on
  schedule regardless of any laptop. Missed-run pileup mostly disappears; the
  design still assumes backlogs can happen and bounds every run anyway.
- **Different tool surface.** Gmail access is via MCP tools (`search_threads`,
  `label_thread`, `create_draft`, …) — single-call, inherently sequential, no
  `applyUserLabelsWithLazyCreate` batching. Searches by label require **label
  IDs**, not names (see `rules/labels.json`).
- **Live goal drift confirmed.** The current Active/Maintenance Life Goals
  differ materially from the examples in the Notion docs (no operator-role or
  civic goals; novels and compulsion-replacement added). Goals must be queried
  fresh every run — one cheap SQL call — never cached across sessions.

## Options considered

**A. One mega-routine, self-managing context.** Port the legacy agent as a
single scheduled prompt that spawns subagents per phase. Rejected: recreates
the context-sprawl monolith; one failure poisons all three tiers; hardest to
budget.

**B. Repo-file state machine.** Tier 1 writes `state/queue.json`, commits, and
Tier 2 consumes it. Workable, but it duplicates state Gmail can hold natively,
adds commit noise and merge races between overlapping runs, and the queue is
invisible from the phone.

**C. Three routines, Gmail as the state store, rules-first classification.**
← **Chosen.** Details below.

## Chosen architecture

The repo is the brain (versioned skills + deterministic rules); Gmail is the
state store (labels are the checkpoint and the queue); Notion stays the system
of record for goals and CRM; scheduled cloud sessions are the compute.

```
                 ┌──────────────────────────────────────────────┐
                 │ repo: skills / rules/senders.json / scripts  │
                 └──────────────────────────────────────────────┘
                        │                │                │
   cron ~3x/day    ┌────▼────┐      ┌────▼─────┐     ┌────▼────┐  cron weekly
   headers only →  │ triage  │ ───▶ │ deep-pass│     │  intel  │
                   └────┬────┘ label└────┬─────┘     └────┬────┘
                        │   "Tier 2 Queue"│                │
              label/archive          Gmail drafts     digest +
              in Gmail               + Touchpoints    proposed DB updates
                        │                 │                │
                        └────── notification only when something needs Robert ──┘
```

### State model: Gmail labels, not timestamps

- **Checkpoint:** the `Triaged` label. Tier 1's work query is
  `in:inbox -label:Triaged` (by label ID). Every processed thread gets
  `Triaged`. This is idempotent by construction: no `last_run_date`, no
  `run_status`, no aborted-run ambiguity. An interrupted run simply leaves
  untriaged threads for the next run.
- **Tier 1 → Tier 2 queue:** the existing `Tier 2 Queue` label. Durable,
  visible in the Gmail UI (Robert can inspect or manually queue/dequeue a
  thread from his phone), and no repo write races. Tier 2 completion swaps it
  for `Tier 2 Done`.
- **Bounded runs:** Tier 1 caps at ~60 threads/run, Tier 2 at ~10, intel at
  ~15 sources. Backlogs drain across runs instead of blowing up one run.

### Token model: deterministic first, model second

`scripts/classify.py` + `rules/senders.json` classify known senders with zero
model inference. Tier 1 dumps thread headers (sender/subject/snippet only) to
a scratch JSON, runs the script, and the model only judges the *unknown*
remainder — in the current inbox mix, rules cover the large majority of volume
(political blasts, Venmo, LinkedIn alerts, receipts, known newsletters).

**Learning loop:** when the model classifies an unknown *bulk* sender (never a
human), it appends the sender to `rules/senders.json` and commits. The repo
gets deterministically smarter every run; git history is the audit log.
Recurring rule-classified senders also feed the Gmail-filter suggestions list
(3+ hits → suggest a native filter, the zero-token endgame).

### Approval model: async, not interactive

No polls, no mid-run questions. Everything requiring judgment lands in a
review surface Robert already checks:

- **Reply drafts** → native Gmail drafts (`create_draft` never sends).
  Review-and-send in the Gmail UI is the approval.
- **DB writes** (new People/Org records, workstream status changes) → staged
  as checkbox line items on a Notion **Agent Approvals** page; the next
  deep-pass run executes checked items and clears them. Exact-match
  Touchpoints remain auto-logged (append-only, low-risk, per the original
  Tier 2 spec). Family threads never get CRM writes.
- **Notifications** carry the summary: triage pings only for urgent/high-signal
  items or failures; deep-pass pings with its digest; intel pings weekly.
  Quiet runs stay silent.

### The three routines

| Routine | Cadence | Skill | Bound | Notifies when |
|---|---|---|---|---|
| triage | ~3x/day | `.claude/skills/triage` | 60 threads, headers only | urgent items, or failure |
| deep-pass | 1x/day (evening) | `.claude/skills/deep-pass` | 10 threads, full read | always (drafts/approvals digest) |
| intel | weekly (Sun evening) | `.claude/skills/intel` | 15 sources | always (signal digest) |

All three call `.claude/skills/goals-context` first (one SQL query → Priority
Context Block → hard gate). If the goals query fails, the run aborts and
notifies rather than triaging blind — carried over from the legacy agent.

Tier 2 keeps its context flat by processing one thread at a time and may
delegate long threads/newsletters to a subagent that returns a compact
summary + draft text, so full bodies never accumulate in the main window.

### Gmail rate-limit posture

The old 429 playbook was built for batched multi-call bursts across two
accounts. Here: single account, one MCP call at a time, naturally sequential,
~1 call/sec worst case — far under Gmail's concurrency limits. Retained
guardrails: never parallelize label calls, back off and finish the run early
on any 429 (untriaged threads simply carry to the next run).

## Cost sketch (steady state)

- **triage:** ~60 headers ≈ 10–20k input tokens + rules output + a handful of
  model judgments on unknowns. Small even 3x/day.
- **deep-pass:** ≤10 full threads, one at a time ≈ moderate; bounded.
- **intel:** ≤15 newsletter bodies weekly via subagents; bounded.

This is a fraction of the legacy agent, which read bodies at Tier 1 scale and
re-derived everything from Notion instructions each run.

## Rollout

1. **Now (this branch):** skills, classifier, seeded rules, label-ID map,
   this document. No inbox mutations yet.
2. **On go-ahead:** arm the three schedules; create the Notion Agent Approvals
   page.
3. **Backlog burn (one-time, needs sign-off on scope):** 784 unread threads.
   Plan: run the same triage skill in backlog mode (cap raised to ~150/run,
   headers only, oldest-first) over a few sessions until `in:inbox
   -label:Triaged is:unread` is empty. Bulk senders will be rules-classified,
   so the marginal cost is mostly the Gmail calls, not tokens. Estimate: 5–8
   runs.
4. **Iterate:** promote high-frequency rule hits to native Gmail filters;
   consider auto-executing checked approvals; revisit Tier 2 subagent use.

## Open questions for Robert

1. **Schedule times/timezone** — proposal: triage 07:30 / 12:30 / 17:30,
   deep-pass 21:00, intel Sunday 18:00 (local).
2. **Backlog scope** — burn all 784 unread, or auto-archive everything older
   than 30 days that rules classify as bulk, and only hand-triage the rest?
3. **Political fundraising blasts** (high volume currently): Marketing-archive
   by rule, or keep any in inbox? Current seed rules say Marketing-archive;
   civic engagement is no longer an Active/Maintenance goal.
4. **`Archived by Notion Agent` label** — keep the name for continuity, or
   rename to `Archived by Agent`? (Seed keeps the existing label.)
