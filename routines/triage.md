# Routine: Triage (Tier 1)

Fast label-and-archive pass. Headers only — never fetch full thread bodies in this
routine. No drafting. Target: complete in one small context window regardless of backlog.

**Cap: 40 threads per run.** Process newest-first (Gmail's natural order); report the
remainder.

## Steps

1. **Load context.** Read `routines/context.md`. Run the Life Goals query and build the
   Priority Context Block. On failure: abort + notify.

2. **Fetch queue.** `search_threads` with query `in:inbox -label:Label_123`
   (view MINIMAL, pageSize 50). Take up to 40 threads. Note the total-remaining estimate.

3. **Classify** each thread from sender + subject + snippet + existing labels only.
   If more than ~15 threads, delegate in batches of ~20 to classification subagents that
   receive only the metadata rows and return JSON verdicts
   (`{threadId, labels: [...], archive: bool, tier2: bool, gate_goal: string|null, spam: bool}`).
   Decision tree, first match wins:
   1. Clear spam/phishing → mark spam, done.
   2. Family sender (see context.md) → `Reply` + `Tier 2 Queue`.
   3. Needs Robert's words (direct question, intro, meeting request, deliverable,
      deadline, decision) → `Reply` + `Tier 2 Queue`.
      - **Cold sales/vendor/promo outreach is Marketing, not Reply**, even when it asks
        for a meeting.
      - **Cold recruiter outreach is always Reply** + Gmail `IMPORTANT` + `Tier 2 Queue`,
        never Marketing, never archived.
   4. Robert sent the last message and likely expects a response → `Follow Up`.
   5. Notification needing a click/decision → `Action`; if it passes the Life Goals gate
      (sender/subject only), also `Tier 2 Queue`.
   6. Newsletter → `Newsletters`, archive (gate-passed or not — the weekly intel digest
      finds candidates via the Newsletters label and re-applies the gate itself).
   7. Marketing/promotional → `Marketing`, archive.
   8. Automated notification, receipt, confirmation, analytics-only, CC'd-not-primary →
      `FYI`, archive.
   9. Anything else → `FYI`, keep in inbox only if paired with an actionable label.
   When torn between Reply and Action: words → Reply; clicks → Action.

4. **Apply labels — sequentially.** For each thread, one `label_thread` call with all its
   labels **plus `Triaged`** (`Label_123`); for archives, add `Archived by Notion Agent`
   (`Label_116`) and remove `INBOX`. One thread at a time, never parallel. On 429, wait
   and resume.

5. **Reply-label hygiene** (deterministic, metadata only): search
   `label:Label_8246006494034532062 in:inbox`, view METADATA_ONLY. For threads where the
   last message sender is Robert (rjmckayiv@gmail.com or robert@springbranch.partners),
   remove `Reply` and `Tier 2 Queue`; add `Follow Up`.

6. **Filter suggestions.** Any sender archived 3+ times this run → include exact Gmail
   filter criteria in the notification. Never create filters.

7. **Report.** Notify **only if** at least one of: new Reply threads, recruiter outreach,
   spam marked, ≥100 threads still un-triaged, or the run failed. The notification leads
   with Reply/recruiter items (sender + subject), then counts per label, remainder count,
   and filter suggestions. Otherwise end silently.
