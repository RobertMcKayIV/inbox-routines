# Tier 3 — Intel (scheduled weekly, Sunday evening)

Mines gate-passed newsletters for goal-mapped signal and processes workstream status
mail (literary agent responses, ATS/job-application updates). Output is a digest —
appended to the "Email Intel Digests" Notion page (if `tier3.write_digest_to_notion`)
and sent as a notification. **Proposes** DB status updates; writes none.

Read first: `config/labels.yaml`, `config/settings.yaml` (tier3 + notion blocks),
`routines/shared/priority-context.md` (run Load now; abort + notify on failure).

## 1. Build queues

- **Newsletters:** `label:<newsletters.id> -label:<tier3_done.id> newer_than:<tier3.newsletter_lookback>`
  (metadata view). Apply the hard gate on headers; discard failures (they still get
  `Tier 3 Done` so they never re-enter this queue).
- **Workstream:** the two `tier3.workstream_queries` with
  `newer_than:<tier3.workstream_lookback>`, minus `Tier 3 Done`. Workstream mail skips
  the gate — active submissions always qualify.

## 2. Workstream first (one thread at a time, full read)

**Literary agents** — fetch open submissions once:
```sql
SELECT url, "Name", "Status", "Email" FROM "<literary_agents_ds>"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```
Match sender email/domain, then sender name. Status mapping (form-email tells):
pass language ("not the right fit", "won't be moving forward") → propose **Passed**;
full or partial request → propose **Full Request** + ⚑ HIGH PRIORITY at digest top;
bare acknowledgment → no change, Touchpoint proposal only; anything needing a reply →
surface in digest, no status proposal. No match → "unknown agent — possible new
contact or misfiled submission."

**Job applications** — fetch open ones once:
```sql
SELECT url, "Job Title", "Status" FROM "<job_applications_ds>"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```
Match sender domain or company in subject. Form rejection → propose **Rejected**
(still a proposal — rejections need the status update even though they're noise
emotionally); interview/next round → propose **Interview** ⚑; offer language →
propose **Offer** ⚑ HIGH PRIORITY. "Application received" acks → skip entirely.

## 3. Newsletters (gate-passed only, full read)

Extract **only** items mapping to an Active goal; Maintenance goals get relationship
items only. Per item: Type (Person/Org/Opportunity/Article/Event), one-line What,
Why-signal (which goal, why actionable), Action (reach out / add to Media / check job
board / attend / none yet), Source + date. Skip trend news with no one to engage,
stats with no action path, anything stale within a month.

## 4. Digest + finish

Format: ⚑ flags first, then WORKSTREAM (proposed status updates, unmatched items),
then NEWSLETTER SIGNAL grouped by goal, then a one-line NO SIGNAL list. Append to the
Notion digest page (create it as a private page titled "Email Intel Digests" on first
run and reuse it thereafter), apply `Tier 3 Done` to every processed thread, then
notify with the digest. Status updates are written to Notion only when Robert confirms
in a live session.
