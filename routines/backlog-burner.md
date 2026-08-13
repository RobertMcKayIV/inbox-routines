# Routine: Backlog Burner (temporary)

Identical to Tier 1 triage (`routines/tier1-triage.md`) with three overrides — follow that file for everything not listed here:

1. **Scope:** query `in:inbox is:unread -label:Label_123` (unread, untriaged), **oldest first**, cap `backlog.max_threads_per_run` (default 50). The read backlog stays untouched — this is about the ~1,100 unread pile.
2. **Notifications:** never notify per run. Exception: recruiter outreach or an unread thread from a real human that clearly still needs a reply — batch those into at most **one notification per day**. Everything else just gets filed.
3. **Self-termination:** when a run finds fewer than 5 matching threads, the backlog is drained — send one final notification with total counts across all burner runs (tallied from `state/runs.log`), and tell Robert this routine can be deleted (or delete it yourself via CronDelete if you have access to it).

Stale-thread judgment: for old threads, bias toward archive. A 3-month-old "needs reply" thread from a human still gets Reply + Tier 2 Queue, but old event invites, expired deadlines, and dated Action items are FYI/archive — the moment has passed.

Log lines use `backlog` instead of `tier1` as the routine name.
