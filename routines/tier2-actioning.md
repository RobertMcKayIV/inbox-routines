# Tier 2 — Actioning (full reads, drafts, enrichment)

Daily deep pass over the Tier 2 queue. Reads full threads, drafts replies, enriches contacts.
Drafts are never sent; People/Organization records are never created autonomously.

Read first: `shared/labels.md`, `shared/priority-context.md`, `shared/drafting.md`.

## Caps

- Max **8 threads** per run, oldest first. Leftovers stay queued.
- Thread reads: `get_thread` with `messageFormat: PLAIN_TEXT` only.
- One thread fully processed at a time — never batch or parallelize.

## Steps

1. **Load priority context** per `shared/priority-context.md`. On failure: abort + notify.
2. **Fetch queue:** `search_threads` query `label:Label_124 -label:Label_121` (Tier 2 Queue,
   not Tier 2 Done), pageSize 25. Take the oldest 8.
3. **Per thread, sequentially:**
   a. `get_thread` (PLAIN_TEXT). Note sender identity + signature details (title, company,
      LinkedIn, phone) and whether it's a Springbranch thread.
   b. **Draft reply** if Reply-labeled, per `shared/drafting.md`.
   c. **Contact enrichment** (skip for family threads and automated senders):
      - Query People (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) by exact
        lowercased sender email. One query per unique sender — never pull the whole table.
      - **Exact match:** fill blank Email/LinkedIn/Role fields only (never overwrite), and log
        a Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`:
        Name `[first name] — email [date]`, Date = latest message, one-sentence note, linked
        to the People record. No Touchpoints for family.
      - **No match** and sender is a real person mapping to an active goal: stage a proposal
        (name, email, title, org, which goal) for the notification. **Do not create records.**
   d. Mark state: `label_thread` add `Label_121` (Tier 2 Done), `unlabel_thread` remove
      `Label_124` (Tier 2 Queue).
4. **Reply-label hygiene** (cap 15 checks): `search_threads` `label:Label_8246006494034532062 in:inbox`,
   MINIMAL view. For threads where the latest message is from Robert, remove the Reply label
   (add Follow Up if he's plausibly awaiting a response). For Reply threads whose latest
   inbound is >7 days old with no draft, list them as stale in the notification — never
   auto-demote.

## Finish

**Always notify** (this is the daily digest). Include: drafts created (sender | subject |
one-line preview | Springbranch/multi-participant flags), Touchpoints logged, fields filled,
proposed new contacts awaiting confirmation, stale Reply list, queue depth remaining.
