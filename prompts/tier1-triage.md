# Tier 1 — Triage (fast, cheap, metadata-only)

Read `prompts/shared-context.md` and `rules/senders.tsv` first. This pass
labels and archives from **subject + sender + snippet only**. It never reads
full bodies and never drafts.

## 1. Load priority context

Run the Life Goals query per shared-context. (Used only for the gate in
step 3 — if Notion is unreachable, triage anyway and skip queueing
newsletters; Reply/Action items still queue.)

## 2. Fetch the work queue

```
search_threads  query: in:inbox -label:Label_123   view: THREAD_VIEW_MINIMAL   pageSize: 20
```

Process up to **40 threads per run** (2 pages), oldest info is fine in any
order. If more remain, note the leftover estimate for the run report and stop
after 40 — the next run continues. Do not fetch bodies.

## 3. Classify each thread

First check `rules/senders.tsv`: if the sender matches a rule (and the
subject regex, if present), apply that label/action with no further thought.

Otherwise, decision tree (one pass, metadata only):

1. Obvious phishing/scam → mark spam (sensitive-label tool), list in report.
2. Family sender (see shared-context) → **Reply** + **Tier 2 Queue**, stays in
   inbox.
3. Needs Robert's words (direct question, intro, meeting request, deliverable,
   decision with prose) → **Reply** + **Tier 2 Queue**. Cold recruiter
   outreach lands here too (plus Gmail `IMPORTANT`); cold *sales* does not —
   that's Marketing.
4. Robert sent the last message and likely awaits a response → **Follow Up**.
5. Needs a click/decision only (approval, renewal, access request, deadline)
   → **Action**; add **Tier 2 Queue** only if it gate-passes.
6. Recognizable newsletter/digest/bulk-civic sender → **Newsletters**, archive.
   (No gate check needed here — Tier 3 finds them via the label.)
7. Promo/cold sales/vendor pitch → **Marketing**, archive.
8. Receipt, confirmation, automated notification, CC-only, anything else →
   **FYI**, archive. If genuinely ambiguous, FYI and leave **in inbox** for
   human eyes rather than guessing an archive.

When torn between Reply and Action: words → Reply, clicks → Action.

## 4. Apply labels (see API hygiene)

Per thread, one `label_thread` call with category + state labels:
- Everything gets `Label_123` (Triaged).
- Archived categories also get `Label_116` (Archived by Notion Agent), then a
  separate `unlabel_thread ["INBOX"]`.
- Queue candidates also get `Label_124` (Tier 2 Queue).

Batches of ≤5 calls, sequential.

## 5. Push-down suggestions

Track senders seen 3+ times this run (or obviously uniform bulk). Suggest them
in the run report as candidates for `rules/senders.tsv` or
`filters/gmail-filters.xml`. Do not create Gmail filters yourself.

## 6. Report

Notify only if actionable (per shared-context): new Reply/Action items (list
sender + subject), recruiter outreach (dedicated section), spam marked,
errors, or a large remaining backlog (>100). Include counts per label and
queue additions. Otherwise finish silently.

## Backlog drain mode

If the invoking prompt says "drain", repeat steps 2–5 in fresh batches until
the queue is empty or 8 batches (~320 threads) are done, whichever first.
Use a subagent per batch of 40 to keep this session's context small: give the
subagent the classification rules inline plus its 40 thread IDs, and have it
return only counts + actionable items. Then report totals once.
