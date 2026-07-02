# Design — Migrating Email Triage from Cowork to Cloud Routines

## What broke before

The Cowork setup had the right decomposition (Tier 1 cheap triage → Tier 2 deep
processing → Tier 3 newsletter mining, all gated by Life Goals context) but two
structural problems:

1. **Scheduled runs required the laptop.** Missed runs piled email up, and the
   recovery run then tried to swallow the whole backlog in one context window —
   the exact "context sprawl" failure the legacy agent had.
2. **State lived in a Notion config table** (`last_run_date`, `run_status`).
   Timestamp state is fragile: an interrupted run either re-processes a window or
   silently skips one, and someone has to write the timestamp back every run.

## Core decisions

### 1. Gmail labels ARE the state — no timestamps, no run status

Every tier's queue is a label query, and every tier's completion is a label write:

| Tier | Queue = | Done = |
|---|---|---|
| 1 | `in:inbox` minus all six category labels | category label applied |
| 2 | `(Reply OR Action) in:inbox` minus `Tier 2 Done` | `Tier 2 Done` |
| 3 | `Signal` minus `Tier 3 Done` (+ workstream searches) | `Tier 3 Done` |

Properties this buys:
- **Idempotent:** re-running after a crash re-selects only unfinished threads.
- **Self-healing:** a missed run just means a longer queue; nothing is skipped.
- **Bounded:** each run takes a fixed slice (50 / 8 / 15+20) oldest-first and
  stops. The backlog drains across runs instead of blowing up one run.
- **Zero state infrastructure:** nothing to read, write, lock, or repair.

The current ~200-thread backlog needs no special "burn-down mode" — Tier 1 at
50/run × 3 runs/day clears it in under two days while staying small per run.

### 2. Cloud scheduling

Routines run in managed cloud sessions, so the laptop-off failure mode is gone
outright. Cadences: Tier 1 3×/day, Tier 2 daily, Tier 3 weekly (see README).

### 3. Determinism where it's free

- **`config/sender-rules.yaml`:** in a 50-thread sample of the live backlog, ~80%
  of threads came from repeat bulk senders. A sender-rule match settles a thread
  with no model judgment and no gate check. The file grows over time via a
  learning loop: Tier 1 proposes additions in its summary; a human commits them.
- **`config/labels.json`:** label→ID map baked in at setup (the MCP tools address
  labels by ID). Saves a discovery call every run and makes queries copy-paste
  deterministic. If a label apply ever 404s, re-run `list_labels` and update.
- **Native Gmail filters** for the highest-volume senders (see README) cost zero
  tokens forever. The Springbranch marker especially should be a filter, not an
  agent decision.
- **Notion lookups are per-sender exact SQL queries**, not a full People match-map
  load. The old match-map made sense for big batch runs; with Tier 2 capped at 8
  threads, 8 exact-match queries are far cheaper than paginating the whole People
  DB into context each run.

### 4. Autonomy adaptations (routines can't ask questions mid-run)

The Cowork flows paused for chat confirmation. Routines translate those pauses
into safe defaults plus staged proposals:

| Cowork behavior | Routine behavior |
|---|---|
| Ask before reply-all | Draft to primary sender only; note other participants |
| Stale-Reply multi-select poll | List stale Reply threads in the notification |
| Confirm People/Org creates | Stage in notification; write from interactive session |
| Confirm workstream status updates | Same — digest proposes, never writes |
| Backlog approval prompt | Unnecessary — hard caps make every run bounded |

Two things remain autonomous because they were already: Touchpoint logging for
exact-email People matches, and blank-field fills on existing records. And one
hard safety property is new: **this environment's Gmail connector cannot send
mail at all** — drafts are the only outbound artifact.

### 5. Three routines, not one

A single mega-routine would re-couple the tiers and rebuild the context-sprawl
problem. Separate routines keep each context window small, let cadences differ
(triage is cheap and frequent; drafting is expensive and daily; mining is
weekly), and let a failure in one tier leave the others running. The handoff
that used to be an ephemeral chat summary (`gate_passed` list) is now durable:
the `Signal` label.

### 6. Account consolidation

The Workspace sunset collapses the two-account logic everywhere. One connector,
one inbox, no cross-account rate-limit choreography. Springbranch mail is a
label + a reply-from flag on drafts (the draft tool can't set the From header,
so Tier 2 flags those drafts for a From-line check before sending).

## Cost model (rough)

- **Tier 1:** one 50-thread minimal-view search (~subject+snippet each), rule
  lookups, one Life Goals query, ≤50 sequential label calls. No body reads.
  Comfortably a small session even at full cap; typical incremental runs will
  see 10–25 threads.
- **Tier 2:** ≤8 full thread reads + ≤8 drafts + ≤8 Notion queries. The cap is
  the context-window guard; queue overflow waits a day.
- **Tier 3:** ≤35 full reads once a week, two small Notion table loads.

Gmail MCP calls are one-thread-at-a-time and run sequentially, which keeps the
old 429 storms (born of 60+ concurrent raw API calls) structurally impossible;
the etiquette rules in shared-context are a belt on top of suspenders.

## Considered and not chosen (for now)

- **Repo as state store** (committing `last_run.json` from routines): labels made
  it unnecessary, and routine pushes to main add auth/merge failure modes.
- **Make.com pre-filter scenario** for sender rules at true zero tokens: viable
  (the Make MCP is connected) but adds a second system to keep in sync with
  `sender-rules.yaml`. Revisit if Tier 1 volume ever feels expensive.
- **Subagent fan-out inside Tier 2** (one agent per thread): unnecessary at cap 8;
  the escape hatch if drafting quality degrades on long threads.
- **Auto-committing sender-rule additions from routines:** kept human-in-the-loop
  until the proposals prove reliable for a few weeks.
- **Notion "Pending Enrichment" page** as a durable staging area for proposed
  creates: notifications (which also arrive as email) serve as the record for
  now; add the page if proposals start slipping through cracks.

## Failure modes & handling

- **Run dies mid-batch:** labels applied so far are durable; the next run's query
  simply excludes finished threads. Nothing re-processed, nothing lost.
- **Life Goals query fails:** abort and notify (never triage ungated).
- **429:** wait for the resume time, continue the same queue. Caps make a full
  retry cheap anyway.
- **Label deleted/renamed in Gmail:** apply calls fail → run notifies with the
  mismatch; fix `config/labels.json` interactively.
