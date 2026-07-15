# Tier 1 — Triage (scheduled 3–4×/day)

Fast, cheap label-and-archive pass. **Headers only — never fetch thread bodies in this
routine.** Sender + subject + snippet decides everything; genuinely ambiguous threads get a
conservative default and move on.

Load `routines/_conventions.md` first, then the Life Goals priority context (per
conventions), then `context/auto-archive-senders.md`.

## Step 1 — Fetch the queue

```
search_threads  query: "in:inbox -label:Label_123"  view: THREAD_VIEW_MINIMAL  pageSize: 50
```

Newest first (Gmail default) so fresh actionable mail gets labeled promptly; older backlog
drains across subsequent runs. **Cap: 100 threads per run** (2 pages). If more remain,
note the remainder count and stop after the cap — do not fetch page 3.

If the queue is empty: end the run silently.

## Step 2 — Classify and label via subagents

Split the fetched thread metadata into batches of ~25. For each batch, spawn a subagent
(max 3 concurrent) whose prompt contains: the conventions label table, the priority context
block, the auto-archive sender list, the decision tree below, and its batch of
`{threadId, sender, toRecipients, subject, snippet, lastMessageSender}` rows.

Each subagent classifies **and applies labels itself**, sequentially (one `label_thread`
call per thread, then `unlabel_thread INBOX` if archiving), and returns only a compact
JSON tally: counts per label, plus itemized lists for: queued-for-Tier-2 (sender, subject,
reason/goal), recruiter outreach, family threads, spam marked, and proposed additions to
the auto-archive sender list (sender seen 3+ times this batch, clearly bulk).

### Decision tree (first match wins; every processed thread also gets `Triaged`)

1. **On the auto-archive sender list** → apply the label the list specifies +
   `Archived by Notion Agent`, archive. No deliberation.
2. **Clear spam / phishing** → `apply_sensitive_thread_label SPAM`. Report it.
3. **Family sender** (see conventions) → `Reply` + `Tier 2 Queue`, keep in inbox.
4. **Cold recruiter outreach** (job/role/search pitch, no prior relationship) → `Reply` +
   `IMPORTANT` + `Tier 2 Queue`, keep in inbox. Never Marketing, never archived.
5. **Needs Robert's written response** (direct question, meeting request, intro,
   deliverable, deadline, decision) → `Reply` + `Tier 2 Queue` (Reply always queues,
   gate not required). Add `Action` too if it also needs a non-written action.
6. **Robert sent the last message and likely awaits an answer** → `Follow Up`.
7. **Notification needing a click/decision** (approval, access request, deadline) →
   `Action`; if the hard gate passes, also `Tier 2 Queue`. Keep in inbox.
8. **Newsletter** (recognizable sender, digest format, bulk) → `Newsletters` +
   `Archived by Notion Agent`, archive. (Tier 3 applies the gate later — archive all.)
9. **Cold sales / vendor pitch / promo** → `Marketing` + `Archived by Notion Agent`,
   archive. A cold pitch asking for a meeting is still Marketing, not Reply.
10. **Automated notification, receipt, confirmation, survey, CC-not-primary** → `FYI` +
    `Archived by Notion Agent`, archive.
11. **Genuinely ambiguous** → `FYI`, keep in inbox (no archive) so Robert sees it.

Rule of thumb: if Robert must write words → Reply; if he must click or decide → Action.

## Step 3 — Merge and finish

Merge subagent tallies. Compose the run summary:

```
Tier 1 run — [datetime]
Processed: N of M in queue (remainder carries to next run)
Reply: N (queued) | Follow Up: N | Action: N (N queued) |
Newsletters: N | Marketing: N | FYI: N | archived: N | spam: N
Tier 2 queue now holds: [list: sender — subject — reason]
Auto-archive list candidates: [senders or none]
```

Notify per the conventions policy (recruiters, family, gate-passed signal, spam, failures
— otherwise end silently). Auto-archive candidates go in the notification only when
present; Robert adds them to `context/auto-archive-senders.md` via commit, or asks for a
native Gmail filter (zero-token — preferred for high-volume senders).
