# Tier 3 — Newsletter signal & workstream intelligence

Weekly pass. Two input streams processed separately: (1) workstream status
emails — literary agent responses and job-application ATS mail — matched
deterministically against Notion DBs; (2) gate-passed newsletters mined for
items mapping to active Life Goals. Output: a digest committed to `digests/`
and delivered via notification. **No DB status writes without staging** except
Touchpoint-style acknowledgment logging described below.

Label IDs: see `routines/tier1-triage.md`. Notion IDs: `docs/notion-ids.md`.
Caps: 20 newsletters, 30 workstream threads.

## Procedure

1. **Load context:** Priority Context Block (same query/cache logic as Tier 2,
   step 1). Load `state/tier3.json`.

2. **Build queues:**
   - **Workstream** (14-day lookback, no Life Goals gate — active submissions
     always qualify):
     - Literary: `(subject:query OR subject:submission OR subject:manuscript OR
       subject:"full request" OR subject:"partial request" OR
       subject:QueryManager) newer_than:14d -label:Label_122`
     - Jobs: ATS senders (greenhouse.io, lever.co, ashbyhq.com, workday,
       icims, taleo, jobvite, smartrecruiters, myworkdayjobs) with
       application-status subjects, `newer_than:14d -label:Label_122`
   - **Newsletters:** `label:Label_118 -label:Label_122 newer_than:7d`. Apply
     the hard gate on sender + subject only; discard failures (they are already
     archived; just mark `Tier 3 Done`).

3. **Workstream first, one thread at a time (full read via subagent):**
   - **Literary:** load open agents (`Status NOT IN ('Passed','Signed','Decided
     Not to Submit')` from Literary Agents DB); match sender email/domain, then
     name. Map signals: pass language → Passed; full request → Full Request
     (FLAG HIGH); partial request → Full Request (FLAG); bare acknowledgment →
     no change; anything needing a reply → surface only. Unmatched → flag as
     unknown agent.
   - **Jobs:** load open applications from Job Applications DB; match by domain
     against Companies relation or company name in subject. Signals: form
     rejection → Rejected; interview/next round → Interview (FLAG); offer →
     Offer (FLAG HIGH); "application received" → skip.
   - All proposed status changes go to `state/pending-approvals.json` under
     `workstream`. Do not write statuses to Notion.

4. **Newsletters via subagents (batches of ≤5):** each subagent reads full
   bodies and extracts only items mapping to a goal: `{type: Person|Org|
   Opportunity|Article|Event, what (1 sentence), why_signal (goal + why
   actionable), action, source, date}`. Noise rules: no general trend news
   without a specific person/org to engage, no stats without an action path,
   nothing stale within a month. Mark each processed thread `Tier 3 Done`.

5. **Digest:** assemble workstream-first digest (flags on top), then newsletter
   signal grouped by goal, then a one-line "no signal" list. Write to
   `digests/YYYY-MM-DD.md`, commit + push with state.

6. **Notify** with the flags (full/partial requests, interviews, offers) and
   top signal items; note staged status updates awaiting approval. Silent only
   if both queues were empty.
