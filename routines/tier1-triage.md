# Tier 1 — Label & Archive Triage

Cheap, frequent, header-only pass. Suggested cadence: 3×/day.
Reads `shared/context.md` first. Never reads full thread bodies. Never drafts.

**Budget: max 50 threads per run.** If more remain, stop — the next run picks
them up. This is the design, not a failure.

## Step 0 — Priority Context

Run the Life Goals query from `shared/context.md`. Abort + notify on failure.

## Step 1 — Build queues (label IDs from shared/labels.json)

- **Q1 (new mail):** `in:inbox -label:<Triaged>` — pageSize 50, `THREAD_VIEW_MINIMAL`.
  **Client-side guard:** the search index lags recent writes and matches at
  message level, so skip any returned thread whose `labelIds` already include
  Triaged. Fetch the queue once up front; never re-query mid-run.
- **Q2 (reactivated):** `in:inbox label:<Triaged> newer_than:2d` — `METADATA_ONLY`.
  Keep only threads whose **latest message is inbound** (sender ≠ rjmckayiv) and
  which carry none of Reply/Action/Follow Up. Reclassify those (labels are
  idempotent; brief double-processing inside the 2d window is acceptable).

If Q1 exceeds the 50-thread page, process the first page only and report the
`resultCountEstimate` in the notification.

## Step 2 — Classify each thread (subject + sender + snippet only)

Decision tree, first match wins; actionable labels may stack per context rules:

1. Clear spam/phishing → `SPAM`, done (report it).
2. Family sender → **Reply**, add **Tier 2 Queue**.
3. Needs Robert's written response (direct question, meeting request, intro,
   deliverable, deadline, decision) → **Reply**, add **Tier 2 Queue**.
4. Cold recruiter outreach → **Reply** + **IMPORTANT**, add **Tier 2 Queue**.
5. Robert sent the last message and likely expects an answer → **Follow Up**.
6. Notification requiring a click/decision → **Action**; if the hard gate
   passes (sender/subject maps to a goal), also add **Tier 2 Queue**.
7. Newsletter → **Newsletters**; hard gate: pass → also **Signal**.
   Either way archive.
8. Marketing/promo/cold sales → **Marketing**, archive.
9. Automated notification, receipt, confirmation, analytics, pure-CC → **FYI**, archive.
10. Anything else → **FYI** (keep in inbox only if genuinely unsure).

Reply vs Action tiebreak: writing words = Reply; clicking/deciding = Action.
Springbranch mail (`@springbranch.partners` in To/Delivered-To): also add
**Springbranch** label.

## Step 3 — Apply, sequentially

For each thread, one `label_thread` call with ALL labels for that thread at
once (category + markers + **Triaged** always). For archive-class threads
(Marketing, gate-failed Newsletters, gate-passed Newsletters, solo FYI): add
**Archived by Notion Agent**, then `unlabel_thread` INBOX. Strictly
sequential; on 429 wait and resume.

## Step 4 — Archive-audit sweep (deterministic, cheap)

`in:inbox label:<Marketing>` and `in:inbox label:<Newsletters>` (METADATA_ONLY):
re-archive any stragglers that returned to the inbox.

## Step 5 — Report

Notify only if the run found Reply/Action items, marked spam, hit errors, or
left backlog unprocessed. Include: counts per label, Tier 2 Queue additions
(sender | subject | goal), spam marked, and Gmail-filter suggestions for any
sender seen 3+ times this run with uniform content (suggest — never create).
Pure-bulk runs with nothing actionable: no notification.
