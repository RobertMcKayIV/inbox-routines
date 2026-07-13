# Migration design — Cowork email triage → Claude Code routines

Written 2026-07-13, migrating four Notion instruction sets (legacy agent,
Tier 1, Tier 2, Newsletters/Workstream, plus the Life Goals Context Loader)
into this repo. This doc records what changed, why, what was considered and
rejected, and what's still open.

## What broke in Cowork, and what fixes it here

| Cowork failure | Cause | Fix here |
|---|---|---|
| Scheduled runs skipped (laptop off), backlog piled up | Local execution | Cloud routines run regardless |
| Backlog jammed the context window on the next run | `last_run_date` window grows with every missed run | Label-based queue + hard per-run cap: work per run is bounded no matter the backlog |
| `gate_passed` handoff lost between sessions | Ephemeral chat-summary queue | `Tier 2 Queue` / `Signal` labels — persistent, idempotent, visible in Gmail |
| Tier 3 never ran | Everything upstream of it was fragile | Independent weekly routine with its own queue |
| Aborted runs needed `run_status` bookkeeping | Timestamp state | None needed — re-running against `-label:Triaged` is naturally idempotent |

## Decisions

1. **Three routines, not one.** Different cadences, budgets, and risk profiles;
   independent failure domains; each gets a fresh container so a heavy deep pass
   can never starve triage. Rejected: one mega-routine with self-scheduling —
   recreates the single-context fragility we're escaping.
2. **Gmail labels as the state machine.** The account already had `Triaged`,
   `Tier 2 Queue`, `Tier 2 Done`, `Signal`, `Tier 3 Done` from the Cowork
   iteration — we adopt them verbatim (IDs in `config/labels.yaml`). Rejected:
   timestamps in-repo (drift, race with missed runs) and a Notion config table
   (extra round-trip, and Notion SQL timed out twice during this design session).
3. **Hard caps, drain across runs.** 150 header-only threads (~30k tokens of
   snippets) per triage; 10 full threads per deep pass via subagents; 15
   newsletters per digest. At 3 triage runs/day that's 450 threads/day of drain
   — a backlog clears in days while every individual run stays cheap.
4. **Deterministic-first, three tiers of cheapness:**
   native Gmail filters (zero tokens, manual create — MCP exposes no filter
   API) → `rules.yaml` mechanical matching (near-zero tokens) → model
   classification on headers only (cheap) → full reads only for the ≤10/day
   deep-pass queue (expensive, bounded). The learning loop moves senders
   leftward. Rejected: offloading deterministic labeling to Make.com — native
   filters already cover it for free, and it adds a second system to maintain.
5. **Subagents for context isolation** in deep pass and newsletter mining. The
   orchestrator only ever holds compact JSON returns, never bodies. This is the
   direct answer to "context sprawl": body-reading happens in disposable
   contexts. Fallback if subagent MCP access misbehaves: process inline and
   halve the cap.
6. **Autonomy adaptations** (Cowork versions paused to ask; routines can't):
   - Multi-participant reply-all question → draft to primary sender only, report
     participant count.
   - Stale-Reply multi-select poll → list stale threads in the notification.
   - Backlog-size confirmation gate → replaced by hard caps (the thing the gate
     protected against can no longer happen).
   - DB-write confirmations → staged proposals in the notification; only
     exact-email-match Touchpoints auto-write (same as Cowork behavior).
7. **Priorities cached in-repo, 7-day refresh.** The loader skill said "do not
   cache across sessions," but that guarded against unreliable Cowork sessions;
   a dated cache with auto-refresh and hard-stale abort gets the same safety at
   a fraction of the cost, and doubles as the fallback for Notion outages
   (observed during this session). Set `refresh_after_days: 0` to restore
   always-live behavior.
8. **Gmail rate limits.** The old 429 pain came from parallel label writes.
   Here: strictly sequential writes, ~150ms spacing, caps bounding total call
   volume (~300–400 calls per triage run worst case), and 3–5 sessions/day
   total. The old cross-account parallelism playbook is obsolete — single
   account now (Workspace sunset; ForwardEmail → Gmail).

## What was dropped or deferred

- **Contact origination / Calendly intake parsing** (legacy agent §Contact
  Enrichment): deferred. Core enrichment (match/Touchpoint/propose) is in the
  deep pass; the Calendly-intake-answer parsing rules can be ported into
  `deep-pass.md` once the basics prove out.
- **Roles/Relationships/Organizations triple-linking**: deferred with it —
  staged People+Org proposals cover the common case; the full relational build
  belongs in an interactive session where Robert confirms.
- **Auto-writing workstream statuses**: the mapping is rule-based and could be
  trusted eventually; kept propose-only for v1. Revisit after a few clean weekly
  digests.

## Open questions for Robert

1. **Schedule times** — proposal in `docs/setup.md` assumes America/Chicago.
2. **Gmail send-as**: confirm "Reply from the same address the message was sent
   to" is enabled, and that the `robert@springbranch.partners` send-as alias
   still exists post-Workspace-sunset (ForwardEmail SMTP or Gmail alias?).
   Draft From-addresses depend on it; the API can't set From.
3. **Springbranch filter**: create the native filter
   (`deliveredto:robert@springbranch.partners` → apply Springbranch) so labeling
   costs zero tokens. Details in setup doc.
4. **Backlog blitz**: let scheduled triage drain the current disaster at
   ~450/day, or run one interactive supervised session to clear it in an
   afternoon? Recommend the interactive blitz, then let routines maintain.
5. **Routine commits to main**: priorities refresh + append-only rule promotion
   are currently allowed. Comfortable, or prefer proposal-only via notification?
