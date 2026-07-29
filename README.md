# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (which also receives
robert@springbranch.partners via ForwardEmail). Migrated from the
Notion/Cowork "Organize Email Inboxes" agent — see [DESIGN.md](DESIGN.md) for
the architecture, what changed, and why.

## Layout

- `.claude/skills/triage` — Tier 1: headers-only label/archive pass (~3x/day)
- `.claude/skills/deep-pass` — Tier 2: full reads, Gmail drafts, CRM
  enrichment proposals (daily)
- `.claude/skills/intel` — Tier 3: newsletter signal + workstream status
  sweep (weekly)
- `.claude/skills/goals-context` — Life Goals loader / hard gate (called by
  all three)
- `scripts/classify.py` — deterministic sender classifier (rules before model)
- `scripts/match_people.py` — sender → Notion People matcher
- `rules/senders.json` — learned sender rules (grown by the triage loop)
- `rules/labels.json` — Gmail label name → ID map

## State lives in Gmail, not here

`Triaged` label = checkpoint; `Tier 2 Queue` label = handoff queue;
`Tier 2 Done` / `Tier 3 Done` = processed markers. Runs are idempotent and
interruption-safe by construction. The only thing this repo accumulates is
smarter rules.
