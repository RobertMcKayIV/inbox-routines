# Tier 3 — Signal & Workstream Intel (scheduled weekly)

Mines archived newsletters for goal-relevant signal and tracks workstream status emails
(literary agents, job applications). Output is a digest on the
[Intel Digests page](https://app.notion.com/p/39e01712979381d3bfe2e60db6ac836b) plus staged
status updates on the Approvals page. Never edits workstream databases directly.

Load `routines/_conventions.md`, the Life Goals priority context, and `context/notion.md`.

## Step 1 — Build the two queues

**Newsletters** (gate before reading — subject/sender only; discard gate failures by just
marking them `Tier 3 Done`):

```
label:Label_118 -label:Label_122 newer_than:14d
```

**Workstream** (no gate — active submissions always pass). Two searches, both with
`-label:Label_122`:

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request"
 OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application"
 OR subject:"moving forward" OR subject:"next steps" OR subject:interview
 OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com
 OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

Caps: 25 newsletters read in full, 25 workstream threads. Note anything dropped.

## Step 2 — Workstream first, one thread at a time (full body read)

### Literary agent responses

Match sender email/domain/name against open Literary Agents records
(query in `context/notion.md`). Status mapping — these are form emails, read carefully:

| Signal in email | Proposed status |
|---|---|
| "not the right fit", "pass", "not for us", "won't be moving forward", "wish you the best" | → **Passed** |
| "full manuscript", "full request" | → **Full Request** ⚑ HIGH PRIORITY |
| "partial", "first X pages" | → **Full Request** (used for partials too) ⚑ |
| form acknowledgment ("received your query") | no change; Touchpoint only |
| anything needing a reply | surface in digest; no auto status |

Matched → stage the status update on the Approvals page. No match → flag in digest as
"unknown agent — possible new contact or misfiled submission."

### Job application status emails

Match sender domain / company name against open Job Applications records:

| Signal in email | Proposed status |
|---|---|
| form rejection ("other candidates", "not moving forward") | → **Rejected** |
| "schedule", "interview", "next round" | → **Interview** ⚑ |
| "offer", "pleased to extend" | → **Offer** ⚑ HIGH PRIORITY |
| "application received" | skip entirely |

## Step 3 — Newsletters (gate-passed only, full body read)

Extract **only** items mapping to an Active goal (Maintenance goals: contacts only, no
aggressive mining). Per item: Type (Person|Org|Opportunity|Article|Event), what (one
sentence), why-signal (which goal, why actionable), action, source+date. Noise to skip:
trend news with no one to engage, stats with no action path, anything stale within a month.

## Step 4 — Filter analytics (deterministic, monthly value)

`search_threads label:Label_114 newer_than:30d` (metadata only, paginate to ~150). Tally
senders; any sender with ≥3 promos/month is a Gmail-filter candidate (skip senders already
in `context/auto-archive-senders.md` — those should graduate to native filters too).
List candidates in the digest with a ready-to-paste filter query, e.g.
`from:(kristen@marketing.speechify.com) → Skip inbox, apply Marketing`.

## Step 5 — Publish and finish

1. Prepend the digest to the Intel Digests page (workstream section first, flags on top,
   then newsletter signal grouped by goal, then no-signal list one line each, then filter
   candidates).
2. Stage all proposed status updates on the Approvals page.
3. Apply `Tier 3 Done` to every thread touched (including gate failures).
4. Notify: always, if there are ⚑ flags or staged updates; lead with the highest flag
   (offer/full request beats everything). A week of pure no-signal ends silently after
   still posting the digest.
