# Shared Email Policy

Canonical rules used by both routines. Sourced from the Notion "Organize Email Inboxes"
agent instructions and Tier 1/Tier 2 skills; this file is now the single source of truth.

## Accounts

One Gmail account: **rjmckayiv@gmail.com**. Mail to **robert@springbranch.partners** is
forwarded into it by ForwardEmail and carries the `Springbranch` label (applied by a native
Gmail filter on `to:robert@springbranch.partners`). There is no second account; ignore any
cross-account logic in older docs.

## Labels (exact canonical names)

| Label | Meaning | Inbox? |
|---|---|---|
| `Reply` | Needs Robert's written response | keep |
| `Follow Up` | Robert replied; awaiting their response | keep |
| `Action` | No reply needed, but Robert must do/decide something | keep |
| `FYI` | Automated mail / alerts needing review only | archive if solo |
| `Marketing` | Ads, promos, cold sales | archive, always solo |
| `Newsletters` | Non-promotional newsletters | archive, always solo |
| `Springbranch` | Forwarded from robert@springbranch.partners | (filter-applied) |
| `Agent/Triaged` | Processing marker — thread has been through triage | n/a |
| `Agent/Archived` | Audit marker — archived by the agent | n/a |
| `Agent/Tier2 Done` | Draft/enrichment pass completed on this thread | n/a |

Combination rules:
- `Reply` / `Follow Up` / `Action` may coexist.
- `Marketing` and `Newsletters` are always solo and always archived — if a thread genuinely
  needs an actionable label, it is not Marketing or a Newsletter.
- Solo `FYI` → archive. `FYI` + actionable label → stays in inbox, not archived.
- `Agent/*` markers may coexist with anything.

## Classification decision tree (headers only: sender + subject + snippet)

1. Clear spam/phishing → mark spam, report in summary. Use sparingly.
2. Family sender (see below) → `Reply`, flag family, queue for Tier 2 draft.
3. Needs Robert's words (direct question, intro, meeting request, deliverable, deadline,
   decision) → `Reply`, queue for Tier 2.
4. Robert sent the last message and likely expects a response → `Follow Up`.
5. Notification requiring an action (approval, deadline, access request) → `Action`.
6. Newsletter (recognizable sender, digest format, bulk send) → `Newsletters`, archive.
7. Marketing / promo / **cold sales pitch** → `Marketing`, archive. A cold vendor asking
   for a meeting is still Marketing, not Reply. Tells: SaaS/agency/cleaning pitches,
   generic flattery + discount.
8. **Cold recruiter outreach** (job/role/search) → NEVER Marketing, never archived. Apply
   `Reply` + system `IMPORTANT`; queue for Tier 2 draft; list in a dedicated "Recruiter
   outreach" section of the run summary (name, firm, role, link).
9. Automated notification, receipt, confirmation, analytics, CC-only → `FYI`, archive.
10. Genuinely ambiguous from headers → `FYI`, keep in inbox (do not archive), note in
    summary. Tier 2 or Robert resolves it.

Rule of thumb: needs words → `Reply`; needs a click or decision → `Action`.

## Family senders (special handling)

- **Barbara McKay** — barbaraluciam@gmail.com
- **Frank Avellone** — FGAvellone@protonmail.com, avellone1@sbcglobal.net,
  frankavellonelaw@gmail.com

Draft guidance: warm, never dismissive, short. Make them feel heard; at most one gentle
redirect per reply away from rage-consumption toward civic action. Climate news →
enthusiasm, saved to reading list. Doomerism → acknowledge, pivot to solutions/local action.
Non-actionable outrage → brief agreement, note doom-scrolling is counterproductive, redirect
to what can be done. AI topics → Robert shares education/inequality concerns, is positive on
economic potential, opposes moratoria except as leverage for constructive concessions
(clean energy, demand response, grid investment). Never log family threads as Touchpoints.

## Drafting rules (Tier 2)

- Always set `to:` explicitly to the most recent inbound sender. Reply via
  `replyToMessageId` so threading is preserved.
- Tone: warm, direct, professional; match the incoming formality; concise — Robert is not
  verbose.
- Multi-participant threads: do NOT reply-all and do NOT guess. Draft to the primary sender
  only and flag "N other participants — expand to reply-all?" in the summary.
- Recruiter drafts: short, courteous, noncommittal. Thank them; ask compensation band and
  remote policy if absent; no call commitments.
- Intro/meeting requests: confirm interest or politely decline; if confirming, offer
  Calendly or ask availability.
- Springbranch threads (`Springbranch` label or To: contains `@springbranch.partners`):
  intended From is robert@springbranch.partners. The draft tool cannot set From — tag the
  draft's intended From in the run summary so Robert verifies before sending.
- **Never send. Drafts only.**

## Notion data sources (weekly intel routine only)

| Data | Collection URL |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

## Hard gate (Life Goals)

Content that cannot be mapped to a goal in `shared/priority-context.md` gets
label-and-archive only — no enrichment, no mining, no DB proposals. Gate evaluation uses
sender + subject only, one inference step, never a body read. Maintenance goals pass the
gate for relationship upkeep (Touchpoints) but not for aggressive newsletter mining.
