# Backlog Burn-down (temporary — delete this routine when the queue is empty)

Same classification logic as Tier 1, without the recency window, with a larger cap.
Purpose: clear the accumulated inbox backlog incrementally without ever jamming a context
window. Runs a few times a day until done.

**Precondition (one-time, manual, ~2 minutes):** Robert bulk-archives ancient inventory in
the Gmail UI — search `in:inbox older_than:6m -label:Reply -label:Action -is:starred`,
select all, archive. Zero tokens; everything stays searchable. Until he confirms this
happened, restrict this routine to `newer_than:6m` so it never grinds through years-old mail.

## Caps

- Max **100 threads** per run, metadata only (search snippets — never a thread body).
- Lean hard on `rules/senders.tsv` and structural tells (bulk senders, no-reply addresses,
  receipts, notifications). When ambiguous, prefer FYI-leave-in-inbox over a wrong archive —
  Tier 1's ongoing runs and Robert's own review are the safety net.

## Steps

1. Load priority context per `shared/priority-context.md`.
2. `search_threads` `in:inbox -label:Label_123 newer_than:6m older_than:3d` (the `newer_than:3d`
   end is Tier 1's territory), pageSize 25, up to 4 pages. **Unread first** if the first pass
   returns mixed results: prefer query variant with `is:unread` until unread is exhausted.
3. Classify and label exactly per `routines/tier1-triage.md` step 3–4, including Triaged
   marking and archive rules. Family/recruiter/urgent still queue for Tier 2.
4. Track sender frequency across the run; propose Gmail filters / senders.tsv rows for
   anything seen 3+ times.

## Finish

Notify with: threads processed, remaining queue estimate (`in:inbox -label:Label_123` count
from a final 1-page probe), label counts, filter proposals. When the remaining queue hits
zero, say so prominently — that's the signal to delete this routine.
