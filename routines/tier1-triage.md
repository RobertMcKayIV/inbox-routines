# Tier 1 — Header-Only Triage

Fast, cheap label-and-archive pass. Runs 2–3× per day on a schedule.
Headers + snippet only — **never fetch full thread bodies in this routine.**
No drafting; that is Tier 2's job.

**Per-run cap: 50 threads.** Overflow stays queued (untriaged) for the next run.

## Steps

1. **Load context.** Read `rules/senders.yaml` and `context/priority-context.md`
   (refresh the snapshot first if >7 days old, per CLAUDE.md).

2. **Fetch queue.** `search_threads` with query `in:inbox -label:Label_123`,
   `THREAD_VIEW_MINIMAL`, pageSize 50. Process newest first, up to the cap.
   If the untriaged queue is >150 threads, note backlog size in the run report
   and recommend a backlog-blitz run — do not raise the cap.

3. **Classify each thread** (subject + sender + snippet only):
   1. Check `senders.yaml` first — a match decides the label with no reasoning.
      (`never_auto` entries always get model judgment.)
   2. Clear spam/phishing → `apply_sensitive_thread_label` (SPAM), report it, done.
   3. Family sender → **Reply** + Tier 2 Queue.
   4. Needs Robert's words (question, intro, meeting request, deliverable,
      deadline, decision) → **Reply** + Tier 2 Queue.
   5. Robert sent last message, likely awaiting response → **Follow Up**.
   6. Notification needing a click/decision → **Action**; add Tier 2 Queue only
      if the hard gate passes.
   7. Newsletter → **Newsletters**; if hard gate passes add **Signal**; archive
      either way.
   8. Marketing/promo (incl. cold sales pitches, even those asking for meetings)
      → **Marketing**, archive.
   9. Cold **recruiter** outreach → Reply + Gmail `IMPORTANT` + Tier 2 Queue.
      Never Marketing, never archived.
   10. Automated notification / receipt / confirmation / CC-only / anything else
      → **FYI**, archive (solo FYI only — FYI+Action/Reply stays in inbox).
   - Ambiguous even with snippet? → **FYI**, keep in inbox, add Tier 2 Queue.
   - Rule of thumb: needs written words → Reply; needs a click or decision → Action.

4. **Apply labels + archive.** Strictly sequential calls. For every processed
   thread add `Triaged` (Label_123). For archived threads: add
   `Archived by Notion Agent` (Label_116) then remove `INBOX`.

5. **Learning loop.** Any sender classified identically 3+ times across runs
   (check senders.yaml + this run): append to `senders.yaml`. Senders hit 3+
   times **this run alone** are Gmail-filter candidates — list them in the report.

6. **Finish.** Write a dated run report to `logs/` (counts per label, Tier 2
   queue adds, spam marked, filter candidates, backlog size). Commit and push
   rules/context/log changes.

## Notification policy

Notify only for: recruiter outreach, apparent urgent/deadline-today items,
family email that reads as urgent, run failure, or backlog >150. Routine
Reply/Action items surface through the inbox labels themselves — stay silent.
