# Tier 2 — Actioning (scheduled, 1×/day, mornings)

Deep pass over threads Tier 1 queued. Full reads, reply drafts, contact enrichment.
Drafts land in Gmail's Drafts folder for Robert's review — **nothing is ever sent.**
Read `shared/labels.md` and `shared/priority-context.md` first.

Hard cap: **8 threads per run** (oldest queued first). If a thread is very long (>10
messages), delegate it to a subagent that returns only: classification, draft text,
sender identity facts. Keep the orchestrator context lean.

## Step 1 — Fetch the queue

```
search_threads  query: "label:Label_124 -label:Label_121"  pageSize: 8
```

(Tier 2 Queue minus Tier 2 Done.) Standalone fallback if the queue is empty but Reply
backlog exists: `label:Label_8246006494034532062 -label:Label_121 in:inbox`.

## Step 2 — Per thread (sequential, one at a time)

### 2a. Read
`get_thread` for full content. Note reply-from context: if the thread has the
Springbranch label or `robert@springbranch.partners` in To/Cc, the reply should go out
from the Springbranch alias — say so in the notification (`create_draft` has no from
field; Robert flips the alias when reviewing if Gmail's default doesn't match).

### 2b. Draft (Reply-labeled threads)
`create_draft` with `replyToMessageId` = newest inbound message, `to` = its sender
explicitly. Tone: warm, direct, concise — match the thread's formality; Robert is not
verbose.

- **Family** (Barbara, Frank — see rules file): always warm, never dismissive; max one
  gentle redirect per reply. Climate news → enthusiasm. Doomerism → acknowledge, pivot to
  solutions/local action. Non-actionable outrage → brief agreement, redirect to what can
  be done. Actionable civic → encouraging. AI → agrees on education/inequality concerns,
  positive on economic potential, anti-moratorium except as negotiating leverage.
- **Recruiters**: short, courteous, noncommittal; ask comp band + remote policy if absent;
  no call commitments.
- **Intros / meeting requests**: confirm interest or politely decline; suggest scheduling.
- **Multi-participant threads**: draft to the primary sender only and flag "possible
  reply-all needed" in the notification — never silently reply-all.

### 2c. Enrich (gate-passed threads, real humans only)
Targeted queries, not a full match map (queue is small):

```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf"
WHERE lower("Email") = lower(?) OR lower("Name") = lower(?)
```

- **Exact email match** → fill blank Email/LinkedIn fields only (never overwrite), and log
  a Touchpoint: Name `[first name] — email [date]`, Date = newest message, one-sentence
  note, relation to the People record. (Exact-match Touchpoints are the one pre-authorized
  DB write. Skip Touchpoints for family.)
- **Name-only or fuzzy match, or no match** → NO writes. Stage the proposal (person, email,
  org, which goal passed the gate) for the notification.
- Organization link: check Organizations by name; found → reference it in the proposal;
  not found → include org as part of the proposed create.

### 2d. Mark
`label_thread` `Label_121` (Tier 2 Done), `unlabel_thread` `Label_124` (Tier 2 Queue).

## Step 3 — Report

Tier 2 almost always notifies (drafts need review). Lead with "N drafts ready". Body:
per-draft line (sender — subject — reply-from alias — first sentence of draft), then
enrichment: Touchpoints logged, staged People/Org proposals awaiting a yes/no, fuzzy
matches needing confirmation. If the queue was empty and nothing happened → no
notification.
