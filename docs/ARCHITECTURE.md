# Architecture & Migration Notes

How the Cowork-era email triage system was redesigned for cloud Routines
(Claude Code on the web), and why. Written 2026-07-06.

## What broke before, and the fix

| Cowork failure mode | Root cause | Fix here |
|---|---|---|
| Scheduled runs silently skipped | Ran on the laptop; laptop off | Routines run in the cloud on schedule |
| Backlog jammed the context window on the next run | State was a timestamp (`last_run_date`) → missed runs meant giant windows, and the run tried to finish everything | State is **Gmail labels** + a **hard per-run cap**; backlog drains across runs automatically |
| Tier handoff was ephemeral (`gate_passed` list in chat) | Tiers shared one session | Handoff is the **Tier 2 Queue / Signal labels** — durable, survives any gap between runs |
| Tier 3 never ran | Everything competed for one context | Separate weekly routine with its own queue label |
| Two-account juggling logic | Workspace account existed | Workspace sunset; ForwardEmail → single Gmail account |

## Core design decisions

1. **Gmail labels are the entire state machine.** `Triaged` = Tier 1
   idempotency anchor (queue = `in:inbox -label:Triaged`); `Tier 2 Queue` /
   `Tier 2 Done` and `Signal` / `Tier 3 Done` are the inter-tier handoffs.
   No timestamps, no config page, no repo state files. Every run is
   stateless, idempotent, and self-healing: a missed run just leaves a bigger
   labeled queue.

2. **Hard caps, not completeness.** Tier 1 ≤50 threads/run, Tier 2 ≤10,
   Tier 3 ≤15 newsletters. Caps bound tokens, context, and Gmail API pressure
   per run; cadence (not run size) is the throughput knob. A 200-thread
   backlog drains in ~4 Tier 1 runs with zero risk of a blown run.

3. **Header-only until a thread earns a full read.** Tier 1 classifies on
   subject+sender+snippet (`THREAD_VIEW_MINIMAL`); sweeps use
   `METADATA_ONLY`; only Tier 2/3 call `get_thread FULL_CONTENT`, and only
   for queued threads. This is the main token lever.

4. **Deterministic where possible.**
   - Label IDs hardcoded in `shared/labels.json` (no discovery calls).
   - Reply/Follow Up hygiene is a metadata comparison (who sent last), not judgment.
   - Archive-audit sweep is a fixed query + unlabel.
   - Workstream status mapping is a lookup table.
   - The biggest determinism win costs zero tokens: **Gmail filters** created
     by Robert for recurring bulk senders and the Springbranch label. The
     routines' job includes suggesting these; each accepted filter permanently
     shrinks Tier 1's queue.
   - Targeted per-sender SQL against Notion replaces the old "load the whole
     People DB into a Python match map" pattern (there is no persistent
     sandbox here, and 10 exact-match queries are cheaper than 500 rows of
     context anyway).

5. **Human-in-the-loop preserved asynchronously.** Runs are unattended, so
   "pause and ask" became "stage and notify": drafts are created but never
   sent; CRM creates and status updates are proposed in the notification and
   written only after Robert confirms (typically by opening the run's session
   or a fresh session and saying "approve X"). The one auto-write kept from
   the old system: Touchpoints on exact-email matches (never family).
   The old interactive affordances (multi-select stale-Reply poll, reply-all
   question) became notification line-items.

6. **Live goals, never cached.** The Life Goals gate is one cheap SQL query
   per run. The goal set already drifted from what the legacy docs hardcoded
   ("Land Operator/CoS Role" and civic goals are gone; "Write and Publish
   Novels" replaced the two literary goals) — proof that examples must not be
   baked into runbooks.

## Why three routines instead of one orchestrator

A single routine spawning subagents per tier was considered (subagents do
isolate context). Rejected because: the tiers want different cadences (3×/day
vs daily vs weekly); label-based queues make shared session state worthless;
separate routines fail independently (a Tier 3 blowup can't take down triage);
and per-run token spend stays small and predictable, which is what "run
multiple times a day without burning limits" requires. Tier 2 *may* use a
subagent per thread if a thread is enormous, but the 10-thread cap usually
makes that unnecessary.

## Token budget (rough)

- Tier 1: one search page + ≤50 sequential label calls + tiny sweeps ≈ small
  five-figure tokens per run; 3×/day is sustainable.
- Tier 2: ≤10 full-thread reads + drafts + ~10 SQL calls — the heavy run, 1×/day.
- Tier 3: ≤15 newsletter bodies + workstream reads, 1×/week.

## Gmail API pressure

All label mutations sequential, one thread per call, ≤50/run, three-ish runs a
day — far below the concurrency behavior that caused the old 429 storms. The
MCP layer adds its own pacing; on any 429, wait and resume sequentially.

## Known gaps / open questions

- **Send-as alias:** `create_draft` cannot set the From address. Springbranch
  drafts are flagged in notifications; Robert selects the alias when sending.
  Also confirm outbound SMTP for the alias still works post-Workspace (ForwardEmail
  SMTP or Gmail send-as needs valid credentials).
- **Reactivated-thread window:** Tier 1's Q2 catches archived/triaged threads
  that receive a new inbound message within a 2-day lookback; a thread
  reactivated during a >2-day routine outage could be missed until touched
  again. Acceptable; widen the window if outages happen.
- **Approval loop v1.1:** a Notion "Pending Approvals" page with checkboxes
  that Tier 2 reads on its next run would close the confirm-and-write loop
  without any chat interaction. Deferred until the v1 flow proves out.
- **Legacy Notion pages** remain the historical spec; this repo is now
  canonical. Consider adding a pointer note to those pages.
