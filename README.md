# inbox-routines

Staged Gmail triage for rjmckayiv@gmail.com (+ forwarded robert@springbranch.partners),
migrated from the Notion Custom Agent / Cowork skills into Claude Code cloud scheduled
tasks. Design rationale and failure-mode analysis: [docs/DESIGN.md](docs/DESIGN.md).

**Core idea:** all runtime state is Gmail labels (`Triaged`, `Tier 2 Queue`,
`Tier 2 Done`, `Tier 3 Done`). No checkpoints, no date anchors — a missed or killed run
just leaves a longer labeled queue, drained under per-run caps. Deterministic rules
(`rules/senders.yaml` via `scripts/rules_engine.py`) classify known senders before any
model judgment; native Gmail filters are the terminal, zero-token home for high-volume
senders.

## Layout

```
routines/tier1-triage.md   ~4x/day  headers-only label+archive, gate, queue handoff
routines/tier2-desk.md     daily    full reads, Gmail drafts, CRM match, digest
routines/tier3-intel.md    weekly   newsletter signal + workstream status proposals
routines/shared/priority-context.md   Life Goals loader + hard gate (all tiers)
config/labels.yaml         Gmail label name → ID map (IDs verified 2026-08-03)
config/settings.yaml       caps, cadences, queries, Notion data-source IDs
rules/senders.yaml         deterministic sender rules (grow this over time)
scripts/rules_engine.py    batch rule matcher (stdin JSON → verdicts)
```

## Setup (one-time)

1. **Create three scheduled tasks** on claude.ai, each in an environment with this
   repo plus the Gmail and Notion connectors. Stored prompts:
   - *Email Triage — Tier 1* (~7:10am, 11:10am, 3:10pm, 7:10pm):
     > In the email-routine repo, read routines/tier1-triage.md and follow it exactly.
     > It is canonical — do not improvise beyond it.
   - *Email Desk — Tier 2* (daily ~6:45am):
     > In the email-routine repo, read routines/tier2-desk.md and follow it exactly.
   - *Email Intel — Tier 3* (Sundays ~5:05pm):
     > In the email-routine repo, read routines/tier3-intel.md and follow it exactly.

   Retire the old Cowork schedules and the bootstrap task that generated this repo.

   *Fewer task slots?* Single-task variant: schedule only Tier 1 4x/day with a prompt
   that appends: "If this is the first run of the day, also run routines/tier2-desk.md
   afterward; if it is Sunday's last run, also run routines/tier3-intel.md." Costs
   longer sessions and shared failure blast radius — see DESIGN.md.

2. **Create native Gmail filters** (zero-token layer):
   - `to:(robert@springbranch.partners)` → apply label **Springbranch**, never spam.
   - Add more as Desk digests suggest them (that's the learning loop: 3+ hits →
     Gmail filter, or a `rules/senders.yaml` entry if it needs nuance).

3. **Backlog rescue before steady state** — the inbox holds ~23.5k threads. Bulk
   archive in the Gmail UI first (searches in DESIGN.md §Backlog rescue), then drain
   the recent residue with assisted Tier 1 runs. Keep `tier1.recency_guard` until done.

## Operating notes

- Tier 1 notifies only on family/recruiter/≥3-Reply items or failure; the daily Desk
  digest is the routine summary. Tier 3 digests also append to the "Email Intel
  Digests" Notion page.
- Nothing is ever sent, and no Notion CRM records are created, by a scheduled run —
  drafts and proposals wait for confirmation in a live session.
- Springbranch drafts: the draft tool can't set the From address — flip it manually
  before sending (flagged per-draft in the digest; see DESIGN.md alias caveat).
- Tune everything in `config/settings.yaml`; routines re-read it every run.
