# Backlog Burndown (temporary — disable when clean)

Nightly chunked cleanup of the accumulated backlog (~1,000 unread inbox threads as of
2026-08-07). Applies Tier 1 logic with an archive bias appropriate for old mail.
Deletes nothing, sends nothing, drafts nothing.

**Schedule prompt:** `Read routines/backlog-burndown.md from the repo and execute it.`

## Hard limits

- Max **100 threads** per run (2 pages × 50), oldest-available first if practical.
- Max **5** `get_thread` opens per run. When in doubt on old mail, prefer FYI + archive
  over opening the thread — anything archived stays searchable and labeled.
- Same sequential-mutation and no-spam/no-trash rules as Tier 1.

## Procedure

1. Load `rules/labels.yaml`, `rules/senders.yaml`, and the Life Goals Priority Context
   Block (abort + notify on failure).
2. `search_threads` → `in:inbox -label:Label_123 older_than:3d`, MINIMAL view, ≤2 pages.
   (Threads newer than 3 days belong to Tier 1 — don't double-handle.)
3. Classify per the Tier 1 decision tree, with these backlog adjustments:
   - **Bulk mail bias:** newsletters, marketing, receipts, notifications → label +
     `Archived by Notion Agent` + archive, regardless of unread status.
   - **Gate-passed newsletters older than 30 days:** archive without queueing — stale
     signal is noise per the Tier 3 rules.
   - **Tier 2 Queue only for items <30 days old.** Older genuine-human threads get
     `Reply` (kept in inbox) and a line in the summary's stale list instead — Robert
     decides whether months-old threads deserve drafts.
   - Family threads: `Reply` label, keep in inbox, no queueing (Tier 1/2 handle current
     family mail; old family threads just need to be visible).
4. Apply labels sequentially exactly as Tier 1 Step 4. Every processed thread gets
   `Triaged`.
5. Learning loop: backlog runs see the best filter-candidate data of any routine — append
   repeat bulk senders to `rules/senders.yaml` (`filter_candidates` with counts), commit,
   push with retries.

## Report

Notify every run (this routine exists to show progress):
`<routine_summary>` leading with "Backlog: N threads processed, M remaining (est.)",
then archived/kept counts, any genuinely-important old threads surfaced (recruiters,
real humans awaiting replies), and new filter candidates.

**Termination:** when Step 2 returns zero threads, notify "Backlog clear — disable the
backlog-burndown schedule" and recommend which filter candidates to turn into native
Gmail filters.
