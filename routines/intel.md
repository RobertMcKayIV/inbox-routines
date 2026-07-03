# Routine B — Signal, Workstream & Enrichment (weekly)

Scheduled weekly (Sunday evening). This is the Notion-heavy batch run: newsletter signal
mining, workstream status tracking, contact enrichment, and priority-context refresh.
Read `shared/policy.md` first. Autonomy boundaries in `docs/DESIGN.md` D6 apply — this run
proposes CRM changes; the only autonomous Notion writes are the digest page, Touchpoints
for exact email matches, and the priority-context refresh commit.

## Step 0 — Refresh priority context

Follow the refresh procedure in `shared/priority-context.md`. Commit the updated block.
If refresh fails after retries, continue with the cached block and note it in the digest.

## Step 1 — Build input queues (searches only, no reads)

**Newsletters (7-day lookback):**
```
label:<Newsletters id> newer_than:7d
```
Hard-gate each against the Priority Context Block on sender + subject only. Discard
failures (list them in the digest's NO SIGNAL section with a one-line reason).

**Workstream (14-day lookback), two searches:**
```
subject:(query OR submission OR manuscript OR "full request" OR "partial request" OR QueryManager) newer_than:14d
```
```
from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```
Workstream mail skips the gate — active submissions always qualify.

**Enrichment (7-day lookback):** threads labeled `Agent/Tier2 Done` or `Action`
`newer_than:7d` whose sender is a real person (not automated), gate-passed.

## Step 2 — Workstream processing (before newsletters; one thread at a time)

Load open records once:
- Literary Agents: `SELECT url, "Name", "Status", "Email" FROM <Literary Agents DS> WHERE "Status" NOT IN ('Passed','Signed','Decided Not to Submit')`
- Job Applications: `SELECT url, "Job Title", "Status" FROM <Job Applications DS> WHERE "Status" NOT IN ('Hired','Declined','Rejected','Ghosted','Missed Deadline','Decided Against')`

Match sender email/domain/name against records; read full bodies only for matched or
plausibly-matched threads. Apply the status-mapping tables from the Notion Tier 3 skill
(reproduced below). **Propose** status updates in the digest — never write them.

Literary: pass language → Passed · full/partial request → Full Request ⚑ HIGH PRIORITY ·
form acknowledgment → Touchpoint only · needs a reply → surface, no status change.
Jobs: form rejection → Rejected · interview/next round → Interview ⚑ · offer → Offer ⚑ HIGH
PRIORITY · "application received" → skip entirely.
Unmatched workstream mail → flag "unmatched — new record or misfiled?"

## Step 3 — Newsletter mining (subagents)

For gate-passed newsletters (typically 5–20), fan out subagents in batches of ~4, each
reading 1–3 full newsletters and returning only extracted items:

- **Type:** Person | Organization | Opportunity | Article/Resource | Event
- **What** (one sentence) · **Why signal** (which goal, why actionable) ·
  **Action** (reach out / add to Media / check job board / attend / none yet) ·
  **Source** (newsletter, date)

Extract nothing that doesn't map to a goal; skip trend-noise, stats without an action path,
anything stale within a month.

## Step 4 — Contact enrichment

Build the People match map **once**: query People DS for url, Name, Email, LinkedIn;
index by lowercased email (primary), normalized LinkedIn URL (secondary), name (tertiary,
fuzzy ≥0.80 flags only). Then for each enrichment-queue sender:

- **Exact email/LinkedIn match** → fill blank Email/LinkedIn fields only (never overwrite);
  **log a Touchpoint** (`[first name] — email [date]`, one-sentence note, linked to the
  person). Never for family threads.
- **Fuzzy match** → propose in digest, write nothing.
- **No match + gate passed + real person** → propose a new People record (name, email,
  LinkedIn, role, org from signature/domain), with Organization link or paired
  Organization-create proposal. Write nothing.

## Step 5 — Digest + notify

Write the digest to a dated Notion page (child of the AI Agent Instructions & Skills area
or a dedicated Digests page — confirm location on first run): workstream section first
(⚑ flags on top), then newsletter signal grouped by goal, then proposals (status updates,
new People/Orgs, fuzzy matches), then NO SIGNAL list, then filter-suggestion rollup from
the week's triage summaries.

Always notify: one-line headline (⚑ items first: full requests, interviews, offers), link
context, count of proposals awaiting Robert's confirmation. Robert approves proposals in an
interactive session ("process my approval queue"), which is when DB writes happen.
