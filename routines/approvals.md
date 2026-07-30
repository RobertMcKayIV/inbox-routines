# Approvals (interactive — run in a live session, never scheduled)

Applies staged Notion writes from `state/pending-approvals.json` after Robert reviews
them. This is the human half of the autonomy-safe approval model: scheduled routines
stage, this session writes.

## Flow

1. Read `state/pending-approvals.json`. If empty, say so and stop.
2. Present every item grouped by type, each with its evidence (quoted email language,
   sender, date, which goal justified it):
   - `new_person` / `new_organization` — proposed record fields
   - `fuzzy_match_confirm` — the email identity vs. the candidate Notion record + score
   - `literary_status_update` / `job_status_update` — current status → proposed status
   - `field_update` — record, field, old (blank) → new value
3. Let Robert approve/reject per item or in bulk ("apply all status updates").
4. Apply approved items to Notion one at a time (People/Organizations/Touchpoints/
   Literary Agents/Job Applications data sources per `config/settings.json`). Fill
   blanks only; never overwrite populated fields without an explicit instruction.
5. Remove applied and rejected items from the pending file (keep rejected items' IDs in
   a `rejected` list for 30 days so routines don't re-stage the same proposal).
6. Commit (`approvals: <date> — <N> applied, <M> rejected`) and push.

## Also worth doing in the same session

- Review Tier 1's latest stale-Reply list and ask for drafts on any of them (they'll be
  queued for the next Tier 2 run, or drafted right here on request).
- Review auto-promoted rules in `config/rules.json` (`"source": "auto"`) and delete any
  that promoted wrongly.
- Create any suggested Gmail filters from recent notifications (manual, in Gmail
  settings — filters are the zero-token tier of the determinism ladder).
