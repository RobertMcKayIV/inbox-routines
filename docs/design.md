# Design Notes — Migrating Email Triage from Cowork to Claude Code Routines

Date: 2026-07-24. Source material: the four Notion instruction pages (legacy
Custom Agent, Tier 1, Tier 2, Newsletters/Workstream) plus the Life Goals
Context Loader.

## Why the Cowork version kept failing

1. **Time-window state.** Tier 1 keyed off `last_run_date`. Any missed run
   (laptop closed) widened the window; the next run tried to swallow the whole
   gap in one context and jammed. State that grows with downtime is the bug.
2. **Ephemeral handoffs.** The `gate_passed` list lived in a chat message, so
   Tier 2 only worked in the same session. Tier 3 never ran at all.
3. **Laptop-bound scheduling.** Solved for free by cloud routines.
4. **Dual-account complexity.** Also solved: Springbranch mail now forwards
   into the one Gmail account via ForwardEmail, pre-labeled by a Gmail filter.

## Decisions

### One routine or several? → Several (3 scheduled + 1 on-demand)

A single mega-routine spawning subagents was considered and rejected: the three
tiers have different cadences, costs, and failure modes, and coupling them
means a Tier 3 failure can take down cheap Tier 1 hygiene. Separate schedules
are independently cheap, independently retryable, and each stays far from
context limits by design.

- **Tier 1** (2–3×/day): header-only triage, cap 50 threads.
- **Tier 2** (daily): full reads, drafts, CRM staging, cap 8 threads.
- **Tier 3** (weekly): newsletter mining + workstream status, caps 10+15.
- **Backlog blitz** (on demand): oldest-first burn-down, cap 100/run.

### State in Gmail labels, not timestamps or files

The Cowork iteration already created the right labels (`Triaged`,
`Tier 2 Queue`, `Tier 2 Done`, `Signal`, `Tier 3 Done`); this design adopts
them as the entire state machine:

- Tier 1 queue: `in:inbox -label:Triaged`
- Tier 2 queue: `label:"Tier 2 Queue" -label:"Tier 2 Done"`
- Tier 3 queue: `label:Signal -label:"Tier 3 Done"`

Properties: idempotent (re-labeling is harmless), backlog-proof (a missed run
just leaves a longer queue; caps drain it steadily), and stateless sessions
need no committed state file to know where they left off. The repo carries only
slow-moving config (rules, cached priority context) and run logs.

### Fixed per-run caps are the context-window defense

Every failure mode in the old system traces to unbounded input. Caps convert
"backlog" from a crash risk into extra runs. 50 header-only threads ≈ a few
thousand tokens of tool results; 8 full threads is the expensive ceiling for
Tier 2. If caps prove loose or tight, tune the numbers in the routine files.

### Determinism: what actually saves tokens, and what doesn't

Considered piping thread metadata through a local classifier script. Rejected:
Gmail is reached via MCP tools, so results transit the context window
regardless — a script can't intercept them. The real deterministic wins, in
order of leverage:

1. **Native Gmail filters** (zero tokens, run 24/7): the routines maintain a
   list of repeat bulk senders as filter candidates; Robert creates filters in
   the Gmail UI (the MCP has no filter API). Every filter permanently removes a
   sender class from all future runs.
2. **`rules/senders.yaml`**: exact sender/domain → disposition, applied without
   reasoning. Appended automatically as senders repeat (learning loop that
   compounds), and doubles as the filter-candidate list.
3. **Header-only until a thread earns a full read** (kept from Tier 1 design).
4. **Cached priority context**: the Life Goals gate block is committed to the
   repo and refreshed at most weekly via one SQL query. The old "never cache"
   rule traded tokens for freshness it didn't need — goals drift on the scale
   of weeks (observed: June's snapshot vs. today differ by 3 goals), and the
   dated snapshot makes staleness visible.

### Gmail rate limits

Largely dissolved by the new shape: one account, sequential mutations, and
caps that bound a run to well under 200 API calls. The old 429-recovery
playbook (cross-account interleaving) is obsolete; what remains is "sequential
always, pause-and-resume on 429".

### Unattended-run adaptations of the old instructions

The Cowork skills assumed a human in the chat (mid-run polls, reply-all
questions, confirmation dialogs). Scheduled runs can't ask, so every ask
becomes a **stage-and-report**: drafts flag "reply-all?" in the report instead
of pausing; stale Reply threads are listed, never polled; CRM creates and
workstream status changes are staged in the run report/notification and wait
for Robert's word. The only autonomous CRM write kept is Touchpoint logging on
exact-match People (already sanctioned in the Tier 2 spec).

## Known limitations / open questions

- **From-alias on drafts.** `create_draft` can't set the From address, so
  Springbranch replies may be drafted from the Gmail default. Tier 2 flags
  affected drafts; verify Gmail's alias behavior on the first real run.
- **No Gmail filter API in the MCP** — filter creation stays manual by design.
- **Spam handling** uses the sensitive-label tool and is deliberately rare.
- **Contact enrichment scope.** Per-sender SQL lookups replace the old
  build-the-whole-People-map pattern (correct at cap=8; revisit if the cap grows).
- **Schedules not yet created.** Awaiting Robert's go on cadence (proposed:
  Tier 1 at 8:00/13:00/18:00 ET, Tier 2 at 7:30 ET, Tier 3 Sunday 18:00 ET,
  blitz hourly until drained then deleted).
