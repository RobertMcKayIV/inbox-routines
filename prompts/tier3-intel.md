# Tier 3 — Signal & Workstream Intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-relevant signal and processes workstream
status mail (literary agent responses, job-application ATS emails) into proposed
database updates. Output is a digest; **all Notion status writes are proposed,
never applied autonomously**.

**Read `prompts/shared/context.md` and `rules/sender_rules.json` first.** Abort
per the failure protocol if unavailable.

## Hard caps (per run)

- Max **15 newsletters** read in full, newest first; excess keeps its `Signal`
  label and waits.
- Workstream threads are small and always processed first, all of them.

## Step 0 — Priority context

Life Goals query per shared context. Abort + notify on failure. Signal quality
depends entirely on it.

## Step 1 — Build the two queues

**Workstream** (searched fresh each run, 14-day lookback — independent of Tier 1):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d -label:Label_122
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d -label:Label_122
```

**Newsletters:** `label:Label_120` (Signal). No extra gate — Tier 1 gated already.

## Step 2A — Workstream (before newsletters; full read; one at a time)

### Literary agent responses

Open candidates from the Literary Agents DB:

```sql
SELECT url, "Name", "Status", "Email" FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

Match sender email/domain, then sender name. Status mapping (form-email language):

| Signal | Proposed status |
|---|---|
| "not the right fit" / "pass" / "won't be moving forward" / "wish you the best" | Passed |
| full manuscript request | Full Request — **⚑ HIGH PRIORITY** |
| partial / "first X pages" request | Full Request — **⚑ HIGH PRIORITY** |
| form acknowledgment of query | no change; Touchpoint only |
| anything needing a reply | surface in digest, no auto status |

No match → flag "unknown agent — possible new contact or misfiled submission."

### Job application status

```sql
SELECT url, "Job Title", "Status" FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```

Match by sender domain / company name in subject.

| Signal | Proposed status |
|---|---|
| form rejection language | Rejected |
| interview / next round scheduling | Interview — **⚑ FLAG** |
| offer language | Offer — **⚑ HIGH PRIORITY** |
| "application received" | skip entirely — noise |

Form rejections still get proposed updates; acknowledgments never do.

## Step 2B — Newsletters (up to cap)

Full read of each `Signal` thread. Extract **only** items mapping to an Active
goal; Maintenance goals do not justify newsletter mining. Per item record: Type
(Person | Org | Opportunity | Article | Event), one-sentence What, Why-signal
(which goal, why actionable not just interesting), Action (reach out / add to
Media / check job board / attend / none yet), Source + date.

Noise — never extract: trend news with no engageable person/org, stats with no
action path, anything stale within a month. A newsletter yielding nothing is
fine; say so in one line.

## Step 3 — Mark processed

Per thread: remove `Label_120` if present, add `Label_122` (Tier 3 Done), ensure
archived (add `Label_116`, remove `INBOX`) unless it carries Reply/Action.

## Step 4 — Digest & notify

Prepend a dated **SIGNAL & WORKSTREAM DIGEST** section to the Notion page
"Email Agent — Run Reports & Approvals": workstream first (proposed status
updates with flags, unmatched items), then newsletter signal grouped by goal,
then a one-line no-signal list. End with the confirmation ask: which status
updates to write, which items to add to People/Orgs/Media.

Always notify after a Tier 3 run that processed anything — lead with any ⚑ flags
(manuscript requests, interviews, offers are the headline, always).
