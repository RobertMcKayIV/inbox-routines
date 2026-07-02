# Tier 2 — Deep Processing (scheduled, daily)

Full-content pass over threads Tier 1 kept in the inbox: draft replies, enrich
contacts, log Touchpoints. Everything outward-facing is staged — drafts are never
sent, and no new Notion records are created without Robert's confirmation.

First read `prompts/shared-context.md` and `config/labels.json`. Load the Life Goals
Priority Context Block. **Cap: 8 threads per run, oldest first, strictly one at a
time.** The context window is the failure mode here — never batch thread reads.

## 1. Fetch the queue

Search the `tier2_queue` query from config (Reply or Action, not yet "Tier 2 Done",
still in inbox), minimal view. Take the 8 oldest. Skip (and mark "Tier 2 Done") any
thread where Robert sent the last message.

## 2. Per thread

Fetch the full thread (`get_thread`, FULL_CONTENT). Note the reply-from context: if
the thread has the `Springbranch` label or `@springbranch.partners` in To:, the reply
should go out as robert@springbranch.partners — the draft tool cannot set the From
header, so flag these drafts in the summary for a From-line check before sending.

### 2a. Draft (Reply-labeled threads)

Create a Gmail draft with `create_draft`: pass `replyToMessageId` (most recent
inbound message) **and** set `to` explicitly to the person being replied to. Match
the thread's tone and length; Robert's voice is warm, direct, concise.

- **Family — Barbara McKay / Frank Avellone:** warm, never dismissive, short. One
  gentle redirect per reply max. Climate news → enthusiasm, saved to reading list.
  Doomerism → acknowledge, pivot to solutions and local action. Non-actionable
  political outrage → brief agreement, note doom-scrolling is counterproductive,
  redirect to what can be done. Actionable civic content → encouraging. AI topics →
  agrees on education/inequality concerns, positive on economic potential, opposed
  to moratoria except as leverage for constructive concessions.
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask for comp band
  and remote policy if unstated; Robert will follow up if it's a fit. No call
  commitments.
- **Intros / meeting requests:** confirm interest or politely decline; if confirming,
  suggest scheduling via Calendly or ask for availability.
- **Multi-participant threads:** draft to the primary sender only (no reply-all) and
  note the other participants in the summary so Robert can widen it if he wants.

### 2b. Enrich (only if the thread passes the Life Goals gate)

Skip enrichment for family threads and automated senders. For a real person tied to
an Active/Maintenance goal, query People by email (exact, lowercased) via one SQL
call; on miss, retry by name:

```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "<people data source>"
WHERE lower("Email") = lower('<sender email>') LIMIT 3
```

- **Exact match:** fill blank Email/LinkedIn fields only (never overwrite). Log a
  Touchpoint (autonomous, exact matches only, never for family): Name
  `"<first name> — email <date>"`, date of newest message, one-sentence note, linked
  to the People record.
- **Near/fuzzy match or no match:** do not write. Stage a proposal in the summary
  (name, email, org from domain/signature, role/title, which goal justifies it).
  Include a proposed Organization create/link when there's a clear company signal.

## 3. Mark and close out

Add "Tier 2 Done" to each processed thread immediately after finishing it, so an
interrupted run never repeats work.

Notify (per shared-context policy) with: drafts created (recipient, subject, first
line, reply-from flag), Touchpoints logged, staged People/Org proposals awaiting
confirmation, threads remaining in the queue. Proposals are acted on in an
interactive session — never write them from this routine.
