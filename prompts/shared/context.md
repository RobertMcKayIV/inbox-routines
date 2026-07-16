# Shared Context — Email Routine System

Every tier prompt starts by reading this file. It holds the invariants: identity,
label registry, priority context loader, rate discipline, and the failure/notification
protocol. Tier prompts only describe what differs between passes.

## Identity & accounts

- Single Gmail account: **rjmckayiv@gmail.com** (personal).
- **robert@springbranch.partners** (professional, sole prop "Springbranch Partners")
  is DNS-routed through ForwardEmail into the same Gmail inbox. A Gmail filter
  already applies the `Springbranch` label to that mail — trust the label; fallback
  signal is a `To:`/`Delivered-To:` header containing `@springbranch.partners`.
- Robert reviews everything before anything is *sent* or *written to CRM databases*.
  Drafts and labels are autonomous; sends and Notion CRM creates are not.

## Gmail label registry (IDs are stable — use directly, no list_labels needed)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied last, awaiting their response |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos/cold sales; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always solo, always archived |
| Springbranch | `Label_8279485846959165822` | Forwarded professional mail (applied by Gmail filter) |
| Triaged | `Label_123` | **State marker**: Tier 1 has processed this thread |
| Tier 2 Queue | `Label_124` | **Queue**: awaiting Tier 2 deep processing |
| Tier 2 Done | `Label_121` | Tier 2 has processed this thread |
| Signal | `Label_120` | **Queue**: gate-passed newsletter/workstream awaiting Tier 3 |
| Tier 3 Done | `Label_122` | Tier 3 has processed this thread |
| Archived by Notion Agent | `Label_116` | Audit marker on anything the agent archives (legacy name, kept) |

Labels are the **only state store**. There are no state files and no
`last_run_date`. A missed run costs nothing: work accumulates under the queue
queries and the next run picks it up, bounded by per-run caps.

- Archive = `unlabel_thread` removing `INBOX`. Always add `Label_116` first.
- If a needed label is ever missing, create it with `create_label`, then continue.
- **Never** use `apply_sensitive_thread_label` (spam/trash) in a scheduled run.
  Suspected spam/phishing: apply a `Suspected Spam` user label (create lazily),
  add `Label_116`, archive, and report it in the run notification.

## Label combination rules

- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived. If it genuinely
  needs an actionable label, it is not Marketing or a Newsletter.
- Solo FYI is archived. FYI + Action/Reply stays in the inbox — never archive it.
- `Triaged` goes on **every** thread Tier 1 touches, whatever else it gets.

## Priority Context Block (run at Step 0 of every tier)

One Notion query, no page reads. Query the Life Goals data source
(`collection://35f01712-9793-80d9-a30a-000b32d3c152`) with
`mcp__Notion__notion-query-data-sources`:

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render one line per domain, dated. **If this query fails, abort the run and send
a notification — never process email without priority context.**

### Hard gate (sender + subject only — never read bodies to gate)

Content maps to a goal → gate passes; record which goal. No mapping → gate fails:
label-and-archive only, no queues, no CRM writes. Mapping examples (judgment, not exhaustive):

- Climate tech / clean energy / grid → climate career goals
- Operator, CoS, COO roles; ATS mail → operator-role goal
- Fractional/consulting/VC-adjacent → Springbranch Partners
- Literary agents, publishing, noir/crime → querying/writing goals
- Civic orgs, DSA, local politics → civic engagement
- Family (see `rules/sender_rules.json`) → relationships (Maintenance: gate passes
  for contact/reply purposes, not for newsletter mining)

## Deterministic pre-classification

Load `rules/sender_rules.json` before classifying. If a sender matches a rule,
apply the rule's disposition **without further reasoning** — that is the point.
Exception: an otherwise-bulk sender whose subject clearly signals something
actionable (fraud alert, "action required", a real human replying) may be
upgraded to Action/Reply. Never downgrade a family rule.

Suggest additions to the rules file (and Gmail-native filters, the true zero-token
path) in the run report when a sender appears ≥3 times with uniform disposition.
Do not edit the rules file from a scheduled run; suggestions only.

## Gmail API discipline

- All Gmail tool calls strictly **sequential** — never parallel.
- Respect the per-run caps in each tier prompt; they are hard ceilings.
- On HTTP 429: wait for the indicated resume time, then continue where you left off.
- Prefer `search_threads` (returns sender/subject/snippet) over `get_thread`.
  Full thread reads happen only where a tier prompt explicitly says so.

## Failure & notification protocol

- Prerequisite failure (this repo unreadable, Gmail or Notion connector missing/
  erroring, Life Goals query fails) → send a notification saying the run could not
  proceed and why, then stop. Never guess your way through.
- Wrap every notification body in `<routine_summary>` tags; lead with the single
  most important sentence (it becomes the phone banner).
- **When to notify:** new Reply/Action items surfaced, drafts ready for review,
  suspected spam, staged CRM proposals, workstream flags (interview/offer/
  manuscript requests are always high priority), or any error/abort.
- **When to stay silent:** the run only archived bulk mail and nothing needs
  Robert. Silence is a feature.
