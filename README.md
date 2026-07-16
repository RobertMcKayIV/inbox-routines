# email-routine

Robert's email triage system, migrated from Notion Custom Agent / Cowork skills
to Claude Code cloud routines. Three scheduled passes over one Gmail inbox
(rjmckayiv@gmail.com, which also receives robert@springbranch.partners via
ForwardEmail), coordinated entirely through Gmail labels — no state files, no
cursors, nothing that breaks when a run is missed.

| Pass | Prompt | Cadence | Cost profile |
|---|---|---|---|
| **Tier 1 — Fast Triage** | `prompts/tier1-triage.md` | ~3×/day | Headers/snippets only, ≤50 threads/run |
| **Tier 2 — Deep Actioning** | `prompts/tier2-action.md` | daily | Full reads + drafts, ≤15 threads/run |
| **Tier 3 — Signal & Workstream Intel** | `prompts/tier3-intel.md` | weekly | Newsletter mining + submission tracking |

Shared invariants (labels, priority-context loader, rate discipline, notification
protocol) live in `prompts/shared/context.md`. Deterministic sender dispositions
live in `rules/sender_rules.json`. Rationale and alternatives: `docs/DESIGN.md`.

## How it fits together

```
                       in:inbox -label:Triaged
                                │
                    ┌───── TIER 1 (3×/day) ─────┐
                    │  label + archive + gate    │
                    └──┬──────────────┬──────────┘
        label: Tier 2 Queue      label: Signal
                    │                  │
             TIER 2 (daily)      TIER 3 (weekly)
             drafts, contacts,   newsletter signal,
             reply hygiene       agent/ATS status
                    │                  │
                    └───► Notion "Email Agent — Run Reports
                          & Approvals" + push notifications
```

Every mutation that matters is staged, not executed: reply drafts sit unsent in
Gmail; proposed CRM records and status updates sit on the Notion report page
until Robert approves them from an interactive session.

## Setting up the routines (one-time)

Create three scheduled Routines in claude.ai / Claude Code (each needs the
Gmail and Notion connectors plus this repo):

1. **Tier 1** — suggested ~7:40am, 12:40pm, 5:40pm —
   prompt: `Read prompts/tier1-triage.md in this repo and execute it exactly. If the file or a required connector is unavailable, notify and stop.`
2. **Tier 2** — suggested daily ~8:10am —
   prompt: `Read prompts/tier2-action.md in this repo and execute it exactly. If the file or a required connector is unavailable, notify and stop.`
3. **Tier 3** — suggested Sunday ~6:20pm —
   prompt: `Read prompts/tier3-intel.md in this repo and execute it exactly. If the file or a required connector is unavailable, notify and stop.`

(Off-hour minutes are deliberate; don't round to :00/:30.)

## Backlog note

As of 2026-07-16 there are ~200 untriaged inbox threads. No special handling
needed: at 50/run, Tier 1 drains it in ~4 runs (~1.5 days at normal cadence), or
run the Tier 1 prompt manually a few times to burn it down immediately.

## Maintenance

- **Sender rules**: run reports suggest additions; commit them here (or better,
  create the suggested Gmail-native filter — zero tokens forever).
- **Labels**: registry with stable IDs is in `prompts/shared/context.md`. Don't
  rename labels in Gmail without updating it.
- **Priorities**: triage judgment follows the Life Goals DB (Active/Maintenance
  rows) live at each run — keep it current and the gate stays correct.
