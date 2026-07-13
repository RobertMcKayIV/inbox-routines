# Routine: Deep Pass (Tier 2)

Full-content pass over triage-queued threads: reply drafts, contact enrichment
proposals, Touchpoints. Runs daily. Drafts are never sent; DB creates are never
autonomous.

## 0. Load context

Same as triage step 0 (configs + priorities, refresh if stale).

## 1. Fetch the queue

```
search_threads  query: "label:Label_124 -label:Label_121"  view: THREAD_VIEW_MINIMAL
```

Take up to `deep_pass_threads_per_run` (10). Queue empty → end silently.

## 2. Process each thread — one subagent per thread

Context isolation is the point: the orchestrator never holds full thread bodies.
Spawn one subagent per thread (sequential or ≤2 concurrent to respect Gmail
pacing) with: thread ID, the Priority Context Block, the drafting rules below,
and label IDs. The subagent:

1. `get_thread` (FULL_CONTENT).
2. Notes reply-identity: thread has `Springbranch` label OR any message addressed
   to `robert@springbranch.partners` → reply should go from the Springbranch
   alias. (From-address is set by Gmail send-as settings; record which identity
   applies so the notification can flag any mismatch for manual fixing.)
3. If `Reply`-labeled: create a draft via `create_draft` with
   `replyToMessageId` = newest inbound message, `to` = that sender's address
   explicitly. Multi-participant threads: draft to the primary sender only —
   never reply-all — and report participant count so Robert can widen it.
4. Extracts sender identity: name, email, title/company/LinkedIn/phone from
   signature.
5. Returns compact JSON only: `{threadId, category, draftId?, replyFrom,
   participants, sender:{...}, oneLineSummary, gateGoal?}`.

### Drafting rules

- Warm, direct, professional; match the inbound formality; concise — Robert's
  voice is not verbose.
- **Family (Barbara McKay, Frank Avellone):** make them feel heard; one gentle
  redirect max. Climate news → enthusiasm, saved to reading list. Doomerism →
  acknowledge, pivot to solutions/local action. Non-actionable outrage →
  brief agreement, doom-scrolling is counterproductive, redirect to what can be
  done. Actionable civic → encouraging. AI → agrees on education/inequality
  concerns, positive on economic potential, opposes moratoria except as leverage
  for constructive concessions (clean energy, DR, grid investment). Short.
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask comp band
  and remote/in-person policy if unstated; Robert will follow up if it's a fit.
  Never commit to a call.
- **Intros / meeting requests:** confirm interest or politely decline; if
  confirming, suggest Calendly or ask availability.

## 3. Contact enrichment (orchestrator, after all subagents return)

One batched query for all senders (never per-thread):

```sql
SELECT url, "Name", "Email", "LinkedIn"
FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf"
WHERE lower("Email") IN (<sender emails, lowercased>)
```

Unmatched senders: one follow-up query matching lowercased full names. Then:

- **Exact email match** → auto-log a Touchpoint in
  `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`:
  Name `[first name] — email [date]`, Date = newest message date, Notes =
  one-line summary, linked to the People record. **Never for family threads.**
  Fill blank Email/LinkedIn fields on the People record; never overwrite.
- **Name-only or fuzzy match** → stage as "possible match, confirm" in the
  notification. No writes.
- **No match + gate passed + real human** (not automated/vendor/newsletter) →
  stage a proposed People record (name, email, title, org, LinkedIn) and, if a
  clear company signal, check Organizations
  (`collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`, exact lowercased name)
  and stage the org link/create alongside. No writes.

## 4. Close out

Per processed thread: add `Tier 2 Done` (Label_121), remove `Tier 2 Queue`
(Label_124). Sequential, paced.

## 5. Notify (always, if ≥1 thread processed)

Lead with drafts ready for review (sender | subject | reply-from | first line).
Then: Touchpoints logged, field fills, staged People/Org proposals, fuzzy
matches needing confirmation, threads where reply-from identity may need manual
correction, remaining queue depth.
