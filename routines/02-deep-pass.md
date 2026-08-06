# Routine 2 — Deep Pass (Tier 2)

Full-content processing of everything triage queued. Suggested schedule: daily, 7am ET,
so drafts are ready with morning coffee.

Read `routines/00-shared.md` first. Load the priority context (abort on failure).

## Step 0 — Pull the queue

```
label:Label_124
```

(`Tier 2 Queue` — the durable handoff from triage; Robert can also drop threads into it
manually from any mail client.) **Cap: 10 threads per run**, oldest first. Remainder
waits for tomorrow; note the count in the notification.

If the queue is empty, end silently — no notification.

## Step 1 — Build the People match map (once per run)

Query the People data source (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) for
`url, Name, Email, LinkedIn` (paginate via LIMIT/OFFSET until exhausted). Build
email → record (primary), normalized-LinkedIn → record, lowercased-name → record maps.
Hold them for the whole run; never re-query per thread.

## Step 2 — Process threads one at a time (never in parallel)

For each queued thread, fetch the full thread once, then:

### 2a. Draft a reply (threads carrying `Reply`)

- Create a **Gmail draft** on the thread — never send.
- `To:` set explicitly to the most recent inbound sender. Multi-participant threads:
  draft to the primary sender only and record "N other participants: [names]" for the
  notification (Robert decides reply-all before sending).
- Reply-from per the shared Springbranch rule.
- Tone: warm, direct, concise; match the thread's formality. Robert is not verbose.
- **Family threads (Barbara, Frank):** always warm, never dismissive; one gentle
  redirect per reply max. Climate news → enthusiasm, saved to reading list. Doomerism →
  acknowledge, pivot to solutions/local action. Non-actionable outrage → brief
  agreement, note doom-scrolling is counterproductive, redirect to what can be done.
  Actionable civic content → encouraging. AI topics → agrees on education/inequality
  concerns, positive on economic potential, opposed to moratoria except as leverage for
  constructive concessions.
- **Recruiters:** short, courteous, noncommittal. Ask for comp band and remote policy if
  unstated; no call commitments.
- **Intros / meeting requests:** confirm interest or politely decline; if confirming,
  suggest Calendly or ask for availability.

### 2b. Contact enrichment (gate-passed threads only)

Match the sender via the map (email → LinkedIn → exact name; fuzzy name ≥0.80 is
flag-only, never auto-matched):

- **Exact match:** fill blank Email/LinkedIn fields only (never overwrite). Log a
  Touchpoint (Step 3) — *pending Robert's standing approval of unattended Touchpoint
  writes; until he confirms, stage these in the notification instead.*
- **Fuzzy match:** stage for confirmation. No writes.
- **No match + gate passed + real human 1:1 correspondent:** stage a proposed People
  record (name, email, LinkedIn, role/title, organization from domain/signature). If the
  org is new too, stage it as part of the same proposal. No writes.

Never enrich from automated senders, and never extract "roles" from Robert's own
Calendly intake answers (anything after a question-colon in an invite description is
Robert's response, not the visitor's info).

### 2c. Close out the thread

Remove `Tier 2 Queue`, add `Tier 2 Done`. Do this per-thread, not at the end, so an
interrupted run resumes cleanly.

## Step 3 — Touchpoints (exact matches only, non-family)

`collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` — Name `[first name] — email
[date]`, Date = latest message date, one-sentence note, relation to the People record.
Never for family threads.

## Step 4 — Notify

Always notify when ≥1 thread was processed:

- **Drafts ready:** sender | subject | reply-from | first sentence of draft
  (+ participant note where relevant).
- **Enrichment:** Touchpoints logged/staged, field updates, proposed new People/Orgs
  with the goal that justified each, fuzzy matches with scores.
- Queue remainder count, any errors.

Nothing in the CRM changes without Robert seeing it here first.
