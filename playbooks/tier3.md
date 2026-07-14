# Tier 3 — Weekly signal & workstream digest

Mines gate-passed newsletters for goal-relevant intel and matches workstream emails (literary submissions, job applications) against their Notion trackers. Output is a digest page in Notion + a notification. **Proposes status updates; never writes them without confirmation.**

## Setup

Read `playbooks/shared.md`; load priority context per shared.md.

## Queues

- **Newsletters:** `label:Label_120 -label:Label_122` (Signal minus Tier 3 Done), `pageSize: 50`. **Cap: 12 bodies read per run**, newest first; leftovers keep their Signal label and wait.
- **Workstream (14-day lookback, no gate — active submissions always qualify):**
  - `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d`
  - `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward" OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d`

Process workstream first, one thread at a time, full body.

## Workstream matching

**Literary:** fetch open submissions once —
`SELECT url, "Name", "Status", "Email" FROM "collection://734bb170-b247-48c0-9196-90432af742e9" WHERE "Status" NOT IN ('Passed','Signed','Decided Not to Submit')` — match sender email/domain, then sender name. Signals: pass language ("not the right fit", "won't be moving forward") → propose **Passed**; full or partial request → propose **Full Request** + ⚑ HIGH PRIORITY at top of digest; bare acknowledgment → no status change; anything needing a reply → surface only.

**Jobs:** fetch open applications once —
`SELECT url, "Job Title", "Status" FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6" WHERE "Status" NOT IN ('Hired','Declined','Rejected','Ghosted','Missed Deadline','Decided Against')` — match by company domain/name. Form rejection → propose **Rejected**; interview/next round → propose **Interview** ⚑; offer → propose **Offer** ⚑ HIGH PRIORITY; "application received" → skip entirely.

Unmatched workstream email → list as "unmatched — new record or misfiled?".

## Newsletter mining

Per gate-passed newsletter, read the body and extract **only** items mapping to a current goal. Per item: Type (Person/Org/Opportunity/Resource/Event), what (one sentence), why it's signal (which goal, why actionable), suggested action, source+date. Noise (do not extract): trend commentary with nobody to engage, stats without an action path, anything that goes stale within a month. A newsletter yielding nothing is fine — list it under "no signal" with a five-word reason.

## Stale-Reply report

Search `label:Label_8246006494034532062 in:inbox older_than:7d`, headers only. List sender/subject/age for each — Robert decides; do not demote or draft.

## Output

1. Create a Notion page (workspace-level, title `Signal & Workstream Digest — YYYY-MM-DD`): workstream section first (⚑ items on top), then newsletter signal grouped by goal, then no-signal list, then stale-Reply list, then proposed status updates as a checklist.
2. Label all processed newsletter threads `Label_122` (Tier 3 Done). Workstream threads read here get `Label_122` too.
3. Notify: lead with ⚑ items (or "no workstream movement"), item counts, link to the digest page. A completely empty week (no queues, no stale replies) → no page, no notification.
