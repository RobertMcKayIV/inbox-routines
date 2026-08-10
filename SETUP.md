# SETUP — turning this repo into live routines

Scheduled sessions can't create *durable* schedules themselves (in-session
cron dies with the session), so the three routines below need to be created
once in the Claude Code scheduled-tasks UI, pointed at this repo. Merge this
branch to `main` first — scheduled sessions clone `main`.

## 0. One-time prerequisites

1. **Merge** `claude/optimistic-carson-6qsu7h` → `main`.
2. **Import the filter pack** (biggest token saver, zero ongoing cost):
   Gmail → Settings → Filters and Blocked Addresses → Import filters →
   upload `filters/gmail-filters.xml` → select all → Create filters.
   (Optionally check "apply to matching conversations" to sweep history.)
3. **Retire the old schedule**: disable/replace the scheduled task whose
   stored prompt is the migration-design request (the one that produced this
   repo), and the legacy Cowork schedules. Otherwise the design task will
   keep re-running.
4. Connectors: each scheduled task's session needs the **Gmail** and
   **Notion** connectors authorized (Tier 3 also uses Notion page creation).

## 1. The three scheduled tasks

Stored prompts are one-liners; all real instructions live in this repo so
they're versioned and editable without touching the schedules.

| Task | Schedule (suggested) | Stored prompt |
|---|---|---|
| Email Tier 1 — Triage | every 3h, 07:11–21:11 (5×/day) | `Run the Tier 1 email triage routine: read prompts/tier1-triage.md in this repo and execute it exactly as written.` |
| Email Tier 2 — Deep | daily 07:23 | `Run the Tier 2 email deep-processing routine: read prompts/tier2-deep.md in this repo and execute it exactly as written.` |
| Email Tier 3 — Intel | Sundays 17:37 | `Run the Tier 3 newsletter & workstream intelligence routine: read prompts/tier3-newsletter-intel.md in this repo and execute it exactly as written.` |

Off-hour minutes are deliberate (avoids the :00 thundering herd). Cadence is
tunable: Tier 1 at 5×/day × 40-thread cap = 200 threads/day of headroom,
several times current volume once filters absorb the bulk senders.

## 2. Draining the current backlog (~1,000 unread)

Nothing special is required — Tier 1 drains ~200/day automatically and never
jams (fresh session per run, hard caps, label-state). To finish faster, start
a one-off session with:

> Run the Tier 1 email triage routine in drain mode: read
> prompts/tier1-triage.md and execute it with the "Backlog drain mode"
> section active.

Each drain run clears up to ~320 threads via batch subagents.

## 3. Iterating

- Tier 1 run reports will propose new `rules/senders.tsv` entries and Gmail
  filter candidates — accept them by committing to this repo / importing
  filters. That's the flywheel that keeps token spend falling.
- Tone/classification feedback: edit the prompt files; next run picks it up.
- The Notion instruction pages stay as reference/history; this repo is now
  canonical for execution.
