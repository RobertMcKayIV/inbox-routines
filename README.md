# email-routine

Cloud-native migration of Robert's email triage stack (formerly Notion Custom Agent → Cowork skills). Three scheduled Claude Code routines over one Gmail inbox, with Gmail labels as the state store and this repo as the config store.

- `docs/DESIGN.md` — architecture, what changed vs. Cowork, alternatives considered, open questions
- `routines/tier1-triage.md` — cheap headers-only label/archive pass (3×/day)
- `routines/tier2-deep-pass.md` — full reads, reply drafts, enrichment proposals (daily)
- `routines/tier3-newsletter-intel.md` — newsletter signal + workstream digest (weekly)
- `rules/senders.yaml` — deterministic sender rules (grows over time via `rules/proposed.yaml`)
- `config/` — label IDs, Notion collection IDs, caps, addresses

## Installing the schedules

Create three scheduled tasks in Claude Code (cloud), each with a one-line prompt:

> Read `routines/tier1-triage.md` in this repo and execute it.

(and likewise for tier2 / tier3), at the cadences proposed in `docs/DESIGN.md`. Keeping the prompts thin means the real instructions stay versioned here and can be iterated by PR.
