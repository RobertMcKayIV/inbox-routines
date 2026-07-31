# Design Notes — Migrating Email Triage from Cowork to Claude Code Routines

Written 2026-07-31 by the scheduled migration session. This records what changed from
the Notion/Cowork versions and why, so future edits don't relitigate settled decisions.

## What was wrong before

1. **Scheduling was fragile.** Cowork runs required the laptop to be on. Missed runs
   piled into backlogs that blew up the next run's context window.
2. **State was fragile.** `last_run_date` + `run_status` lived in a Notion page and had
   to be updated at the exact right moments; an interrupted run left it lying.
3. **The Tier 1 → Tier 2/3 handoff was ephemeral** (a list in a chat message), so
   Tier 2 could only run in the same session, and Tier 3 never ran at all.
4. Instructions carried two-account logic and Notion-tool rate-limit lore
   (`applyUserLabelsWithLazyCreate` batching) that no longer apply.

## Core decisions

### 1. Gmail labels are the entire state machine

`Triaged` = processed by Tier 1. `Tier 2 Queue` / `Signal` = durable work queues.
`Tier 2 Done` / `Tier 3 Done` = queue completion. All of these labels already existed
in the account from the Cowork era, with stable IDs (pinned in `shared/context.md`).

Why: labels are idempotent (re-applying is a no-op), survive any crash, need no
bookkeeping writes, and make missed runs harmless — the untriaged set just grows and
the per-run cap drains it. No timestamps, no run_status, no Notion config table.

### 2. Backlog immunity = time window + cap, not "process everything"

Tier 1 scope is `in:inbox -label:Triaged newer_than:7d`, max 50 threads/run, 3 runs/day
= 150/day capacity against ~30/day measured inflow (≈200 threads/week). A week of
missed runs self-heals in about a day. The historical inbox (23k threads) is explicitly
out of scope — that's a one-time on-demand backlog drain, not a routine's job.

### 3. Cloud routines replace Cowork schedules

Scheduled routines on claude.ai run regardless of laptop state and get the same
connectors (verified: this session is one). Note: the in-session `CronCreate` tool is
session-only and expires in 7 days — it is **not** the scheduling mechanism. Durable
schedules are configured in the claude.ai routines UI; each routine's stored prompt just
points at a file in this repo (see README). The repo is cloned fresh every run, so
editing instructions = pushing a commit.

### 4. Determinism ladder — push work down a level whenever possible

Cheapest to most expensive:

1. **Gmail filters** (zero tokens forever) — already doing Springbranch labeling; Tier 1
   proposes new ones for high-volume senders.
2. **`rules/senders.yaml`** (near-zero: substring match, no judgment) — checked before
   any model classification; the learning loop appends to it.
3. **Header-only model judgment** (Tier 1) — subject/sender/snippet, 50 threads per
   search call, never a body read.
4. **Full-thread subagents** (Tier 2/3) — bodies never enter the main session context;
   each subagent returns ≤150 words of JSON. Caps: 10 threads (T2), 15 newsletters (T3).

Make.com is connected and could host step 1–2 logic as scenarios, but Gmail's native
filters cover the same ground with zero moving parts — not worth the extra system.

### 5. Rate-limit posture

All Gmail writes sequential (the old ~60-70 concurrent-request 429 was real); ~2 writes
per thread → ~100 sequential calls per Tier 1 run, well under limits. Verified live:
label + audit-label + archive on 5 threads, no friction. On 429: pause ~30s, resume —
idempotency makes resume trivial. Search reads are 50 threads/call, 1-2 calls/run.

### 6. Safety rails carried over unchanged

- Drafts are never sent; Tier 2/3 never create People/Org records or change workstream
  statuses without confirmation (proposals go in the notification).
- Touchpoints for exact-email matches are the one autonomous Notion write (as before).
- Family threads never enter the CRM.
- Priority Context is queried live every run, never cached — verified the goal set has
  already drifted from what the old Notion pages hardcoded (e.g. "Query Fear Algo" and
  "Land Operator/CoS Role" are gone; "Write and Publish Novels" and "Replace Compulsive
  Behavior" are current). Tier 3 maps to whatever the query returns, not to memorized
  goal names.

## Options considered and rejected

- **One mega-routine with sub-sessions**: a single daily routine spawning tier subagents
  would work, but couples cadences (Tier 1 wants 3×/day; Tier 3 wants weekly), and one
  failure takes down everything. Three routines with label-based queues are decoupled
  and individually restartable.
- **State file in the repo** (last-run commit): worse than labels — requires push access
  on every run and diverges when runs race. Labels can't diverge.
- **Bulk-loading the People table for match maps** (old Tier 2): at ≤10 threads/run,
  one exact-match SQL query per sender is far cheaper than paginating the whole table
  into context. Fuzzy matching demoted from code to "propose only."

## Open items / future

- **Backlog drain**: on-demand interactive session, oldest-first in 50-thread chunks
  using the same Tier 1 rules (`in:inbox -label:Label_123 before:YYYY/MM/DD`). Not
  scheduled — Robert should watch the first one.
- **Political bulk mail** (zohranfornyc, abdulformichigan, ccsend): deliberately left
  out of senders.yaml — needs Robert's call (Marketing vs. keep). Will surface as
  filter suggestions.
- Confirmation loop for proposals (new People records, status updates) currently means
  "open a session and say apply." If claude.ai adds actionable notification replies,
  wire that in.
- The legacy Notion instruction pages are superseded by this repo and should be marked
  as such (or pointed here) to avoid double-maintenance.
