# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (which also receives
robert@springbranch.partners via ForwardEmail). Successor to the Notion Custom Agent /
Cowork "Email Triage Tier 1/2 + Newsletter Intelligence" skills — redesigned for Claude
Code scheduled sessions so runs never depend on a laptop being on.

**Read `docs/DESIGN.md` first** — architecture, decisions, and the rollout plan.

## Layout

| Path | Purpose |
|---|---|
| `docs/DESIGN.md` | Why it's built this way; rollout plan; open questions |
| `routines/tier1-triage.md` | 3×/day snippet-level label/gate/archive/queue pass |
| `routines/tier2-actioning.md` | Daily full-read pass: reply drafts + enrichment proposals |
| `routines/tier3-newsletter-intel.md` | Weekly newsletter signal + workstream status digest |
| `routines/backlog-burndown.md` | Nightly backlog cleanup — temporary, self-terminating |
| `rules/labels.yaml` | Canonical Gmail label IDs (the state machine) |
| `rules/senders.yaml` | Deterministic sender rules — grown by the routines over time |

## How scheduling works

Each routine is enabled as a separate scheduled task in Claude Code (web), attached to an
environment with this repo plus the Gmail and Notion connectors. The stored prompt is one
line, e.g.:

> Read `routines/tier1-triage.md` from the repo and execute it.

Suggested cadence (America/New_York): Tier 1 at 7:15 / 12:15 / 17:15 · Tier 2 at 7:45 ·
Tier 3 Sunday 18:00 · Burndown nightly 23:30 until it reports clean.

Runbooks are the source of truth; editing a runbook changes the next run with no other
setup. Runs notify only when something needs Robert.

## Safety posture

- The Gmail connector cannot send email; replies are always drafts for review.
- Nothing is ever marked spam or trashed automatically.
- Notion People/Organizations/status writes are proposed, never committed without
  confirmation (exception: Touchpoints on exact People matches, as before).
- Archiving is label + remove-from-inbox only — always reversible, always searchable.
