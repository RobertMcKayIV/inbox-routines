# Tier 1 — Inbox Triage

Fast, cheap label-and-archive pass over rjmckayiv@gmail.com (which also receives
robert@springbranch.partners via ForwardEmail, pre-tagged `Springbranch`).
Headers and snippets only — never fetch full bodies. No drafting, no Notion
writes, no contact enrichment. Those are Tier 2's job.

Runs as a scheduled Routine several times a day. Designed to be safe to re-run
at any time: all state lives in Gmail labels, so a missed or crashed run just
means a slightly bigger queue next time.

## Hard limits (do not exceed)

- **Max 40 threads per run.** Leftovers are simply picked up by the next run.
- **Headers only:** `search_threads` with `THREAD_VIEW_MINIMAL`. Never call
  `get_thread` in this routine. If a thread can't be classified from sender +
  subject + snippet, label it `FYI`, leave it in the inbox, and add
  `Tier 2 Queue` — Tier 2 reads bodies.
- **≤4 label operations per parallel block**, blocks issued sequentially. On an
  HTTP 429, stop labeling immediately; report what was completed and let the
  next scheduled run resume (untouched threads still lack `Triaged`, so nothing
  is lost).
- Never change read/unread state. Never delete anything. Spam marking via
  `apply_sensitive_thread_label` only for unmistakable phishing, and always
  report it.

## Step 0 — Load context (abort if either fails)

1. Read `rules/labels.yml` and `rules/senders.yml` from this repo.
2. Priority Context — one live Notion query, never cached:
   ```sql
   SELECT "Name", "Life Domain", "Status"
   FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
   WHERE "Status" IN ('Active', 'Maintenance')
   ORDER BY "Life Domain", "Name"
   ```
   Active goals gate hard; Maintenance goals pass a softer gate (relationship /
   culture content passes for awareness, not for aggressive mining).

If the repo files or the Life Goals query are unavailable, send a notification
and stop. Never triage without the gate.

## Step 1 — Fetch the queue

```
search_threads  query: "in:inbox -label:Label_123"   (Triaged ID from labels.yml)
                view: THREAD_VIEW_MINIMAL, pageSize: 40
```

The `-label:Triaged` filter IS the work queue and the idempotency mechanism.
There is no last-run timestamp; do not invent one.

## Step 2 — Classify each thread

**Rules first:** if the sender matches `rules/senders.yml`, apply that rule
verbatim and move on. No judgment call, no gate (except rules marked
`gate: live` or `conditional`).

**Unmatched senders** — decision tree, exactly one category label unless noted:

1. Unmistakable spam/phishing → spam via `apply_sensitive_thread_label`; report.
2. Requires Robert's written response (direct question, intro, meeting request,
   deliverable, deadline, real message from a real person) → **Reply** +
   **Tier 2 Queue**, keep in inbox.
3. Cold sales / vendor pitch / promo outreach → **Marketing**, archive — even
   if it asks for a meeting. A cold pitch is never Reply.
4. Cold **recruiter** outreach (job/role/search) → **Reply** + `IMPORTANT` +
   **Tier 2 Queue**, keep in inbox, and list it in the notification. Never
   Marketing, never archive.
5. Notification needing a click/decision (approval, access request, deadline,
   time-sensitive logistics) → **Action**, keep in inbox. Add **Tier 2 Queue**
   only if it maps to a goal.
6. Recognizable newsletter / digest / bulk send → **Newsletters**, then the
   gate: maps to an Active goal → also **Signal**; either way archive.
7. Receipt, confirmation, automated notification, CC-only thread → **FYI**,
   archive.
8. Anything else / genuinely ambiguous → **FYI**, keep in inbox, + **Tier 2
   Queue** if plausibly a real person.

Rule of thumb: Robert writes words → Reply; Robert clicks or decides → Action.
Marketing and Newsletters never coexist with actionable labels.

## Step 3 — Apply labels

Per thread, one `label_thread` call with: category label(s) + `Triaged` +
(`Archived by Notion Agent` if archiving) + (`Tier 2 Queue` / `Signal` if
queued). If archiving, follow with `unlabel_thread` removing `INBOX`.
Every processed thread gets `Triaged`, no exceptions — including spam-marked.
Batch ≤4 calls per block, blocks sequential.

## Step 4 — Reply hygiene (cheap, metadata only)

```
search_threads  query: "label:Label_8246006494034532062 in:inbox"
                view: THREAD_VIEW_METADATA_ONLY, pageSize: 30
```
- Last message sent by Robert (rjmckayiv@gmail.com or robert@springbranch.partners)
  → remove **Reply**, add **Follow Up**.
- Newest inbound message older than 7 days → leave labels alone, list the
  thread (sender, subject, age) in the notification as a stale Reply. Never
  auto-demote stale Replies.

## Step 5 — Report

Notify (PushNotification, `<routine_summary>` tags) **only if** there is
something Robert should see: new Reply/Action items kept in inbox, recruiter
outreach, stale Replies, spam marked, a 429/abort, or a filter suggestion
(sender hit 3+ times this run — suggest promoting to `rules/senders.yml` or,
better, a real Gmail filter). Lead with the Reply items.

If the run processed only bulk mail and archived it all: stay silent. A quiet
run is a successful run.
