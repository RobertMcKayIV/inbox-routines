# email-routine

Cloud-scheduled email triage for Robert McKay's Gmail (`rjmckayiv@gmail.com`, which also
receives `robert@springbranch.partners` via ForwardEmail).

This repo is the **operating system** for the workflow: the routine prompts are the
programs, `config/` is policy, `state/` is durable memory, and Gmail labels are the
per-thread workflow queue. Scheduled Claude Code Routines clone this repo, execute a
prompt from `routines/`, and commit state back.

## Layout

| Path | Purpose |
|------|---------|
| `docs/ARCHITECTURE.md` | Design rationale — why this shape, options considered |
| `docs/SETUP.md` | One-time setup checklist (create the Routines, verify filters) |
| `routines/tier1-triage.md` | Fast label-and-archive pass. Scheduled ~3x/day |
| `routines/tier2-deep.md` | Full reads, reply drafts, CRM enrichment. Daily |
| `routines/tier3-intel.md` | Newsletter signal + workstream (agents/ATS) intel. Weekly |
| `routines/backlog-burndown.md` | Temporary: drain the ~800-thread unread backlog |
| `routines/approvals.md` | Interactive: apply staged Notion writes after review |
| `config/settings.json` | Accounts, label IDs, Notion data sources, caps, policies |
| `config/rules.json` | Deterministic sender→disposition rules (grows over time) |
| `state/state.json` | Run cursors, status, backlog cursor |
| `state/sender_stats.json` | Sender frequency counts feeding rule promotion |
| `state/pending-approvals.json` | Staged Notion writes awaiting Robert's approval |
| `reports/` | Weekly intel digests |

## Provenance

Migrated 2026-07-30 from the Notion-based Cowork workflow:
- [Legacy monolith agent](https://app.notion.com/p/35c0171297938004ad67c129628f267e)
- [Email Triage — Tier 1](https://app.notion.com/p/3720171297938135957fd32d7576805d)
- [Email Triage — Tier 2](https://app.notion.com/p/37201712979381089eabd33dd7ba2dce)
- [Newsletters — Signal & Workstream Intelligence](https://app.notion.com/p/37201712979381dea2f5eb76e30238e1)
- [Life Goals Context Loader](https://app.notion.com/p/3720171297938149ad89d702c34e3f58)

The Notion pages remain the archive; **this repo is now the source of truth** for the
executable workflow. The Life Goals database in Notion remains the live source for
priority context (queried fresh each run, never cached across days).
