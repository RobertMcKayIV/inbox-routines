# Routine: Intel Digest (Tier 3)

Weekly. Mines gate-passed newsletters for goal-relevant signal and processes workstream
status emails (literary agent responses, job-application ATS mail). Output is a digest —
a Notion page plus a notification. **No DB status writes without approval.**

**Caps: 15 newsletters, 20 workstream threads per run.** Newsletter bodies are read only
inside subagents (batches of ~5), never in the orchestrator.

## Steps

1. **Load context.** Read `routines/context.md`. Run the Life Goals query. On failure:
   abort + notify.

2. **Build queues.**
   - **Newsletters:** `search_threads` query `label:Label_118 -label:Label_122 newer_than:8d`
     (Newsletters, not Tier 3 Done), view MINIMAL. Apply the Life Goals gate on
     sender + subject only; discard failures (still stamp them `Tier 3 Done`). Cap 15
     gate-passed.
   - **Workstream (no gate — auto-pass):**
     - Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d -label:Label_122`
     - Jobs: `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward" OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d -label:Label_122`

3. **Workstream first, one subagent per thread** (full body read inside the subagent).
   Match deterministically with targeted Notion queries:
   - Literary: query Literary Agents where Status not in ('Passed','Signed','Decided Not
     to Submit'), match sender email/domain, then name. Status mapping: pass language →
     propose **Passed**; full or partial request → propose **Full Request** + ⚑ HIGH
     PRIORITY; bare acknowledgment → no change, Touchpoint only; anything needing a reply
     → surface in digest, no status proposal.
   - Jobs: query Job Applications where Status not in ('Hired','Declined','Rejected',
     'Ghosted','Missed Deadline','Decided Against'), match sender domain / company name.
     Form rejection → propose **Rejected**; interview/next round → propose **Interview** ⚑;
     offer → propose **Offer** ⚑ HIGH PRIORITY; "application received" → skip entirely.
   - No match → flag "unmatched workstream email" with suggested action.
   - **Proposals only** — write no status changes.

4. **Newsletters, subagents in batches of ~5.** Each subagent reads full bodies and
   extracts only items mapping to a specific active goal, as
   `{type: Person|Organization|Opportunity|Article|Event, what, whySignal → goal, action,
   source}`. Noise rules: no trendless deal news, no stats without an action path, nothing
   stale within a month. Empty extraction is a fine result.

5. **Stamp state.** Add `Tier 3 Done` (`Label_122`) to every processed thread (including
   gate-fails), sequentially.

6. **Publish digest.** Create a Notion page titled `Signal & Workstream Digest — <date>`
   (workstream section first: literary ⚑ flags at top, then jobs, then unmatched; then
   newsletter signal grouped by goal; then sources-reviewed/no-signal list). Include the
   proposed status updates as a checklist for approval.

7. **Report.** Notify with: any ⚑ HIGH PRIORITY items first (full requests, interviews,
   offers), count of proposed status updates awaiting approval, signal item count, and the
   digest page link. If both queues were empty: end silently.
