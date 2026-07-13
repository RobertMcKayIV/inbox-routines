# Routine: Triage (Tier 1)

Fast label-and-archive pass. Headers and snippets only — **never fetch full
bodies in this routine.** No drafts. Runs 3×/day.

## 0. Load context

- Read `config/labels.yaml`, `config/rules.yaml`, `config/settings.yaml`.
- Read `context/priorities.md`; refresh per its procedure if older than
  `refresh_after_days`. Abort + notify only per its hard-stale rule.

## 1. Fetch the queue

```
search_threads  query: "in:inbox -label:Label_123"  pageSize: 50  view: THREAD_VIEW_MINIMAL
```

Paginate up to `triage_threads_per_run` (150) threads. Snippets returned by
search are the only content you use. If more threads remain beyond the cap,
note the remaining count for the notification and stop fetching.

There is no timestamp bookkeeping: the absent `Triaged` label IS the queue.
Re-running after any failure is safe — labeling is idempotent.

## 2. Classify each thread

**First** check `config/rules.yaml` (first match wins) — a hit applies the
listed labels mechanically, no reasoning.

Otherwise classify from sender + subject + snippet, exactly one primary path:

1. **Clear spam/phishing** → `apply_sensitive_thread_label` SPAM. Use sparingly;
   always list in the notification. Never spam cold recruiter outreach.
2. **Needs Robert's words** (direct question, intro, meeting request,
   deliverable, deadline, decision) → `Reply` + `Tier 2 Queue`.
3. **Cold recruiter outreach** (job/role/search) → `Reply` + `IMPORTANT` +
   `Tier 2 Queue`. Never Marketing, never archive. Dedicated notification section.
4. **Robert sent the last message, likely expects a response** → `Follow Up`.
5. **Notification needing a click/decision** → `Action`; if it maps to a goal
   (gate check, below) also `Tier 2 Queue`.
6. **Newsletter** → `Newsletters`; gate check: pass → also `Signal`; archive
   either way.
7. **Marketing / cold sales / promos** → `Marketing`, archive. A cold vendor
   pitch asking for a meeting is still Marketing, not Reply.
8. **Automated receipt/confirmation/notification/CC-only** → `FYI`, archive.
9. **Ambiguous** → `FYI`, leave in inbox (deep pass or Robert will see it).

Rule of thumb: needs words → Reply; needs a click/decision → Action.

**Gate check** (Newsletters, Action, borderline Reply): does sender/domain/subject
map to a goal in the Priority Context Block? Pass → add `Signal` (newsletters)
or `Tier 2 Queue` (actionable). Fail → category label only.

## 3. Apply labels and archive

For every thread: category label(s) + state label(s) + `Triaged` (Label_123).

Archive set = `Marketing`, gate-failed or gate-passed `Newsletters`, solo `FYI`:
add `Archived by Notion Agent` (Label_116), then `unlabel_thread` INBOX.
Never archive anything carrying Reply, Follow Up, or Action.

Pacing: strictly sequential label calls, ~150ms apart, back off on 429.

## 4. Reply-hygiene sweep (cheap, metadata only)

```
search_threads  query: "label:Label_8246006494034532062 in:inbox"  view: THREAD_VIEW_MINIMAL
```

Remove the `Reply` label (and `Tier 2 Queue` if present) from threads where the
most recent message is from Robert. List Reply threads whose newest inbound
message is >7 days old with no draft in the notification as "stale — want a
draft?" — never auto-demote them.

## 5. Learning loop

Tally senders classified without a rules.yaml hit. Any sender at ≥3 with the
same outcome (check `git log`-tracked prior tallies is unnecessary — within-run
count is enough): append a rule to `config/rules.yaml`, commit to main
(`rules: promote <sender> after N consistent classifications`), push. Senders
already rules-matched ≥3 times this run are Gmail-filter candidates → suggest
in the notification (filters must be created manually; MCP has no filter API).

## 6. Notify

Follow `notifications.triage` policy in settings.yaml — stay silent on a quiet
run. When notifying, lead with what needs Robert (Reply senders/subjects,
recruiters), then counts by label, spam list, filter suggestions, and remaining
backlog if the cap was hit.
