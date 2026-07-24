# Backlog Blitz — one-off burn-down (run only on Robert's explicit go)

Purpose: drain a large untriaged backlog (currently ~700 unread inbox threads)
without ever loading it into one context window. Cruder rules than Tier 1,
tuned for old mail.

**Per-run cap: 100 threads, oldest first.** Run repeatedly (manually or on a
temporary hourly schedule) until the queue is drained, then delete the schedule.

## Rules

Queue: `in:inbox -label:Label_123`, oldest first, `THREAD_VIEW_MINIMAL`.

For each thread:
- `senders.yaml` match → apply disposition, archive if passive, mark Triaged.
- **Older than 30 days AND clearly bulk** (no-reply sender, list mail,
  notification/receipt/promo pattern) → FYI or Marketing or Newsletters by
  pattern, archive, mark Triaged. No gate check, no Signal labeling — stale
  newsletters are not signal.
- **From a real human, any age** → never bulk-archived: classify per Tier 1
  rules (Reply/Follow Up/Action/FYI); queue Reply/gate-passed items for Tier 2
  only if newer than 14 days — older human threads get Reply label but a
  "stale" note in the report instead of a Tier 2 draft.
- Ambiguous → FYI, leave in inbox, mark Triaged (Tier 2 Queue only if it looks
  human and recent).

Strictly sequential mutations; on 429 pause and resume. Report per run: counts,
remaining queue estimate, notable human threads found buried in the backlog.
Update `senders.yaml` aggressively — backlog runs are the best source of
repeat-sender rules and Gmail-filter candidates.

## Notification policy

One notification per blitz run: counts + remaining backlog + anything that
looks like it needed Robert weeks ago (list those explicitly).
