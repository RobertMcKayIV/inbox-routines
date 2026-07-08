# Tier 1 — Triage (scheduled, 3×/day)

Fast, cheap label-and-archive pass. **Metadata only — never fetch a thread body in
this routine.** Subject + sender + snippet decide everything; genuinely ambiguous
threads get FYI and stay for a human or Tier 2. No reply drafting here.

Read `CLAUDE.md` and `config/settings.json` first. Honor the mode gate.

## Step 0 — Setup (per run)
1. Load `config/settings.json` and `config/sender-rules.json`.
2. `list_labels` → name→ID map. Create any missing `Agent/*` labels (live mode only).
3. Load Priority Context (one Life Goals query per CLAUDE.md). Abort + notify on failure.

## Step 1 — Build the queue
Two searches, both `THREAD_VIEW_MINIMAL`:
1. **New threads:** `in:inbox -label:<Agent/Triaged id>` — take up to
   `tier1.max_threads_per_run`, oldest first (drain the backlog tail before it goes stale).
2. **Reactivated threads:** `in:inbox label:<Agent/Triaged id> is:unread newer_than:<tier1.reactivity_window>`
   — re-classify only if the new message plausibly changes the disposition (e.g. a
   Follow Up thread got an inbound reply → becomes Reply). Skip otherwise. These do
   not count against the cap.

If query 1 matched more threads than the cap, note the remainder as `backlog`.

## Step 2 — Deterministic pass
For each queued thread, match sender (and subject if the rule specifies) against
`sender-rules.json`, first match wins. Matched threads take the rule's disposition
verbatim — no judgment, no gate check (rules encode the decision already). Track
rule-hits for the report.

## Step 3 — Classify the remainder
Exactly one pass per thread, from metadata only, using this decision tree:
1. Clear spam/phishing → mark spam (sensitive-label tool), report it. Skip rest.
2. Needs Robert's written response (direct question, intro, meeting request,
   deliverable, deadline, decision) → **Reply** + queue for Tier 2.
   - **Cold sales/vendor pitch is NOT Reply** even when it asks for a meeting →
     **Marketing**, archive. Tells: SaaS/agency pitches, "loved your work" + discount.
   - **Cold recruiter outreach IS Reply**: also add Gmail `IMPORTANT`, queue for
     Tier 2, and list in a "Recruiter outreach" section of the report. Never archive.
3. Robert sent the last message and likely expects a response → **Follow Up**.
4. Notification needing a click/decision (approval, deadline, access request) →
   **Action**; queue for Tier 2 only if the hard gate passes.
5. Newsletter (recognizable sender, digest format, bulk) → **Newsletters**; hard gate:
   pass → also `Agent/Tier2` (feeds Tier 3), fail → nothing extra. Archive either way.
6. Marketing/promotional → **Marketing**, archive.
7. Automated notification, receipt, confirmation, analytics, CC-only → **FYI**, archive.
8. Anything else → **FYI**, keep in inbox only if it also earned an actionable label.

Reply vs Action tiebreak: needs words → Reply; needs a click or decision → Action.
Workstream signals (literary agent responses, ATS mail from greenhouse.io / lever.co /
workday / icims / taleo / jobvite / smartrecruiters) → label per tree AND add
`Agent/Tier2` so Tier 3 finds them; never archive interview/offer/full-request mail.

## Step 4 — Apply (live mode only)
Strictly sequentially, one thread at a time:
- Category labels + `Agent/Triaged` on every processed thread.
- Queue marker `Agent/Tier2` where flagged.
- Archives (Marketing, Newsletters, solo FYI): add `Agent/Archived`, remove `INBOX`.
- Never archive anything holding Reply / Follow Up / Action.

## Step 5 — Housekeeping (live mode, cheap)
Straggler sweep: `in:inbox label:<Marketing id> -label:<Agent/Archived id>` and same
for Newsletters — archive any stragglers (cap 10/run).

## Step 6 — Report & notify
Assemble the run summary: counts per label, archived count, Tier 2 queue additions
(sender | subject | triggering goal), recruiter outreach, spam marked, backlog size,
and **filter/rule suggestions** (any sender seen 3+ times this run with identical
disposition — suggest a sender-rule or, for pure bulk senders, a real Gmail filter).

Notify (PushNotification) only when at least one is true, else stay silent:
- `notify_on_clean_run` is true, or mode is dry-run (always notify, prefix `[DRY RUN]`)
- recruiter outreach found, spam marked, run failed/aborted
- backlog exceeds `tier1.backlog_alert_threshold` (recommend a Backlog Blitz)
