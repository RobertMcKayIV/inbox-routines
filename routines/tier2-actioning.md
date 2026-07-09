# Tier 2 — Actioning (scheduled, daily)

Deep pass over threads Tier 1 queued. Full reads, reply drafts, contact enrichment,
Touchpoints. You are running unattended: **create drafts, never send**; auto-write to Notion
only where explicitly allowed below; stage everything else in the notification.

Read first: `shared/labels.md`. Use label IDs in queries.

## Step 0 — Priority context

Execute `shared/priority-context.md`. On failure: notify and abort.

## Step 1 — Fetch the queue (cap 8, oldest first)

```
search_threads  query: label:Label_124 -label:Label_121   view: THREAD_VIEW_MINIMAL
```

Empty → end silently. More than 8 → process the 8 oldest, report the remainder.

## Step 2 — Build the People match map (once per run)

Query all People records (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) via
`notion-query-data-sources` — `SELECT url, "Name", "Email", "LinkedIn"`, paginate
`LIMIT 500 OFFSET n` until exhausted. Dump rows to a JSON file in the scratchpad and build
lookup maps with a real Python script (email → primary key, LinkedIn URL normalized
secondary, exact lowercased name tertiary, `difflib` fuzzy ≥0.80 flag-only). Do not re-query
People per thread.

## Step 3 — Process threads one at a time

For each thread, `get_thread` for full content, then:

### 3a. Reply draft (Reply-labeled threads)
- `create_draft` with `replyToMessageId` = latest inbound message, and **explicitly set `to`**
  to the reply recipient. Multi-participant threads: draft to the primary sender only; note the
  other participants in the notification (reply-all is Robert's call).
- Tone: warm, direct, professional; match the thread's formality; concise — Robert's voice is
  not verbose.
- **Family (Barbara McKay / Frank Avellone):** make them feel heard; one gentle redirect per
  reply max. Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge, pivot
  to solutions/local action. Non-actionable outrage → brief agreement, doom-scrolling is
  counterproductive, redirect to what can be done. Actionable civic → encouraging. AI topics →
  agrees on education/inequality concerns, positive on economic potential, opposed to
  moratoria except as leverage for constructive concessions (clean energy, DR, grid).
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask compensation band and
  remote policy if unstated; Robert will follow up if it's a fit. Never commit to a call.
- Intros / meeting requests: confirm interest or politely decline; if confirming, suggest
  Calendly or ask availability.
- **Springbranch threads** (label `Label_8279485846959165822` or To: contains
  `@springbranch.partners`): the draft tool cannot set the From address — flag these in the
  notification so Robert checks the From picker before sending.

### 3b. Contact enrichment (gate-passed threads; skip pure family threads)
Match sender via the Step 2 map:
- **Exact match (email/LinkedIn/exact name):** fill blank Email/LinkedIn fields only (never
  overwrite), and **auto-log a Touchpoint** (allowed) in
  `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`: Name `[first name] — email [date]`,
  Date = latest message, one-sentence note, linked to the People record. No Touchpoints for
  family.
- **Fuzzy match:** stage for confirmation — write nothing.
- **No match:** if a real person mapping to an active goal (not a newsletter/bot/vendor),
  stage a proposed People record (name, email, LinkedIn, role/title, org from signature or
  domain) — write nothing. Check Organizations
  (`collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`) by name; propose linked Org create if
  absent.

### 3c. Mark done
`label_thread` add **Tier 2 Done** (`Label_121`), remove **Tier 2 Queue** (`Label_124`) via
`unlabel_thread`. Do this per thread as completed, so an interrupted run never re-processes.

## Step 4 — Notification (always, if ≥1 thread processed)

Lead with drafts ready for review: sender | subject | one-line preview | springbranch-From
flag if applicable. Then staged Notion writes (proposed People/Orgs, fuzzy matches) as a
compact confirm list, then Touchpoints auto-logged count, then queue remainder. Robert
confirms staged writes in any interactive session — repeat them verbatim enough to act on.
