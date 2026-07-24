# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly (Sunday evening). Two input streams, processed separately.
Digest output only; DB status updates are staged for confirmation.

**Caps: 10 newsletters + 15 workstream threads per run.**

## Steps

1. **Load context.** `context/priority-context.md` (refresh if stale).

2. **Workstream queue** (process FIRST, full body reads, no gate — active
   submissions pass automatically):
   - Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d`
   - Jobs: `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward" OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com OR ashbyhq.com) newer_than:14d`
   - Skip threads already labeled `Tier 3 Done`.

   **Literary matching** against `collection://734bb170-b247-48c0-9196-90432af742e9`
   (Status NOT IN ('Passed','Signed','Decided Not to Submit')), by sender
   email/domain, then name. Status mapping:
   - "not the right fit" / "pass" / "won't be moving forward" → propose **Passed**
   - full or partial manuscript request → propose **Full Request** ⚑ HIGH PRIORITY
   - form acknowledgment → no change, Touchpoint-style note only
   - anything needing a reply → surface in digest, no auto status

   **Job matching** against `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`
   (Status NOT IN ('Hired','Declined','Rejected','Ghosted','Missed Deadline','Decided Against')),
   by sender domain / company name. Mapping: form rejection → **Rejected**;
   interview/next round → **Interview** ⚑; offer → **Offer** ⚑ HIGH PRIORITY;
   "application received" → skip.

   Unmatched workstream email → flag in digest ("unknown agent / unmatched
   application — possible new record or misfiled").

3. **Newsletter queue:** `label:Label_120 -label:Label_122` (Signal,
   gate-passed at Tier 1), newest first up to cap. Read full body; extract ONLY
   items mapping to an active goal. Per item: Type (Person/Org/Opportunity/
   Article/Event), What (one sentence), Why signal (which goal), Action, Source.
   Noise (do not extract): trend news with no one to engage, stats with no
   action path, anything stale within a month.

4. **Mark processed:** add `Tier 3 Done` (Label_122) to every thread read.

5. **Digest:** workstream section first (⚑ flags at top), then newsletter
   signal grouped by goal, then no-signal list with one-line reasons. Save to
   `logs/`, commit and push.

## Notification policy

Notify with the digest summary whenever there are workstream status proposals
or extracted signal items — lead with any ⚑ HIGH PRIORITY (manuscript
requests, interviews, offers). Proposed DB updates wait for Robert's
confirmation. Silent if both queues were empty.
