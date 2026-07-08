# email-routine

Scheduled email triage for Robert McKay's Gmail, run as Claude Code cloud routines.
Successor to the Notion Custom Agent / Cowork skill chain (Tier 1 / Tier 2 /
Newsletter Intel), redesigned for unattended scheduled runs: label-based stateless
queues, per-run caps, subagent context isolation, and a determinism ladder that
keeps tokens for judgment only.

- **`DESIGN.md`** — architecture, what changed from Cowork and why
- **`CLAUDE.md`** — shared conventions every routine session loads
- **`routines/`** — the three scheduled passes + one manual backlog sweep
- **`config/settings.json`** — mode (dry-run/live), caps, Notion data source IDs
- **`config/sender-rules.json`** — deterministic sender→disposition rules
- **`docs/SETUP.md`** — go-live checklist (Gmail filters, schedules, dry-run flow)
