# Tier 1 — Triage (scheduled, ~3x/day)

Fast label-and-archive pass over the Gmail inbox. Headers + snippet only — **never fetch
full thread bodies in this routine**. Applies deterministic rules first, LLM judgment
second, the Life Goals hard gate for queueing, and never drafts replies (Tier 2's job).

## Step 0 — Load context

1. Read `config/settings.json`, `config/rules.json`, `state/state.json`,
   `state/sender_stats.json`. All labels below refer to IDs in settings.
2. If `state.tier1.run_status == "in_progress"`: a prior run was interrupted. Keep the
   old cursor (it was not advanced), mention the recovery in the end-of-run report, and
   proceed — label application is idempotent.
3. Set `run_status = "in_progress"` in `state/state.json` (local edit; committed at the end).
4. **Priority Context Block**: query Notion Life Goals (one query, no page reads):
   `SELECT "Name", "Life Domain", "Status", url FROM "<notion_data_sources.life_goals>"
   WHERE "Status" IN ('Active', 'Maintenance') ORDER BY "Life Domain", "Name"` —
   condense to one line per domain, dated today.
   **If this query fails**: continue the run in degraded mode — rules + classification
   still work, but skip Step 3's gate entirely (apply no `Tier 2 Queue` labels for
   Newsletters/Action; Reply threads still get queued since they don't need the gate)
   and flag the degradation in the notification.

## Step 1 — Fetch new thread headers

Search: `in:inbox after:<epoch_seconds_of(state.tier1.last_run_cursor)>` with the
minimal view (subject, sender, snippet, labelIds). Paginate fully, but if the total
exceeds `caps.tier1_max_threads_per_run`, process only the **oldest** N and set the
new cursor to the timestamp of the newest thread actually processed (not "now"); if the
total exceeds `caps.tier1_backlog_alert_threshold`, also raise a backlog alert in the
notification recommending the burndown routine.

Skip any thread whose latest message is from Robert himself or that already carries
`Tier 2 Done`.

## Step 2 — Classify each thread (headers only)

**Rules first (no judgment):** if sender exactly matches `rules.senders` or its domain
suffix-matches `rules.domains`, apply that disposition and record a stats hit. Done.

**Family always outranks rules:** any sender in `settings.family_senders` → label
**Reply**, queue for Tier 2 (gate auto-passes as Nurture Relationships).

**Otherwise, one judgment from sender + subject + snippet**, using this tree:

1. Clear spam/phishing → mark spam, note in report. Use sparingly.
2. Thread requires Robert's response (direct question, meeting request, introduction,
   deliverable, deadline, decision) → **Reply**, queue for Tier 2.
   - **Cold recruiter outreach** (job/role/search) is always Reply + Gmail `IMPORTANT`,
     never Marketing, and gets a dedicated "Recruiter outreach" section in the report.
   - **Cold sales/vendor pitches** are NOT Reply even when they ask for a meeting →
     **Marketing**, archive.
3. Robert sent the last message and likely expects a response → **Follow Up**.
4. Notification requiring action (approval, deadline, access request) → **Action**;
   run the gate (Step 3) for Tier 2 queueing.
5. Newsletter (recognizable sender, digest format, bulk) → **Newsletters**; run the
   gate; archive either way.
6. Marketing/promotional → **Marketing**, archive. No gate.
7. Automated notification, receipt, confirmation, analytics, pure-CC → **FYI**, archive.
8. Anything else → **FYI**, keep in inbox only if genuinely ambiguous; else archive.

When torn between Reply and Action: words → Reply; clicks/decisions → Action.
Actionable labels (Reply/Follow Up/Action) may coexist; Marketing/Newsletters are always
solo; FYI+Action or FYI+Reply stays in the inbox un-archived.

## Step 3 — Life Goals hard gate (Newsletters and Action only)

Input: sender name, domain, subject — nothing else. Question: does it map to an Active
or Maintenance goal in the Priority Context Block?
- Pass → apply `Tier 2 Queue` label and record threadId → {goal, reason} in
  `state/queue-annotations.json`.
- Fail → no queue label. (Newsletters/FYI still archive.)

## Step 4 — Apply labels and archive

Sequentially, never in parallel, ~`caps.gmail_mutation_spacing_ms` between mutations:
- Apply category labels per thread (`label_thread`).
- For archived dispositions: also apply `Archived by Notion Agent`, then remove `INBOX`
  (`unlabel_thread`). Never archive a thread carrying Reply, Follow Up, or Action.
- On HTTP 429: stop, wait for the reset time, resume where you left off.

## Step 5 — Reply hygiene

1. Search `label:<Reply-ID> in:inbox` (IDs, not names). Remove the Reply label from
   threads where Robert sent the last message (leave `Follow Up` if he plausibly awaits
   a response).
2. List threads still Reply-labeled whose newest inbound message is older than
   `caps.stale_reply_age_days` days in the notification's "Stale Reply" section.
   **Never auto-demote them.** Robert requests drafts for the ones he cares about.

## Step 6 — Learning loop

Update `state/sender_stats.json` for every non-rule sender processed. Promote any sender
with ≥3 lifetime occurrences, one consistent passive disposition (FYI/Marketing/
Newsletters), and no `never_rule` exclusion into `config/rules.json` with
`"source": "auto"`. Separately, for senders with ≥5 hits, include a ready-to-paste Gmail
filter suggestion (e.g. `from:(x@y.com) → Skip Inbox, Apply label "Newsletters"`) in the
notification. Never create filters yourself.

## Step 7 — Finish

1. Advance `state.tier1.last_run_cursor` (per Step 1), set `run_status = "complete"`,
   stamp `last_run_completed`.
2. `git pull --rebase`, commit all state/config changes with message
   `tier1: <date> — <N> threads, <M> queued`, `git push -u origin <current branch>`
   (retry 4x with backoff on network failure).
3. Notify per `notification_policy.tier1`. Lead with what needs Robert (new Reply
   items, recruiter outreach, stale Reply list); include counts by label, promotions,
   filter suggestions, spam actions, and any degraded-mode or backlog warnings.
   If the run only archived bulk mail and nothing needs him: stay silent.
