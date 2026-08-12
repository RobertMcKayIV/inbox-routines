# Email Triage Migration — Design

**Status:** Proposal v1 (2026-08-12), built autonomously from the Notion instruction sets.
**Source material:** Notion pages "Organize Email Inboxes (Legacy)", "Email Triage — Tier 1", "Email Triage — Tier 2", "Email Newsletters — Signal & Workstream Intelligence", "Life Goals Context Loader".

## What broke in Cowork, and what fixes it here

| Cowork failure mode | Root cause | Fix in this design |
|---|---|---|
| Scheduled runs skipped (laptop off), backlog piled up | Schedule ran on-device | Cloud scheduled routines — run regardless of laptop state |
| Backlog jammed the context window on the next run | `last_run_date` state meant a missed run doubled the window | **Labels are the state.** The work queue is `in:inbox -label:Triaged`; a missed run just leaves items in the queue. **Per-run caps** bound every run's context regardless of backlog size. |
| Tier 3 never ran | Everything competed for one session | Each tier is its own routine with its own schedule and fresh context window |
| Expensive runs | LLM judged every email | Deterministic layers: a sender-rules table checked before any model judgment, plus native Gmail filters for repeat offenders (zero tokens) |
| Gmail 429s | Parallel label calls | The MCP tools here are per-thread anyway; all label ops are strictly sequential, small pages |

## Architecture: three routines + one temporary burn-down

Each routine's stored prompt is two lines: *"Clone/read `routines/<file>.md` in robertmckayiv/email-routine and execute it exactly."* Instructions live in git — versioned, editable, no Notion dependency for instructions. Notion stays the system of record only for **data** (Life Goals, People, Organizations, Touchpoints, Literary Agents, Job Applications).

| Routine | File | Suggested cadence | Context cost profile |
|---|---|---|---|
| Tier 1 — Triage | `routines/tier1-triage.md` | every ~3h, waking hours (e.g. `23 7-22/3 * * *`) | Metadata only, never reads a thread body. Cap 50 threads/run. Cheapest possible; a candidate for a smaller model. |
| Tier 2 — Actioning | `routines/tier2-actioning.md` | daily, morning (e.g. `41 8 * * *`) | Full reads + drafts, cap 8 threads/run. |
| Tier 3 — Intel | `routines/tier3-intel.md` | weekly, Sunday evening (e.g. `7 17 * * 0`) | Newsletter bodies + workstream matching, capped. |
| Backlog burn-down | `routines/backlog-burndown.md` | temporary, until backlog clear | Tier 1 logic without the recency window, cap 100/run. Delete when done. |

### Why not one mega-routine that spawns subagents?

Considered. A single orchestrator using the Agent tool per tier would work, but: (a) tiers have genuinely different natural cadences (3h / daily / weekly) — one schedule forces the wrong cadence on two of them; (b) a failure in one tier shouldn't take down the others; (c) separate routines let each pick the cheapest sufficient model. Subagents *are* used inside a run if a tier hits its cap and needs isolation, but the default is: caps keep each run small enough not to need them.

### State model: labels, not timestamps

- `Triaged` — Tier 1 has processed this thread. Queue query: `in:inbox -label:Triaged`.
- `Tier 2 Queue` — Tier 1 flagged it for deep processing (Reply always; Action if it passes the Life Goals gate).
- `Tier 2 Done`, `Tier 3 Done` — processed markers preventing rework.
- `Archived by Notion Agent` — audit marker on anything the agent archived (kept for continuity with the existing label; rename later if desired).

Idempotent by construction: re-running over the same thread is harmless, interrupted runs need no recovery logic, and there is no config page whose staleness can corrupt a run.

### Determinism ladder (cheapest first)

1. **Native Gmail filters** — zero tokens. The routines *propose* filters (sender seen 3+ times with uniform disposition) in their notifications; Robert creates them in the Gmail UI. First candidates: auto-apply `Springbranch` to anything delivered to `@springbranch.partners`, and skip-inbox+label for known bulk senders.
2. **`rules/senders.tsv`** — a committed table of sender-pattern → disposition. Tier 1 consults it before spending any judgment; matches are applied mechanically. Routines append proposals to the notification; accepted rules get committed.
3. **Model judgment on metadata only** (Tier 1) — subject + sender + snippet, never the body.
4. **Model judgment on full content** (Tiers 2–3) — only for the small, gate-passed queue.

### Autonomy adaptations (scheduled runs can't ask questions)

The Cowork instructions had interactive steps. Their scheduled-run equivalents:

| Interactive behavior | Scheduled equivalent |
|---|---|
| Multi-select poll for stale Reply threads | Listed in Tier 2's notification; Robert acts in a live session |
| "Reply-all or reply to sender?" pause | Draft to primary sender only; note multi-participant threads in the notification |
| Confirm new People/Organization records | Staged as proposals in the notification; never written autonomously |
| Confirm workstream status updates | Proposed in the Tier 3 digest; never written autonomously |
| Backlog >30 threads → pause and ask | Caps + burn-down routine make big backlogs safe to process incrementally |

Still fully autonomous (low-risk, was already permitted): label + archive, reply *drafts* (never sent), Touchpoint logging on exact email match, blank-field fills on matched People records.

### Contact enrichment: per-sender query instead of the match map

The old Tier 2 pulled the entire People table into context to build a match map. With ≤8 threads/run, one `WHERE lower(Email) = '<sender>'` query per unique sender is cheaper, simpler, and can't overflow. Fuzzy name matching is dropped from scheduled runs (it always required confirmation anyway); no-match senders are staged as proposals with extracted details.

### The 23,000-thread elephant

The inbox currently holds ~23,800 threads (~1,090 unread). Token-burning through all of that is the wrong tool. Recommended split:

1. **Bulk sweep (manual, 2 minutes, zero tokens):** in the Gmail UI, search `in:inbox older_than:6m -label:Reply -label:Action -is:starred`, select all → archive. Everything stays searchable.
2. **Burn-down routine** for the remainder (recent + unread): Tier 1 logic, cap 100/run, oldest first, running a few times a day until `in:inbox -label:Triaged` is empty. Then delete the routine.

### Rate limiting

MCP Gmail tools are one-thread-per-call, so the old batch-of-5 rule maps to: strictly sequential label operations, `pageSize ≤ 25` searches, `PLAIN_TEXT` format for the few full reads, and per-run caps that keep total API calls per run under ~150. On a 429-style error: stop the current phase, note progress (labels already applied are durable state), and let the next scheduled run continue — never retry-loop.

### Known limitation: the Springbranch From-address

`create_draft` has no From parameter, so drafts can't programmatically select the `robert@springbranch.partners` alias. Mitigation: enable Gmail's "Reply from the same address the message was sent to" setting; Tier 2 flags Springbranch-labeled drafts in its notification so Robert can verify the From line before sending.

## Open questions for Robert

1. Cadences and caps above are starting guesses — tune after a week of runs.
2. Tier 1 on a smaller/cheaper model? The metadata-only decision tree is well within a smaller model's ability.
3. Rename `Archived by Notion Agent` → `Archived by Agent`? (Cosmetic; old label kept for continuity.)
4. Approve the manual bulk sweep in step 1 above before the burn-down routine starts?
5. The 7 threads currently in `Tier 2 Queue` predate this system — process or clear them on the first Tier 2 run?
