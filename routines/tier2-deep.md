# Tier 2 — Deep pass (scheduled, daily)

Full-content processing for threads that earned it: reply drafts (as Gmail drafts, never
sent), CRM enrichment (exact-match Touchpoints auto-logged; everything else staged for
approval). Runs autonomously — the old chat-confirmation steps are replaced by staging +
notification (see `docs/ARCHITECTURE.md` §4).

## Step 0 — Load context

1. Read `config/settings.json`, `state/state.json`, `state/queue-annotations.json`,
   `state/pending-approvals.json`.
2. Priority Context Block: same single Life Goals query as Tier 1 Step 0.
   **If Notion is unreachable: abort and notify** — this routine's value depends on it.
3. Build the **People match map**, once per run, before any thread work: page through the
   People data source (`SELECT url, "Name", "Email", "LinkedIn" FROM ... LIMIT 500
   OFFSET n` until exhausted), then build lookups by lowercased email (primary),
   normalized LinkedIn URL (secondary), lowercased name (tertiary). Keep in memory;
   never re-query People per thread. Fuzzy name matches (similarity ≥ 0.80) are
   flag-only, never auto-matched.

## Step 1 — Build the work queue

Union of (search by label ID, not name):
- `label:<Tier 2 Queue-ID>`
- `(label:<Reply-ID> OR label:<Action-ID>) -label:<Tier 2 Done-ID> newer_than:14d`

Order: family senders first, then newest first. Cap at
`caps.tier2_max_threads_per_run`; leftovers keep their labels and are picked up
tomorrow (note the deferral count in the notification).

## Step 2 — Process each thread, one at a time

For each thread, **spawn a subagent** that fetches the full thread and returns a compact
result — this keeps the main context flat regardless of thread size. The subagent
receives: thread ID, the Priority Context Block, the queue annotation (if any), the
drafting rules below. It returns JSON only: `{summary (2 sentences), needs_reply,
draft_text, reply_to_address, reply_from_alias (per settings.alias_rule),
multi_participant (list of non-Robert participants), sender_identity {name, email,
title, company, linkedin, phone}, workstream_flag (literary|job|null)}`.

Main session then:

### 2a. Draft (Reply-labeled threads)
- Create a Gmail draft on the thread with `to` explicitly set to the reply recipient.
  **Never send.**
- **Multi-participant threads**: the old ask-before-reply-all poll is replaced by:
  draft to the primary sender only, and note "N other participants — reply-all needs
  your call" at the top of the notification entry for that thread.
- Tone: warm, direct, professional, concise; match the thread's formality.
- **Family** (Barbara McKay, Frank Avellone): warm, never dismissive, at most one gentle
  redirect per reply. Climate news → enthusiasm, saved to reading list. Doomerism →
  acknowledge, pivot to solutions/local action. Non-actionable outrage → brief
  agreement, doom-scrolling is counterproductive, redirect to what can be done.
  Actionable civic content → encouraging. AI topics → agrees on education/inequality
  concerns, positive on economic potential, opposed to moratoria except as leverage for
  constructive concessions.
- **Cold recruiters**: short, courteous, noncommittal; ask for comp band and
  remote policy if absent; no call commitments.
- Introductions/meeting requests: confirm interest or politely decline; suggest
  Calendly or ask for availability.

### 2b. Enrichment (gate-passed threads only)
Using the match map:
- **Exact match** (email/LinkedIn/exact name): fill blank Email/LinkedIn fields only
  (never overwrite), and log a Touchpoint: name `"<first name> — email <date>"`, date of
  newest message, one-sentence note, linked to the People record. **Not for family
  threads** — those stay out of the CRM.
- **Fuzzy match**: stage `fuzzy_match_confirm` in `state/pending-approvals.json`.
- **No match**: if the sender is a real person Robert directly interacted with (not
  automated, not a vendor blast) AND maps to an active goal: stage `new_person` (with
  extracted details and, if there's a clear company signal, a linked `new_organization`
  checked against the Organizations data source first). Otherwise skip.

### 2c. Workstream flag
If the subagent flagged literary/job workstream content, do NOT process it here — leave
it for Tier 3, but mention it in the notification if it looks urgent (full request,
interview, offer).

### 2d. Mark done
Apply `Tier 2 Done`, remove `Tier 2 Queue`, delete the queue annotation. Sequential
mutations, standard spacing, 429 → wait and resume.

## Step 3 — Finish

1. Stamp `state.tier2`, prune consumed annotations, append staged items.
2. Commit (`tier2: <date> — <N> threads, <D> drafts, <A> staged`), pull-rebase, push
   with retries.
3. Notify (always): drafts ready for review in Gmail Drafts (sender | subject |
   from-alias | first line), reply-all questions, Touchpoints logged, staged approvals
   count with one-line descriptions, deferred-thread count. Remind: run
   `routines/approvals.md` in an interactive session to apply staged writes.
