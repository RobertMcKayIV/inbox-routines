# inbox-routines

Scheduled email triage for rjmckayiv@gmail.com (+ forwarded
robert@springbranch.partners), migrated from the Notion/Cowork workflow.
Design rationale: [docs/DESIGN.md](docs/DESIGN.md).

## Layout

| Path | Purpose |
|---|---|
| `routines/tier1-triage.md` | Label-and-archive pass, headers only. Multiple runs/day. |
| `routines/tier2-deep-process.md` | Full reads, reply drafts, light CRM. Daily. |
| `routines/tier3-newsletter-intel.md` | Newsletter signal + workstream status digest. Weekly. |
| `rules/labels.yml` | Gmail label name → ID map (tools take IDs). |
| `rules/senders.yml` | Deterministic sender rules — the token-reduction layer. |

State lives entirely in Gmail labels (`Triaged`, `Tier 2 Queue`, `Tier 2
Done`, `Signal`, `Tier 3 Done`) — there is no checkpoint file, and every
routine is safe to re-run at any time.

## Setting up the Routines (one-time, claude.ai)

Create three scheduled tasks, each attached to this repo with the **Gmail,
Notion, and Google Calendar** connectors enabled:

| Routine | Suggested schedule | Stored prompt |
|---|---|---|
| Tier 1 | 3×/day, e.g. 7:10, 12:40, 17:50 ET | `Read routines/tier1-triage.md in this repo and execute it exactly. It is this run's complete instruction set.` |
| Tier 2 | daily, e.g. 8:20 ET | `Read routines/tier2-deep-process.md in this repo and execute it exactly. It is this run's complete instruction set.` |
| Tier 3 | weekly, Mon e.g. 6:40 ET | `Read routines/tier3-newsletter-intel.md in this repo and execute it exactly. It is this run's complete instruction set.` |

To pause a tier, pause its schedule; to change behavior, edit the repo file —
the stored prompts never need to change.

## Maintenance

- **Promote recurring senders** into `rules/senders.yml` when Tier 1 suggests
  them; promote the heaviest into real Gmail filters (zero tokens).
- **Life Goals drive the gate live** — edit goals in Notion, never here.
- If label operations fail, refresh `rules/labels.yml` from `list_labels`.
