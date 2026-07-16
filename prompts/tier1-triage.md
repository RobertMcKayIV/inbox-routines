# Tier 1 — Fast Triage (scheduled, ~3×/day)

Cheap label-and-archive pass over the Gmail inbox. Header/snippet only — **never
fetch full thread bodies in this pass**. Feeds the Tier 2 and Tier 3 queues via
labels. Does not draft replies, does not touch Notion CRM databases.

**Read `prompts/shared/context.md` and `rules/sender_rules.json` first.** Abort
per the failure protocol if either is unavailable.

## Hard caps (per run)

- Max **50 threads** classified (one `search_threads` page).
- If more remain, stop after 50 — the next run continues automatically. Include
  the remaining-estimate in the report if you notify.

## Step 0 — Priority context

Run the Life Goals query from shared context. Abort + notify on failure.

## Step 1 — Fetch the work set

```
mcp__Gmail__search_threads
  query: "in:inbox -label:Label_123"
  pageSize: 50
```

Default view already returns sender, subject, and snippet — that is all you get
and all you need. `resultCountEstimate` tells you the backlog size.

## Step 2 — Classify each thread

First check `rules/sender_rules.json` — a sender match decides immediately.
Otherwise walk this tree (sender + subject + snippet only):

1. **Suspected spam / phishing** → `Suspected Spam` handling per shared context.
2. **Family sender** (rules file) → `Reply` + `Tier 2 Queue`.
3. **Needs Robert's written response** (direct question, meeting request, intro,
   deliverable, deadline, decision) → `Reply` + `Tier 2 Queue`.
   - **Cold sales/vendor pitches are NOT Reply** even when they ask for a meeting
     → `Marketing`, archive.
   - **Cold recruiter outreach IS Reply** — also add Gmail `IMPORTANT`, queue for
     Tier 2, and call it out in the notification.
4. **Robert sent the last message** and likely awaits a response → `Follow Up`.
5. **Notification needing a click/decision** (approval, access request, deadline)
   → `Action`; if the hard gate passes, also `Tier 2 Queue`.
6. **Newsletter** → `Newsletters`; hard gate: pass → also `Signal` (Tier 3 queue);
   either way archive.
7. **Workstream mail** (literary agent response; ATS domain in rules file) →
   `FYI` + `Signal`, leave in inbox if it needs a reply (then also `Reply` +
   `Tier 2 Queue`), otherwise archive.
8. **Marketing / promotional** → `Marketing`, archive.
9. **Automated notification, receipt, confirmation, CC-only** → `FYI`, archive.
10. **Anything else / genuinely ambiguous** → `FYI`, leave in inbox, flag in report.

Reply vs Action tiebreak: needs words → Reply; needs a click or decision → Action.

## Step 3 — Apply labels & archive

Sequentially per thread: one `label_thread` call with **all** labels for that
thread at once (category + `Label_123` Triaged + any queue labels + `Label_116`
if archiving), then `unlabel_thread INBOX` if archiving. Never parallelize.

## Step 4 — Report

Tally: processed / per-label counts / archived / queued for Tier 2 / queued for
Signal / spam / backlog remaining. Note rules-file or Gmail-filter suggestions
(senders seen ≥3× with uniform disposition).

Notify per shared protocol — new Reply/Action/recruiter/spam items or errors
warrant a notification; a bulk-only run stays silent.
