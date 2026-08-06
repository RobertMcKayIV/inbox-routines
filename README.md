# email-routine

Robert's email triage stack, migrated from Notion/Cowork custom agents to Claude Code
scheduled routines. One Gmail account (`rjmckayiv@gmail.com`, with
`robert@springbranch.partners` forwarded in via ForwardEmail under the `Springbranch`
label).

**Start here:** [`docs/DESIGN.md`](docs/DESIGN.md) — the migration reasoning, options
considered, and open questions.

## Layout

| Path | What |
|---|---|
| `docs/DESIGN.md` | Architecture, what broke in Cowork and why this fixes it |
| `routines/00-shared.md` | Label-ID map, priority-context loader, safety rails, notification policy |
| `routines/01-triage.md` | Tier 1: header-only label/archive/queue — 3x daily |
| `routines/02-deep-pass.md` | Tier 2: full reads, reply drafts, enrichment — daily |
| `routines/03-intel.md` | Tier 3: newsletter signal + workstream tracking — weekly |
| `rules/senders.yaml` | Deterministic sender rules the model never has to judge |

## How state works (the short version)

No state files. Gmail labels are the state: `Triaged` is the idempotency anchor,
`Tier 2 Queue` is the durable handoff between routines, `Tier 2/3 Done` mark completion.
Interrupted runs resume safely; missed runs just mean the next run finds more untriaged
mail (bounded by per-run caps). Priorities are queried live from the Notion Life Goals
DB at the start of every run.

## Setting up the schedules

Create three scheduled tasks in Claude Code (cloud), each with a thin pointer prompt so
the real instructions stay version-controlled here:

1. **Triage** — 8am / 1pm / 6pm ET:
   `Read routines/00-shared.md and routines/01-triage.md in this repo and execute the triage routine.`
2. **Deep pass** — daily 7am ET:
   `Read routines/00-shared.md and routines/02-deep-pass.md in this repo and execute the deep pass routine.`
3. **Intel** — Sunday 7pm ET:
   `Read routines/00-shared.md and routines/03-intel.md in this repo and execute the intel routine.`

Each schedule needs the Gmail and Notion connectors enabled.

## Operating it

- **Queue something manually:** apply the `Tier 2 Queue` label from any mail client;
  tomorrow's deep pass picks it up.
- **Teach it a sender:** paste the YAML line proposed in a triage notification into
  `rules/senders.yaml` (or just ask a session to).
- **Kill the noise for free:** create the native Gmail filters proposed in the weekly
  intel digest.
- **Change priorities:** edit the Life Goals DB in Notion — routines re-query it every
  run; nothing here needs updating.
