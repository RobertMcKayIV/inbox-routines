# Email Triage Migration — Design

**Status:** Proposal v1 — built 2026-08-07 by a scheduled Claude Code session. Nothing is
scheduled or enabled yet; no email was modified while producing this design. Review, then
enable routines per the rollout plan at the bottom.

## 1. What broke before, and why this environment fixes it

The Cowork-era system (Tier 1 → Tier 2 → Tier 3 skills in Notion) had the right *shape* —
staged passes, a cheap header-only first pass, a Life Goals hard gate — but three
structural problems:

1. **Local scheduling.** Runs fired only when the laptop was on. Missed runs piled into
   backlogs, and backlogs blew up the context window of the next run.
2. **Ephemeral handoff.** The `gate_passed` list lived in a chat message. If Tier 2 didn't
   run in the same session, the handoff was lost.
3. **Token-expensive state.** `last_run_date` / `run_status` lived in a Notion page that had
   to be read and written every run, and the Tier 2 "match map" pulled the entire People
   database into context.

This environment changes the constraints:

- **Cloud scheduling.** Scheduled sessions run in Anthropic's cloud regardless of any local
  machine. The "laptop off" failure mode is gone.
- **Gmail labels as the state machine.** Labels are durable, per-thread, and idempotent.
  They replace both `last_run_date` (idempotency) and the `gate_passed` chat message
  (handoff): `Triaged` marks Tier-1-processed threads, `Tier 2 Queue` *is* the handoff,
  `Tier 2 Done` / `Tier 3 Done` close the loop. An aborted run needs no recovery logic —
  unprocessed threads simply still lack the label.
- **The repo as durable config.** Runbooks, deterministic sender rules, and label IDs live
  in git. Every scheduled run clones fresh, so config is always current, and runs can
  *push improvements back* (e.g. append newly observed bulk senders to the rules file) —
  the "learning loop" from the original instructions, made durable.
- **Notifications instead of chat.** Runs are unattended. Anything needing Robert goes out
  as a push notification / email summary; silence when nothing needs him.

## 2. Simplifications since the original instructions were written

- **One Gmail account.** The Google Workspace account is sunset; `robert@springbranch.partners`
  now forwards via ForwardEmail into `rjmckayiv@gmail.com`. All two-account logic
  (cross-account 429 recovery, sequential per-account passes) is deleted. The existing
  Gmail filter that applies the `Springbranch` label to forwarded mail is the only
  account-routing logic left — **keep that filter**.
- **The Gmail MCP shapes the design for us:**
  - `search_threads` (minimal view) returns sender + subject + snippet + labels for up to
    50 threads per call. Tier 1 classification needs **zero** per-thread fetches.
  - Archiving = `unlabel_thread` removing the `INBOX` system label.
  - `create_draft(replyToMessageId=…)` creates reply drafts; there is **no send tool**, so
    "never auto-send" is enforced by the platform, not just by instructions.
  - Spam/Trash require a separate sensitive-label tool. Policy: **never** auto-spam or
    auto-trash. Suspicious phishing gets flagged in the run summary instead.

## 3. Architecture: four token layers

The core cost principle: **push every classification down to the cheapest layer that can
make it.**

| Layer | Mechanism | Cost | Handles |
|---|---|---|---|
| 0 | **Gmail native filters** | zero tokens, zero API calls | Highest-volume repeat bulk senders (label + skip inbox at delivery time) |
| 1 | **`rules/senders.yaml` lookup** | ~zero reasoning | Known senders: family, ATS domains, recognized newsletters/marketing/FYI sources |
| 2 | **Snippet-level model triage** | cheap (no thread bodies) | Everything else in Tier 1's decision tree |
| 3 | **Full-thread reads** | expensive | Only Tier 2 (capped ≤15 threads/run) and Tier 3 (gate-passed newsletters only) |

