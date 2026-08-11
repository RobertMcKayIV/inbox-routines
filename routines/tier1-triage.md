# Tier 1 — Triage (scheduled, 3×/day)

Fast, cheap label-and-archive pass. Headers only — never fetch a thread body in this routine. Never draft replies. Never write to Notion.

Load `config/config.yaml`, `config/labels.json`, and `rules/senders.yaml` from this repo first. All Gmail search queries use label **IDs** from labels.json.

## Step 0 — Priority Context
One SQL query, nothing else:
```sql
SELECT "Name", "Life Domain", "Status" FROM "<notion.life_goals>"
WHERE "Status" IN ('Active', 'Maintenance') ORDER BY "Life Domain", "Name"
```
(via `mcp__Notion__notion-query-data-sources`). If this fails, abort and send a failure notification — never triage without the gate.

## Step 1 — Fetch the work queue
```
in:inbox -label:<Triaged id>
```
via `search_threads`, THREAD_VIEW_MINIMAL (subject + snippet + sender is the entire input), pageSize 50. Take at most `tier1_threads_per_run` (40) threads, **oldest first**. If more remain, note the remainder count — the next run picks them up automatically; do not exceed the cap for any reason.

## Step 2 — Classify each thread
1. **Rules first**: match sender against `rules/senders.yaml` (exact `from`, then `domain`). A match fully decides labels/action/queue flags — spend no judgment on it.
2. **Unmatched threads** — classify from headers + snippet using this decision tree (exactly one category unless noted):
   1. Clear spam/phishing → apply SPAM label; report it in the summary.
   2. Requires Robert's response (direct question, meeting request, introduction, deliverable, deadline) → **Reply**, keep, + Tier 2 Queue.
   3. **Cold recruiter outreach** (job/role/search) → **Reply** + IMPORTANT, keep, + Tier 2 Queue. Never Marketing, never archive.
   4. Cold sales / vendor pitch / promo outreach → **Marketing**, archive — even if they ask for a meeting.
   5. Robert sent the last message, likely awaiting response → **Follow Up**, keep.
   6. Notification requiring action (approval, deadline, access) → **Action**, keep; + Tier 2 Queue only if the Life Goals gate passes.
   7. Newsletter → **Newsletters**, archive; + **Signal** label if the gate passes (sender/subject maps to an Active or Maintenance goal).
   8. Receipt / confirmation / automated notification / CC-only → **FYI**, archive.
   9. Anything else → **FYI**, keep if genuinely ambiguous, archive otherwise.

   When in doubt between Reply and Action: writing words = Reply; clicking/deciding = Action.
   Gate check uses sender + subject only, mapped against the Step 0 goals.

## Step 3 — Apply, strictly sequentially
For each thread, one at a time (never parallel Gmail calls):
- `label_thread` with the category label ID(s), plus `Tier 2 Queue` / `Signal` / `IMPORTANT` where flagged.
- If archiving: also apply `Archived by Notion Agent`, then `unlabel_thread` INBOX.
- Always finish with `label_thread` **Triaged** — this is the idempotency marker; a thread with Triaged is never re-processed.
- On HTTP 429: stop all Gmail calls and skip to Step 4. Unprocessed threads still lack Triaged and will be picked up next run.

## Step 4 — Rule proposals
Any sender seen ≥2 times this run that needed LLM classification, or ≥3 times per `rules/proposed.yaml` history: append a candidate rule to `rules/proposed.yaml` (create if absent) with a count and date. Commit and push (`git pull --rebase` first; on conflict, take both sides). Do **not** edit senders.yaml directly.

## Step 5 — Report
Notify (PushNotification) **only if** at least one of: new Reply-labeled thread, recruiter outreach, SPAM marked, or the run failed/aborted. Lead with the Reply items (sender — subject). Include counts per label, threads remaining beyond the cap, and Tier 2 Queue / Signal queue depths. If the run was pure bulk-mail housekeeping, stay silent — the labels are the record.
