# Email Triage Migration — Design

Migrating the Notion/Cowork email workflow (Tier 1 triage → Tier 2 enrichment → Tier 3
newsletter/workstream intel, gated by Life Goals) to scheduled Claude Code routines running
in the cloud. This doc is the architecture and rationale; the runnable pieces live in
`routines/`, `rules/`, and `scripts/`.

## What the new environment changes

The Cowork version failed for environmental reasons, not logic reasons:

1. **Laptop-off = missed runs.** Cloud routines run server-side on schedule, every time.
   The backlog-pileup → context-jam failure mode disappears if each run also self-limits
   (see caps below).
2. **No durable state.** The Notion-page config table (`last_run_date`, `run_status`) was
   slow, token-costly, and non-transactional. Here the **git repo is free persistent
   state**: rules, prompts, and sender stats are versioned files; every run clones fresh
   and can commit learnings back.
3. **Instructions cost tokens to load.** Fetching four Notion pages per run is now zero
   marginal cost: the routine prompt and its reference files are in the repo. Notion
   remains the source of truth only for **live data** (Life Goals, People, Organizations,
   Touchpoints, Literary Agents, Job Applications).
4. **One account now.** Springbranch forwards into Gmail via ForwardEmail and the
   `Springbranch` label is already auto-applied by a Gmail filter. All cross-account
   sequencing logic is deleted; the label drives reply-from-alias selection in Tier 2.

## Core design decisions

### 1. Labels are the state machine (no watermark, no run_status)

The old design tracked `last_run_date` and `run_status` to know what was processed.
Replace both with Gmail labels, which are transactional and survive any crash:

| Query | Meaning |
|---|---|
| `in:inbox -label:Triaged` | Tier 1's entire work list |
| `label:"Tier 2 Queue" -label:"Tier 2 Done"` | Tier 2's work list |
| `label:Signal -label:"Tier 3 Done"` | Tier 3's newsletter work list |

A thread gets `Triaged` in the *same* label call that classifies it, so a run killed at
thread 30 of 60 simply leaves the rest for the next run. No aborted-run detection, no
re-processing window, no idempotency dance. All five labels already exist in the account
from the Cowork iterations (IDs pinned in `rules/labels.json` so runs never call
`list_labels`).

### 2. Tier 0: deterministic sender rules before any model reasoning

Most of the current 200-thread backlog is trivially classifiable by sender alone
(`ebay@ebay.com`, `no.reply.alerts@chase.com`, `noreply@robinhood.com`, Apple/Zoom
notifications…). Burning model reasoning on these was the big token sink in Tier 1.

New flow per Tier 1 run:

1. `search_threads` (metadata view, ≤50/page) → dump thread metadata to a scratch JSON.
2. Run `scripts/classify.py` against `rules/senders.json` → emits a ready-made action list
   (labels to apply, archive or not, queue routing) plus a residual `unknown` list.
3. The model executes the action list mechanically and **reasons only about the
   unknowns** — typically a handful of threads, using subject + snippet only.

The rules file is the **learning loop made durable**: when a sender shows up 3+ times with
a consistent classification, the run appends it to `senders.json` and commits — the git
diff is the audit trail Robert can review or revert. The very-top offenders graduate to
actual Gmail filters (suggested in the notification; Gmail's MCP surface can't create
filters, so Robert applies those by hand — each one is mail the agent never sees again).

### 3. Three routines, not one — decoupled by the label queues

Different cadences, budgets, and blast radii. A failure in one never wedges the others,
and each run starts with a fresh, small context.

| Routine | Cadence | Budget/caps | Writes |
|---|---|---|---|
| **tier1-triage** | 4×/day (≈ 8a/12p/4p/8p ET) | metadata only; ≤60 threads/run; leftovers wait | Gmail labels + archive only |
| **tier2-enrich** | 1×/day (morning, after the 8a triage) | full reads; ≤15 threads/run, one at a time | Gmail drafts, Touchpoints (exact match only), staged proposals |
| **tier3-intel** | 1×/week (Sunday evening) | ≤10 newsletters + workstream sweep | digest page; staged status updates |

The old Tier 1 → Tier 2 handoff was a chat message ("the gate_passed list is ephemeral")
— its acknowledged weakness. Now the handoff is the `Tier 2 Queue` / `Signal` labels:
durable, inspectable in Gmail itself, and immune to session loss.

### 4. Async approvals instead of chat polls

The Cowork skills paused to ask questions mid-run (stale-Reply poll, reply-all vs
reply-one, confirm People/Org creates). A scheduled routine can't block on a human. The
replacement is a **Notion approval page** ("Email Agent Approvals", to-do blocks):

