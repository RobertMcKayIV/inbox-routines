# Tier 1 — Triage (label / gate / archive / queue)

Fast, cheap pass over new inbox mail. Snippet-level only. Runs 3×/day.
Never drafts replies, never writes to Notion databases, never sends anything.

**Schedule prompt:** `Read routines/tier1-triage.md from the repo and execute it.`

## Hard limits for every run

- Max **200 threads** per run (4 pages × 50). If more remain, stop and report overflow —
  the next scheduled run continues (the `Triaged` label makes this safe).
- Max **10 `get_thread` calls** per run (MINIMAL format), only for genuinely ambiguous
  1:1 human mail. Everything else classifies from search results alone.
- All label mutations **sequential**, one thread per call. On HTTP 429: pause, then resume
  where you left off; re-labeling an already-labeled thread is harmless.
- **Never** mark spam, trash anything, or send email. Suspected phishing → note in summary.

## Step 0 — Load context

1. Read `rules/labels.yaml` and `rules/senders.yaml` from the repo.
2. Query Life Goals (Notion `notion-query-data-sources`, data source
   `collection://35f01712-9793-80d9-a30a-000b32d3c152`):
   `SELECT "Name", "Life Domain", "Status" WHERE Status IN ('Active','Maintenance')`.
   Format the compact Priority Context Block (one line per domain).
   **If this query fails: abort the run and send an error notification.** Never triage
   without priority context.

## Step 1 — Fetch new threads

`search_threads` with query `in:inbox -label:Label_123 newer_than:3d`, pageSize 50,
view `THREAD_VIEW_MINIMAL`. Page up to 4 pages. Collect: thread id, sender, subject,
snippet, existing labelIds, message count, and who sent the last message.

## Step 2 — Classify each thread

First try `rules/senders.yaml` (address match, then domain match). Only reason about
threads the rules file doesn't decide. Decision tree (exactly one *category* outcome
unless noted):

1. **Family sender** (rules: `family.addresses`) → `Reply` + `Tier 2 Queue`, stays in inbox.
   Family-circle senders → keep in inbox; `Reply` only if Robert is directly addressed.
2. **ATS/workstream sender** (rules: `workstream_ats`) → `Action` + `Tier 2 Queue`, stays in inbox.
3. **Needs Robert's written response** (direct question, intro, meeting request,
   deliverable, deadline, decision) → `Reply` + `Tier 2 Queue`.
   - **Cold recruiter outreach** (job/role/search): always this branch, plus `IMPORTANT`.
     Never Marketing, never archived.
   - **Cold sales/vendor pitch**: NOT this branch even if it asks for a meeting → `Marketing`.
4. **Robert sent the last message** and likely expects a response → `Follow Up`.
5. **Notification requiring an action** (approval, deadline, access request) → `Action`;
   add `Tier 2 Queue` only if the gate (Step 3) passes.
6. **Newsletter** → `Newsletters`; gate decides archive (Step 3).
7. **Marketing/promotional** → `Marketing`, archive.
8. **Automated notification / receipt / confirmation / CC-only** → `FYI`, archive.
9. **Anything else** → `FYI`. If it's ambiguous 1:1 human mail and the thread-open budget
   remains, open it (MINIMAL) before settling.

Tiebreak: needs words → Reply; needs a click/decision → Action.

## Step 3 — Life Goals hard gate (Newsletters + Action only)

Input: sender + subject only. Question: does this map to an Active/Maintenance goal?
- Gate fails + Newsletter → archive it.
- Gate passes + Newsletter → still archive (Tier 3 finds it by date + label), but record
  the goal domain in the summary.
- Gate passes + Action → add `Tier 2 Queue`.

## Step 4 — Apply labels and archive

For every processed thread, sequentially:
1. `label_thread` with the category label(s) + `Triaged` (Label_123) in one call.
2. If archiving (Marketing, Newsletters, solo FYI): also include `Archived by Notion Agent`
   (Label_116), then `unlabel_thread` removing `INBOX`.
   Never archive a thread carrying Reply, Follow Up, or Action. FYI + actionable stays in inbox.

## Step 5 — Resolve stale Reply labels

`search_threads` for `label:Label_8246006494034532062 in:inbox`, metadata view, 1–2 pages:
- If Robert (rjmckayiv@gmail.com / robert@springbranch.partners) sent the last message:
  remove `Reply`; add `Follow Up` if a response is plausibly expected.
- If the newest inbound message is >7 days old and no draft exists: list it in the
  summary's **Stale replies** section (sender, subject, age). Do NOT demote it.

## Step 6 — Learning loop

If any sender was archived 3+ times this run (or is clearly a recurring blast not yet in
the rules): append it to the matching section of `rules/senders.yaml` with a dated
comment, and/or to `filter_candidates` with observed counts. Commit to the repo's
designated branch and push (`git push -u origin <branch>`; retry with backoff on network
errors). Config appends only — never delete or reclassify existing entries.

## Step 7 — Report

Tally: threads processed, per-label counts, archived count, Tier 2 Queue additions,
gate-passed goals, recruiter outreach, stale replies, filter candidates, errors.

**Notify (PushNotification, `<routine_summary>` tags) only if at least one of:**
new `Reply`/`Tier 2 Queue` items, recruiter outreach, stale replies newly >7d, overflow
(>200 remaining), or any error/abort. Lead with the most actionable line (e.g. "3 emails
need replies, 1 recruiter reachout").

**Stay silent** if the run only labeled/archived bulk mail. That's the routine working.
