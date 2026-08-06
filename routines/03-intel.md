# Routine 3 — Intel (Newsletters + Workstream)

Weekly signal extraction. Suggested schedule: Sunday 7pm ET.

Read `routines/00-shared.md` first. Load the priority context (abort on failure) —
signal quality depends entirely on it.

## Step 1 — Build two queues

**Newsletters** (gate first, read later):

```
label:Label_118 -label:Label_122 newer_than:7d
```

Gate each on sender + subject only; discard failures (label them `Tier 3 Done` so they
don't recur). Cap: 20 gate-passed newsletters per run.

**Workstream** (no gate — active submissions auto-pass):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

Skip anything already labeled `Tier 3 Done`.

## Step 2 — Workstream first, one thread at a time (full read)

**Literary agents** — match sender email/domain/name against open records:

```sql
SELECT url, "Name", "Status", "Email"
FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

Status mapping (form-email language): pass language → propose **Passed**; full or
partial request → propose **Full Request** + FLAG HIGH PRIORITY; bare acknowledgment →
no change; anything needing a reply → surface in digest, no auto-update. Unmatched →
flag "unknown agent."

**Job applications** — match sender domain / company in subject against open records:

```sql
SELECT url, "Job Title", "Status"
FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```

Form rejection → propose **Rejected**; interview/next round → **Interview** + FLAG;
offer → **Offer** + FLAG HIGH PRIORITY; "application received" → skip entirely.

**Propose all status updates in the digest — write nothing without confirmation.**
Label processed threads `Tier 3 Done` as you go.

## Step 3 — Newsletters (full read of gate-passed only)

Extract only items that map to an Active goal; Maintenance goals get relationship items
only, not aggressive mining. Per item: Type (Person | Org | Opportunity |
Article/Resource | Event), one-sentence What, Why-signal (which goal, why *actionable*),
Action (reach out / check job board / attend / add to Media / none yet), Source.

Noise — do not extract: trend news with no one to engage, stats with no action path,
anything stale within a month. Label read newsletters `Tier 3 Done`; apply `Signal`
(`Label_120`) to newsletters that yielded items.

## Step 4 — Deliver the digest

Write the digest (workstream section first, flags on top; then newsletter signal grouped
by goal; then a "no signal" list with one-line reasons) to a Notion page in the AI Agent
Instructions & Skills workspace area — one page per week, titled
`Signal & Workstream Digest — [date range]` — and send a notification leading with any
HIGH PRIORITY flags, linking the page, and listing proposed status updates so Robert can
reply "confirm" to have a session write them.

Also include the week's Gmail-filter candidates: senders the triage runs classified
repeatedly that deserve zero-token native filters.
