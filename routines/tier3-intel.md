# Routine: tier3-intel

Weekly pass over gate-passed newsletters (signal extraction mapped to Life Goals) and
workstream emails (literary agent responses, job-application ATS mail → proposed status
updates). Digest out; DB writes staged, not written. This tier never ran in Cowork —
start conservative.

**Scheduled-run cadence:** 1×/week, Sunday evening (~7pm ET).

## Hard limits

- ≤10 newsletters full-read per run; excess keeps `Signal` for next week (note the
  carry-over in the digest).
- Workstream emails processed before newsletters, one at a time, full read.
- No DB status writes without an approval-page checkmark. Digest is read-only output.

## Steps

### 0. Context

Shared Life Goals gate (`routines/_shared/life-goals-gate.md`). Abort + notify on failure.

### 1. Queues

**Newsletters:** `label:<Signal-id> -label:<Tier 3 Done-id>` (Tier 1 already gate-checked
these; re-verify the gate on subject/sender before reading any body — goals may have
changed since labeling).

**Workstream** (no Life Goals gate — active submissions pass automatically):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request"
 OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR
 subject:"moving forward" OR subject:"next steps" OR subject:interview OR
 subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR
 taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

Skip threads already labeled `Tier 3 Done`.

### 2A. Workstream (first)

**Literary agents** — match sender email/domain, then name, against:

```sql
SELECT url, "Name", "Status", "Email"
FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

| Signal | Proposed status |
|---|---|
| "not the right fit" / "pass" / "not for us" / "won't be moving forward" / "wish you the best" | → Passed |
| "full manuscript" / "full request" | → Full Request ⚑ HIGH PRIORITY |
| "partial" / "first X pages" | → Full Request ⚑ |
| form acknowledgment ("received your query") | no change; Touchpoint only |
| anything needing a reply | surface in digest, no auto-status |

No match → digest as "unknown agent — possible new contact or misfiled submission."

**Job applications** — match sender domain / company in subject against:

```sql
SELECT url, "Job Title", "Status"
FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline',
                       'Decided Against')
```

| Signal | Proposed status |
|---|---|
| form rejection / "other candidates" / "not moving forward" | → Rejected |
| "schedule" / "interview" / "next round" | → Interview ⚑ |
| "offer" / "pleased to extend" | → Offer ⚑ HIGH PRIORITY |
| "application received" / "we'll be in touch" | skip entirely |

Form rejections still get processed — a rejection is a status update. Unmatched →
digest as "unmatched application."

### 2B. Newsletters

Per gate-passed newsletter, full read; extract ONLY items mapping to an Active goal
(Maintenance goals: contact-relevant items only). Per item: Type (Person | Organization |
Opportunity | Article | Event), What (one sentence), Why-signal (which goal, why
actionable), Action (reach out / add to Media / check job board / attend / none yet),
Source. Noise (no extraction): trend news with no engageable person/org, stats with no
action path, anything stale within a month.

### 3. Digest

Write the digest (workstream first, then newsletter signal grouped by goal domain, then
no-signal list with one-line reasons) to a dated Notion page under the Email Agent
Approvals parent, and put every proposed status update on the approvals page as a
checkbox item. Label everything processed `Tier 3 Done`.

### 4. Notify

Always notify with the headline items: any ⚑ flags first (full requests, interviews,
offers), then counts (workstream updates proposed, signal items extracted, sources
reviewed). Link the digest page. If both queues were empty: silent.

### Graduation path

After ~3 clean weeks (Robert approving workstream status updates unedited), flip
workstream writes to direct-with-notification; newsletter mining stays staged
indefinitely (taste is a parameter — if signal is off, the fix is updating Life Goals,
not this prompt).
