# Routine: Intel Digest (Tier 3)

Weekly. Two streams, processed separately: (A) workstream status emails
(literary agents, job applications) — deterministic status mapping, propose
only; (B) gate-passed newsletters — goal-mapped signal extraction. Output is a
digest; DB status changes are proposals, never autonomous writes.

## 0. Load context

Same as triage step 0. A fresh priorities block matters most here — refresh if
older than `refresh_after_days`.

## 1. Build queues

**Newsletter queue** (triage already gated these):

```
search_threads  query: "label:Label_120 -label:Label_122"  view: THREAD_VIEW_MINIMAL
```

Cap at `intel_newsletters_per_run` (15), newest first. This also surfaces
workstream items triage flagged with `Signal` — split them into stream A.

**Workstream sweep** (backstop for anything triage missed, 14-day lookback):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```
```
(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward") from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com OR ashbyhq.com) newer_than:14d
```

Skip anything already `Tier 3 Done` (Label_122). Workstream emails bypass the
goals gate — being a response on an active submission IS the signal.

## 2A. Workstream first — full read, one thread at a time

**Literary agents** — load open submissions once:

```sql
SELECT url, "Name", "Status", "Email"
FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

Match sender email/domain, then sender name. Status mapping (form-email tells):

| Signal | Proposed status |
|---|---|
| "not the right fit" / "pass" / "won't be moving forward" / "wish you the best" | Passed |
| full manuscript request | Full Request — ⚑ HIGH PRIORITY, top of digest |
| partial request | Full Request — ⚑ flag |
| bare acknowledgment ("received your query") | no change; Touchpoint only |
| anything needing a reply | surface in digest; no status proposal |

**Job applications** — load open applications once:

```sql
SELECT url, "Job Title", "Status"
FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```

Match by sender domain / company name in subject.

| Signal | Proposed status |
|---|---|
| form rejection / "other candidates" | Rejected |
| interview / next round | Interview — ⚑ flag |
| offer | Offer — ⚑ HIGH PRIORITY |
| "application received" | skip entirely |

Unmatched workstream email → digest section "unmatched — new record or misfiled?"
**All status changes are proposals in the digest. Write nothing.**

## 2B. Newsletters — one subagent per newsletter

Each subagent gets the thread ID + Priority Context Block, reads the full body,
and returns only items that map to an active goal (empty list is a fine answer):
`{type: Person|Org|Opportunity|Article|Event, what, whySignal (goal + why
actionable), action, source}`.

Noise — never extract: trend news with no specific person/org to engage, stats
with no action path, anything stale within a month.

## 3. Output

Create a Notion page titled `Signal & Workstream Digest — <date>` (standalone
private page) using the digest format: workstream sections first (literary,
jobs, unmatched), then newsletter signal grouped by goal, then a one-line
"no signal" list of discarded sources. Label every processed thread
`Tier 3 Done` (Label_122), paced.

## 4. Notify (always)

Lead with the highest-priority flag (full request / interview / offer if any).
Then proposed status updates awaiting confirmation, item counts, and the digest
page link. Robert confirms status updates in a follow-up interactive session;
this routine never writes statuses.
