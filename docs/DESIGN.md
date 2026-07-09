# Email Workflow Migration — Design

**Date:** 2026-07-09
**From:** Notion Custom Agent → Cowork skills (Tier 1 / Tier 2 / Newsletter Intel / Life Goals Loader)
**To:** Claude Code scheduled routines in always-on cloud sessions, instructions versioned in this repo

## 1. What was wrong, precisely

The Cowork iteration already solved the *instruction* problem — the monolith was split into a
cheap header-only pass, an expensive full-read pass, and a weekly intel pass, gated by a compact
Life Goals context block. What it never solved was the *execution* problem:

1. **Laptop-dependent scheduling.** Cowork scheduled runs silently skipped when the machine was
   off. Missed runs piled into backlogs.
2. **Time-window state.** Tier 1 keyed off `last_run_date` / `run_status` stored in a Notion
   table. After missed runs the window ballooned, and a single catch-up run tried to swallow the
   whole backlog → context overflow → failed run → even bigger window. The failure mode
   compounded itself.
3. **Ephemeral handoffs.** The `gate_passed` list lived only in the post-run chat summary. If
   Tier 2 didn't run in the same session, the handoff evaporated (the Tier 1 doc itself flags
   this as a known gap).
4. **Human-in-the-loop steps inside scheduled runs.** Multi-select polls and "confirm before
   proceeding" gates stall an unattended run.

## 2. What changed in the environment (and what it buys us)

- **Always-on cloud sessions.** Scheduled routines run regardless of any laptop. Missed-run
  backlog stops being the norm and becomes the rare exception.
- **One Gmail account.** The Google Workspace sole-prop account is sunset;
  `springbranch.partners` MX now points to ForwardEmail, which forwards to `rjmckayiv@gmail.com`.
  A Gmail filter already applies the `Springbranch` label to forwarded mail (verified live).
  All dual-account choreography — cross-account rate-limit juggling, sequential per-account
  passes — is deleted from the workflow.
- **MCP toolset.** Gmail/Notion access is through MCP tools, which are naturally sequential —
  the old "max 5 threads per call, never parallelize" guidance mostly dissolves into "one
  labeling call at a time," which is how the tools work anyway.
- **Ephemeral containers.** No local state survives between runs. This forces the single best
  design decision below.

## 3. Core design decisions

### D1 — State lives in Gmail labels, not in dates or files

The Cowork iteration was already converging here (the `Triaged`, `Tier 2 Queue`, `Tier 2 Done`,
`Tier 3 Done`, `Signal` labels all exist in the account). This design commits to it fully:

| Queue | Query |
|---|---|
| Tier 1 work | `in:inbox -label:Triaged` |
| Tier 2 work | `label:"Tier 2 Queue" -label:"Tier 2 Done"` |
| Tier 3 work | `label:Signal -label:"Tier 3 Done"` (+ time-boxed workstream searches) |

`last_run_date` and `run_status` are **gone**. Consequences:

- **Idempotent:** a crashed run leaves labels partially applied; the next run's query simply
  picks up whatever is still unlabeled. No aborted-run detection, no re-processing risk.
- **Backlog-proof:** the queue query returns the same work whether the last run was 3 hours or
  3 weeks ago. Volume control comes from per-run caps (D2), not window sizes.
- **Durable handoffs:** the `gate_passed` list is no longer a chat message; it is the
  `Tier 2 Queue` / `Signal` label on the thread itself. Tiers can run days apart in different
  sessions and nothing is lost.
- **Human-legible:** Robert can see and edit the queues directly in Gmail (drag a thread into
  `Tier 2 Queue` to force deep processing; remove `Triaged` to force re-triage).

### D2 — Per-run caps instead of time windows

Tier 1 processes at most **50 threads per run**; Tier 2 at most **8**; Tier 3 at most **15
newsletters**. If more work remains, the run says so in its summary and stops — the next
scheduled run continues. A 200-thread backlog is not a crisis requiring approval; it is four
Tier 1 runs (~one day at the normal cadence). This replaces the old "pause and confirm scope
with Robert" guardrail, which cannot work unattended.

### D3 — Deterministic-first, three layers deep

Token spend drops when judgment is reserved for mail that needs it:

1. **Layer 0 — native Gmail filters (zero tokens).** Recurring machine senders (Venmo receipts,
   USPS Informed Delivery, LinkedIn notifications…) should be filtered by Gmail itself:
   label + skip inbox. Tier 1 runs surface candidates (3+ hits from one sender) into its
   summary; confirmed ones go into `rules/filter-candidates.md` and Robert creates the filter
   (MCP cannot create filters). Over time this shrinks the judged set toward zero-cost.
2. **Layer 1 — `rules/senders.md` (mechanical).** Exact sender/domain → labels + action,
   applied without deliberation. Family senders, known ATS domains, known newsletter senders.
   The rules file is versioned, reviewable, and grows via the same learning loop.
3. **Layer 2 — model judgment.** Only the residual, and in Tier 1 only from headers
   (sender + subject + snippet — never a body read).

