# Design notes — Cowork → Claude Code migration

## What broke before, and the structural fixes

| Failure | Cause | Fix here |
|---|---|---|
| Runs silently skipped | Cowork schedule required the laptop | Cloud scheduled tasks |
| Catch-up runs jammed context | timestamp state (`last_run_date`) forced each run to swallow the whole gap | **Label-state + hard caps**: each run takes ≤N threads from `in:inbox -label:Triaged`; the gap drains across runs instead of exploding one run |
| Tier 3 never ran | manual, and Tier 1's `gate_passed` handoff was ephemeral chat output | Durable label handoffs (`Tier 2 Queue`, `Tier 3 Done`) — any run can pick up where any other left off |
| Token burn | LLM read everything | Token ladder: Gmail filters → sender rules → metadata-only → full reads only for queue survivors |

## Key decisions

1. **Gmail labels are the entire state machine.** No repo state files, no
   timestamps. Reasons: idempotent (re-labeling is a no-op), survives crashed
   runs mid-batch, inspectable/repairable by hand in Gmail, and works no
   matter how many runs were missed. The label set (incl. `Triaged`,
   `Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`) already existed from the
   Cowork iteration and is reused as-is, including the historical
   "Archived by Notion Agent" audit label.
2. **Fresh session per run = context management by construction.** We don't
   manage a long-lived context; we cap the work so each run fits comfortably.
   Subagents are used only in explicit drain mode.
3. **Three routines, not one.** Different cadences, different cost profiles,
   and a failure in one never blocks the others. The Life Goals gate is the
   only shared dependency (one cheap Notion query per run).
4. **Single account.** Springbranch mail arrives via ForwardEmail with a
   filter-applied `Springbranch` label; the old two-account logic
   (cross-account 429 juggling) is deleted. The label drives reply-from
   alias selection in Tier 2.
5. **No mid-run questions.** Scheduled runs have no human. Every legacy
   "pause and ask" became "stage the conservative option + surface in the
   report": reply-all → draft to primary only + flag; stale Replies → listed,
   never auto-demoted/auto-drafted; new People/Orgs and workstream status
   changes → proposed in report/digest, never written.
6. **Notifications are the product.** Runs are silent unless actionable;
   reports lead with the most important item. Tier 3's digest is a Notion
   page (durable) with the notification carrying the headline flags.
7. **Rate limits:** ≤5 concurrent Gmail MCP calls, sequential batches, ~2–3
   calls per thread, caps bounding total calls per run (Tier 1 ≤ ~120).
   Well under Gmail's ~60-concurrent ceiling; 5×/day cadence is trivial for
   quota. 429 handling: wait and resume (labels make resume idempotent).

## Validated 2026-08-10 (this session)

A live 20-thread Tier 1 batch ran end-to-end: metadata-only classification
was sufficient for 20/20; label + archive mechanics worked; 18 bulk threads
archived, 1 family Reply + 1 Action queued to Tier 2. No 429s at 5
concurrent calls.

## Open questions / future work

- **Tier 1 without Notion?** The gate matters mainly for Tier 2/3. Tier 1
  could run Gmail-only (queueing all Reply/Action) and let Tier 2 gate — one
  fewer dependency at the highest-frequency tier. Current prompt already
  degrades this way when Notion fails.
- **Priority-context caching** (Tier 2 commits a dated snapshot to the repo;
  Tier 1 reads it) — worth it only if the Notion query proves slow/flaky.
- **Contact origination points** (Calendly confirmations → People records)
  from the legacy agent are folded into Tier 2's enrichment but not
  specially pattern-matched yet (the "text after the intake-question colon
  belongs to Robert" rule is preserved implicitly by staging proposals).
- **Auto-committing sender rules**: Tier 1 currently proposes senders.tsv
  additions; it could commit them to a branch for one-click merge.
- **ForwardEmail SPF/alias health check** could be a monthly micro-routine
  (send-as alias breakage is silent otherwise).
