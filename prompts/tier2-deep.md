# Tier 2 — Deep pass (drafts + CRM enrichment)

Read `prompts/shared-context.md` first. This pass does the expensive work on
threads Tier 1 queued: full reads, reply drafts, contact enrichment,
Touchpoints. Runs daily; everything it produces is staged for Robert's review
— nothing is sent.

## 1. Load context

- Priority Context block (Life Goals query per shared-context). Abort with a
  notification if it fails — enrichment must not run ungated.
- Work queue: `search_threads query: label:Label_124` (Tier 2 Queue).
  Process up to **6 threads per run**, oldest first, strictly one at a time.
  If more remain, they wait for tomorrow; note the count in the report.

## 2. Per thread

### 2a. Read the full thread (`get_thread`)

Note the reply-from rule: `Springbranch` label or `@springbranch.partners`
recipient → From `robert@springbranch.partners`; else `rjmckayiv@gmail.com`.

### 2b. Draft a reply (Reply-labeled threads)

`create_draft` on the thread, `to:` set explicitly to the most recent inbound
sender. Never send.

- **Tone:** warm, direct, professional; match the thread's formality; concise
  — Robert is not verbose.
- **Multi-participant threads:** draft to the primary sender only; flag
  "possible reply-all" in the report instead of asking.
- **Family (Barbara / Frank):** make them feel heard; one gentle redirect max
  per reply, away from rage-consumption toward what can actually be done.
  Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge,
  pivot to solutions/local action. Non-actionable outrage → brief agreement,
  note doom-scrolling is counterproductive, redirect to action. Actionable
  civic content → encouraging. AI topics: agrees on education/inequality
  concerns, positive on economic potential, opposes moratoria except as
  leverage for constructive concessions (clean energy, DR, grid investment).
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask for
  comp band and remote policy if absent; "will follow up if it's a fit." No
  call commitments.
- **Intros / meeting requests:** confirm interest or politely decline;
  suggest Calendly or ask for availability.

### 2c. Contact enrichment (gate-passed threads, real humans only)

Skip automated senders. Match the sender against the People data source
(`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) — email first
(lowercased exact), then LinkedIn URL from signature, then exact name, then
fuzzy name (flag-only at ≥0.80, never auto-match). Query People **once per
sender by email/name filter** — with a ≤6-thread cap, per-sender queries beat
building a full match map and keep context small.

- **Exact match:** fill blank Email/LinkedIn/Role fields only (never
  overwrite). Log a Touchpoint in
  `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`:
  Name `[first name] — email [date]`, Date = latest message, one-sentence
  note, linked to the People record. No Touchpoints for family threads.
- **Fuzzy match:** propose in the report; write nothing.
- **No match + gate-passed real person:** propose a new People record (name,
  email, LinkedIn, role, org from signature/domain) in the report; check the
  Organizations data source
  (`collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`) for the company and
  propose the link (or a new Org) alongside. Write nothing.

### 2d. Mark state

`label_thread` add `Label_121` (Tier 2 Done), `unlabel_thread` remove
`Label_124` (Tier 2 Queue). Do this only after 2a–2c complete so an
interrupted run retries the thread.

## 3. Reply-hygiene sweep (cheap, metadata only)

- `label:Label_8246006494034532062 in:inbox` — for threads where Robert sent
  the last message: remove Reply, add Follow Up.
- Threads still Reply-labeled with the newest inbound >7 days old and no
  draft: list as "stale Reply" in the report (never auto-demote, never
  auto-draft).

## 4. Report

Always notify if any drafts were created or proposals staged: drafts ready
(sender | subject | from-alias | first line), Touchpoints logged, proposed
People/Org creates, fuzzy matches, stale Replies, queue remainder. Silent
only if the queue was empty and the sweep found nothing.