Note: "deterministic" here means data-driven prompting, not scripts — Gmail is reachable only
through MCP tools, which shell scripts can't call. Where real scripting *is* possible (Notion
People match-map in Tier 2), we dump query results to JSON and run actual Python for the
matching, which is cheaper and more reliable than in-context fuzzy matching.

### D4 — Three routines, not one

One mega-routine with self-managed context or spawned sub-sessions was considered and rejected:
the three passes want different cadences (hours / day / week), different budgets, and different
blast radii. Keeping them separate means a Tier 3 failure can never cost a Tier 1 run, and each
run's context stays small enough that sub-agent choreography is unnecessary. Sub-agents remain
an *option inside* Tier 2/3 if a single thread or newsletter is unusually heavy, but are not
load-bearing.

| Routine | Cadence | Budget guess / run | Daily total |
|---|---|---|---|
| Tier 1 triage | every 3h (8×/day) | ~20–40k tokens, ~2–5 min | ~150–300k |
| Tier 2 actioning | 1×/day (morning) | ~80–150k tokens | ~80–150k |
| Tier 3 intel | 1×/week (Sun eve) | ~150–250k tokens | ~25k amortized |

Gmail API pressure is trivial at these numbers: Tier 1 makes ~1 search call + ≤2 label calls
per thread, strictly sequential. The old 429 playbook survives only as "on 429, wait and
retry; never parallelize label operations."

### D5 — Unattended-mode adaptations (what replaces the human-in-the-loop steps)

- **Drafts are inherently safe.** The Gmail MCP tool can create drafts but cannot send.
  Tier 2 drafts freely; Robert reviews in Gmail.
- **Multi-participant reply-all question** → don't ask; draft to the primary sender only and
  note other participants in the draft-review notification.
- **Stale-Reply multi-select poll** → becomes a list in the notification; Robert answers in
  any interactive session.
- **Notion DB writes, tiered by risk:** Touchpoints on *exact-email-match* People records are
  logged automatically (low-risk, additive, reversible). Everything else — new People/Org
  records, fuzzy matches, workstream status changes — is **staged into the run notification**
  for confirmation in an interactive session. Nothing risky writes unattended.
- **Spam marking** → only obvious phishing; everything borderline is labeled Marketing instead.

### D6 — Notify only when it matters

Runs are silent when nothing actionable happened (a Tier 1 run that archived 12 promos does
not ping a phone). Notification triggers: new Reply-labeled threads, recruiter outreach,
family mail queued, drafts ready for review, staged DB writes awaiting confirmation, gate/API
failures, or backlog above cap. The notification (not the transcript) is the product of a run.

## 4. Alternatives considered

- **Make.com scenarios as Layer 0** (Make MCP is connected): could do sender-based
  label/archive with zero Claude tokens and richer logic than Gmail filters. Deferred — native
  filters cover the bulk, and one fewer system to babysit. Revisit if filter volume gets silly.
- **State in the repo (committed JSON/log per run):** rejected — push-per-run is noisy, racy
  across concurrent runs, and Gmail labels are strictly better (visible, editable, atomic per
  thread).
- **`last_run_date` kept as an optimization:** rejected — `-label:Triaged` on `in:inbox` is
  already cheap, and one state mechanism is better than two.

## 5. Bootstrap plan

1. **Merge this branch to `main`** (routines run from a clone of the default branch).
2. **Create three scheduled routines** with prompts pointing at the three runbooks
   (suggested: Tier 1 at 07:00/10:00/13:00/16:00/19:00/22:00 ET; Tier 2 at 07:30 ET daily;
   Tier 3 Sunday 18:00 ET).
3. **Backlog burn-down:** ~201 untriaged threads as of 2026-07-09. At 50/run, Tier 1 clears it
   in ~4 runs (day one). No special bootstrap session needed — that's the point of D1/D2.
   Expect day-one Tier 1 notifications to be chunky.
4. **First week = calibration:** watch label quality, tighten `rules/senders.md`, create the
   first batch of native Gmail filters from `rules/filter-candidates.md`.
5. **Mark the Notion instruction pages superseded** (pointer to this repo) so future edits land
   here.

## 6. Open questions / deferred

- **Draft From-address:** `create_draft` exposes no From field, so springbranch-alias replies
  can't be set programmatically. Mitigations: Gmail setting "reply from the same address the
  message was sent to," and drafts are always human-reviewed. Tier 2 flags springbranch
  threads in its notification so Robert checks the From picker.
- **Rule-file self-maintenance:** should Tier 1 be allowed to commit new sender rules to
  `main` itself? Deferred — proposals go in notifications for now; revisit once trust is
  established.
- **Staged-write inbox:** staged Notion writes currently live only in notifications. A
  "Pending Confirmations" Notion page (or DB) would make them durable and tickable. Good v2.
- **Tier 3 digest archival:** currently notification-only. Could also write each weekly digest
  to a Notion page for history.
- **`Notes` label (Label_119):** exists in the account, purpose unknown to this workflow —
  left untouched.
