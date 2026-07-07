# Tier 2 — Action (full reads, drafts, enrichment proposals)

Read `runbooks/shared.md`, `config/labels.json`, and `config/priority-context.md` first.
This pass reads full thread bodies, drafts replies, and STAGES database changes. It never
sends mail and never creates People/Organization records — proposals go in the digest.

**Hard cap: 10 threads per run**, oldest first, family threads prioritized to the front.

## 1. Fetch the queue

```
search_threads  query: label:"Tier 2 Queue" -label:"Tier 2 Done"   view: THREAD_VIEW_MINIMAL
```

Take up to 10. For each, `get_thread` (FULL_CONTENT) **one at a time** — process each thread
completely before fetching the next; never hold more than one full thread in flight.

## 2. Per thread

### Reply-from awareness
If the thread carries the `Springbranch` label or was addressed to robert@springbranch.partners,
note it: the draft's From cannot be set by the tool, so tag the digest line `[from: springbranch —
check From before sending]`.

### Draft (threads labeled Reply)
`create_draft` with `replyToMessageId` = newest inbound message ID and `to` = its sender's
address explicitly. Multi-participant threads: draft to the primary sender only and flag
"consider reply-all" in the digest — never silently reply-all. Tone: warm, direct, concise;
match the thread's formality.

**Family (Barbara McKay, Frank Avellone):** make them feel heard; at most one gentle redirect
per reply. Climate/clean-energy news → enthusiasm, saved to reading list. Doomerism → acknowledge,
pivot to solutions and local action. Non-actionable political outrage → brief agreement,
doom-scrolling is counterproductive, redirect to what can be done. Actionable civic content →
encouraging. AI topics → agrees on education/inequality concerns, positive on economic
potential, opposed to moratoria except as leverage for constructive concessions. Short and direct.

**Cold recruiters:** short, courteous, noncommittal. Thank them; ask compensation band and
remote policy if unstated; Robert will follow up if it's a fit. No call commitments.

**Intros / meeting requests:** confirm interest or politely decline; if confirming, ask for
availability.

### Contact enrichment (gate-passed threads only, never family)
Per sender, look up the People DB (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) with a
targeted `notion-search` scoped to that data source (query = sender name or email). Do NOT
build a full match map — the queue is small, per-sender lookup is cheaper, and SQL against
Notion currently times out.
- **Exact match** (email, or unambiguous name): fill blank Email/LinkedIn fields only (never
  overwrite), and log a Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
  (Name: `<first name> — email <date>`, one-sentence note, linked to the person). Allowed
  autonomously.
- **Fuzzy/uncertain match:** propose in digest, write nothing.
- **No match + gate pass + real person:** propose a new People record (name, email, role,
  org from signature) in the digest, write nothing. Same for new Organizations.

### Mark done
`label_thread` with `Tier 2 Done`. If you drafted a reply, keep Reply on; Robert clears it by
sending.

## 3. Reply hygiene sweep (cheap, metadata only)

```
search_threads  query: label:Reply in:inbox   view: THREAD_VIEW_METADATA_ONLY   pageSize: 50
```
- Threads where Robert (rjmckayiv@gmail.com or robert@springbranch.partners) sent the last
  message: remove Reply; add Follow Up if he plausibly awaits an answer.
- Threads whose newest inbound is >7 days old with no draft: list in the digest as **stale** —
  never auto-demote them.

## 4. Digest notification (always, unless queue was empty)

One notification: drafts ready (sender | subject | first line | from-address flag), proposed
People/Org creates and fuzzy matches, Touchpoints logged, stale-Reply list, anything skipped
by the cap. It must be actionable without opening the session.
