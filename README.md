# inbox-routines

Cloud-scheduled email triage for Robert McKay's Gmail (`rjmckayiv@gmail.com`, which also
receives `robert@springbranch.partners` via ForwardEmail). This repo replaces the earlier
Notion Custom Agent and Claude Cowork skill stack — see [docs/DESIGN.md](docs/DESIGN.md)
for the full migration rationale.

## How it works, in one paragraph

Three small scheduled Claude Code sessions ("routines") run against this repo. Each one
loads a runbook from `routines/`, does a bounded amount of work against Gmail/Notion via
MCP connectors, and exits. **All queue state lives in Gmail labels** (`Triaged`,
`Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`) so runs are idempotent, crash-safe, and
need no timestamp bookkeeping — a missed run simply means the next run finds more
unprocessed threads, and per-run caps stop any backlog from blowing up a context window.
Human-in-the-loop actions flow through Gmail drafts (never auto-sent) and a Notion
[Pending Approvals page](https://app.notion.com/p/39e01712979381bcaa58de39782b74d0)
(database writes staged, executed only after Robert checks the box).

## The routines

| Routine | Runbook | Cadence | What it does |
|---|---|---|---|
| Tier 1 — Triage | `routines/tier1-triage.md` | 3–4×/day | Label + archive from headers only (sender/subject/snippet). Queues high-signal threads for Tier 2. Cheapest pass; never reads bodies. |
| Tier 2 — Action | `routines/tier2-action.md` | 1×/day | Reads queued threads in full, drafts replies, enriches contacts, logs Touchpoints, stages DB writes for approval. |
| Tier 3 — Intel | `routines/tier3-intel.md` | 1×/week | Mines archived newsletters against Life Goals; tracks literary-agent + job-application workstreams; posts a digest to Notion; proposes Gmail filters. |
| Backlog burndown | `routines/backlog-burndown.md` | manual, once | Chunked catch-up over the current ~200-thread backlog. Run it once to reach steady state. |

## Setup (one-time)

1. **Create the scheduled sessions** at [claude.ai/code](https://claude.ai/code) against this
   repo's environment (Gmail + Notion connectors must be enabled). Suggested schedules
   (America/New_York, off-minute to be polite to the API):

   | Session | Schedule | Prompt |
   |---|---|---|
   | Email Tier 1 | 07:43, 12:19, 16:53, 20:37 daily | `Read routines/tier1-triage.md and execute it exactly.` |
   | Email Tier 2 | 17:23 daily | `Read routines/tier2-action.md and execute it exactly.` |
   | Email Tier 3 | Sun 18:47 | `Read routines/tier3-intel.md and execute it exactly.` |

   Stagger matters: Tier 2 at 17:23 lands between Tier 1 runs so they never race on labels.
2. **Gmail setting check**: Settings → Accounts → *"When replying to a message: Reply from the
   same address the message was sent to"*. The draft tool has no `from` parameter, so this
   setting is what makes Springbranch replies go out as `robert@springbranch.partners`.
3. **Run the backlog burndown once** (manual session: `Read routines/backlog-burndown.md and
   execute it.`) to clear the current pile before the schedule takes over.

## Changing behavior

Runbooks are the source of truth — the old Notion instruction pages are superseded.
To tune tone, routing rules, caps, or the auto-archive sender list, edit the files here
(ideally via PR so there's a review trail). The routines treat the repo as **read-only**
at runtime; they never commit.

```
routines/    runbooks executed by scheduled sessions
context/     shared reference: voice rules, Notion IDs, sender lists
docs/        design + migration notes
```
