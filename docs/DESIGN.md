# Design & migration notes

Written 2026-07-15 during the migration session. This is the "reflect, ideate, iterate"
record — what was considered, what was chosen, and why.

## Lineage

1. **v1 — Notion Custom Agent** ("Organize Email Inboxes"): one monolithic instruction set
   doing triage + drafting + CRM enrichment in a single pass. Worked, but expensive and
   prone to context sprawl; every run paid for every capability.
2. **v2 — Cowork skills**: split into Tier 1 (header triage) / Tier 2 (deep action) /
   Tier 3 (newsletter intel, never launched), with a cheap Life Goals context loader
   gating enrichment. Better economics, but scheduled on a laptop: missed runs → backlog
   → the next run tried to swallow the pile in one context window → failure → bigger pile.
   Also carried structural weaknesses: `last_run_date` as idempotency anchor (fragile
   across aborted runs) and the `gate_passed` handoff living only in a chat message
   (evaporates between sessions).
3. **v3 — this repo**: same tiering, re-hosted on cloud-scheduled Claude Code sessions,
   with the state model rebuilt around Gmail labels.

Superseded Notion pages (kept for history, no longer executed): the v1 agent page, Email
Triage Tier 1 & Tier 2, the Newsletters skill, and the Life Goals Context Loader (its SQL
lives on in `routines/_conventions.md`).

## The three failure modes v3 designs against

| Failure | v2 cause | v3 answer |
|---|---|---|
| Runs don't fire | laptop off | cloud scheduled sessions — always on |
| Backlog jams context | one run tries to eat everything | hard per-run caps + label-defined queues; backlog drains across runs by construction. A missed day just means the next runs find more threads |
| State lost between runs | timestamps + chat-message handoffs | Gmail labels ARE the state machine; every run is a pure function of current label state |

## The state model (the key decision)

`Triaged`, `Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done` — labels Robert already created
during the Cowork iteration — turn Gmail into the workflow database:

- Tier 1 queue = `in:inbox -label:Triaged`
- Tier 2 queue = `label:"Tier 2 Queue" -label:"Tier 2 Done"`
- Tier 3 queue = `label:Newsletters -label:"Tier 3 Done"` (+ workstream searches)

Properties that fall out for free: **idempotency** (re-running is harmless — the query
just returns unfinished work), **crash-safety** (a thread's state label is applied in the
same step as its processing; a crash mid-run loses nothing), **no clock skew / no
`last_run_date` / no `run_status` flag**, and **no git writes at runtime** (the repo is
read-only runbooks; no merge races between concurrent sessions). Verified live:
`-label:<id>` queries work against the connector, and `THREAD_VIEW_MINIMAL` returns
exactly the sender/subject/snippet signal Tier 1 needs.

## Options considered for the topology

- **A. One mega-routine that manages its own context / spawns sessions** — rejected.
  A single cadence can't serve passes with hourly, daily, and weekly economics; failure
  isolation is poor; and it recreates v1's "every run pays for everything" problem.
- **B. Three scheduled sessions, one per tier (chosen)** — independent cadences, tiny
  contexts, and the label state machine makes them composable without any coordination
  channel. Tier 1 still fans out to subagents internally: the orchestrator holds only
  tallies while batches of ~25 threads are classified-and-labeled inside disposable
  subagent contexts. That's the answer to "somehow manages context window" — the
  orchestrator never holds thread data at all.
- **C. Push determinism outside the LLM entirely (Make.com / Apps Script / raw API)** —
  partially adopted, deliberately not maximized. The genuinely deterministic subset is
  better served by **native Gmail filters** (zero tokens, zero latency, no new
  infrastructure): the Springbranch label is already filter-applied, and Tier 3's filter
  analytics exist to keep graduating repeat bulk senders into filters. The
  `context/auto-archive-senders.md` list is the intermediate tier: deterministic
  matching, but maintained in git where it's reviewable. Going further (e.g. Make
  scenarios calling the Gmail API for classification) was rejected for now — the
  classification core is judgment, and the plumbing around it is already nearly free.

## Cost & rate budget

- **Tier 1** (4×/day): ≤100 threads × ~80 tokens of metadata, split across ≤4 subagents;
  no body reads. Ballpark 20–50k tokens/run worst case, near-zero on quiet runs (the
  queue-empty check is one search call).
- **Tier 2** (1×/day): ≤12 full thread reads + one People pull. The People match map is
  the biggest single cost and is fetched once per run.
- **Tier 3** (1×/week): ≤50 body reads, bounded by caps.
- **Gmail rate limits**: the old 429 problem came from parallel label bursts. All writes
  are sequential per agent, ≤3 agents concurrent — comfortably under the ~60-concurrent
  ceiling, with a documented 429 backoff that resumes from label state.

## Human-in-the-loop, made async

v2's Tier 2 was unscheduled because it needed Robert present (polls in chat, confirm
before DB writes). v3 schedules it anyway by converting every confirmation into an
artifact he reviews on his own time:

- Replies → **Gmail drafts** (never sent; the draft folder is the review queue).
- DB writes → **Pending Approvals page** in Notion; checked items are executed by the
  next run, giving a full async approve→execute loop with an audit trail (Executed /
  Expired sections).
- Stale-Reply triage (the old multi-select poll) → a list in the notification instead;
  never auto-demoted.

## Deltas from the v2 instructions worth knowing about

- **Single account.** Google Workspace sunset + ForwardEmail means the dual-account
  sequential logic is gone; `Springbranch` label carries provenance, and reply-from is
  delegated to Gmail's "reply from same address" setting (one-time settings check).
- **Newsletter gating moved from Tier 1 to Tier 3.** Tier 1 archives all newsletters
  unconditionally; the goal-gate is applied when Tier 3 decides what to read. Same
  outcome, one less gate evaluation on the hot path, and no gate state to hand off.
- **Recruiter rule restored.** The v2 Tier 1 skill dropped v1's cold-recruiter handling;
  it's back (Reply + IMPORTANT + queue, never Marketing).
- **Life Goals stay a live query** (one cheap SQL per run) with graceful label-only
  degradation instead of v2's hard abort. Current goals confirmed live at migration
  time — they differ from the examples fossilized in the v2 pages, which is exactly why
  caching was rejected.
- **Volume guardrail replaced by caps.** v2 paused to ask permission for >30-thread
  backlogs; v3's caps make big backlogs structurally safe, so the ask-first rule survives
  only in the explicit, manually-triggered burndown runbook.

## Future ideas (deliberately not built yet)

- **Auto-send for a whitelisted class** (e.g. family acknowledgments) once draft quality
  has a track record. Requires an explicit opt-in and probably a send-delay window.
- **`Signal` label** (exists, unused) could mark threads whose intel made a digest, so
  digest items are traceable back to source threads.
- **Learning loop as PRs**: when Robert corrects a classification or draft, the next
  session proposes a diff to the relevant runbook/context file instead of editing Notion.
- **Filter-first funnel**: the steady-state goal is that Tier 1's LLM only ever sees mail
  no filter could classify — the sender-list → native-filter graduation path is the
  mechanism.
