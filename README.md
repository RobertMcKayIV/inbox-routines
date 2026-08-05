# inbox-routines

Robert's email triage system, migrated from Notion Cowork scheduled runs to Claude Code
cloud routines. This repo is the single source of truth: every scheduled session clones it
fresh and executes a runbook from `routines/`.

## Why this architecture

The Cowork version failed for two structural reasons:

1. **Runs depended on the laptop being on.** Missed runs piled up, and because the old
   design tracked a `last_run_date` timestamp, a late run had to swallow the whole gap in
   one context window — which blew it up.
2. **Everything ran in one giant instruction set**, so cheap header-triage and expensive
   full-thread work shared one budget.

The migration fixes both:

- **Cloud routines** run regardless of any device being on.
- **Gmail labels are the entire state machine.** There is no `last_run_date`, no
  `run_status`, no state file. The work queue for Tier 1 is literally
  `in:inbox -label:Triaged`. A missed run means nothing breaks — the queue is just longer,
  and every run drains at most a fixed cap. Backlogs self-heal at ~cap × runs/day.
- **Three separate routines** with different cadences and budgets, instead of one
  mega-prompt (see below).
- **A deterministic rules layer** (`rules/sender_rules.json`): known bulk senders are
  classified by lookup, not by model judgment. The rules file grows over time, so token
  cost per run *decreases* as the system learns. Repeat offenders graduate further into
  native Gmail filters (zero tokens forever).

## The three routines

| Routine | File | Cadence | Budget/run | Job |
|---|---|---|---|---|
| Tier 1 — Triage | `routines/tier1-triage.md` | 3–4×/day | ≤40 threads, headers only | Label, archive, queue |
| Tier 2 — Action | `routines/tier2-actioning.md` | 1×/day (mornings) | ≤8 threads, full reads | Draft replies, enrich contacts |
| Tier 3 — Intel | `routines/tier3-intel.md` | 1×/week (Sun evening) | ≤15 newsletters + workstream sweep | Signal digest, status updates |

State handoff between tiers is done entirely with Gmail labels:

```
in:inbox ──Tier 1──► Triaged (+ category label)
                       ├─► archived (Marketing / Newsletters / solo FYI)
                       ├─► Tier 2 Queue (needs draft/enrichment)  ──Tier 2──► Tier 2 Done
                       └─► Signal (gate-passed newsletter)        ──Tier 3──► Tier 3 Done
```

Label names ↔ IDs and Gmail API practices: `shared/labels.md`.
Life Goals loading + the hard gate: `shared/priority-context.md`.

## Accounts

One Gmail account now: **rjmckayiv@gmail.com**. Mail to robert@springbranch.partners
arrives via ForwardEmail (Google Workspace sunset). The `Springbranch` label marks that
mail; a native Gmail filter (`to:robert@springbranch.partners` → apply Springbranch)
should do this at zero cost — verify it exists in Gmail settings. Replies to Springbranch
threads send from the robert@springbranch.partners alias.

## Scheduling (to enable)

Create three scheduled tasks (routines) on the account, each with a one-line stored
prompt, e.g.:

> Clone/open the email-routine repo, read `routines/tier1-triage.md`, and execute it
> exactly. It is self-contained.

Suggested times (Pacific): Tier 1 at 7:00 / 11:00 / 15:00 / 19:00 · Tier 2 at 6:30 ·
Tier 3 Sunday 17:00. Stagger so runs never overlap.

## Learning loop

Runs may append entries to the `proposed` section of `rules/sender_rules.json` and push
the commit. Robert (or a session he's driving) reviews proposals and moves them to
`confirmed`. Senders hit 3+ times become Gmail-filter suggestions in the run notification.

## Validation

2026-08-05: 12-thread live pilot of Tier 1 ran clean from this environment — labels by ID,
negative-label queries, archive via `unlabel INBOX`, 4-concurrent batching, Life Goals SQL
query, gate check. See git history for the runbooks as validated.
