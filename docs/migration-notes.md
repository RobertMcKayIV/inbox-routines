# Migration notes — Cowork/Notion → Claude Code Routines (2026-07-07)

## What changed and why

| Cowork design | This repo | Why |
|---|---|---|
| `last_run_date` / `run_status` config on the Notion Tier 1 page | Gone. State = Gmail labels (`Triaged`, `Tier 2 Queue`/`Done`, `Signal`/`Tier 3 Done`) | Time-window state is what jammed piled-up runs; labels are idempotent and self-healing after any number of missed runs |
| Ephemeral `gate_passed` chat list handed Tier 1 → Tier 2 | `Tier 2 Queue` / `Signal` labels | The chat list died with the session; labels survive |
| Two Gmail accounts, cross-account 429 games | One account; `Springbranch` label distinguishes forwarded mail | Workspace account sunset → ForwardEmail → Gmail |
| Batch-of-5 label calls, 100–200ms spacing | Strictly sequential single-thread calls | The MCP tools here are one-call-per-thread; parallelism is the only 429 risk left |
| "Pause and ask Robert" on big backlogs, multi-select polls for stale Replies | Hard per-run caps + digest notifications | Routines are unattended; nobody can answer a mid-run poll. Caps make backlog size irrelevant to run size; stale items are listed in the digest instead |
| Live Life Goals SQL query at every run start | Committed snapshot (`config/priority-context.md`), refreshed ≤ every 14 days | Notion SQL times out from this environment (see below); goals change slowly; a run must never abort because Notion is slow |
| Tier 2 builds a full People match map in Python sandbox | Targeted per-sender notion-search | No sandbox `notion.querySql` here, and with a capped queue of ~10, per-sender lookup is cheaper than paginating the whole People DB |
| Tier 3 never run | `runbooks/tier3-intel.md`, subagent fan-out | Subagents keep newsletter bodies out of the orchestrator's context — the sprawl risk that blocked it before |

## Environment facts discovered (repeat-verify if behavior seems off)

- `search_threads` filters by label **name** (quoted), not label ID — the tool description
  claims the opposite. `label_thread`/`unlabel_thread` take **IDs**. Map: `config/labels.json`.
- Archive = remove `INBOX` label; spam = add `SPAM`. No batch endpoint exists.
- `create_draft` cannot set the From address → Springbranch-thread drafts need a manual From
  flip at send time. Worth checking Gmail's "reply from the same address the message was sent
  to" setting for manual replies, but it does not affect API-created drafts.
- `notion-query-data-sources` (SQL) timed out at 60s on 3/3 attempts; `notion-fetch` of the
  same data source's schema returned instantly, and per-page fetches work fine. Hence the
  snapshot + fetch-based refresh design.
- Cron tools inside a session are session-only — durable scheduling must come from claude.ai
  Routines. Hence one Routine per runbook.
- Thread search matches if ANY message matches → new messages on `Triaged` threads resurface
  them automatically (verified live: Barbara's 7/6 thread). This is the re-triage mechanism.

## Census at migration time (2026-07-07)

- **~200 threads sitting untriaged in the inbox** (backlog since the Cowork cadence broke).
  At 50/run × 4 runs/day, Tier 1 drains it in roughly a day without any special backlog mode.
- Tier 2 Queue has 3 live threads (all family/Barbara), Reply backlog contains stale threads
  back to 2026-06-12 — first Tier 2 digest will list them.
- Priority context shift since the June instructions: **Find Best Use in Civic Engagement is
  now Backlog** (fails gate); "Land Operator / CoS Role" no longer appears as a goal;
  Literary consolidated to "Write and Publish Novels".
- Top noise, first 50 untriaged threads: eBay (~12), QueryTracker digests (4 — routed to
  Signal, they're literary workstream), LinkedIn, USPS Informed Delivery, calendar
  notifications, Slack, Stripe/PayPal/Affirm/Citi receipts.

## Recommended Gmail filters (zero-token wins — create these in Gmail settings)

1. `from:(ebay.com OR members.ebay.com OR reply.ebay.com)` → label Marketing, skip inbox
2. `from:(notifications-noreply@linkedin.com)` → label FYI, skip inbox
3. `from:(uspsinformeddelivery@email.informeddelivery.usps.com OR calendar-notification@google.com)` → label FYI, skip inbox

Everything a filter archives stays searchable; the routines then never spend a token on it.
Tier 1 keeps proposing new filter candidates as it observes repeat senders.

## Open questions for Robert

1. Rename `Archived by Notion Agent` (kept for continuity) to something agent-neutral?
   Renaming in Gmail preserves the ID, so it's safe anytime.
2. Should Tier 1 runs also commit run tallies to the repo for trend tracking? Currently no —
   labels are the only record, notifications the only reporting.
3. Tier 3 digest → also write to a Notion page (needs a parent page choice), or is the
   notification/email enough?
4. Cadences are a first guess (4×/day triage, daily action, weekly intel) — tune after a week
   of real runs.
