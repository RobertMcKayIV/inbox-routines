# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly. Two streams, processed separately. Digest-only output — **no DB writes without
confirmation ever**; proposed status updates go in the notification.

Read first: `shared/labels.md`, `shared/priority-context.md`.

## Caps

- Max **20 newsletters** and **15 workstream threads** per run.
- Bodies via `get_thread` PLAIN_TEXT, one at a time.

## Steps

1. **Load priority context** per `shared/priority-context.md`. On failure: abort + notify.
2. **Build queues:**
   - Newsletters: `search_threads` `label:Label_118 -label:Label_122 newer_than:8d`.
     Apply the Life Goals gate on sender + subject only; discard failures (mark them
     `Label_122` too so they aren't re-evaluated).
   - Workstream (no gate — auto-passes):
     - `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d`
     - `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward" OR subject:offer) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d`
     - Skip threads already labeled `Label_122` (Tier 3 Done).
3. **Workstream first, one thread at a time (full read):**
   - **Literary agents:** match sender email/domain/name against Literary Agents DB
     (`collection://734bb170-b247-48c0-9196-90432af742e9`, Status not in Passed/Signed/Decided
     Not to Submit). Signals: pass language ("not the right fit", "won't be moving forward")
     → propose **Passed**; full or partial manuscript request → propose **Full Request** +
     FLAG HIGH PRIORITY; bare acknowledgment → Touchpoint-only note; anything needing a reply
     → surface in digest, no status proposal. No match → "unknown agent" flag.
   - **Job applications:** match sender domain / company against Job Applications DB
     (`collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`, Status not terminal). Form
     rejection → propose **Rejected**; interview/next round → propose **Interview** + FLAG;
     offer → propose **Offer** + FLAG HIGH PRIORITY; "application received" → skip entirely.
     No match → "unmatched application" flag.
4. **Newsletters (gate-passed only, full read):** extract ONLY items mapping to an active
   goal — Type (Person/Org/Opportunity/Article/Event), what (one sentence), why it's signal
   (which goal), action (reach out / check job board / attend / none yet), source. Noise
   rules: no general trend news without a specific person/org to engage, no stats without an
   action path, nothing stale within a month. Apply `Label_120` (Signal) to threads that
   yielded items.
5. **Mark all processed threads** `Label_122` (Tier 3 Done).

## Finish

**Always notify** with the digest: workstream section first (lit submissions, job apps,
flags at top, unmatched list), then newsletter signal grouped by goal, then sources reviewed
with no signal (one line each). End with the proposed status updates as a checklist Robert
can confirm in a live session.
