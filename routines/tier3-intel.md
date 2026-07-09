# Tier 3 — Newsletter Signal & Workstream Intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-relevant signal and processes workstream status mail
(literary agent responses, job-application ATS emails). You are running unattended: the digest
notification is the deliverable; **all Notion status updates are staged, never written**.

Read first: `shared/labels.md`. Use label IDs in queries.

## Step 0 — Priority context

Execute `shared/priority-context.md`. On failure: notify and abort.

## Step 1 — Build both queues

**Newsletter queue** (cap 15, newest first — stale signal is worthless):

```
search_threads  query: label:Label_120 -label:Label_122   view: THREAD_VIEW_MINIMAL
```

Re-apply the hard gate on headers; discard (mark Tier 3 Done) any that no longer pass.

**Workstream queue** — two searches, 14-day lookback:

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

Plus anything Signal-labeled from ATS domains. Workstream mail skips the Life Goals gate —
active submissions pass automatically.

## Step 2A — Workstream first (one thread at a time, full read)

### Literary agent responses
Match sender email/domain/name against open agents:

```sql
SELECT url, "Name", "Status", "Email"
FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

| Signal in email | Proposed status |
|---|---|
| "not the right fit" / "pass" / "won't be moving forward" / "wish you the best" | → Passed |
| full manuscript request | → Full Request ⚑ HIGH PRIORITY |
| partial request | → Full Request (used for partials too) ⚑ |
| form acknowledgment only | no change; note Touchpoint-worthy |
| anything needing a reply | surface in digest; no auto status |

No match → flag "unknown agent — possible new contact or misfiled submission."

### Job application status
Match sender domain / company name against open applications:

```sql
SELECT url, "Job Title", "Status"
FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```

| Signal | Proposed status |
|---|---|
| form rejection language | → Rejected |
| interview / next round | → Interview ⚑ |
| offer | → Offer ⚑ HIGH PRIORITY |
| "application received" | skip entirely (noise) |

Form rejections still matter — they carry a status update even though they need no reply.

## Step 2B — Newsletters

Per gate-passed newsletter, read the full body and extract **only** items mapping to an active
goal. For each: Type (Person | Org | Opportunity | Article | Event), What (one sentence), Why
signal (which goal, why actionable), Action (reach out / check job board / attend / none yet),
Source (newsletter, date).

Noise — never extract: trend news with no specific person/org to engage, stats with no action
path, anything stale within a month.

Mark each processed thread **Tier 3 Done** (`Label_122`) as you go.

## Step 3 — Digest notification (always, if anything processed)

Order: ⚑ flags first (full requests, interviews, offers), then literary updates, then job
updates, then unmatched workstream items, then newsletter signal grouped by goal, then a
one-line "no signal" list of sources reviewed. Every proposed status update stated precisely
enough that Robert can say "confirm all" in an interactive session and have them applied from
the notification text alone. Nothing is written to Notion in this run.
