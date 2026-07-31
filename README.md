# email-routine

Scheduled email triage for rjmckayiv@gmail.com (which also receives
robert@springbranch.partners via ForwardEmail), migrated from Notion/Cowork custom
agents to Claude Code cloud routines. This repo is the **source of truth** for all
instructions; the old Notion pages are legacy.

## Architecture

```
                    ┌─ every new thread ─┐
Gmail filters ──────►  Springbranch label (zero-token, native)
                    │
Tier 1 (3×/day) ────►  headers only → category labels → archive bulk
  rules/senders.yaml     │                    │
  + model judgment       ├─► Reply/Action ──► "Tier 2 Queue" label
  + Life Goals gate      └─► gate-passed newsletters ──► "Signal" label
                                 │                            │
Tier 2 (daily) ─────►  full read via subagents → unsent drafts,
                       Touchpoints (exact matches), CRM proposals
                                                              │
Tier 3 (weekly) ────►  workstream status tracking (deterministic)
                       + newsletter signal mining → digest notification
```

State lives entirely in Gmail labels (`Triaged`, `Tier 2 Queue`, `Signal`, `Tier 2/3
Done`) — no timestamps, no config to maintain, idempotent by construction, immune to
missed runs. See `DESIGN.md` for rationale.

## Files

| File | Purpose |
|---|---|
| `shared/context.md` | Accounts, label IDs, priority gate, drafting voice — loaded by every tier |
| `rules/senders.yaml` | Deterministic sender rules, checked before model judgment |
| `routines/tier1-triage.md` | Label & archive pass (headers only) |
| `routines/tier2-action.md` | Drafts + contact enrichment |
| `routines/tier3-intel.md` | Workstream tracking + newsletter signal |
| `DESIGN.md` | Decision record for the migration |

## Setup — create these three scheduled routines on claude.ai

Point each at this repo/environment (same as the migration session). Stored prompts:

**Tier 1 — Triage** · ~3×/day, e.g. 7:20am / 12:40pm / 5:50pm

> Read `routines/tier1-triage.md` in this repo and execute it exactly. Load
> `shared/context.md` and `rules/senders.yaml` first; abort and notify if any of the
> three cannot be loaded.

**Tier 2 — Action** · daily, e.g. 6:40am

> Read `routines/tier2-action.md` in this repo and execute it exactly. Load
> `shared/context.md` first; abort and notify if either cannot be loaded.

**Tier 3 — Intel** · weekly, e.g. Sunday 7:10pm

> Read `routines/tier3-intel.md` in this repo and execute it exactly. Load
> `shared/context.md` first; abort and notify if either cannot be loaded.

Then **retire the Cowork schedules and the one-off migration task** so nothing runs
twice.

Recommended one-time Gmail setting: *Settings → Accounts → "Reply from the same address
the message was sent to"* — makes Springbranch drafts go out from the right address with
zero routine logic.

## Changing behavior

Edit the markdown/yaml and push — every routine run clones fresh. Tier 1 also appends
confirmed bulk senders to `rules/senders.yaml` itself (its "learning loop"); review
those commits occasionally. For a one-time backlog drain of the old inbox, start an
interactive session and ask for Tier 1 rules applied to `before:` windows in 50-thread
chunks (see DESIGN.md → Open items).
