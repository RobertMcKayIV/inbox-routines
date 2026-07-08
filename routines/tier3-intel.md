# Tier 3 — Signal & Workstream Intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-mapped signal and maps workstream emails
(literary agents, job-application ATS) to proposed status updates. Digest output;
**no DB status writes without confirmation** — proposals only.

Read `CLAUDE.md` and `config/settings.json` first. Honor the mode gate.

## Step 0 — Setup
Settings, label map, Priority Context (abort + notify on failure).

## Step 1 — Build two queues
**Newsletter queue** (gate already passed in Tier 1):
`label:<Newsletters id> label:<Agent/Tier2 id> -label:<Agent/Tier2 Done id> newer_than:<tier3.newsletter_lookback>`
— cap `tier3.max_newsletters_per_run`, note anything dropped.

**Workstream queue** (no gate — active submissions pass automatically):
- Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:<tier3.workstream_lookback>`
- ATS: `(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:<tier3.workstream_lookback>`
- Plus any Tier 1 workstream-flagged threads still carrying `Agent/Tier2`.

## Step 2 — Workstream first (deterministic mapping)
Load open records once: Literary Agents (`notion.literary_agents_ds`) where Status NOT
IN ('Passed','Signed','Decided Not to Submit'); Job Applications
(`notion.job_applications_ds`) where Status NOT IN ('Hired','Declined','Rejected',
'Ghosted','Missed Deadline','Decided Against'). Read each workstream thread in full
(these are few — subagents only if >10) and match sender email/domain/name against
the open records.

Literary status mapping: "not the right fit"/"pass"/"won't be moving forward"/"wish
you the best" → **Passed**. "full manuscript"/"full request" → **Full Request** ⚑ HIGH
PRIORITY. Partial/"first X pages" → **Full Request** ⚑. Form acknowledgment → no
change, Touchpoint only. Anything needing a reply → surface in digest, no auto-update.

ATS mapping: form rejection → **Rejected**. "schedule"/"interview"/"next round" →
**Interview** ⚑. "offer"/"pleased to extend" → **Offer** ⚑ HIGH PRIORITY.
"application received" → skip entirely.

Unmatched workstream mail → digest as "unmatched — possible new record or misfiled."
All status changes are **proposed** in the digest, never written this run.

## Step 3 — Newsletters (subagent fan-out)
Batches of 3 newsletters per subagent, ≤2 concurrent. Each subagent reads full bodies
and returns ONLY extracted items mapping to an Active goal (Maintenance goals do not
justify newsletter mining):
`{type: Person|Organization|Opportunity|Article|Event, what (1 sentence), goal, why_actionable, action: reach out|add to Media|check job board|attend|none yet, source, date}`
Noise to drop: trend news with no engageable person/org, stats with no action path,
anything stale within a month. An empty result for a newsletter is a fine result.

## Step 4 — Digest & wrap-up
Assemble: WORKSTREAM UPDATES first (literary, then jobs, ⚑ items on top; unmatched
list), then NEWSLETTER SIGNAL grouped by goal, then sources reviewed with no signal.

Live mode: write the digest as a dated Notion page under `notion.digest_parent_page`
(if null, digest lives in the notification only); mark processed newsletter threads
`Agent/Tier2 Done`. **Always notify** with ⚑ items first and the Notion link;
close with "reply in a session to confirm status updates / adds and I'll write them."
Dry-run: full digest in notification, `[DRY RUN]` prefix, nothing written.
