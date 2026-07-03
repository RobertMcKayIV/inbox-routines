# Email Workflow Migration — Design

**Status:** Proposal v1 (2026-07-03). Migrates the Notion/Cowork email triage stack to
Claude Code cloud scheduled routines backed by this repo.

## What we're migrating

Four Notion instruction pages, built iteratively in Cowork:

1. **Original monolith** — "Organize Email Inboxes" custom agent (labels, routing, drafting,
   contact enrichment, all in one context-hungry run).
2. **Tier 1** — cheap header-only label-and-archive pass (worked well).
3. **Tier 2** — full-read pass: drafts, contact enrichment, Touchpoints (worked well, manual).
4. **Tier 3** — newsletter signal mining + workstream (literary agents / job apps) status
   tracking (never deployed).

Plus the **Life Goals Context Loader**, a one-query priority snapshot used as a hard gate.

## Why the Cowork version failed operationally

- Scheduled runs required the laptop to be on. Missed runs → backlog → the next run tried to
  eat the whole backlog in one context window → run died partway → worse backlog.
- State (`last_run_date` in a Notion table) was a fragile timestamp anchor: an aborted run
  left the window ambiguous.
- Everything ran in one session: header triage, full reads, drafting, and CRM writes all
  shared one context window.

## What changed since those docs were written

- **One account now, not two.** The Google Workspace sole-prop account is sunset;
  `springbranch.partners` MX now points at ForwardEmail, which forwards to
  `rjmckayiv@gmail.com`. All cross-account logic in the old docs is dead weight.
- **Runs happen in the cloud.** Claude Code scheduled routines run in ephemeral cloud
  containers regardless of laptop state. The "missed run" failure mode disappears; what
  remains is designing for bounded, resumable runs.
- **Tooling changed.** Gmail is accessed through MCP tools (sequential by nature — the
  429 concurrent-request problem from Cowork largely evaporates). Notion is still available
  for Life Goals, CRM databases, and digests.

## Architecture: two routines + repo as the brain

```
                       ┌──────────────────────────────────────────┐
  Gmail native filters │  deterministic, zero tokens              │
  (Springbranch label, │  runs before any AI sees anything        │
   known bulk senders) └──────────────────────────────────────────┘
                                        │
        ┌───────────────────────────────┴───────────────────────────────┐
        │                                                               │
  ROUTINE A: triage (3×/day)                              ROUTINE B: intel (weekly)
  Gmail-only. No Notion calls.                            Notion-heavy. Batchable work.
  • Tier 1 classify from headers                          • Newsletter signal digest
  • label + archive per policy                            • Workstream status proposals
  • Tier 2 drafts (bounded, ≤8/run)                         (literary agents, job apps)
  • Reply/Follow-up resolution                            • Contact enrichment + Touchpoints
  • notify only when there's signal                       • Refresh cached priority context
                                                          • Roll up filter suggestions
```

Instructions live **in this repo** (versioned, cheap to load, no Notion fetch dependency);
the Notion pages become historical reference. Live data (Life Goals, People, Organizations,
Touchpoints, Literary Agents, Job Applications) stays in Notion.

## Key decisions

### D1 — Labels are the state. No timestamps, no state file.
The Cowork design tracked `last_run_date` + `run_status` in Notion. Instead, every processed
thread gets an `Agent/Triaged` marker label, and the work query is simply:

```
in:inbox -label:<Agent/Triaged id>
```

Properties this buys:
- **Idempotent** — re-running after a crash re-finds only unprocessed threads.
- **Self-healing backlog** — if runs are missed, the query just returns more threads; the
  per-run cap (D3) drains it over subsequent runs instead of one run choking.
- **No clock skew / no aborted-run ambiguity** — a thread is either marked or it isn't.
- Archived bulk mail leaves `in:inbox` anyway, so the marker mostly annotates kept threads.

### D2 — Daily path touches Gmail only; all Notion work batches into the weekly run.
Triage (time-sensitive: labels, drafts) needs nothing from Notion if the priority context is
cached (D5). Contact enrichment, Touchpoints, workstream status, and newsletter mining are
not time-sensitive — batching them weekly means the People match map is built **once a week
instead of three times a day**, and CRM-write risk is concentrated in one reviewable run.

### D3 — Hard per-run caps; subagents for overflow, never a bigger context.
- Tier 1: max **75 threads/run**, fetched in pages of 25 (`THREAD_VIEW_MINIMAL` — subject +
  sender + snippet only). Classify a page, apply labels, discard details, keep tallies.
- Tier 2: max **8 full-thread reads + drafts/run**, executed by subagents in batches of ~4 so
  full bodies never enter the orchestrating context.
- Overflow is reported ("N threads remain") and picked up next run. At 3 runs/day the
  steady-state inbox (~tens of emails/day) never hits the caps; a disaster backlog drains at
  ~225 threads/day without any run ever risking its context window.

