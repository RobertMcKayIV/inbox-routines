# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly pass (Sunday evening) over two streams:
1. **Newsletters** — gate-filtered, goal-mapped signal extraction (read-only output).
2. **Workstream emails** — literary-agent responses and job-application ATS mail →
   proposed status updates (never written without confirmation).

**Schedule prompt:** `Read routines/tier3-newsletter-intel.md from the repo and execute it.`

## Hard limits

- Max **25 newsletters** read in full per run; prioritize gate-passed senders Tier 1
  recorded most recently. Workstream threads are typically few; read all matches.
- No Notion DB writes at all in this routine. Digest page creation is the only write.

## Step 0 — Load context

`rules/labels.yaml`, `rules/senders.yaml`, and the Life Goals Priority Context Block
(same query as Tier 1; abort + notify on failure).

## Step 1 — Build queues

**Newsletter queue:** `search_threads` →
`label:Label_118 label:Label_116 -label:Label_122 newer_than:7d`
(Newsletters, archived by agent, not yet Tier 3 Done). Apply the hard gate on
sender + subject before opening anything; discard failures (and mark them `Tier 3 Done`
so they never re-enter).

**Workstream queue** (14-day lookback, gate auto-passes):
- Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d -label:Label_122`
- Jobs: subject markers (application, candidacy, interview, "next steps", "moving forward",
  position) from ATS domains in `rules/senders.yaml` `workstream_ats`, `newer_than:14d -label:Label_122`

## Step 2A — Workstream first, one thread at a time (full read)

**Literary agents** — match sender email/domain/name against
`collection://734bb170-b247-48c0-9196-90432af742e9` (exclude Passed / Signed / Decided
Not to Submit). Status mapping (these are form emails — read carefully):
- "not the right fit" / "pass" / "won't be moving forward" / "wish you the best" → propose **Passed**
- full-manuscript request → propose **Full Request**, ⚑ HIGH PRIORITY flag
- partial request → propose **Full Request** too, ⚑ flag
- bare acknowledgment ("received your query") → no status change
- anything needing a reply → surface in digest, no auto-status
- no match → flag "unknown agent — possible new contact or misfiled submission"

**Job applications** — match sender domain / company name against
`collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` (exclude Hired / Declined / Rejected /
Ghosted / Missed Deadline / Decided Against):
- form rejection → propose **Rejected** (still counts — proposals include rejections)
- interview/scheduling language → propose **Interview**, ⚑ flag
- offer language → propose **Offer**, ⚑ HIGH PRIORITY
- "application received" acknowledgment → skip entirely (noise)
- no match → flag "unmatched application"

## Step 2B — Newsletters (gate-passed only, full read)

Extract ONLY items mapping to an active goal. Per item: Type (Person / Organization /
Opportunity / Article / Event), What (one sentence), Why-signal (which goal, why
actionable), Action (reach out / add to Media / check job board / attend / none yet),
Source (newsletter, date).

Noise — never extract: general trend news with no specific person/org to engage, stats
with no action path, anything stale within a month.

Mark each processed thread `Tier 3 Done` (Label_122) as you go.

## Step 3 — Publish the digest

Create a standalone private Notion page titled
`Signal & Workstream Digest — [date range]` with sections: LITERARY SUBMISSIONS (flags
first), JOB APPLICATIONS, unmatched workstream items, then NEWSLETTER SIGNAL grouped by
goal domain, then a short NO SIGNAL list with one-line reasons.

For every proposed status update, state it as a proposal: "Confirm and I'll write it."

## Step 4 — Notify

`<routine_summary>`: lead with the highest-priority item (full request > offer >
interview > rejection count > top signal item), then counts per section and the digest
page link. If both queues were empty and no signal was found, stay silent.
