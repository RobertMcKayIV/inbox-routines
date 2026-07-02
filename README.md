# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (+ forwarded
robert@springbranch.partners mail), migrated from the Cowork/Notion Custom Agent
setup. Three staged routines share one principle: **Gmail labels are the state** —
no timestamps, no run-status flags, every run idempotent and hard-capped. Rationale
and trade-offs live in [DESIGN.md](DESIGN.md).

## Layout

```
prompts/shared-context.md   Taxonomy, Life Goals gate, etiquette, safety rails (read by every tier)
prompts/tier1-triage.md     Label & archive from headers/snippets — 3×/day, cap 50
prompts/tier2-enrich.md     Full reads, reply drafts, contact enrichment — daily, cap 8
prompts/tier3-signal.md     Newsletter mining + workstream status digest — weekly
config/labels.json          Label→ID map, canned queries, Notion data source IDs
config/sender-rules.yaml    Deterministic sender→disposition table (grows via learning loop)
```

## Setup

**Already done** (2026-07-02): all category labels existed from the Cowork era;
marker labels `Signal` (Label_120), `Tier 2 Done` (Label_121), `Tier 3 Done`
(Label_122) created; IDs baked into `config/labels.json`.

**1. Create three scheduled routines** (each in an environment with the Gmail and
Notion connectors enabled). Prompt for each is one line:

| Routine | Prompt | Suggested schedule |
|---|---|---|
| Email Tier 1 | `In the inbox-routines repo, read prompts/tier1-triage.md and execute it exactly.` | 8:00 / 13:00 / 18:00 daily |
| Email Tier 2 | `In the inbox-routines repo, read prompts/tier2-enrich.md and execute it exactly.` | 7:00 daily |
| Email Tier 3 | `In the inbox-routines repo, read prompts/tier3-signal.md and execute it exactly.` | Sunday 18:00 |

Stagger Tier 2 before the day's first Tier 1 so it drains yesterday's queue.

**2. One-time native Gmail filters** (zero-token wins, set in Gmail settings):

- `to:(robert@springbranch.partners)` → apply label **Springbranch**, never send to
  spam. (Replaces agent-side detection of ForwardEmail-forwarded mail.)
- `from:(noreply@e.headway.co)` → apply **FYI**, skip inbox. (4 in the last day;
  Tier 1 will keep proposing more candidates like this in its summaries.)

**3. Backlog:** ~200 untriaged threads as of setup. No action needed — Tier 1
drains 50/run oldest-first; expect a clean inbox within ~2 days of scheduling.

## Maintenance loop

- Tier 1 summaries propose new `sender-rules.yaml` entries and Gmail filter
  candidates → review and commit from an interactive session.
- Tier 2/3 summaries stage People/Organization creates and workstream status
  updates → confirm in an interactive session, which performs the Notion writes.
- Life Goals changes need no action here; every run re-queries the live DB.
