# Email Triage System — Design

Migration of the Notion/Cowork email workflow (Tier 1 / Tier 2 / Newsletter Intel +
Life Goals Context Loader) to Claude Code cloud routines running against this repo.

## What broke before, and why this fixes it

| Cowork failure mode | Cause | Fix here |
|---|---|---|
| Scheduled runs silently skipped | Laptop off — Cowork runs locally | Cloud routines run server-side on schedule, always |
| Missed runs → backlog jammed the next run's context window | State was a `last_run_date` timestamp; a big gap meant a big window | **Stateless label-based queue** + hard per-run cap. Backlogs self-drain across runs instead of exploding one run |
| Tier 1 → Tier 2 handoff was ephemeral (`gate_passed` list lived in chat) | Session-scoped memory | Handoff is a **Gmail label** (`Agent/Tier2`). Durable, inspectable in Gmail, survives any crash |
| Expensive instruction loading (5 chained Notion pages per run) | Instructions lived in Notion | Instructions live in this repo; the session clones them for free. Only one Notion call per run remains (Life Goals query) |
| Human-in-the-loop steps (polls, confirmations) blocked scheduled runs | Cowork chat assumed you were present | Routines never wait on chat. Anything needing your judgment goes to Gmail drafts, a Notion proposals page, or a push notification |

## Architecture: three routines + one manual skill

**Decision: multiple small routines, not one big one.** The tiers have different
cadences, different token profiles, and different blast radii. Small routines mean a
failure in one never takes down the others, and each stays far under context limits.

1. **Tier 1 — Triage** (`routines/tier1-triage.md`) — 3×/day.
   Metadata only (subject + sender + snippet, never bodies). Deterministic
   sender-rules first, judgment second. Labels, archives, queues high-signal threads
   for Tier 2 via the `Agent/Tier2` label. Silent unless something needs you.
2. **Tier 2 — Deep pass** (`routines/tier2-deep.md`) — 1×/day, weekday mornings.
   Reads full threads **inside subagents** (bodies never enter the main context),
   creates Gmail reply drafts, logs Touchpoints for known contacts, stages new
   People/Org records for your confirmation. Always notifies with a drafts-ready digest.
3. **Tier 3 — Signal & Workstream Intel** (`routines/tier3-intel.md`) — weekly.
   Mines gate-passed newsletters for goal-mapped signal; deterministically maps
   literary-agent and ATS emails to proposed status updates. Digest → Notion page + notification.
4. **Backlog Blitz** (`routines/backlog-blitz.md`) — manual, run once now.
   The current inbox disaster is too big for incremental runs. Kick this off yourself
   in an interactive session; it fans out subagents over the backlog with a bigger cap.

## Key design decisions

### State lives in Gmail labels, not timestamps
Every processed thread gets `Agent/Triaged`. The Tier 1 queue is simply
`in:inbox -label:Agent/Triaged` (capped at 25/run, oldest first). This is:
- **Idempotent** — re-running is harmless, labels are set-like.
- **Self-healing** — a missed run just means the next run's queue is longer; the cap
  keeps every run bounded, and 3 runs/day drains faster than mail arrives.
- **Zero infrastructure** — no repo commits per run, no Notion state page, no clock skew.

New activity on already-triaged threads is caught by a second cheap query
(`in:inbox label:Agent/Triaged is:unread newer_than:1d`) and re-classified only if the
disposition would change. Alternatives considered: `last_run` in a Notion property
(extra dependency, the old failure mode), committing state to the repo (commit noise,
race with concurrent sessions). Labels won.

### Determinism ladder — push work down until tokens are only spent on judgment
1. **Gmail filters (zero tokens, zero calls)** — anything a filter can express should
   never reach the agent. Setup includes: `deliveredto:robert@springbranch.partners` →
   `Springbranch` label (replaces the old two-account logic entirely), plus filters for
   repeat-offender senders as Tier 1 suggests them.
2. **`config/sender-rules.json` (tool calls, no classification tokens)** — exact
   sender/domain → disposition. Tier 1 applies these mechanically before doing any
   thinking. Family VIPs are seeded here. Tier 1 *suggests* new rules when it sees a
   sender 3+ times; it never edits the file itself (flip `auto_learn_rules` to change).
3. **Model judgment** — only for what's left, from metadata only.
4. *(Future rung: Make.com scenarios could take over rung 2 entirely — Gmail trigger →
   label, no LLM in the loop. Not built now; sender-rules.json is the portable spec
   for it if run volume ever justifies it.)*

### Context-window management
- Tier 1 never fetches a body. `THREAD_VIEW_MINIMAL` search results only.
- Tier 2's full-thread reads happen in **subagents** (≤3 threads each, ≤2 concurrent to
  respect Gmail's per-user concurrency limits). Each returns a compact JSON verdict;
  drafts are created by the subagent directly, so thread bodies die with the subagent.
- Hard caps per run (`config/settings.json`), overflow rolls to the next run.
- Life Goals context is one Notion query (~15 rows), formatted to ~6 lines.

### Human-in-the-loop, redesigned for unattended runs
The old skills paused for chat polls. Routines can't. The replacements:
- **Reply drafts**: created in Gmail, never sent. Your review gate is the Drafts folder.
- **New People/Organization records**: never auto-created. Staged on a Notion
  "Agent Proposals" page (configurable) or, if unset, listed in the notification.
- **Multi-participant threads**: default to replying only to the most recent sender;
  the digest flags "N other participants — consider reply-all" instead of asking mid-run.
- **Stale Reply triage**: the old multi-select poll becomes a digest section listing
  stale Reply threads; ask for drafts on the ones you want in any interactive session.
- **Spam**: still marked (sparingly, via the sensitive-label tool) and always reported.

### Rate-limit posture
The old 429 problems came from parallel batch label calls. Here every Gmail mutation is
a single sequential MCP call, subagent concurrency is capped at 2, and per-run caps
bound worst-case call volume to ~75 calls per Tier 1 run — far under Gmail's limits
even at 4 runs/day. The cross-account interleave trick is obsolete (one account now).

### Notification discipline
Runs are unattended; the notification is the product. Tier 1 is **silent** on clean
runs and pings only for: recruiter outreach, spam marked, backlog above threshold, or
run failure. Tier 2 always pings (drafts exist for review). Tier 3 pings with the
weekly digest. `notify_on_clean_run` flips Tier 1 to always-report while you're
building trust in it.

## Known limitations
- **`create_draft` cannot set a From alias.** Drafts on Springbranch threads will
  default to rjmckayiv@gmail.com; the digest flags which drafts should be sent as
  robert@springbranch.partners so you can flip the From dropdown before sending.
  (Gmail setting "reply from the same address the message was sent to" helps for
  manual replies but does not apply to API-created drafts.)
- **Gmail `label:` queries need label IDs**, not names — each run resolves the
  name→ID map once via `list_labels` (and creates missing `Agent/*` labels).
- **Contact matching is per-sender targeted queries**, not the old full-table match
  map: Tier 2 handles ≤10 threads/run, so ~10 exact-email lookups beat pulling 500+
  People rows into context. Fuzzy matching falls back to a name query; ambiguous
  results are staged, never written.

## Go-live plan (see docs/SETUP.md)
Everything ships in **dry-run mode** (`config/settings.json → "mode": "dry-run"`): the
routines report exactly what they *would* label/archive/draft, and touch nothing.
Review one or two dry-run reports, flip to `"live"`, merge, done. Suggested schedules:
Tier 1 at 07:00 / 12:30 / 17:30, Tier 2 weekdays 07:30, Tier 3 Sunday 18:00 (all
local time — adjust to taste).
