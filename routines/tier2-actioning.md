# Tier 2 — Deep Processing (Drafts, Enrichment, Hygiene)

Daily run. Reads full threads, drafts replies, enriches CRM, keeps the Reply
and Follow Up labels honest. Reads `shared/context.md` first.

**Budget: max 10 threads per run**, oldest first, family threads prioritized.
Leftovers keep their Tier 2 Queue label and wait for the next run.

## Step 0 — Priority Context

Life Goals query per `shared/context.md`. Abort + notify on failure.

## Step 1 — Queue

`label:<Tier 2 Queue>` (METADATA_ONLY, pageSize 50). Sort oldest-first, take
up to 10 (family first). If the queue is empty, skip to Step 4.

## Step 2 — Per thread (one at a time, never parallel)

`get_thread` FULL_CONTENT, then:

### 2a. Draft reply (threads with Reply label)

- `create_draft` with `replyToMessageId` = latest inbound message; set `to`
  explicitly to the reply recipient.
- **Multi-participant threads:** draft to the primary sender only and note the
  reply-all question in the notification — never silently reply-all.
- Tone: warm, direct, professional, concise; match the thread's formality.
- **Family (Barbara / Frank):** warm, never dismissive, max one gentle
  redirect per reply. Climate news → enthusiasm, saved to reading list.
  Doomerism → acknowledge, pivot to solutions/local action. Non-actionable
  outrage → brief agreement, doom-scrolling is counterproductive, redirect to
  what can be done. Actionable civic content → encouraging. AI topics →
  agrees on education/inequality concerns, positive on economic potential,
  against moratoria except as leverage for constructive concessions.
- **Cold recruiters:** short, courteous, noncommittal. Ask for comp band and
  remote policy if absent; no call commitments.
- **Springbranch threads:** the draft tool cannot set the From address; flag
  in the notification that the draft should be sent as
  robert@springbranch.partners.
- Never send. Drafts only.

### 2b. Contact enrichment (gate-passed, real humans only)

Skip automated senders, newsletters, vendors, and family. For a real human
correspondent:

1. Targeted match, one SQL query:
   `SELECT url, "Name", "Email", "LinkedIn" FROM "<People>" WHERE lower("Email") = lower('<sender>') LIMIT 3`
   No email hit → try exact name; then `LIKE '%<lastname>%'` as fuzzy (fuzzy = propose only).
2. **Exact match:** fill blank Email/LinkedIn fields only (never overwrite);
   log a Touchpoint: Name `"<first> — email <date>"`, date of latest message,
   one-sentence note, relation to the People record. (Never for family.)
3. **No match + gate passed:** extract name/email/LinkedIn/role/org from
   signature; check Organizations by name; stage a proposed People (+Org)
   create for the notification. **Do not create.**

### 2c. Mark processed

`label_thread` **Tier 2 Done**, `unlabel_thread` **Tier 2 Queue**.

## Step 3 — Contact-origination sweep

If any processed thread is a booking confirmation (Calendly etc.) or intake
form: extract the counterparty's details for 2b. Anything after a
"Question: Answer" colon in invite descriptions is Robert's own intake answer,
not the visitor's info. No category label on purely administrative mail.

## Step 4 — Reply/Follow Up hygiene (deterministic, metadata-only)

1. `label:<Reply> in:inbox` — if the latest message is from Robert, remove
   **Reply**; if he likely awaits an answer, add **Follow Up**.
2. `label:<Follow Up> in:inbox` — if the latest message is inbound, remove
   **Follow Up** and re-queue as Reply candidate (add **Reply** + **Tier 2 Queue**).
3. **Stale Reply list:** Reply-labeled threads whose latest inbound is >7 days
   old with no existing draft — list in the notification for Robert to decide.
   Never auto-demote.

## Step 5 — Report

Notify with: drafts ready (sender | subject | first line | send-as flag),
Touchpoints logged, proposed People/Org creates and fuzzy matches (awaiting
confirmation — write nothing), reply-all questions, stale Reply list, hygiene
changes, queue remaining. If literally nothing happened (empty queue, no
hygiene changes), stay silent.
