# Migration Design — Cowork Email Triage → Claude Code Routines

*2026-07-16. Written during the initial migration session, after reading all five
Notion instruction pages and auditing the connectors available in this environment.*

## What broke before, and why it can't break here

The Cowork version failed for one structural reason: **scheduled runs depended on
the laptop being on**, so missed Tier 1 runs piled up, and the recovery run tried
to swallow the whole backlog into one context window. The fix is not "manage
context better" — it's making missed runs *cost nothing*:

1. **Cloud execution.** Claude Code routines run server-side; laptop state is irrelevant.
2. **Gmail labels are the only state.** The old design carried `last_run_date` /
   `run_status` fields in a Notion page — a cursor that drifts when runs are
   missed. Now the work set is defined by a query (`in:inbox -label:Triaged`),
   the Tier 1→2 handoff is a label (`Tier 2 Queue`), and the Tier 1→3 handoff is
   a label (`Signal`). Idempotent, self-healing, survives any number of missed
   runs, and needs zero repo/Notion state writes.
3. **Hard per-run caps.** Tier 1 processes ≤50 threads per run, Tier 2 ≤15, Tier 3
   ≤15 newsletters. A 200-thread backlog is not a crisis; it's four Tier 1 runs.
   Caps bound context, tokens, and Gmail API pressure simultaneously.

## Capability audit that shaped the design

- `search_threads` returns **sender + subject + snippet** for up to 50 threads in
  one call. Tier 1's entire input is one tool call — the old "batch 5, space
  100–200ms, applyUserLabelsWithLazyCreate" choreography was a Notion-agent-ism
  and is gone. Label application is per-thread here and stays sequential.
- Archiving = removing the `INBOX` system label. Spam/trash require a special
  "sensitive label" tool, which a headless run should never invoke — replaced
  with a `Suspected Spam` user label + archive + notification.
- `create_draft` supports `replyToMessageId` threading but not a From-alias
  field. Springbranch drafts are flagged in the report so Robert checks the From
  line (Gmail's "reply from the address the message was sent to" setting covers
  most of it). One inbox now (Workspace account sunset; ForwardEmail forwards)
  — the old two-account choreography is deleted.
- `CronCreate` in this harness is **session-scoped** (dies with the session) —
  durable scheduling must be claude.ai Routines, one per tier. The repo is the
  instruction store each routine reads at start; the Notion instruction pages
  are retired as runtime dependencies (the "abort if instructions won't load"
  rule now applies to this repo).
- Live Notion queries stay for **data** (Life Goals, People, Orgs, Touchpoints,
  Literary Agents, Job Applications) — one cheap SQL query each, no page reads.

## Options considered

**A. One mega-routine that self-manages context / spawns subagents.** Rejected.
Subagent isolation helps, but one schedule means one blast radius: a single
failure stalls triage *and* drafting *and* intel. Cadences genuinely differ
(3×/day vs daily vs weekly), and the cheap pass shouldn't pay the expensive
pass's tokens.

**B. Three routines with label-based queues.** ✅ Chosen. Each tier is small,
independently schedulable, independently failable, and hard-capped. The tiers
communicate only through Gmail labels, so any run order works and any run can
be skipped or repeated safely.

**C. Fully deterministic Tier 1 (Make.com scenario or Apps Script watching the
inbox).** Deferred, deliberately. The Make connector is available and a
router-based scenario could do sender-rule labeling for zero Claude tokens —
but it forks the rule set into a second system to maintain, and Tier 1's model
judgment on *unknown* senders is most of its value. Instead: the same economics
via (1) `rules/sender_rules.json`, which lets known senders skip reasoning, and
(2) **Gmail-native filters** as the promotion path — when a sender proves 100%
uniform, the run report suggests a filter and that sender exits the token
economy entirely. Revisit Make only if volume makes even capped Tier 1 runs
expensive.

## Cost model (rough)

- Tier 1: one search (≤50 thread headers ≈ 5–8k tokens in) + ~1–2 label calls per
  thread + one Life Goals query. No bodies. Runs 3×/day comfortably.
- Tier 2: ≤15 full threads/day + ≤15 targeted People lookups (single-row SQL
  queries replace the old paginate-the-whole-People-DB match map — cheaper below
  ~30 threads/run, and we're capped at 15) + drafts.
- Tier 3: weekly; ≤15 newsletter bodies + two workstream searches + two DB queries.
- Gmail API: strictly sequential calls, ~100–150/run worst case — far below the
  concurrency limits that caused the old 429s, which were driven by parallelism,
  not volume.

## Headless adaptations (the old flow assumed a human in the chat)

| Old interactive behavior | Headless replacement |
|---|---|
| "Ask Robert mid-run" (backlog approval, reply-all, stale-Reply poll) | Caps make backlog approval moot; draft-to-primary-sender + flag participants; stale Replies listed in report, never auto-demoted |
| Drafts presented in chat | Drafts staged in Gmail; notification lists them |
| CRM creates confirmed in chat | Proposals staged on Notion page "Email Agent — Run Reports & Approvals"; Robert actions them from any interactive session |
| Mark as spam | `Suspected Spam` label + archive + notify (sensitive tool never used headless) |
| Post-run summary in chat | Notification (only when something needs Robert) + Notion report page |

## Failure modes & mitigations

- **Connector missing/expired in a headless run** → abort + notify (never
  half-run). This is the new version of "never access email without instructions."
- **Two routines overlap** → label operations are idempotent; worst case a thread
  is examined twice. Schedules are offset anyway.
- **Duplicate Touchpoints on a re-run** → Tier 2 marks `Tier 2 Done` per thread
  immediately after processing it, so a crashed run resumes without repeating
  completed threads.
- **Rules file drift** → scheduled runs never edit it; suggestions flow through
  reports and get committed interactively.

## v2 ideas (deliberately not built yet)

1. **Checkbox approvals**: proposals as to-do blocks on the Notion report page; a
   small weekly routine executes checked items. Closes the approval loop without
   an interactive session.
2. **Self-updating sender rules**: let Tier 1 commit rule additions to `main`
   once trust is established (requires write-scoped routines and conflict care).
3. **Make.com deterministic pre-filter** (option C above) if token spend warrants.
4. **Subagent-per-thread in Tier 2** for pathological threads (huge attachments,
   long histories) to protect the parent context.
5. **Learning loop**: a monthly routine that diffs Robert's actual edits to sent
   drafts against the staged versions and proposes tone-rule updates.
