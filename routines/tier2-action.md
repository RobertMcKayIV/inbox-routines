# Tier 2 — Action Pass (full read, drafts, enrichment)

Deep-processing pass over threads Tier 1 enqueued. Reads full content **inside
per-thread subagents**, creates reply drafts for Robert to review, logs CRM
touchpoints for known contacts, and proposes (never creates) new contact records.
Runs daily; safe to re-run.

## Hard rules

- **Never send email.** Drafts only. Robert sends.
- **Never create People or Organization records.** Exact-match updates and
  Touchpoints only; everything else is proposed in the run report.
- **Cap: 10 threads per run**, oldest first. The queue label persists — the rest
  is next run's work.
- **One subagent per thread; strictly sequential.** Full thread bodies must never
  enter the coordinating context — only the subagents read bodies and each returns
  a compact structured summary.
- No parallel Gmail calls anywhere.

## Labels

Work queue: `Tier 2 Queue` = `Label_124`. On completion of each thread: remove
`Label_124`, add `Tier 2 Done` = `Label_121`. Other IDs as in
`routines/tier1-triage.md`.

## Notion sources

| DB | Data source |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |

## Step 1 — Setup

1. Load the Priority Context Block (same single Life Goals SQL query as Tier 1;
   fallback file on failure).
2. `search_threads` query `label:Label_124`, `THREAD_VIEW_MINIMAL`. Take the 10
   oldest. If empty, end silently — no notification.

## Step 2 — Per-thread subagent (sequential)

For each thread, spawn one subagent with: the thread ID, the Priority Context
Block, the sender metadata, and the instructions below. The subagent does all
full-content work and returns ONLY a compact JSON summary (classification, draft
created y/n + first sentence, sender identity fields, enrichment recommendation,
anything needing Robert's attention).

Subagent instructions:

1. `get_thread` for full content.
2. **Reply-from awareness:** if the thread carries the `Springbranch` label
   (`Label_8279485846959165822`) or was addressed to `robert@springbranch.partners`,
   note `reply_from: springbranch` in the summary. (The draft tool cannot set a
   From address — in-thread drafts should inherit it via Gmail's reply-from-same-
   address setting. On the first run, flag in the summary that this needs a visual
   check in Gmail.)
3. **Draft a reply** (Reply-labeled threads only) via `create_draft` with
   `replyToMessageId` set to the latest inbound message and `to` set explicitly to
   its sender. Tone: warm, direct, professional, concise; match the thread's
   formality. Never verbose.
   - **Family (Barbara McKay / Frank Avellone):** goal is to make them feel heard
     and gently redirect from rage-consumption toward civic action. Always warm,
     never dismissive, max one gentle redirect per reply. Climate news →
     enthusiasm, saved to reading list. Doomerism → acknowledge, pivot to
     solutions/local action. Non-actionable outrage → brief agreement,
     doom-scrolling is counterproductive, redirect to what can be done. Actionable
     civic content → encouraging. AI topics: agrees on education/inequality
     concerns, positive on economic potential, opposes moratoria except as leverage
     for constructive concessions. Short and direct.
   - **Cold recruiters:** short, courteous, noncommittal. Thank them; ask for comp
     band and remote/in-person policy if unstated; Robert will follow up if it's a
     fit. Never commit to a call.
   - **Intros / meeting requests:** confirm interest or politely decline; if
     confirming, suggest scheduling via Calendly or ask for availability.
   - **Multi-participant threads:** draft to the primary sender only (no
     reply-all) and note the other participants in the summary so Robert can widen
     it before sending.
4. **Extract sender identity** from headers + signature: name, email, title,
   company, LinkedIn, phone. Skip entirely for automated senders.
5. Return the JSON summary. Do not write to Notion — the coordinator does that.

## Step 3 — Enrichment (coordinator, per real-human sender)

1. Exact match: `SELECT url, "Name", "Email", "LinkedIn" FROM People WHERE
   lower("Email") = lower(?)`. If no hit, try exact lowercased name.
2. **Exact match found:** fill blank Email/LinkedIn fields only (never overwrite);
   create a Touchpoint — Name `[first name] — email [YYYY-MM-DD]`, Date = latest
   message date, Notes = one-sentence summary, linked to the People record.
   **Exception: no Touchpoints for family (Barbara/Frank).**
3. **No exact match:** if the sender maps to a goal in the Priority Context Block
   and is a real person Robert interacted with directly, add a **proposed create**
   (name, email, title, org, which goal) to the run report. Check Organizations by
   exact name for a linkable org; include as proposed if absent. Write nothing.
4. Ambiguous/fuzzy resemblance to an existing record: report it, write nothing.

## Step 4 — Finish each thread

Remove `Label_124`, add `Label_121`. (Keep `Reply` — it comes off via Tier 1's
hygiene sweep after Robert actually sends.)

## Step 5 — Report

If any thread was processed, send a push notification: lead with the count of
drafts awaiting review in Gmail, then list sender | subject | reply-from for each,
then proposed People/Org creates and anything flagged. If the queue was empty, end
silently.