- Runs **stage** anything requiring judgment there: proposed People/Org creates, fuzzy
  matches, workstream status updates, stale-Reply threads needing drafts, reply-all
  questions, Gmail filter suggestions.
- Each run **starts** by reading that page and executing whatever Robert has checked,
  then unchecks/archives the executed items.
- The push notification says when new approvals are waiting, so Robert can approve from
  his phone between runs.

Conservative defaults where the old flow would have asked: multi-participant threads get
a single-recipient draft (noted in the staged item); stale Reply threads are never
auto-demoted (unchanged).

### 5. Notification policy (the point of a routine)

Silent when nothing needs Robert. Notify when a run surfaces: recruiter outreach (always),
family or other Reply-labeled mail with drafts waiting, literary full/partial requests or
interview/offer signals (high priority), new approvals staged, or a run failure/abort.
Everything else lives in the run summary committed nowhere — the labels ARE the report.

## What stays from the Notion design (ported, not reinvented)

- **Label vocabulary and combination rules** — unchanged, canonical casing.
- **Life Goals hard gate** — unchanged: one SQL query against
  `collection://35f01712-9793-80d9-a30a-000b32d3c152` per run (live data, never cached
  across runs), gate on sender/subject only, Maintenance goals pass a softer gate.
- **Cold outreach rules** — cold sales → Marketing/archive; recruiters → always inbox,
  Important + Reply + short noncommittal draft, surfaced in notification.
- **Tier 2 discipline** — full read one thread at a time, match map built once per run
  (People DB `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`, email → LinkedIn →
  exact name → fuzzy≥0.80 flag-only), fill-blanks-never-overwrite, no auto-sends ever.
- **Tier 3 logic** — workstream matching is deterministic (status-mapping tables ported
  verbatim into `routines/tier3-intel.md`); newsletter mining is taste-gated by Life
  Goals. 14-day workstream lookback, 7-day newsletters.
- **Family handling** — Barbara/Frank tone rules ported; no Touchpoints for family.

## Rate limiting

The 429 problem came from parallel label blasts. Here: all Gmail MCP calls are naturally
sequential; keep search pages ≤50, label calls one thread at a time with ~100–200ms
spacing, retry-after on 429. Four Tier 1 runs/day ≈ 100–300 Gmail API calls total —
far below quota. Cross-account interleaving logic is deleted (one account now).

## Token budget sketch (per day, steady state)

- Tier 1 × 4: metadata search + script + ~5–10 unknown threads reasoned per run.
- Tier 2 × 1: ~5–15 full threads + one People query + drafts.
- Tier 3 × ⅐: ~10 newsletter bodies + two DB queries.

Steady state, the model reads full bodies for only the mail that survives the gate —
the original intent, now enforced structurally instead of by instruction.

## Migration plan

1. **Pilot Tier 1 manually** (one supervised session on this branch): validates the
   archive mechanic (`unlabel_thread` INBOX), label IDs, and the classify script against
   ~50 live threads. Fix rules, commit.
2. **Backlog cleanup** (one-off, chunked): drain the ~200-thread backlog with the Tier 1
   flow in 4 chunks of 50. Mostly Tier 0 rule matches; expect a small Tier 2 queue out
   the other side. Needs Robert's go (mass-archive).
3. **Schedule tier1-triage** (CronCreate, 4×/day) once the pilot run is clean.
4. **Enable tier2-enrich** daily after the approval page exists and one supervised Tier 2
   run looks right — verify `create_draft` can set the Springbranch from-alias; if it
   can't, drafts note "send from Springbranch" in a header line and it goes on the
   approvals page as a known limitation.
5. **Enable tier3-intel** weekly (first time this tier will ever run — start staged-only,
   graduate workstream status updates to auto-write after a few clean weeks, per the
   original "workstream logic is deterministic" note).
6. **Retire** the Cowork schedules and mark the Notion instruction pages as migrated
   (pages stay as documentation; the repo is now canonical).

## Open items to verify in the pilot

- Archiving = `unlabel_thread(INBOX)` — confirm the MCP server permits removing system
  labels.
- `create_draft` from-alias support for `robert@springbranch.partners`.
- Whether ForwardEmail rewrites any headers that break `deliveredto:` queries (the
  Springbranch label filter appears to work, so likely fine).
- Notion MCP here exposes `notion-query-data-sources` for the Life Goals SQL — confirm the
  collection IDs resolve from this workspace connection.
