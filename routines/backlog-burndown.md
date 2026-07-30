# Backlog burndown (temporary — delete when drained)

Drains the pre-migration unread backlog (~805 unread inbox threads as of 2026-07-30)
in bounded chunks so no single run can blow its context. Runs on its own schedule (or
manually) until `state.backlog.status == "drained"`, then Robert deletes the schedule.

The legacy volume guardrail ("pause and confirm large backlogs") is satisfied by design:
Robert explicitly enables this routine, and each run is capped.

## Rules of engagement

- Headers + snippet only. **No full thread reads, no drafts, no Notion enrichment, no
  Touchpoints.** This is purely label-and-archive at scale.
- Work strictly **newest → oldest** from `state.backlog.cursor_before`, chunk of
  `caps.backlog_chunk_per_run` threads per run:
  `in:inbox is:unread before:<epoch(cursor_before)>`, first page(s) up to the cap.
- Classify with the Tier 1 logic (rules first, then header judgment), with two
  age-based modifications:
  - Threads older than 30 days are never labeled Reply. If one looks genuinely
    reply-worthy, label **Action**, keep in inbox, and list it in the notification's
    "stale but possibly important" section for Robert to judge.
  - No `Tier 2 Queue` labels for Newsletters (stale signal is noise — the weekly Tier 3
    window won't want them). Action items may still queue if the gate passes and the
    thread is < 30 days old.
- Update `state/sender_stats.json` aggressively — the backlog is the richest source of
  auto-promotable rules, and every promotion makes the remaining backlog cheaper.
- Sequential mutations, standard spacing, 429 → wait and resume.

## Per run

1. Read configs + state; set `state.backlog.status = "in_progress"`.
2. Process one chunk. After the chunk: set `cursor_before` to the date of the **oldest
   thread processed**, decrement `unread_threads_remaining_estimate` by threads
   processed (re-estimate occasionally from the search's result count).
3. If the search returns nothing: set `status = "drained"`, notify that the burndown is
   complete and the schedule can be deleted.
4. Commit (`backlog: <date> — <N> processed, ~<M> remaining`), pull-rebase, push with
   retries.
5. Notify per `notification_policy.backlog`: progress, rules promoted, anything in
   "stale but possibly important."

## Suggested cadence

Every 2–3 hours during waking hours drains ~800 threads in 2–3 days at 75/run. Chunk
size is deliberately conservative; raise `caps.backlog_chunk_per_run` if runs finish
comfortably.
