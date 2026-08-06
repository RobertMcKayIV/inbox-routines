# Email Workflow Migration — Design

*Migrating the Notion/Cowork email triage stack (Tier 1 → Tier 2 → Newsletter Intel) to
Claude Code scheduled routines. Written 2026-08-06 from a scheduled ideation run.*

## What we're migrating

Four Notion instruction pages, built iteratively in Cowork:

1. **Legacy monolith** — "Organize Email Inboxes" custom agent. Did everything in one pass;
   prone to context sprawl and rate-limit incidents.
2. **Tier 1** — cheap header-only label-and-archive pass (subject + sender + snippet only).
3. **Tier 2** — deep pass: full thread reads, reply drafts, contact enrichment, Touchpoints.
4. **Newsletter / Workstream Intel** — never got running: newsletter signal mining +
   literary-agent / job-application status tracking.

All gated by the **Life Goals Context Loader** (one SQL query against the Life Goals DB
producing a compact Priority Context Block used as a hard gate for enrichment).

## What broke, and why

| Failure | Root cause | Fix in this design |
|---|---|---|
| Scheduled runs silently skipped | Cowork runs required the laptop to be on | Claude Code cloud routines always fire |
| Backlog jams context window | Missed runs piled up; next run tried to eat everything | Per-run caps + label-based idempotency; backlog drains across runs instead of blowing up one run |
| `gate_passed` handoff was ephemeral | Lived only in the Tier 1 chat summary | **Gmail label `Tier 2 Queue` is the durable queue** — survives any session boundary |
| `last_run_date` stored in a Notion page | Fragile, needed a write per run, wrong after aborts | **`-label:Triaged` is the idempotency anchor** — self-healing, no state write needed |
| Tier 3 never ran | Tiers 1+2 consumed the session | Separate weekly routine with its own budget |
| Gmail 429s | ~60–70 concurrent API requests | MCP tool calls are inherently sequential; keep them that way, batch small |
| Token cost | Model classified every known-junk sender, every run | Deterministic `rules/senders.yaml` handles repeat senders with zero judgment; the model only sees the residue |

## What changed since the instructions were written

