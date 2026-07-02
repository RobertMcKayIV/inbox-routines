# Tier 3 — Signal & Workstream Intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-mapped signal and processes workstream status
mail (literary agent responses, job-application ATS emails). Output is a digest
delivered by notification. Proposed status updates are staged, never written.

First read `prompts/shared-context.md` and `config/labels.json`. Load the Life Goals
Priority Context Block. **Caps: 15 newsletters, 20 workstream threads per run.**

## 1. Build the queues

- **Newsletters:** `tier3_newsletter_queue` query (Signal-labeled, not yet
  "Tier 3 Done"), newest first. These already passed the gate in Tier 1.
- **Workstream:** run `tier3_workstream_literary` and `tier3_workstream_jobs`
  queries. Workstream mail skips the gate — active submissions always qualify.

## 2. Workstream first (deterministic; one thread at a time, full read)

**Literary:** load open agents once —
`SELECT url, "Name", "Status", "Email" FROM "<literary_agents>" WHERE "Status" NOT IN ('Passed','Signed','Decided Not to Submit')`.
Match sender email/domain, then sender name. Status mapping:

| Signal in email | Proposed status |
|---|---|
| "not the right fit", "pass", "won't be moving forward", "wish you the best" | Passed |
| full manuscript request | Full Request — ⚑ HIGH PRIORITY, top of digest |
| partial / "first X pages" request | Full Request — ⚑ flag |
| form acknowledgment of query | no change; log Touchpoint only |
| anything needing a reply | surface in digest, no status change |

**Jobs:** load open applications —
`SELECT url, "Job Title", "Status" FROM "<job_applications>" WHERE "Status" NOT IN ('Hired','Declined','Rejected','Ghosted','Missed Deadline','Decided Against')`.
Match by sender domain or company in subject. Mapping: form rejection → Rejected;
interview/next round → Interview ⚑; offer → Offer ⚑ HIGH PRIORITY; "application
received" → skip entirely.

Unmatched workstream mail → flag as "unknown agent / unmatched application" with a
suggested action. A form rejection still warrants a status proposal.

## 3. Newsletters (full read, extract sparingly)

For each queued newsletter, extract **only** items mapping to an Active goal. Per
item: Type (Person | Org | Opportunity | Article | Event), what (one sentence), why
it's signal (which goal, why actionable), action (reach out / add to Media / check
job board / attend / none yet), source + date. Noise — general trend news, stats
without an action path, anything stale — extract nothing. A newsletter yielding zero
items is fine; list it under "no signal" with a one-line reason.

## 4. Mark, digest, notify

Apply "Tier 3 Done" to every processed thread (newsletter and workstream) as you go.

Assemble the digest: workstream section first (literary, then jobs, flags on top),
then newsletter signal grouped by goal, then no-signal sources, then unmatched items.
Send it as the notification (`<routine_summary>`: lead with the single most important
item — a full request or offer beats everything). Close with the staged status
updates awaiting confirmation; they are written to Notion only from an interactive
session after Robert confirms.
