# Email Triage Migration — Design

Migrating the Notion Custom Agent → Cowork staged workflow (Tier 1 / Tier 2 / Newsletter
Intel) into Claude Code cloud scheduled tasks, backed by this repo.

## Why the old setups failed

| Failure mode | Root cause | Fix here |
|---|---|---|
| Missed runs piled up and jammed the context window | Cowork schedules only fire with the laptop on; state anchored to `last_run_date`, so a missed window meant a giant date-range query on the next run | Cloud scheduled tasks always fire. State is **Gmail labels**, not dates: the queue is `in:inbox -label:Triaged`, drained under a hard per-run cap. A missed run just leaves a longer queue — never a bigger context. |
| Interrupted runs left corrupt state (`run_status = in_progress`) | Two-variable checkpoint (date + status flag) in a Notion page | Label application is idempotent and per-thread. A run killed mid-flight loses nothing; unprocessed threads simply still lack the `Triaged` label. No checkpoint variables exist at all. |
| Tier 1 → Tier 2 handoff was ephemeral (`gate_passed` list lived in a chat message) | Cowork session state | Gate-passed threads get the **`Tier 2 Queue` label**. The handoff is durable, queryable, and survives any crash. |
| Context sprawl in the monolith | One agent read bodies, drafted, enriched, and mined newsletters in one context | Three separate scheduled tasks with disjoint scopes and caps. Headers-only until a thread earns a full read. Optional subagent chunking when queues run long. |
| Tokens spent re-deciding the obvious | Every known newsletter/promo sender re-classified by the model each run | Three-layer determinism: (1) **native Gmail filters** (zero tokens), (2) `scripts/rules_engine.py` + `rules/senders.yaml` (near-zero), (3) model judgment only for the ambiguous remainder. |
| Interactive confirmations don't fit scheduled runs | Legacy instructions poll Robert mid-run (reply-all? stale drafts? create People record?) | Every interactive step degrades to a **staged proposal** in the daily digest notification. Nothing waits on input; nothing irreversible happens unattended. |

## Architecture

```
Scheduled task (claude.ai)        Repo (this)                    State (Gmail)
─────────────────────────         ─────────────────────          ─────────────────────
Tier 1 "Triage"  ~4x/day  ──────▶ routines/tier1-triage.md  ───▶ labels: category + Triaged
Tier 2 "Desk"      daily  ──────▶ routines/tier2-desk.md    ───▶ drafts, Tier 2 Done
Tier 3 "Intel"    weekly  ──────▶ routines/tier3-intel.md   ───▶ Tier 3 Done
                                  config/  rules/  scripts/
                                            │
                              Notion (read-mostly): Life Goals gate,
                              People/Orgs/Touchpoints, Agents & Job Apps DBs
```

- **The repo is config + instructions only.** Runtime state never touches git (no
  concurrent-push conflicts, no stale checkpoints). Rules evolve via ordinary edits/PRs,
  proposed by the Desk digest and approved by Robert in a live session.
- **Each scheduled task's stored prompt is 2 lines** (see README) pointing at the
  canonical instruction file, so behavior is versioned and editable without touching the
  schedule.

## Single-account simplification

Google Workspace is sunset; `robert@springbranch.partners` now DNS-routes through
ForwardEmail into `rjmckayiv@gmail.com`. Consequences:

- All legacy "two accounts, cross-account parallelism" logic is deleted.
- Springbranch mail is detected by the original `To:` header surviving the forward.
  A **native Gmail filter** (`to:robert@springbranch.partners` → label `Springbranch`,
  never spam) does this for free; the rules engine has a fallback rule.
- **Alias caveat:** the Gmail MCP `create_draft` tool has no from-address parameter, so
  drafts on Springbranch threads are created from the primary address. Until verified
  otherwise, the Desk digest flags each such draft with "⚠ flip From: to
  robert@springbranch.partners before sending." Recommended Gmail setting: *Send mail
  as → Reply from the same address the message was sent to* (fixes replies typed in the
  UI; first API-created draft should be checked once).

## Determinism ladder (token budget)

1. **Native Gmail filters** — Springbranch labeling, plus any sender the Desk digest
   flags 3+ times. Zero tokens forever. This is the terminal state for every
   high-volume sender.
2. **`scripts/rules_engine.py`** — one batch call per run. Thread metadata JSON in,
   `{decided, ambiguous}` out, driven by `rules/senders.yaml`. Known senders never
   reach the model.
