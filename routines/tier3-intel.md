# Tier 3 — Newsletter Signal & Workstream Intelligence

Weekly pass (Sunday evening). Two streams, processed workstream-first:

1. **Workstream** — deterministic searches for literary-agent responses and job
   application (ATS) status emails, matched against their Notion DBs with fixed
   status-mapping rules.
2. **Newsletters** — goal-gated signal extraction from the `Signal` queue Tier 1
   built during the week.

Output: a dated Notion digest page + one push notification. **No status updates
are written to Notion DBs** — they are staged in the digest for Robert to approve
("apply the digest" in any session applies them).

## Hard rules

- Workstream before newsletters; flags (full request / interview / offer) go at
  the top of both the digest and the notification.
- One newsletter per subagent, sequential; bodies never enter the coordinator.
- Cap: 15 newsletters per run (excess keeps its `Signal` label for next week).
- Do NOT apply the goal gate to workstream emails — active submissions pass by
  definition.
- Write only: the digest page, and `Tier 3 Done` labels. Nothing else.

## Labels

Newsletter queue: `label:Label_120 -label:Label_122` (`Signal` minus `Tier 3
Done`). Stamp `Tier 3 Done` = `Label_122` on every processed newsletter thread.

## Notion sources

| DB | Data source |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

## Step 1 — Setup

Load the Priority Context Block (single Life Goals SQL query; abort → notify if it
fails AND the fallback file is missing — signal extraction is worthless without it).

## Step 2 — Workstream stream (deterministic)

Searches (metadata view first; full-read only matched candidates):

```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```

```
(subject:application OR subject:candidacy OR subject:"your application" OR subject:"moving forward" OR subject:"next steps" OR subject:interview OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

**Literary agents:** load open submissions (`Status NOT IN ('Passed', 'Signed',
'Decided Not to Submit')`), match sender email/domain, then name. Status mapping:

| Signal in email | Proposed status |
|---|---|
| "not the right fit", "pass", "not for us", "won't be moving forward", "wish you the best" | → Passed |
| full manuscript request | → Full Request ⚑ HIGH PRIORITY |
| partial / "first X pages" request | → Full Request ⚑ (used for partials too) |
| form acknowledgment of query | no change; note only |
| anything needing an actual reply | surface in digest; no status change |

**Job applications:** load open applications (`Status NOT IN ('Hired', 'Declined',
'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')`), match by sender
domain / company in subject. Mapping:

| Signal | Proposed status |
|---|---|
| form rejection ("other candidates", "not moving forward") | → Rejected |
| interview / next round / scheduling | → Interview ⚑ |
| offer / "pleased to extend" | → Offer ⚑ HIGH PRIORITY |
| "application received" acknowledgment | skip entirely (noise) |

Unmatched workstream emails: flag in digest as possible new record or misfile.
Form rejections still get proposed updates — a rejection is a status change.

## Step 3 — Newsletter stream

For each thread in the `Signal` queue (cap 15): spawn a subagent with the Priority
Context Block that reads the full body and extracts ONLY items mapping to a
current goal, returning per item: Type (Person | Organization | Opportunity |
Article | Event), What (one sentence), Why-signal (which goal, why actionable),
Action (reach out / check job board / attend / add to reading list / none yet),
Source (newsletter, date). Noise rules: no trendpieces without a specific
person/org to engage, no stats without an action path, nothing stale within a
month. Zero items is a fine answer. Stamp `Tier 3 Done` after each.

## Step 4 — Digest + notify

Create a Notion page titled `Signal & Workstream Digest — [date range]` (workspace
private page): workstream updates first (flags on top, then proposed status
changes, then unmatched), then newsletter signal grouped by goal, then a one-line
"no signal" list of sources reviewed that produced nothing. End the page with:
"Reply 'apply the digest' in any Claude session to write the approved status
updates."

Send one push notification: lead with the highest flag (full request > offer >
interview), then counts and the digest page link. If the entire run produced
nothing (no workstream matches, no signal items), skip the page and the
notification both.
