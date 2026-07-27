# Email Triage Migration — Design

Migrating the Notion/Cowork email workflow (Custom Agent → Tier 1 / Tier 2 / Tier 3 skills)
to Claude Code cloud routines. Written 2026-07-27 from the five source Notion pages plus a
live audit of the Gmail account.

## What was wrong with the Cowork setup

1. **Missed runs jammed the next run.** Scheduled runs required the laptop to be on. Missed
   runs meant the `newer_than:<last_run_date>` window grew unbounded, so the next run tried
   to swallow a multi-day backlog in one context window and failed partway — leaving
   `run_status = in_progress` and an even bigger window next time.
2. **Ephemeral handoff.** The Tier 1 → Tier 2 `gate_passed` list lived only in a chat
   summary. If Tier 2 didn't run in the same session, the handoff evaporated.
3. **Timestamp state is fragile.** `last_run_date` / `run_status` lived in a Notion page and
   had to be updated transactionally by the model. Any crash desynced it.
4. **Interactive steps in a scheduled flow.** "Pause and ask Robert" (multi-participant
   reply-all, stale-Reply polls, backlog approval) blocks a run nobody is watching.
5. **Two-account logic is obsolete.** The Google Workspace account is sunset; ForwardEmail
   now forwards `robert@springbranch.partners` into `rjmckayiv@gmail.com`. The
   cross-account-parallelism rate-limit playbook and "process both accounts sequentially"
   steps no longer apply. One mailbox, one alias.

## Key decisions

### 1. State lives in Gmail labels, not timestamps

The work queue is a **search, not a window**: `in:inbox -label:Triaged`. Every processed
thread gets the `Triaged` label; archived threads leave the inbox. There is no
`last_run_date`, no `run_status`, nothing to desync.

- A missed run just means a slightly bigger result set next time — combined with a hard
  per-run cap, backlogs drain automatically over successive runs instead of jamming one.
- Label application is idempotent, so a crashed run re-processes at most the uncapped
  remainder, safely.
- The Tier 1 → Tier 2 handoff is the `Tier 2 Queue` label (durable, survives sessions),
  cleared by Tier 2 which stamps `Tier 2 Done`. Tier 3 stamps `Tier 3 Done` on newsletters
  it has mined. All four state labels already exist in the account.

### 2. Three routines, not one

Different cadences, risk profiles, and context shapes:

| Routine | Cadence | Cap/run | Writes |
|---|---|---|---|
| **Triage** (`routines/triage.md`) | 3×/day | 40 threads | Gmail labels + archive only |
| **Deep pass** (`routines/deep-pass.md`) | 1×/day | 8 threads | Gmail drafts (never sends), Touchpoints for exact matches only; everything else staged for approval |
| **Intel digest** (`routines/intel-digest.md`) | weekly | 15 newsletters | Notion digest page only; DB status updates staged for approval |

One mega-routine with internal orchestration was considered and rejected: a failure in the
expensive tail (newsletter mining) would take down the cheap, high-value head (labeling),
and cadences genuinely differ. Chaining via labels means the routines never need to share a
context window.

### 3. Hard caps + oldest-unbounded is fine

Each run processes at most its cap and reports how many remain. At 3 triage runs/day × 40
threads, the current ~200-thread recent backlog drains in ~2 days with zero special
handling. The old "pause and confirm scope with Robert" guardrail is replaced by the cap —
no approval step needed because no run can blow up.

### 4. Headers-only Tier 1, subagent-isolated Tier 2/3

- Tier 1 classifies from `search_threads` output alone (sender, subject, snippet, existing
  labels) — **zero `get_thread` calls**. Batches of ~20 threads go to a classification
  subagent that returns compact JSON verdicts, so raw email text never accumulates in the
  orchestrator context.
- Tier 2 and Tier 3 read full bodies **only inside one subagent per thread (or small
  batch)**, each returning a small JSON result. The orchestrator context holds only
  verdicts, never bodies. This is the structural fix for context sprawl — the window can't
  fill up with email content because email content never enters it.

### 5. Deterministic before model, Gmail-native before deterministic