### D4 — Deterministic layer grows over time: `config/senders.json` + native Gmail filters.
Known senders (domain or address → label + archive action) are applied as a lookup before
any judgment call. Each triage run appends newly-seen repeat bulk senders to its summary as
filter candidates; senders confirmed 3+ times get added to `senders.json` (by the routine,
committed and pushed) and, ideally, promoted to **native Gmail filters** — which cost zero
tokens forever. The MCP toolset can't create Gmail filters, so promotions are surfaced as
copy-paste suggestions for Robert (see README setup for the two filters to create on day 1).

### D5 — Priority context is cached in-repo, refreshed weekly. (Deliberate deviation.)
The Life Goals loader said "do not cache across sessions." That rule made sense when the
snapshot cost one query in an already-Notion-connected session. For a 3×/day Gmail-only
routine, a live query adds a dependency and a failure mode for data that changes on a scale
of weeks. Compromise: `shared/priority-context.md` holds the dated Priority Context Block;
the weekly intel routine re-queries Life Goals live, rewrites the block, and commits. Max
staleness ≈ 7 days, and the triage routine warns if the block is older than 14.

### D6 — Autonomy boundaries (what a scheduled run may and may not do).
| Action | Scheduled runs |
|---|---|
| Apply/remove Gmail labels, archive per policy | ✅ autonomous |
| Create reply **drafts** | ✅ autonomous (drafts are inert until Robert sends) |
| Mark spam | ✅ but always reported in the notification |
| Log Touchpoints for **exact email matches** to existing People | ✅ weekly run only (append-only, easily reversed) |
| Create People/Organization records | ❌ staged as proposals for confirmation |
| Update Literary Agent / Job Application statuses | ❌ proposed in digest, never auto-written |
| Send any email | ❌ never |
| Create Gmail filters | ❌ (not possible via MCP; suggested to Robert) |

### D7 — Notifications carry the output; silence when there's nothing.
Runs are unattended, so the push notification *is* the product surface:
- Triage notifies only when: drafts are ready, recruiter outreach arrived, something was
  marked spam, the run failed/was truncated, or a stale-Reply pile needs decisions.
  A run that just filed newsletters says nothing.
- Intel always notifies (it's weekly and its digest is the deliverable), with the digest
  itself written to a dated Notion page so the notification can stay short.

### D8 — Interactive-only work stays interactive.
Things the old docs handled with mid-run polls (stale-Reply multi-select, reply-all
questions, fuzzy-match confirmations) can't block an unattended run. They become **queues**:
listed in the notification/digest, resolved by Robert in a normal interactive session
("process my approval queue"). The runbooks never wait on input.

## Known limitations / gaps

1. **Draft From-address (Springbranch alias).** `create_draft` doesn't expose a From field.
   Mitigation: enable Gmail Settings → Accounts → *"Reply from the same address the message
   was sent to"* — replies to mail addressed to `robert@springbranch.partners` then pick the
   alias automatically when Robert opens the draft. The triage summary also tags each draft
   with its intended From so a mismatch is visible.
2. **No Gmail filter creation via MCP** — handled per D4.
3. **Thread-level marker vs. new inbound messages.** A new message on an already-triaged
   thread inherits the marker, so plain Tier 1 would skip it. Covered by the resolution step:
   each triage run re-checks `label:Reply` and `label:"Follow up"` threads' last sender and
   flips labels accordingly (bounded, header-only).
4. **Learned-sender commits can race** if two routine runs overlap. Cadences are staggered
   (triage at 07/12/17, intel Sunday 18:00) and the write is append-only JSON; a failed push
   is dropped, not retried destructively.

## Cost model (rough)

- Triage steady-state: ~30 headers × ~80 tokens + policy files + label calls ≈ **30–60k
  tokens/run**, ~10–25 Gmail API calls, strictly sequential — far under Gmail per-user
  quotas. 3×/day is comfortable.
- Intel weekly: ~20 newsletters full-read via subagents + 2 DB queries + match map ≈
  **150–400k tokens**, once a week.
- The Cowork monolith burned this in a single unbounded run and then failed.

## Migration plan

1. **Setup (one-time, Robert):** create the two Gmail filters (README), enable
   reply-from-same-address, create the two scheduled routines with the prompts in README.
2. **Backlog drain:** the current "disaster" inbox is just a big `-label:Agent/Triaged`
   result set. Either let the caps drain it over ~2–3 days of scheduled runs, or run one
   supervised interactive session ("run routines/triage.md in backlog mode, loop until
   drained") to clear it in an afternoon.
3. **Week 1:** triage runs 3×/day; watch notification quality; tune `senders.json`.
4. **Week 2:** enable intel routine; first digest reviews the whole backlog window (14-day
   workstream lookback covers the gap).
5. **Sunset:** mark the four Notion instruction pages as superseded, linking here.

## Open questions for Robert

1. Triage cadence: 3×/day proposed (07:00 / 12:00 / 17:00 CT). More? Fewer?
2. Should recruiter outreach still get auto-drafts (old monolith behavior), or just
   Reply + Important + notification? Proposed: keep auto-drafts.
3. Weekly Touchpoint auto-logging for exact matches — comfortable, or stage those too?
4. Family replies (Barbara/Frank special handling): drafts 3×/day could feel robotic if
   several arrive same day. Proposed: cap at one draft per family member per run.
5. Is Notion the right home for the intel digest, or would you rather get it as email/file?
