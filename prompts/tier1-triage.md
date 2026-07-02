# Tier 1 — Triage (scheduled, 3×/day)

Fast label-and-archive pass over untriaged inbox threads. Headers and snippets only —
**never fetch full thread bodies in this tier.** No drafts, no Notion writes.

First read `prompts/shared-context.md`, `config/labels.json`, and
`config/sender-rules.yaml`. Load the Life Goals Priority Context Block (one query,
per shared context). **Cap: 50 threads per run.**

## 1. Fetch the queue

Search with the `tier1_untriaged` query from config (`THREAD_VIEW_MINIMAL`,
pageSize 50, first page only). If a `nextPageToken` remains, note the remaining
backlog estimate for the summary — the next scheduled run will take the next slice.

## 2. Classify each thread

**Sender rules first.** If the sender matches a rule in `sender-rules.yaml`, take its
disposition verbatim — no judgment, no gate. Done.

Otherwise classify from sender + subject + snippet using this tree, top match wins:

1. Clear spam/phishing → mark SPAM, report in summary, skip.
2. Family sender (see rules file) → **Reply**, stays in inbox.
3. Needs Robert's words (direct question, intro, meeting request, deliverable,
   deadline, decision) → **Reply**.
4. **Cold recruiter outreach** (job/role/search) → **Reply** + system label
   `IMPORTANT`, stays in inbox, dedicated section in summary. Never Marketing.
5. Robert sent the last message → **Follow Up**.
6. Notification requiring a click/decision → **Action**.
7. Newsletter → **Newsletters** + gate check (sender/subject only): gate passes →
   also apply **Signal**; either way archive.
8. Promo / cold sales pitch (even if it asks for a meeting) → **Marketing**, archive.
9. Everything else (receipts, confirmations, system mail, CC-only) → **FYI**, archive.

When torn between Reply and Action: words → Reply; clicks → Action. If genuinely
ambiguous, prefer FYI **without** archiving and flag it in the summary.
If the To: header contains `@springbranch.partners` and the thread lacks the
`Springbranch` label, add it alongside the category label.

## 3. Apply

Sequentially per thread (etiquette per shared context): apply category label(s);
for Marketing / Newsletters / solo FYI also add "Archived by Notion Agent" and
remove `INBOX`.

## 4. Reply resolution

Search `tier1_reply_resolution` (minimal view, one page). For any thread whose most
recent message is from Robert: remove **Reply**, add **Follow Up**. List threads
still Reply-labeled whose newest inbound message is >7 days old as "stale replies"
in the summary — never auto-demote them.

## 5. Summarize & notify

Count labels applied per category. Collect: unknown senders seen 3+ times this run
(propose as `sender-rules.yaml` additions and/or native Gmail filters), recruiter
outreach, spam marked, stale replies, remaining backlog.

Notify per shared-context policy — new Reply/Action items, recruiter outreach,
proposals, or errors warrant a push; a run that only archived bulk mail does not.