- **One account now.** The Google Workspace sole-prop account is sunset;
  `robert@springbranch.partners` DNS points at ForwardEmail → forwards into
  `rjmckayiv@gmail.com`. The `Springbranch` Gmail label marks forwarded mail (verified:
  it's being applied). All "two accounts, run sequentially, cross-account parallelism on
  429" logic is dead weight — deleted.
- **The Cowork iterations left useful infrastructure behind**: labels `Triaged`,
  `Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`, `Signal`, `Archived by Notion Agent`
  already exist in Gmail with stable IDs. We reuse them as-is.
- **Life Goals names drifted** from the examples hard-coded in the loader page (e.g.
  "Query Fear Algo" → now "Write and Publish Novels"). Confirms the loader's own rule:
  query live every run, never cache across sessions. The query is one cheap SQL call.

## Current state of the inbox (measured 2026-08-06)

- ~957 unread threads sitting in the inbox; ~23,600 inbox threads never archived.
- Recent mail is the expected mix: political fundraising blasts, receipts/notifications,
  newsletters, plus several genuinely reply-worthy threads (including 4 unprocessed
  emails from Barbara).

## Options considered

**A. One mega-routine that spawns subagents per tier.**
One schedule, orchestrator keeps its own context small, subagents do tier work.
Rejected as the default: couples the cheap frequent pass to the expensive rare passes;
one failure takes down everything; hardest to reason about cost; and the tiers genuinely
want different cadences.

**B. Three routines, Gmail-labels-as-state, deterministic rules file. ← Recommended**
- Triage runs several times a day and is nearly free.
- Deep pass runs daily, bounded to N threads.
- Intel runs weekly.
- Repo holds instructions + rules; Gmail holds queue/idempotency state; Notion holds
  goals and CRM. No cross-run state file to corrupt.

**C. Push determinism further out of the model entirely** (Gmail filters, ForwardEmail
rules, Apps Script).
Not a standalone option but a ratchet applied continuously: the triage routine's
learning loop promotes repeat senders first into `rules/senders.yaml` (cheap tokens),
then — for high-volume offenders — into native Gmail filters (zero tokens). The MCP
server can't create Gmail filters, so the routine proposes them and Robert creates them
by hand (a few clicks each, suggested at most weekly).

## The recommended architecture

```
                    ┌──────────────────────────────┐
  every ~4h         │  Routine 1: TRIAGE           │  headers only, no thread reads
  (3x/day)          │  rules/senders.yaml first,   │  labels + archives + queues
                    │  model classifies residue    │  notifies only on high-signal
                    └──────────────┬───────────────┘
                                   │ Gmail label "Tier 2 Queue"  (durable handoff)
                    ┌──────────────▼───────────────┐
  daily, morning    │  Routine 2: DEEP PASS        │  full reads, ≤10 threads/run
                    │  drafts replies (as Gmail    │  Touchpoints for exact matches
                    │  drafts — never sends),      │  stages new People for approval
                    │  swaps queue→done label      │  notifies with drafts-ready list
                    └──────────────────────────────┘
                    ┌──────────────────────────────┐
  weekly, Sun eve   │  Routine 3: INTEL            │  newsletters (7d) + workstream (14d)
                    │  goal-gated signal digest    │  digest → Notion page + notification
                    └──────────────────────────────┘
```

State lives where it's naturally durable:

| State | Where | Why |
|---|---|---|
| "Has this thread been triaged?" | Gmail label `Triaged` | Idempotent, survives aborted runs, no writes needed to track it |
| Tier 2 work queue | Gmail label `Tier 2 Queue` | Robert can also add/remove items manually from any mail client |
| Tier 2 / intel completion | Labels `Tier 2 Done`, `Tier 3 Done` | Same |
| Known-sender classifications | `rules/senders.yaml` in this repo | Reviewed via git diff; routines propose additions, Robert merges |
| Priorities / hard gate | Live SQL query of Life Goals DB each run | One cheap call; names drift, so never cache |
| Pending approvals (new People/Org records, status updates) | Notification + digest text | Nothing is written to CRM without Robert's confirmation |

## Cost & rate-limit budget (per run, rough)

- **Triage**: 1 Life Goals query + 1–2 metadata-only searches + ~10–30 sequential label
  calls + zero thread reads. Small context; runs 3x/day comfortably. Cap: 50 threads/run.
- **Deep pass**: ≤10 full thread reads + ≤10 draft creates + a handful of Notion queries.
  Cap makes worst case bounded regardless of backlog.
- **Intel**: ~10–20 newsletter bodies + 2 workstream searches, weekly.

Gmail 429s came from *concurrency*, not volume. MCP tool calls execute sequentially, so
the old batch-of-5/100ms-spacing machinery reduces to one rule: **never issue Gmail
calls in parallel**; on a 429, wait and retry once.

## The backlog (one-time, needs Robert's go-ahead)

The ~957 unread / 23.6k inbox threads should not be fixed by the scheduled routines —
they're sized for increments. Proposed backfill, as a separate supervised session:

1. **Frequency sweep first (deterministic, cheap):** count inbox threads per sender for
   the top bulk senders; bulk-archive + label by sender rule for the obvious junk
   (political blasts, receipts, dead newsletters). This likely clears 60–80% untouched
   by the model.
2. **Model triage of the last 30 days** of what remains, using the same triage routine
   logic at a higher cap, chunked across a few runs.
3. **Older than 30 days:** archive unread bulk wholesale; anything with `Reply`-worthy
   signals surfaces via a targeted search (`is:unread -category:promotions` etc.) for a
   final human-in-the-loop skim.

## Open questions for Robert

1. **Cadences** — proposed: triage 8am / 1pm / 6pm ET; deep pass 7am ET daily; intel
   Sunday 7pm ET. Adjust freely; triage is cheap enough to run more often.
2. **Unattended Touchpoints** — Tier 2 assumed Robert was in-session to approve.
   As a routine, proposal: auto-log Touchpoints for *exact-email-match* People only
   (lowest-risk write), stage everything else. OK?
3. **Backlog blitz** — authorize the supervised backfill session above?
4. **Reply-all etiquette** — Tier 2 asked live before multi-recipient drafts. Routine
   default: draft to the most recent sender only, and note "N other participants" in the
   notification so Robert can adjust before sending.

## Future ratchets (not built yet)

- Promote the top repeat senders each week from `senders.yaml` into native Gmail filters
  (zero-token handling). The intel routine includes the candidate list in its digest.
- A `Signal` label pipeline: intel routine labels extracted-from newsletters so the
  digest can link straight to sources.
- If drafting volume grows, deep pass could parallelize via subagents-per-thread with a
  compact-summary return contract — not needed at ≤10 threads/run.
