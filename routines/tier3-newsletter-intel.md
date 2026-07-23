# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly pass. Two independent streams:

1. **Newsletter signal** — mine gate-passed (`Signal`-labeled) newsletters for
   items mapping to current goals.
2. **Workstream status** — literary-agent responses and job-application ATS
   emails matched against their Notion databases.

Read-only toward Notion except the digest page. All status updates are
proposals. Runs as a scheduled Routine weekly (Monday early morning).

## Hard limits

- Max 12 newsletters + 15 workstream threads per run. Leftover newsletters
  keep `Signal` and wait for next week.
- Full-body reads are the point here, but one thread at a time.
- No database status writes, no People/Org creates — proposals only.
- The digest page is the only Notion write.

## Step 0 — Context

`rules/labels.yml` + the live Life Goals query
(`collection://35f01712-9793-80d9-a30a-000b32d3c152`, Active/Maintenance).
Abort with a notification if unavailable. Signal quality depends entirely on
current goals — the examples below may be stale; the query is the truth.

## Step 1 — Build queues

**Newsletters:**
```
search_threads  query: "label:Label_120 -label:Label_122"   (Signal minus Tier 3 Done)
                pageSize: 12
```

**Workstream** (searched fresh each run; labels irrelevant, archived included):
```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```
```
from:(greenhouse.io OR greenhouse-mail.io OR lever.co OR workday.com OR myworkday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```
Workstream emails skip the goals gate — active submissions pass by definition.

## Step 2 — Workstream first

### Literary agents — match against `collection://734bb170-b247-48c0-9196-90432af742e9`
```sql
SELECT url, "Name", "Status", "Email" FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```
Match sender email/domain, then sender name. Form-email signal mapping:
- "not the right fit" / "pass" / "won't be moving forward" → propose **Passed**
- full or partial manuscript request → propose **Full Request** + ⚑ HIGH PRIORITY
- bare query acknowledgment → no status change; note only
- anything needing an actual reply → surface at top of digest, no status proposal
No match → "unknown agent — possible new contact or misfiled submission."

### Job applications — match against `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`
```sql
SELECT url, "Job Title", "Status" FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```
Match by sender domain / company name in subject:
- form rejection → propose **Rejected**
- interview / next round → propose **Interview** + ⚑
- offer → propose **Offer** + ⚑ HIGH PRIORITY
- "application received" → skip entirely (noise, no status value)

## Step 3 — Newsletters

Per gate-passed newsletter, full read; extract ONLY items mapping to a current
goal. Each item: **Type** (Person | Org | Opportunity | Article | Event),
**What** (one sentence), **Why signal** (which goal, why actionable),
**Action** (reach out / check job board / attend / read / none yet),
**Source** (newsletter, date).

Noise — never extract: trend news with no one to engage, stats with no action
path, anything stale within a month. An empty extraction from a newsletter is
a valid and common outcome; say so in one line.

After processing each newsletter: add `Tier 3 Done`, keep `Signal` for
provenance.

## Step 4 — Digest

Create one Notion page titled `Signal Digest — [date]` (standalone private
page): workstream section first (⚑ flags on top), then newsletter items
grouped by goal, then a one-line "no signal" list, then proposed status
updates as a checklist Robert can act on.

Then notify: lead with ⚑ flags (manuscript requests, interviews, offers),
then item counts and the digest page link. If a week has zero workstream
movement and zero signal items, skip the page and send nothing.
