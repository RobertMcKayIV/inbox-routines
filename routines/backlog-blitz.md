# Backlog Blitz (manual, one-time — run from an interactive session)

For when the inbox has piled up far beyond what incremental Tier 1 runs should chew
through (e.g. first adoption, or after the system was off for weeks). Not scheduled.
Robert kicks this off deliberately and stays reachable for scope questions.

Read `CLAUDE.md` and `config/settings.json` first. The mode gate applies, but for a
blitz prefer confirming scope in chat over dry-running twice.

## Step 0 — Scope check (interactive)
1. Setup as in Tier 1 (labels, rules, Priority Context).
2. Count the backlog: `in:inbox -label:<Agent/Triaged id>` — report the total and the
   date range to Robert, and confirm before proceeding. Propose processing in slices
   if the count exceeds ~300.

## Step 1 — Triage sweep (Tier 1 logic at scale)
Work in pages of 25 (`THREAD_VIEW_MINIMAL`), oldest first. For each page apply the
full Tier 1 flow — deterministic rules, then metadata classification, then sequential
label/archive application — **completing each page before fetching the next** so an
interrupted run loses nothing (the `Agent/Triaged` marker makes resumption automatic).

Backlog-specific adjustments:
- Bias to bulk dispositions: old newsletters/marketing/receipts are archive-on-sight;
  only likely-Reply or genuinely ambiguous threads deserve a second look.
- Reply-labeled threads older than 14 days: label but do NOT queue for Tier 2
  drafting; collect them into a "stale — worth a reply?" list for Robert instead.
- Keep a running tally across pages; report progress every ~50 threads in chat.
- Aggressively collect sender-rule and Gmail-filter suggestions — a backlog is the
  best training data the rules file will ever get.

## Step 2 — Hand off
Do not run Tier 2 logic inline. Finish the sweep, then summarize: totals per label,
archived count, Tier 2 queue size, stale-Reply list, spam marked, and the suggested
rules/filters (offer to add approved ones to `config/sender-rules.json` and commit).
The next scheduled Tier 2 run picks up the queue automatically — or run it on the
spot if Robert wants drafts immediately.
