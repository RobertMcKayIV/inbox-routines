# Tier 3 — Newsletter Signal & Workstream Intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-relevant signal and processes workstream status emails (literary agents, job applications). Read-only digest; all Notion status updates are proposals.

Load `config/config.yaml`, `config/labels.json`. Run the Life Goals SQL query (Step 0 as in Tier 1); abort on failure.

## Step 1 — Build queues
**Newsletter queue:** `label:<Signal id> -label:<Tier 3 Done id>`, cap `tier3_newsletters_per_run` (25), oldest first.

**Workstream queue** (14-day lookback, gate exempt):
```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```
```
(subject:application OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```
Skip any thread already labeled Tier 3 Done.

## Step 2A — Workstream first, one thread at a time
**Literary agents** — match sender email/domain/name against:
```sql
SELECT url, "Name", "Status", "Email" FROM "<notion.literary_agents>"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```
Status mapping (form-email language): pass language ("not the right fit", "won't be moving forward", "wish you the best") → propose **Passed**; full-manuscript request → propose **Full Request**, ⚑ HIGH PRIORITY; partial request → **Full Request** + ⚑; bare acknowledgment → no change; anything needing a reply → surface only.
No match → flag "unknown agent — possible new contact or misfiled."

**Job applications** — match sender domain / company in subject against:
```sql
SELECT url, "Job Title", "Status" FROM "<notion.job_applications>"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')
```
Form rejection → propose **Rejected**; interview/next round → **Interview** ⚑; offer → **Offer** ⚑ HIGH PRIORITY; "application received" → skip entirely.

## Step 2B — Newsletters
For each queued newsletter, read the full body and extract **only** items mapping to a Step 0 goal. Per item: Type (Person|Org|Opportunity|Article|Event), what (one sentence), which goal and why actionable, suggested action, source + date. Noise (trend news with no engagement path, stats without action, anything stale) is not extracted. A newsletter yielding nothing gets a one-line "no signal" entry.

## Step 3 — Stale-Reply audit (replaces the old chat poll)
Search `label:<Reply id> in:inbox older_than:7d`. Also remove the Reply label from any thread where Robert sent the last message. List remaining stale Reply threads (sender, subject, age) in the digest — never auto-demote.

## Step 4 — Mark done + digest
Apply Tier 3 Done to every processed thread (sequential calls; on 429 stop and report the frontier).

Notify with the digest: workstream section first (⚑ flags at top), then newsletter signal grouped by goal, then stale-Reply list, then proposed status updates awaiting approval. If Robert has opted for a Notion copy, append the digest to the designated Notion page as well.
