---
name: triage
description: Tier 1 email triage for rjmckayiv@gmail.com. Scheduled ~3x/day. Headers only, rules-first, labels and archives, queues high-signal threads for the deep-pass. Never drafts replies, never reads full bodies, never writes to Notion databases.
---

# Email Triage — Tier 1 (scheduled)

Fast label-and-archive pass. Budget discipline is the point: headers only,
deterministic rules before model judgment, hard cap per run.

**Caps:** 60 threads/run normal mode; 150 in backlog mode (only when the run
prompt explicitly says backlog). Leftovers carry to the next run untouched.

## Step 0 — Context

1. Run the **goals-context** skill (abort + notify on failure).
2. Read `rules/labels.json` for label IDs. All `label:` searches use IDs.

## Step 1 — Fetch headers

`mcp__Gmail__search_threads` with query `in:inbox -label:Label_123`
(Label_123 = Triaged), `THREAD_VIEW_MINIMAL`, pageSize 50, paginate up to the
cap. The Triaged label is the only checkpoint — no timestamps, no state file.
Re-running is always safe.

Write the thread list (id, sender, subject, snippet, labelIds) to a scratch
JSON file.

## Step 2 — Deterministic pass

Run `python3 scripts/classify.py <scratch.json>`.

- `auto` → apply as instructed (Step 4). Zero model judgment.
- `review` → classify yourself in Step 3.
- `skipped` → already triaged; ignore.

## Step 3 — Model pass (review list only)

Classify from sender + subject + snippet alone. Decision tree, exactly one
category label unless noted:

1. Spam/phishing → mark spam, report in summary.
2. Family (per `never_auto` in rules) → **Reply**, queue for deep-pass.
3. Needs Robert's words (question, intro, meeting request, deliverable) →
   **Reply**, queue. Cold *sales* pitches are **Marketing**, not Reply — but
   cold *recruiter* outreach is always **Reply** + queue + urgent-notify.
4. Robert sent last message, awaiting response → **Follow Up**.
5. Needs a click/decision, not words → **Action**; queue only if the Life
   Goals gate passes.
6. Newsletter → **Newsletters**; gate check: pass → also apply **Signal** for
   the weekly intel run; archive either way.
7. Promotional → **Marketing**, archive.
8. Automated/receipt/CC'd/other → **FYI**, archive.
9. Workstream hints (ATS/literary): acknowledgment → **FYI**, archive (intel
   sweeps these by search later); URGENT signal (interview, offer, full/partial
   request) → **Reply**, queue, urgent-notify.

If genuinely ambiguous from headers → **FYI**, keep in inbox, queue — let the
deep-pass read it properly rather than guessing here.

## Step 4 — Apply

Per thread, sequential `label_thread` / `unlabel_thread` calls (never
parallel; on a 429 stop labeling and end the run early — untriaged threads
carry over):

- Apply the category label(s) + **Triaged** (Label_123) to every thread.
- Archive = remove `INBOX`, add `Archived by Notion Agent` (Label_116).
  Marketing/Newsletters/solo-FYI archive; Reply/Follow Up/Action/FYI+Action
  stay in inbox.
- Queue = add **Tier 2 Queue** (Label_124).

## Step 5 — Learning loop

For senders you (the model) classified in Step 3 that are clearly **bulk**
(noreply pattern, mass-mail domain, newsletter/marketing/FYI-archive result):
append them to `rules/senders.json` so next run is deterministic. Never add a
human. Commit and push the rules change with message
`triage: learn N senders`. Track rule hit counts ≥3 in the summary as Gmail
native-filter suggestions.

## Step 6 — Finish

Notify **only if** the run found urgent items (family Reply, recruiter,
interview/offer/manuscript request, hard deadline) or the run failed;
lead with those items, then one line of counts (processed/queued/archived,
remaining backlog if any). Otherwise end silently — the deep-pass digest
covers routine reporting.
