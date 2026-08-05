# Tier 1 — Triage (scheduled, 3–4×/day)

Fast, cheap label-and-archive pass. **Headers only — never fetch a full thread body in
this routine.** No drafts, no DB writes. Read `shared/labels.md` and
`shared/priority-context.md` first; load `rules/sender_rules.json`.

Hard cap: **40 threads per run.** No timestamps, no state files — the queue is defined by
labels alone, so interrupted or missed runs need no special handling.

## Step 1 — Fetch the queue

```
search_threads  query: "in:inbox -label:Label_123"  pageSize: 40  view: THREAD_VIEW_MINIMAL
```

If the result estimate exceeds 40, process the first 40 (newest first) and report the
remainder in the summary. Do not paginate past the cap.

## Step 2 — Classify each thread (sender + subject + snippet only)

1. **Rules first (no reasoning):** match sender against `sender_rules.json` →
   `family` → Reply + Tier 2 Queue, stays in inbox. `confirmed` → apply its label/archive.
   Only unmatched senders proceed to judgment.
2. **Spam/phishing** → `apply_sensitive_thread_label` SPAM; always list these in the summary.
3. **Needs Robert's words** (direct question, intro, meeting request, deliverable) →
   Reply + Tier 2 Queue.
4. **Cold recruiter outreach** (job/role/search) → Reply + IMPORTANT + Tier 2 Queue,
   stays in inbox, dedicated section in notification. Never Marketing.
5. **Cold sales / vendor pitch / promo** → Marketing, archive — even if it asks for a
   meeting.
6. **Robert sent the last message, likely awaiting response** → Follow Up.
7. **Needs a click/decision** → Action; run the hard gate: pass → also Tier 2 Queue.
8. **Newsletter** → Newsletters; run the hard gate: pass → also Signal. Archive either way.
9. **Automated / receipt / confirmation / CC-only** → FYI, archive.
10. **Genuinely ambiguous** → FYI, stays in inbox (rare; Tier 2 Queue only if gate passes).

When in doubt between Reply and Action: words → Reply, clicks → Action.

## Step 3 — Apply

Per thread, one `label_thread` call with all labels at once (category + `Label_123`
Triaged + `Label_116` if archiving + queue labels). Then `unlabel_thread ["INBOX"]` for
archived threads. Batches of ≤4 concurrent calls; on 429 wait ~30s and resume.

## Step 4 — Learn

- Unmatched sender that is clearly recurring bulk mail → append a rule to `proposed` in
  `rules/sender_rules.json` with evidence.
- Any sender (confirmed rule or not) hit 3+ times this run → add to
  `filter_suggestions_log` and mention a native Gmail filter in the notification.
- If the rules file changed: commit with message `tier1: propose rules (<date>)` and push.

## Step 5 — Report

Send a push notification **only if** at least one of: new Reply or gate-passed Action
items; recruiter outreach; anything marked spam; rule proposals needing a decision; or the
run failed/aborted. Lead with the actionable items (sender — subject). Include counts
(processed / archived / queued / remaining backlog) as the detail body.

Quiet run (only bulk mail, nothing actionable) → **no notification.** The transcript is
the log.
