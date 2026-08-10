# Tier 3 — Newsletter Signal & Workstream Intelligence (weekly)

Read `prompts/shared-context.md` first. Two input streams, processed
separately: (A) workstream status emails (literary agents, job-application
ATS), (B) gate-passed newsletters. Output is a digest published to Notion +
a notification. DB status changes are proposed, never written.

## 1. Load context and queues

Priority Context block first (abort with notification if unavailable).

**Workstream queue** (14-day lookback, runs first, no gate — active
submissions always qualify):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```
```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

**Newsletter queue** (8-day lookback):

```
label:Label_118 -label:Label_122 newer_than:8d
```

Apply the hard gate on sender + subject only; gate-failed newsletters just get
`Label_122` (Tier 3 Done) and are skipped. Read at most **15 newsletters** per
run; if more gate-pass, prioritize by goal relevance and mark the rest Done
with a note in the digest ("skipped N low-priority sources").

## 2A. Workstream emails (one at a time, full read)

**Literary agents** — match sender email/domain/name against Literary Agents
DB `collection://734bb170-b247-48c0-9196-90432af742e9` (rows with Status not
in Passed / Signed / Decided Not to Submit). Form-email status mapping:

| Signal | Proposal |
|---|---|
| "not the right fit", "pass", "won't be moving forward", "wish you the best" | → Passed |
| full manuscript request | → Full Request ⚑ HIGH PRIORITY |
| partial request ("first X pages") | → Full Request ⚑ |
| bare acknowledgment ("received your query") | no change; Touchpoint only |
| anything needing a reply | surface in digest, no status change |

**Job applications** — match sender domain / company name against Job
Applications DB `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` (Status
not in Hired / Declined / Rejected / Ghosted / Missed Deadline / Decided
Against):

| Signal | Proposal |
|---|---|
| form rejection ("other candidates", "not moving forward") | → Rejected |
| interview / next round | → Interview ⚑ |
| offer | → Offer ⚑ HIGH PRIORITY |
| "application received" | skip entirely |

Unmatched workstream emails: flag "unknown agent / unmatched application" in
the digest. All status changes are **proposals** in the digest.

## 2B. Newsletters (gate-passed only, full read)

Extract only items mapping to an Active goal; ignore everything else. Per
item: Type (Person | Org | Opportunity | Article | Event), one-sentence What,
Why-signal (which goal, why actionable), Action (reach out / add to Media /
check job board / attend / none yet), Source + date.

Noise (do not extract): trend news with no one to engage, stats without an
action path, anything stale within a month.

Mark each processed newsletter `Label_122` when done.

## 3. Publish the digest

Create a Notion page (standalone private page) titled
`Signal Digest — [date]`, workstream section first:

```
══ WORKSTREAM UPDATES ══
LITERARY: [Agent | Agency — signal. Proposed: → status] (⚑ flags on top)
JOBS:     [Company | Role — signal. Proposed: → status]
Unmatched: [...]

══ NEWSLETTER SIGNAL ══  (grouped by goal)
• item — what. why. Action: ...  (Source, date)
Sources reviewed: N   Extracted: N   Skipped: [...]
```

Full/partial manuscript requests and offers always lead the digest.

## 4. Report

Notify with the digest link and the 1–3 headline items (⚑ flags first, else
top signal). Silent only if both queues were empty. Never write status
changes to Notion — Robert confirms from the digest.
