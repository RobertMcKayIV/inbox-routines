# Tier 3 — Signal & Workstream Intelligence (scheduled weekly, Sunday evening)

Mines gate-passed newsletters for goal-relevant signal and processes workstream status
emails (literary agents, job-application ATS). Read `CLAUDE.md` first. Digest is the
deliverable; all DB status changes are staged, never written.

**Caps:** `MAX_NEWSLETTERS = 12`, `MAX_WORKSTREAM = 15` threads.

## Steps

1. **Context.** Priority-context query. Signal quality depends entirely on it — if Notion
   is down AND the committed snapshot is >30 days old, notify and abort.

2. **Queues.**
   - *Newsletter queue:* `search_threads` `label:Label_120 -label:Label_122` (Signal, not
     Tier 3 Done), minimal view. Re-check the hard gate on sender+subject; discard fails
     (they still get Tier 3 Done).
   - *Workstream queue* (deterministic searches, archived mail included by default;
     no gate — active submissions auto-pass):
     ```
     (subject:query OR subject:submission OR subject:manuscript OR subject:"full request"
      OR subject:"partial request" OR subject:QueryManager) newer_than:14d
     ```
     ```
     (subject:application OR subject:"your application" OR subject:interview OR
      subject:"next steps" OR subject:"moving forward" OR subject:position)
     from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR
      jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
     ```

3. **Workstream first, one thread at a time, full read.**
   - *Literary agents* — match sender email/domain/name against:
     ```sql
     SELECT url, "Name", "Status", "Email"
     FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
     WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
     ```
     Status mapping (form-email language): pass language ("not the right fit", "won't be
     moving forward", "wish you the best") → propose **Passed**; full or partial
     manuscript request → propose **Full Request** + ⚑ HIGH PRIORITY; bare query
     acknowledgment → no change, Touchpoint only; anything needing a reply → surface in
     digest, no status proposal. No match → "unknown agent" flag in digest.
   - *Job applications* — match sender domain / company in subject against:
     ```sql
     SELECT url, "Job Title", "Status"
     FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
     WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted',
                            'Missed Deadline', 'Decided Against')
     ```
     Form rejection → propose **Rejected**; interview/next-round → propose **Interview** ⚑;
     offer → propose **Offer** ⚑ HIGH PRIORITY; "application received" → skip entirely.
     No match → "unmatched application" flag.
   - All proposals go to `state/pending-crm.md`, not to Notion.

4. **Newsletters.** Full read of each gate-passed item. Extract ONLY items mapping to an
   Active goal (Maintenance goals: relationship-relevant items only). Per item: Type
   (Person|Org|Opportunity|Article|Event), What (one sentence), Why-signal (which goal,
   why actionable not just interesting), Action (reach out / check job board / attend /
   none yet), Source. Skip: trend news with no engageable person/org, stats with no action
   path, anything stale within a month. Mark each processed thread `Tier 3 Done`
   (Label_122).

5. **Digest + close out.** Write `reports/signal-YYYY-MM-DD.md`: workstream section first
   (literary ⚑ items at the very top), then newsletter signal grouped by goal, then
   no-signal list with one-line reasons. Commit with pending-crm.md and state.json.
   **Notify** (always): flags first (full requests, interviews, offers), then counts and
   top 3 signal items; note that proposals await "apply the pending CRM proposals."
