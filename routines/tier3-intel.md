# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly pass (Sunday evening). Two independent streams:

1. **Workstream** — deterministic status tracking on active submissions (literary
   agents, job applications). Rule-based; runs first.
2. **Newsletter signal** — mine gate-passed newsletters for actionable intel mapped to
   goals. Judgment-based; capped.

**First: load `shared/context.md`** and run the Priority Context query. Abort + notify
on failure. Note: goal names drift — map signals to whatever the query returns today,
not to goal names memorized from these instructions.

## Stream 1 — Workstream (deterministic, no gate)

Run both searches (14-day lookback; submissions sit):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

Then load open records (skip a stream gracefully if its query returns zero open records
— e.g. the job search is currently dormant):

- Literary Agents `collection://734bb170-b247-48c0-9196-90432af742e9` where Status not in
  ('Passed','Signed','Decided Not to Submit')
- Job Applications `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` where Status not in
  ('Hired','Declined','Rejected','Ghosted','Missed Deadline','Decided Against')

Match by sender email/domain, then sender/company name. Status mapping (these are form
emails — read the signal, not the pleasantries):

| Signal | Proposed status |
|---|---|
| "not the right fit", "pass", "won't be moving forward", "wish you the best" | Passed / Rejected |
| full or partial manuscript request | Full Request ⚑ HIGH PRIORITY |
| "we'd like to schedule", "interview", "next round" | Interview ⚑ |
| "offer", "pleased to extend" | Offer ⚑ HIGH PRIORITY |
| bare acknowledgment ("received your query/application") | no change, skip |
| anything needing a reply | surface only; no status proposal |

**Propose all status updates in the notification — write nothing without confirmation.**
Unmatched workstream emails get flagged as "unknown agent / unmatched application."

## Stream 2 — Newsletter signal

Queue: `label:Label_120 -label:Label_122` (Signal, not yet Tier 3 Done). Cap **15 per
run**, oldest first.

Per newsletter, spawn one subagent (sequential, or 2 at a time) that reads the full
body and extracts **only** items mapping to a current goal, returning compact JSON:
`{threadId, source, items: [{type: Person|Org|Opportunity|Article|Event, what,
why_signal (which goal + why actionable), action}]}`.

Noise (do not extract): trend/deal news with no one to engage, stats with no action
path, anything stale within a month. An empty items list is a fine result.

After each subagent: `label_thread` add `Label_122` (Tier 3 Done).

## Digest & notify

One notification: ⚑-flagged workstream items first (full/partial requests and
interviews/offers always lead), then proposed status updates, then newsletter items
grouped by goal, then a one-line "no signal" list. All DB writes are proposals —
"reply in a session to apply." If both streams came up empty, end silent.
