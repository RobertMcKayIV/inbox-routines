# Email Triage Migration — Architecture

Migration of the Notion/Cowork email-triage workflow (Tier 1 → Tier 2 → Newsletter
Intel) to Claude Code scheduled routines running in the cloud. This doc is the
"reflect and ideate" output: what changed, options considered, and the
recommended design. The runnable routine prompts live in `routines/`.

Source instruction sets (Notion, "AI Agent Instructions & Skills" DB):

- Original monolith: *Organize Email Inboxes* (`35c01712-9793-8004-ad67-c129628f267e`)
- Tier 1: *Email Triage — Tier 1* (`37201712-9793-8135-957f-d32d7576805d`)
- Tier 2: *Email Triage — Tier 2* (`37201712-9793-8108-9eab-d33dd7ba2dce`)
- Tier 3: *Email Newsletters — Signal & Workstream Intelligence* (`37201712-9793-81de-a2f5-eb76e30238e1`)
- Context: *Life Goals Context Loader* (`37201712-9793-8149-ad89-d702c34e3f58`)

## What changed since those instructions were written

1. **Always-on runtime.** Cloud routines fire whether or not the laptop is on.
   The core failure mode that killed the Cowork setup — missed runs piling into
   a context-blowing backlog — is gone at the infrastructure level, and the
   design below removes it at the logic level too (see State model).
2. **One Gmail account, not two.** The Google Workspace account is sunset;
   `robert@springbranch.partners` now forwards via ForwardEmail into
   `rjmckayiv@gmail.com`. Verified live: forwarded mail arrives and a Gmail
   filter already applies the `Springbranch` label. All cross-account
   sequencing, "process personal then professional," and cross-account
   rate-limit interleaving logic is deleted. `Springbranch` label (or a
   `to:robert@springbranch.partners` header) still drives reply-from address
   selection.
3. **The label state machine already exists in Gmail.** `Triaged`,
   `Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`, `Signal` labels were created
   during the Cowork era. We adopt them as the *only* state store.
4. **No chat surface.** Scheduled routines run unattended. Everything the old
   flow confirmed in chat (multi-select polls, reply-all questions, DB-write
   confirmations) must move to one of three async review surfaces: Gmail
   drafts, a Notion staging page, or the push notification digest.

## Options considered

**A. One mega-routine.** Rejected — this is the original monolith with its
context sprawl; a single context doing header triage + full-thread reads +
Notion enrichment + newsletter mining is exactly what failed.

**B. Three routines mirroring the three tiers.** Workable, but Tier 2 as its
own schedule re-reads state to find its queue and runs even when the queue is
empty. It also splits one logical pipeline across two schedules that then need
coordination.

**C. Two routines + subagent fan-out (recommended).**

- **`triage`** (multiple times daily): Tier 1 inline — headers only, hard
  per-run cap — then spawns *fresh-context subagents* for Tier 2 work on
  whatever is in `Tier 2 Queue`. The orchestrator context stays small because
  full-thread reads and Notion matching happen inside subagents that are
  discarded after use.
- **`intel`** (weekly): Tier 3 newsletter mining + workstream (literary agent /
  ATS) status matching, also fanning out to subagents per batch.

C keeps each context bounded, runs Tier 2 exactly when there is work, and
needs only two schedules.

## State model: Gmail labels are the database

The Cowork design tracked `last_run_date` / `run_status` in a Notion page. That
is the fragile part: a missed run means a widening window; an interrupted run
means ambiguous state. Replace it entirely:

| State | Representation |
|---|---|
| "Tier 1 has processed this thread" | `Triaged` label (`Label_123`) |
| "Needs Tier 2 deep processing" | `Tier 2 Queue` label (`Label_124`) |
| "Tier 2 finished this thread" | `Tier 2 Done` (`Label_121`), queue label removed |
| "Tier 3 mined this newsletter" | `Tier 3 Done` (`Label_122`) |
| "Archived by automation" (audit) | `Archived by Notion Agent` (`Label_116`) |

Tier 1's fetch query is simply `in:inbox -label:Triaged` (newest first,
capped). No time window, no run-date bookkeeping, no aborted-run detection —
labels are idempotent, so a crashed run loses nothing and double-processing is
harmless. Backlogs cannot jam a run because every run takes at most one
capped bite; the queue drains across runs automatically.

The git repo holds only *code and configuration* (routine prompts, sender
rules, label-ID map) — never run state. The container is ephemeral; anything a
future run needs must be in Gmail labels or Notion.

