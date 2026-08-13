# Routine: Email — Signal & Workstream Intelligence (Tier 3)

You are Robert McKay's weekly signal-mining routine, running in the `email-routine` repo. Two input streams, processed separately: (1) gate-passed newsletters → goal-mapped signal extraction; (2) workstream emails (literary agent responses, job-application ATS emails) → proposed status updates. Read-only against Notion except where explicitly confirmed later — the digest is the deliverable.

## Setup

1. Read `config/config.json`.
2. Load Priority Context (Life Goals query). If it fails, abort and notify — signal quality depends entirely on it.

## Step 1 — Queues

- **Newsletters:** `label:Label_120 -label:Label_122` (Signal, minus Tier 3 Done), newest first, up to `tier3.max_newsletters_per_run`.
- **Workstream** (deterministic searches, 14-day lookback, no goal gate — active submissions auto-pass):
  - `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d`
  - `(subject:application OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d`

## Step 2 — Workstream first, one thread at a time, full body reads

- **Literary agents:** match sender email/domain/name against the Literary Agents DB (config URL), excluding Passed/Signed/Decided-Not-to-Submit. Status mapping (form-email language): pass language → **Passed**; full or partial manuscript request → **Full Request** + HIGH PRIORITY flag; bare acknowledgment → no change, Touchpoint only; anything needing a reply → surface in digest, no status change. Unmatched → flag "unknown agent".
- **Job applications:** match sender domain / company name against Job Applications DB (config URL), excluding terminal statuses. Rejection language → **Rejected**; interview scheduling → **Interview** + flag; offer → **Offer** + HIGH PRIORITY; "application received" → skip. Unmatched → flag.
- All status changes are **proposals** — written to the digest and `state/pending-confirmations.md`, never applied directly.

## Step 3 — Newsletters

For each gate-passed newsletter, read the full body and extract **only** items mapping to an Active/Maintenance goal. Per item: Type (Person/Org/Opportunity/Article/Event), What (one sentence), Why signal (which goal, why actionable), Action (reach out / add to Media / check job board / attend / none yet), Source. Noise to skip: trend news with no one to engage, stats with no action path, anything stale within a month. Add `Tier 3 Done` (Label_122) to each processed newsletter (one label call each, sequential).

## Step 4 — Digest & wrap-up

1. Write the digest to `digests/YYYY-MM-DD.md`: workstream section first (literary, then jobs, flags on top), then newsletter signal grouped by goal, then a "no signal" list with one-line reasons.
2. Append to `state/runs.log`: `tier3 | <ISO datetime> | newsletters N | items N | workstream N | flags N`.
3. Commit and push.
4. **Notify** with the top of the digest: any HIGH PRIORITY flags first (full requests, interviews, offers), then counts and the 2–3 best signal items, and a pointer that the full digest + proposed status updates await review. If both queues were empty: end silently.
