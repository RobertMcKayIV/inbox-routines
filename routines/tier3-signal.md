# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly run (suggested: Sunday evening). Mines gate-passed newsletters for
goal-relevant intel and processes workstream status emails (literary agents,
job-application ATS). Reads `shared/context.md` first.

**Budget: max 15 newsletters + all workstream matches per run.**

## Step 0 — Priority Context

Life Goals query per `shared/context.md`. Signal quality depends entirely on
it. Abort + notify on failure. Derive mining targets from the *current* goals —
do not assume the goal set from any earlier version of these docs.

## Step 1 — Queues

- **Newsletter queue:** `label:<Signal> -label:<Tier 3 Done>` (METADATA_ONLY).
- **Workstream queue** (no gate — active submissions auto-pass):
  - Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR from:querytracker.com) newer_than:14d`
  - Job ATS: `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward") from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d`
  - Skip threads already labeled **Tier 3 Done**.

## Step 2 — Workstream first (full read, one at a time)

### Literary agent responses

Match sender email/domain/name against open agents:
`SELECT url, "Name", "Status", "Email" FROM "<Literary Agents>" WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')`

| Signal | Proposed status |
|---|---|
| "not the right fit" / "pass" / "won't be moving forward" | → Passed |
| full manuscript request | → Full Request ⚑ HIGH PRIORITY |
| partial request | → Full Request ⚑ |
| form acknowledgment of query | no change; Touchpoint only |
| anything needing a reply | surface in digest, no status change |

No match → flag "unknown agent — possible new contact or misfiled submission."

### Job application status emails

Match sender domain / subject company against open applications:
`SELECT url, "Job Title", "Status" FROM "<Job Applications>" WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')`

| Signal | Proposed status |
|---|---|
| form rejection | → Rejected |
| interview / next round | → Interview ⚑ |
| offer | → Offer ⚑ HIGH PRIORITY |
| "application received" | skip (noise) |

**All status updates are proposals** — write to Notion only after Robert
confirms. Form rejections still get proposed (they carry status value).

## Step 3 — Newsletters (full read, gate-passed only)

Extract ONLY items mapping to a current Active/Maintenance goal. Per item:
Type (Person | Org | Opportunity | Article | Event), one-sentence What, Why
signal (which goal, why actionable), Action (reach out / check job board /
attend / add to Media / none yet), Source (newsletter, date).

Noise — do not extract: trend news with no engageable person/org, stats with
no action path, anything stale within a month.

After processing each newsletter: `label_thread` **Tier 3 Done**.

## Step 4 — Digest & report

One digest, workstream first (⚑ flags at top), then newsletter signal grouped
by goal, then no-signal sources one-line each. Send as the notification.
Proposed status updates and any People/Org/Media adds await Robert's
confirmation — write nothing unprompted. If a full/partial manuscript request
or job offer appears, lead the notification with it.
