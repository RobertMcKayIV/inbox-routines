# Backlog burn-down (on demand)

One-time-ish cleanup of the historical backlog (~900 unread threads; ~23.5k
threads sitting in the inbox as of 2026-08-04). Run repeatedly — manually or on a
temporary hourly schedule — until `in:inbox -label:Label_123` is empty. Each run
is small and safe to kill.

Rules of engagement:

- **Chunk:** 50 oldest untriaged inbox threads per run
  (`in:inbox -label:Label_123`, oldest first), headers only.
- **Classify** exactly as Tier 1 step 3, with two differences:
  1. Nothing goes to `Tier 2 Queue` except unmistakable Reply threads from real
     humans **newer than 30 days**. Older Reply-shaped threads get Reply +
     `Triaged` but stay out of the queue — they're listed in the final report
     for Robert to skim instead of generating stale drafts.
  2. Lean aggressive on archiving: bulk senders, notifications, receipts,
     expired events. When genuinely unsure on old mail, FYI + archive (it stays
     searchable) rather than leaving it in the inbox.
- **Learning loop on steroids:** this is where `rules/senders.yaml` earns its
  keep. Append proposed rules for every sender seen 3+ times; the rules file
  should absorb most of the backlog's volume within a few runs.
- **State:** track cumulative counts in `state/backlog.json`; commit each run.
- **Notify** every 5th run (or when done) with progress: threads remaining,
  rules added, anything urgent unearthed (real Reply threads are always worth a
  push regardless of run number).

Pending Robert's decision (DESIGN.md open question 2): if he approves the
bulk-archive option, first apply `Archived by Notion Agent` + archive to
everything `in:inbox -label:Label_123 older_than:90d` in label-only batches —
no classification — then burn down the remainder as above.