3. **Model judgment** — headers only (subject + sender + snippet), on the ambiguous
   remainder, under the run cap.
4. **Full body reads** — only in Tier 2/3, only for threads that earned it via labels,
   capped per run.

Gmail API load is trivial at these volumes (worst case ~200 read/label calls per Tier 1
run, sequential, well under per-user quotas), but all routines stay strictly sequential
with small pages as belt-and-braces against the 429s that plagued the Notion agent.

## What each tier does (delta vs legacy)

- **Tier 1 Triage** (`routines/tier1-triage.md`): same decision tree and label
  semantics as the Cowork Tier 1, minus `last_run_date`/`run_status`, plus the rules
  engine pre-pass and the durable `Tier 2 Queue` handoff. Notifies only when something
  needs Robert (family, recruiter, ≥3 Replies, or failure) — otherwise silent.
- **Tier 2 Desk** (`routines/tier2-desk.md`): now schedulable because every
  confirmation became a staged proposal. Drafts land in Gmail Drafts. Contact matching
  drops the legacy "load all People into a Python match map" in favor of **targeted SQL
  per sender** (exact email → LinkedIn → name LIKE) — a handful of cheap queries
  instead of paginating the whole CRM into context. Touchpoints auto-logged for exact
  matches only (legacy-sanctioned); People/Org creates are proposed in the digest,
  never written. Also absorbs the legacy end-of-run chores: Reply-resolution and stale-
  Reply listing.
- **Tier 3 Intel** (`routines/tier3-intel.md`): the never-deployed newsletter/workstream
  pass, unchanged in logic (gate-filtered signal extraction; deterministic status
  mapping for literary agents and ATS mail) but with durable output: digest appended to
  a Notion page + notification. Status updates are proposed, not written.
- **Life Goals gate** (`routines/shared/priority-context.md`): same single-SQL loader,
  queried live each run (goals change; the query is one cheap call).

## Options considered and rejected

- **Git-committed runtime state** (last-run files, tallies): rejected — concurrent runs
  would race on pushes, and Gmail labels already are the state, observable in the Gmail
  UI for free.
- **One mega-routine with time-branching** (always Tier 1; if first run of day also
  Tier 2; if Sunday also Tier 3): workable fallback if scheduled-task slots are scarce —
  documented in README — but rejected as default: long tail-runs recreate the context
  sprawl, and one failure takes down all tiers that day.
- **Make.com scenarios** for the deterministic layer: the connector exists here, but it
  adds a second platform to maintain for work that native Gmail filters + a 100-line
  Python script already do.
- **In-session cron (`CronCreate`)**: session-scoped, 7-day expiry — not durable
  scheduling. The claude.ai scheduled-task UI is the right mechanism.
- **Auto-writing clear-cut workstream status updates** (form rejections): tempting, but
  legacy policy ("propose, never write unattended") kept — the cost of a wrong CRM
  write exceeds the cost of tapping "confirm" weekly.

## Backlog rescue (one-time, before steady state)

The inbox currently holds ~23.5k threads (~1.4k unread). Do **not** point the routines
at this; it's a two-phase manual+assisted cleanup:

1. **Phase A — bulk archive in the Gmail UI (5 minutes, zero tokens).** Run these
   searches, Select all conversations that match, Archive:
   - `in:inbox older_than:90d -is:starred has:nouserlabels` (the dead weight)
   - then optionally `in:inbox older_than:90d -is:starred label:fyi`, `…label:newsletters`, `…label:marketing`
   Archived mail stays searchable; nothing is deleted.
2. **Phase B — assisted triage of the recent residue.** In a live session (or by
   temporarily raising `tier1.max_threads_per_run`), run Tier 1 repeatedly over
   `in:inbox -label:Triaged newer_than:30d` until drained. A Workflow fan-out (haiku
   subagents, 25 threads/chunk) can clear ~500 threads in one session with a bounded
   orchestrator context if preferred.

## Open questions for Robert

1. Cadence sign-off: Tier 1 at ~7am/11am/3pm/7pm, Desk ~6:45am, Intel Sunday ~5pm?
2. Tier 1 notification threshold (current default: family/recruiter/≥3 Replies/failure).
3. Green-light Phase A bulk archive searches, and Phase B assisted drain?
4. Rename the `Archived by Notion Agent` label (kept for continuity; cosmetic)?
5. Should Intel digests also append to a Notion page (durable archive) or is the
   notification email enough? (Default: Notion page on, see `config/settings.yaml`.)
