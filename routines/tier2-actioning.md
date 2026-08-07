# Tier 2 — Actioning (full reads, reply drafts, enrichment proposals)

Deep pass over the `Tier 2 Queue` label. Runs once daily, after the morning Tier 1 run.
Creates **drafts only** (the Gmail MCP cannot send — good). Writes to Notion only for
exact-match Touchpoints; everything else is proposed for confirmation.

**Schedule prompt:** `Read routines/tier2-actioning.md from the repo and execute it.`

## Hard limits

- Max **15 threads** per run, oldest first. Leftovers stay queued for tomorrow.
- One thread at a time, fully finished (read → draft → enrich → relabel) before the next.
  This is the context-sprawl guard: never hold more than one thread's content.
- Max 1 draft per thread. Never reply-all: draft to the primary (most recent inbound)
  sender only, and flag possible reply-all threads in the summary.

## Step 0 — Load context

1. `rules/labels.yaml` + `rules/senders.yaml`.
2. Life Goals Priority Context Block (same query as Tier 1; abort + notify on failure).

## Step 1 — Pull the queue

`search_threads` query `label:Label_124` (Tier 2 Queue), metadata view. Take up to 15,
oldest first.

## Step 2 — Per thread

### 2a. Read
`get_thread` FULL_CONTENT. Note sender identity (name, address, signature details:
title, company, LinkedIn, phone) and whether the thread carries the `Springbranch` label
or was addressed to `robert@springbranch.partners`.

### 2b. Draft reply (Reply-labeled threads)
`create_draft` with `replyToMessageId` = newest inbound message, `to` = its sender's
address explicitly. Tone: warm, direct, professional, concise; match the incoming
formality. Never verbose.

- **Springbranch threads:** intended From is `robert@springbranch.partners`. The MCP can't
  set the From on a draft — note "send from Springbranch alias" for this thread in the
  summary so Robert flips it at review if Gmail's reply-from-same-address setting didn't.
- **Family (Barbara McKay / Frank Avellone):** goal is to make them feel heard, gently
  redirect from rage-consumption toward civic action. Always warm, never dismissive; max
  one gentle redirect per reply; keep it short. Climate news → enthusiasm, saved to
  reading list. Doomerism → acknowledge, pivot to solutions/local action. Non-actionable
  outrage → brief agreement, note doom-scrolling is counterproductive, redirect to what
  can be done. Actionable civic → encouraging. AI topics → agrees on education/inequality
  concerns, positive on economic potential, opposed to moratoria except as leverage for
  constructive concessions (clean energy, DR, grid investment).
- **Intros / meeting requests:** confirm interest or politely decline; if confirming,
  suggest Calendly or ask availability.
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask compensation band
  and remote policy if unstated; Robert will follow up if it's a fit. Never commit to a call.

### 2c. Contact enrichment (non-family, gate-passed threads)
Query People (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) **per sender** —
email exact match first, then exact name. Do not bulk-load the People DB.
- **Exact match:** fill blank Email/LinkedIn fields only (never overwrite). Log a
  Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
  (`[first name] — email [date]`, one-sentence note, linked to the person). No Touchpoints
  for family.
- **Near/fuzzy match or no match:** do NOT write. If the sender maps to an active goal
  and is a real person Robert interacted with directly, stage a proposed People record
  (name, email, LinkedIn, role, org — plus proposed Organization link, matched against
  `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` or proposed as a new record) for
  the summary. Not worth adding → skip.

### 2d. Relabel
`label_thread` add `Tier 2 Done` (Label_121); `unlabel_thread` remove `Tier 2 Queue`
(Label_124).

## Step 3 — Report (always notify)

The output of this routine is work awaiting review, so every run that processed ≥1 thread
notifies. `<routine_summary>` leads with the count of drafts ready, then per-draft lines
(sender | subject | one-line preview | From-alias note if Springbranch), then enrichment:
Touchpoints logged, proposed new People/Org records, fuzzy matches needing confirmation,
reply-all flags, remaining queue depth. If the queue was empty, stay silent.

Nothing outside Touchpoints-on-exact-match is written to Notion without Robert's
confirmation in a follow-up session.