Layer 0 grows over time: Tier 1 tracks repeat-archived senders and appends them as filter
candidates to `rules/senders.yaml`; Robert creates the actual Gmail filters (the MCP can't).
Recon of the last 14 days already suggests strong candidates — see the seeded
`filter_candidates` section of the rules file (political fundraising blasts, EV-charger
notifications, storefront promos account for a large share of raw volume).

## 4. The routines

Four schedules, each a thin prompt pointing at a runbook in this repo
("Read `routines/<name>.md` and execute it"):

| Routine | Cadence | Caps | Purpose |
|---|---|---|---|
| `tier1-triage` | 3×/day (7:15, 12:15, 17:15 ET) | 200 threads, ≤10 thread-opens | Label, gate, archive, queue for Tier 2. Snippet-only. |
| `tier2-actioning` | 1×/day (7:45 ET) | 15 threads | Full reads, reply drafts, contact enrichment proposals, Touchpoints. |
| `tier3-newsletter-intel` | Weekly (Sun 18:00 ET) | 25 newsletters | Signal digest + literary-agent / job-application workstream status proposals. |
| `backlog-burndown` | Nightly (23:30 ET) **until clean, then disable** | 100 threads | Chew through the ~1,000-unread backlog with archive-biased Tier 1 logic. |

Why separate routines instead of one mega-routine with subagents:

- **Failure isolation** — a Tier 2 draft problem can't stall basic labeling.
- **Different cadences** — triage wants 3×/day; drafting wants once; intel wants weekly.
- **Context budget** — each session starts fresh and small. The label-based queues mean no
  routine ever needs another routine's context, which was the root cause of the Cowork
  context-sprawl. Subagents remain available *inside* Tier 2 if a single thread is huge,
  but the caps make that rare.

## 5. Decisions and rationale

- **Labels over a state file.** A `state.json` in the repo was considered and rejected:
  concurrent runs would race on git pushes, and labels already encode per-thread state
  idempotently. The repo holds *config* (slow-changing, human-reviewed), not *state*.
- **Live Life Goals query every run.** One SQL query against the Life Goals data source
  (`collection://35f01712-9793-80d9-a30a-000b32d3c152`) per run, exactly as the Context
  Loader skill specified. It's a single cheap call and staleness would misfire the gate.
  If Notion is unreachable, Tier 1 aborts and notifies (per the original abort rule).
- **Per-sender People lookups instead of the bulk match map.** Tier 2 is capped at 15
  threads, so ≤15 targeted queries (email-first, then name) beat pulling the whole People
  DB into context. This deletes the old sandbox-Python match-map machinery and its main
  context-overflow risk.
- **Multi-participant threads: draft to the primary sender only, never reply-all.** The
  Cowork version paused to ask; unattended runs can't. Since drafts are never sent
  automatically, single-recipient is the safe default; the run summary flags threads where
  reply-all might be wanted.
- **Stale-Reply triage becomes a notification digest.** The old multi-select chat poll
  can't happen unattended. Tier 1 lists stale Reply threads (>7 days, no draft) in its
  summary; Robert replies to that session (or starts one) to commission drafts.
- **Recruiter cold outreach** keeps its special path: never Marketing, add `IMPORTANT` +
  `Reply` + `Tier 2 Queue`, dedicated section in the notification.
- **Family senders** (Barbara, Frank, the Avellone list) keep their special path: always
  `Reply` + Tier 2 queue with the warm-redirect drafting rules ported into the Tier 2
  runbook. No Touchpoints/CRM writes for family.
- **Notification policy = the routine contract.** Tier 1 notifies only when something
  needs Robert (Reply/recruiter items, errors, overflow); a run that only archived
  marketing is silent. Tier 2 always notifies (its output is drafts awaiting review).
  Tier 3 writes its digest to a Notion page and sends a short pointer notification.
- **DB writes stay gated.** Touchpoints for *exact* People matches are logged
  automatically (as before). New People/Organization records and workstream status
  changes are only ever *proposed* — in the notification and in the Tier 3 digest page —
  never written without confirmation.

## 6. Known limitations / open questions

1. **Draft From-address.** `create_draft` can't set the Springbranch alias as the From.
   Gmail's "reply from the same address the message was sent to" setting usually fixes
   this at review time; runbooks note the intended From in the run summary for
   `Springbranch`-labeled threads. Verify on the first few drafts.
2. **Gmail filters must be created manually.** The MCP has no filter API. The rules file
   accumulates candidates; creating them is a 2-minute manual step that pays back forever.
3. **Rate limits.** All label calls are sequential, one thread per call, ≤200 mutations
   per run. This is far below the concurrency ceiling that caused the old 429s; if one
   occurs anyway, the runbook says back off and resume — and labels make retry idempotent.
4. **Cowork/Notion agent overlap.** If the old Notion agent or Cowork schedules are still
   live anywhere, disable them before enabling these routines, or threads will be
   double-processed. The `Archived by Notion Agent` label is kept as-is (renaming 233
   threads isn't worth it); these routines apply the same label for continuity.
5. **`Tier 2 Queue` currently holds 5 threads** from the Cowork era — the first Tier 2 run
   will pick them up, which is probably desirable, but expect those in the first summary.

## 7. Rollout plan

1. **Robert reviews this design + runbooks.** Adjust rules/senders.yaml seeds to taste.
2. **Enable `tier1-triage`** (3×/day) alone for 2–3 days. Verify labels/archives look right.
3. **Enable `backlog-burndown`** nightly. ~10 nights clears the current backlog; it
   notifies when done and asks to be disabled.
4. **Enable `tier2-actioning`** daily once Tier 1 output is trusted.
5. **Enable `tier3-newsletter-intel`** weekly.
6. **Create the Layer-0 Gmail filters** from the first week's accumulated candidates.
7. **Sunset the Cowork schedules and the original Notion Custom Agent** (keep the Notion
   pages as documentation of record, or mark them superseded by this repo).