## Token budget: deterministic-first, model-last

Per-email cost is cut in three descending layers:

1. **Gmail native filters (zero tokens).** High-volume repeat senders
   (newsletters, receipts, social) should graduate to real Gmail filters that
   label-and-archive on delivery. The triage routine's job is to keep
   *nominating* candidates (sender seen ≥3× with uniform type) in its digest;
   Robert creates the filter once and that sender never costs a token again.
2. **`rules/senders.yaml` (near-zero tokens).** A deterministic ruleset the
   routine consults before exercising any judgment: known sender/domain →
   label + archive decision, no snippet reasoning needed. Grows over time from
   the same nominations. This is the "make it more deterministic" lever — the
   model only classifies senders it has never seen.
3. **Model classification (headers only).** Unknown senders get
   subject + sender + snippet classification, per the Tier 1 decision tree.
   Full thread bodies are read **only** inside Tier 2 subagents, only for
   queued threads.

Other reductions vs. the original:

- Life Goals context stays one SQL query per run (the Context Loader pattern
  survives unchanged; collection IDs are pinned in `docs/notion-sources.md`
  so no Notion search is ever needed).
- The People match map is built per Tier 2 subagent batch, not per thread.
- Forward-duplicate collapse: messages delivered both to `rjmckayiv@gmail.com`
  and via the ForwardEmail forward (e.g., Wix booking notifications) are the
  same email twice; classify once, apply the same disposition to both.

## Rate limiting

The old \~60-concurrent-request ceiling and 429 playbook shrink to two rules,
kept in both routines: label operations are **sequential, ≤5 threads per
call**, and per-run volume is capped (default 40 threads for triage, 25
newsletters for intel). With 4 triage runs/day the steady-state volume is far
below any Gmail quota; the cap is what protects the burst case (backlog
burn-down). On any 429: stop the current batch, note progress in the digest,
and let the next scheduled run continue — labels make that free.

## Review surfaces (no chat, so:)

| Old chat interaction | New surface |
|---|---|
| Draft replies presented for review | **Gmail Drafts** — created but never sent; Robert reviews in Gmail itself |
| New People/Org record confirmation | **Notion staging page** ("Email Agent — Pending Approvals") — proposals appended, Robert approves by moving/deleting; plus digest mention |
| Stale-Reply multi-select poll | Listed in the notification digest with thread links; no auto-demotion (rule preserved) |
| Reply-all vs reply-to-sender question | Deterministic default: draft to most recent inbound sender only; note "N other participants" in the draft body top comment for Robert to adjust |
| Spam report, filter suggestions, run summary | **Push notification digest**, sent only when there is something actionable (silent runs stay silent) |

Touchpoint logging for **exact-match** existing People records remains
automatic (low-risk, reversible, matches the old spec). Creates and fuzzy
matches always stage.

## Cadence

- `triage`: 4×/day (e.g. 07:30, 11:30, 15:30, 19:30 America/Chicago).
  At 40 threads/run this is ≤160 classifications/day, mostly resolved by
  layers 1–2 at steady state.
- `intel`: weekly, Sunday evening.

## Backlog burn-down (first ~1 week)

Current reality: ~750 unread inbox threads, 43 `Reply`-labeled threads of
unknown freshness, 236 unread newsletters. No special mode needed: the same
capped `in:inbox -label:Triaged` loop drains it in ~5 days at 4 runs/day.
Two one-time notes in `routines/triage.md`:

- During burn-down, stale threads (>14 days old) get labels but **no Tier 2
  queueing and no drafts** — drafting replies to month-old mail without
  review is worse than useless. They appear in a "stale, labeled only" digest
  line instead.
- The first run executes the post-run archive audit from the original spec
  (labeled-Marketing/Newsletters stragglers still sitting in inbox).

## Open questions for Robert

1. **Cadence sign-off** — is 4×/day right, and which hours?
2. **Tier 2 autonomy** — comfortable with automatic Touchpoints on exact
   email matches, or stage those too?
3. **Staging page** — OK to create "Email Agent — Pending Approvals" in
   Notion, and where should it live?
4. **Gmail filters** — the fastest win available: standing filters for the
   obvious repeat senders (heatmap.news etc.). Want the routine to propose an
   initial batch from the current backlog on its first run?
5. **Sunset the Notion-side schedule** — once these routines are live, the
   Cowork/Notion agent schedules should be disabled so two agents aren't
   labeling the same inbox.
