# inbox-routines

Cloud-native migration of the staged email triage workflow (Notion Custom Agent →
Cowork → here). Three scheduled routines share a state machine made entirely of
Gmail labels — no state files, no timestamps, no context pile-up when runs are
missed.

| Routine | Cadence | Queue | Does |
|---|---|---|---|
| [Tier 1 — Triage](routines/tier1-triage.md) | 3×/day | `in:inbox -label:Triaged` | Metadata-only classify, label, archive bulk; enqueue for Tier 2/3. Cap 40/run |
| [Tier 2 — Action](routines/tier2-action.md) | daily | `label:"Tier 2 Queue"` | Full read via per-thread subagents, reply drafts, CRM touchpoints. Cap 10/run |
| [Tier 3 — Intel](routines/tier3-intel.md) | weekly | `label:Signal -label:"Tier 3 Done"` + workstream searches | Agent/ATS status mapping + newsletter signal → Notion digest. Cap 15/run |

Design rationale, options considered, cost model, and open questions:
[docs/DESIGN.md](docs/DESIGN.md).

## Status

**Designed, not yet scheduled.** No crons exist and no mailbox writes have been
made. To go live, tell a Claude session in this repo:

> Create the three crons per README — Tier 1 at 07:30/12:30/17:30 ET, Tier 2 at
> 18:00 ET, Tier 3 Sunday 18:00 ET. Each cron's prompt: "Read
> routines/<file>.md in the email-routine repo and execute it."

Keeping the prompt in the repo means editing a routine is just a commit — the cron
never changes.

## First-run checklist

1. Approve the starter Gmail filters in [docs/DESIGN.md §5](docs/DESIGN.md)
   (created manually in Gmail UI — biggest token saver available).
2. Let Tier 1 drain the ~200-thread backlog (~5 runs), or run it supervised once
   with the cap lifted.
3. On the first Tier 2 run, visually confirm a Springbranch-thread draft shows
   `robert@springbranch.partners` as From (see DESIGN.md §7.2).

## Safety envelope

Routines may: label/archive threads, create reply drafts, log Touchpoints for
exact contact matches, create digest pages, send push notifications. Routines may
not: send email, delete anything, mark spam autonomously, create People/Org
records, or change DB statuses — those are always proposed for review.
