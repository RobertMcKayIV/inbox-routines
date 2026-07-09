# inbox-routines

Cloud-native migration of Robert's email triage workflow — from Notion Custom Agent / Cowork
scheduled tasks (laptop-dependent, context-sprawl-prone) to Claude Code scheduled routines
running in always-on remote sessions.

## Layout

| Path | Purpose |
|---|---|
| `docs/DESIGN.md` | Migration design: decisions, alternatives considered, cost model, bootstrap plan |
| `routines/tier1-triage.md` | **Tier 1** — fast label-and-archive pass, headers only. Every ~3 hours |
| `routines/tier2-actioning.md` | **Tier 2** — full-read pass: reply drafts, contact enrichment, Touchpoints. Daily |
| `routines/tier3-intel.md` | **Tier 3** — newsletter signal mining + workstream (agents/ATS) status updates. Weekly |
| `shared/priority-context.md` | Life Goals context loader + hard gate (used by all tiers) |
| `shared/labels.md` | Canonical Gmail label taxonomy, label IDs, state-machine conventions |
| `rules/senders.md` | Deterministic sender→action rules applied before any model judgment |
| `rules/filter-candidates.md` | Senders that should graduate to native Gmail filters (zero-token layer) |

## How it runs

Each routine is a Claude Code scheduled session whose prompt is simply:

> Read `routines/<file>.md` in this repository and execute it exactly.

All state lives in **Gmail labels**, not in config files or session memory — every run is
idempotent and backlog-proof. See `docs/DESIGN.md` for why.

## Source material

Migrated from the Notion "AI Agent Instructions & Skills" DB pages: *Organize Email Inboxes*
(original monolith), *Email Triage — Tier 1*, *Email Triage — Tier 2*, *Email Newsletters —
Signal & Workstream Intelligence*, and *Life Goals Context Loader*. Those pages are superseded
by this repo for scheduling purposes; the Life Goals DB itself remains the live source of
priorities.