- **Gmail filters (zero tokens):** one-time manual setup — a filter on
  `deliveredto:robert@springbranch.partners` applies the `Springbranch` label natively,
  replacing model logic. The triage routine keeps suggesting auto-archive filters for
  senders seen 3+ times; Robert creates them in Gmail settings, permanently shrinking the
  triage queue.
- **Deterministic model-free steps:** Reply-label resolution (drop `Reply` when Robert sent
  the last message) is computable from `search_threads` metadata — no inference. People/
  Organization matching uses targeted per-sender SQL queries against Notion data sources
  (exact email → exact name), replacing the full-table match-map download; fuzzy matching is
  demoted to "stage for approval," never auto-write.
- **Model judgment is reserved for:** classification verdicts, the Life Goals gate, reply
  drafting, and newsletter signal extraction.

### 6. Gmail rate-limit discipline (unchanged in spirit, simpler in practice)

All Gmail mutations are strictly sequential — never parallel tool calls against Gmail.
Caps bound each run to well under ~100 Gmail API calls, far below the concurrency ceiling
that caused 429s. On a 429, wait and resume sequentially. The cross-account interleaving
playbook is deleted (one account now).

### 7. Autonomy boundaries (amended for unattended runs)

- Drafts are created in Gmail but **never sent** — a draft is inherently review-gated.
- Multi-participant threads: **default to replying only to the most recent sender** and
  note it in the summary, replacing the old "pause and ask" (impossible unattended).
- Touchpoint logging for **exact-match** existing People records stays autonomous (as in
  the original). New People/Organization creates and workstream status updates are staged
  in the run summary / digest page for explicit approval.
- Stale-Reply threads are **listed in the notification**, never auto-demoted (the old
  multi-select poll becomes a reply-to-this-session ask).
- Spam marking stays allowed but is always reported.

### 8. Prompts live in this repo; live data stays in Notion

Routine sessions start with this repo checked out, so each stored schedule prompt is one
line: *read `routines/<x>.md` and execute it.* Instructions are version-controlled,
diffable, and cheap to load — no Notion page fetches for instructions. The **Life Goals
gate stays in Notion** (it's live data): one SQL query per run, ~10 lines of output, per
the original Context Loader design. Reference constants (label IDs, data-source IDs,
family senders) are frozen in `routines/context.md`.

### 9. Notification policy: silence is the default

- Triage notifies only when there are Reply-labeled items, recruiter outreach, spam
  markings, or a failure. "Ran fine, labeled 12 newsletters" is silent.
- Deep pass notifies when drafts are ready for review or approvals are pending.
- Intel digest notifies weekly with a link to the digest page.
- Any routine that cannot load its instructions or the Life Goals context aborts and
  notifies (carried over from the original abort rule).

## Considered and deferred

- **Make.com scenarios** for pure label mechanics (Make MCP is connected): could make
  Tier 1 label application fully token-free, but adds an external system to maintain and
  Gmail-filter suggestions already capture most of that win. Revisit if triage volume stays
  high after filters land.
- **Repo-committed JSON state/logs:** unnecessary once labels are the state; avoids
  push-per-run noise.
- **The one-time backlog:** ~740 unread inbox threads predate the recent window. The triage
  routine only works `in:inbox -label:Triaged` newest-first under its cap, so it will chew
  through this naturally; if faster cleanup is wanted, run a supervised interactive session
  with a raised cap rather than raising the routine cap permanently.

## Proposed schedules (pending Robert's approval)

| Routine | Schedule (America/Chicago) |
|---|---|
| Triage | 07:00, 12:30, 18:00 daily |
| Deep pass | 08:00 daily (after morning triage populates the queue) |
| Intel digest | Sunday 17:00 |

## Open questions for Robert

1. Approve the schedules above (or adjust times)?
2. Create the two one-time Gmail filters (Springbranch label; any suggested auto-archive
   senders) — routine notifications will carry the exact filter criteria.
3. Approval channel for staged Notion writes: reply in the routine's session, or would a
   persistent "Pending Approvals" Notion page be better?
4. The `Archived by Notion Agent` label name is inherited; keep it (existing threads carry
   it) or rename to something agent-neutral?
