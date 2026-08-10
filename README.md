# inbox-routines

Cloud-native migration of the Notion/Cowork email triage system. Three scheduled
Claude Code routines run against Gmail (rjmckayiv@gmail.com, which also receives
robert@springbranch.partners via ForwardEmail), with Notion as the priority
source and CRM.

## Why this architecture

The Cowork version failed two ways: scheduled runs skipped when the laptop was
off (backlog piled up), and catch-up runs then jammed the context window. This
design fixes both **by construction**:

1. **Cloud scheduled tasks** run regardless of laptop state.
2. **Every run is a fresh session** — no context carries over between runs.
3. **Gmail labels are the only state.** No `last_run_date`, no `run_status`,
   no state files. Each tier queries for "work not yet marked done" and
   processes a hard-capped batch. A missed run never jams anything; the next
   run just drains more of the queue. Re-processing is idempotent.
4. **A token-discipline ladder** pushes work to the cheapest layer that can
   handle it (see below).

## The three routines

| Routine | Cadence | Query (state) | Cap | Reads bodies? |
|---|---|---|---|---|
| **Tier 1 — Triage** (`prompts/tier1-triage.md`) | ~every 3h daytime | `in:inbox -label:Triaged` | 40 threads | Never |
| **Tier 2 — Deep** (`prompts/tier2-deep.md`) | daily, morning | `label:"Tier 2 Queue"` | 6 threads | Yes (queue only) |
| **Tier 3 — Intel** (`prompts/tier3-newsletter-intel.md`) | weekly, Sunday | `label:Newsletters -label:"Tier 3 Done" newer_than:8d` + workstream searches | 15 newsletters | Yes (gate-passed only) |

Handoffs are durable labels, not chat messages: Tier 1 marks `Triaged` on
everything it touches and adds `Tier 2 Queue` to gate-passed actionable
threads; Tier 2 swaps `Tier 2 Queue` → `Tier 2 Done`; Tier 3 marks
`Tier 3 Done`.

## Token-discipline ladder

| Layer | Cost | What it handles |
|---|---|---|
| 0. Gmail native filters (`filters/gmail-filters.xml`) | zero tokens | Known bulk senders: labeled + archived at delivery, never seen by any routine |
| 1. Sender rules (`rules/senders.tsv`) | ~zero | Deterministic sender→label mapping, no reasoning |
| 2. Metadata classification (Tier 1) | cheap | subject + sender + snippet only |
| 3. Full-body work (Tier 2/3) | expensive | Only threads that earned it via the Life Goals gate |

Tier 1 also proposes *new* filter/rule candidates in its run reports, so the
system keeps pushing work down the ladder over time.

## Repo layout

```
prompts/shared-context.md        loaded first by every routine (identity, labels, gate, API hygiene)
prompts/tier1-triage.md          fast label-and-archive pass
prompts/tier2-deep.md            drafts + CRM enrichment
prompts/tier3-newsletter-intel.md  newsletter signal + workstream (agents/ATS) digest
rules/senders.tsv                deterministic sender→label rules
filters/gmail-filters.xml        importable Gmail filter pack (layer 0)
docs/DESIGN.md                   migration rationale, decisions, open questions
SETUP.md                         exact schedules + stored prompts to create the routines
```

## Source instruction pages (Notion)

- [Original Custom Agent (legacy)](https://app.notion.com/p/35c0171297938004ad67c129628f267e)
- [Email Triage — Tier 1](https://app.notion.com/p/3720171297938135957fd32d7576805d)
- [Email Triage — Tier 2](https://app.notion.com/p/37201712979381089eabd33dd7ba2dce)
- [Email Newsletters — Signal & Workstream Intelligence](https://app.notion.com/p/37201712979381dea2f5eb76e30238e1)
- [Life Goals Context Loader](https://app.notion.com/p/3720171297938149ad89d702c34e3f58)

This repo is now the canonical home of the executable prompts; the Notion pages
remain the reference for intent and history.
