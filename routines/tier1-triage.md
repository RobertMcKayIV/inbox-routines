# Tier 1 — Triage (label & archive)

Fast, cheap, header-only pass. Runs ~3×/day as a scheduled routine. Never reads full
thread bodies, never drafts, never writes to Notion (one read query only).

**First: load `shared/context.md` and `rules/senders.yaml` from this repo.** If either
cannot be loaded, abort and notify. Then run the Priority Context query per
`shared/context.md`.

## State model — read this before anything else

There are no timestamps, no run logs, no config to update. Gmail labels are the only
state:

- A thread with the **Triaged** label (`Label_123`) has been processed. Ignore it.
- Everything this run does is idempotent — re-labeling an already-labeled thread is a
  no-op, so an interrupted run needs no recovery. Just run again.
- Missed runs cannot corrupt anything; the untriaged set simply grows and is drained
  by the per-run cap over subsequent runs.

## Step 1 — Fetch

```
search_threads  query: "in:inbox -label:Label_123 newer_than:7d"
                view: THREAD_VIEW_MINIMAL   pageSize: 50
```

Process at most **50 threads per run**, newest first (the API's default order). If a
`nextPageToken` remains, do not follow it — leftover threads are next run's problem.
Mention the approximate leftover count in the notification only if it exceeds ~50
(a sign runs are falling behind).

Threads older than 7 days are deliberately out of scope; backlog drains are a separate
on-demand task (see README).

## Step 2 — Classify (headers only: sender, subject, snippet)

For each thread, in order:

1. **Deterministic rules first** — if the sender matches `rules/senders.yaml`, apply
   that rule's outcome. No judgment, no gate except where the rule says so.
2. **Spam/phishing** → `apply_sensitive_thread_label` SPAM. Always list these in the
   notification.
3. Otherwise, one label per the tree (multiple actionable labels allowed):
   - Needs Robert's written words (direct question, intro, meeting request, deliverable,
     deadline, decision) → **Reply** + **Tier 2 Queue**, stays in inbox.
   - Robert sent the last message and likely awaits an answer → **Follow Up**.
   - Needs a click/decision but no prose → **Action**; gate-pass → also **Tier 2 Queue**.
   - Recognizable newsletter/digest → **Newsletters**; run the gate; gate-pass → also
     **Signal**; archive either way.
   - Promo / cold sales / vendor pitch (even if it asks for a meeting) → **Marketing**,
     archive.
   - Automated notification, receipt, confirmation, CC-only → **FYI**; solo FYI →
     archive; FYI + actionable → keep in inbox.
   - Genuinely ambiguous from headers → **FYI**, keep in inbox, do not archive. (Tier 2
     is not allowed to guess either — ambiguity resolves toward leaving it visible.)
   - **Cold recruiter outreach** (job/role/search) → **Reply** + **Tier 2 Queue** +
     Gmail `IMPORTANT`, never Marketing, never archived; always a dedicated line in the
     notification.

When in doubt between Reply and Action: words → Reply, clicks → Action.

## Step 3 — Apply

For each thread, **sequentially** (never parallel — Gmail 429s on concurrent writes):

1. `label_thread` with the category label ID(s) + `Label_123` (Triaged) in one call.
2. If archiving: `label_thread` with `Label_116`, then `unlabel_thread` removing `INBOX`.

On a 429: wait ~30s, halve your pace, continue where you left off (idempotent).

## Step 4 — Reply resolution

Search `label:Label_8246006494034532062 in:inbox` (metadata view, one page). For threads
where the most recent message is from Robert (rjmckayiv@gmail.com or
robert@springbranch.partners): remove **Reply**, add **Follow Up**. Do not chase stale
Reply threads here — that is a human decision; if any Reply thread's newest inbound
message is >14 days old, list it once in the notification.

## Step 5 — Learning loop (filter suggestions)

Senders appearing 3+ times this run with uniform bulk content are filter candidates:

- If unambiguous automated bulk (no-reply addresses, ESP domains): append to the right
  section of `rules/senders.yaml`, commit with message `rules: add <sender> (<label>)`,
  and push. This makes future runs cheaper.
- If judgment-dependent (e.g. political campaigns): propose in the notification instead;
  also suggest a native Gmail filter when a sender is high-volume — filters cost zero
  tokens forever and are strictly better than rules here.

## Step 6 — Notify (or don't)

Send a notification **only if** at least one of: new Reply/Action items left in the
inbox, recruiter outreach, spam marked, stale Reply threads, backlog > 50, senders.yaml
proposals needing a decision, or an aborted/failed run. Format: lead with what needs
Robert (senders + subjects), then one compact count line, e.g.
`Processed 34: Reply 3 · Action 2 · Newsletters 6 (2→Signal) · Marketing 9 · FYI 14 · archived 27`.
A run that only shoveled bulk mail ends silent.
