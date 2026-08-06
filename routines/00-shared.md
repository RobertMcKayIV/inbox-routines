# Shared Conventions (read first from every routine)

These conventions apply to every routine in this repo. Each routine file references this
one instead of repeating it.

## Account model

One Gmail account: **rjmckayiv@gmail.com**. Mail to **robert@springbranch.partners** is
forwarded in via ForwardEmail and carries the `Springbranch` label (applied by a Gmail
filter). There is no second account; never try to switch accounts.

**Reply-from rule:** if a thread has the `Springbranch` label or the `To:` header
contains `@springbranch.partners`, drafts reply from `robert@springbranch.partners`
(Gmail send-as alias). Otherwise from `rjmckayiv@gmail.com`.

## Label map (use IDs in searches; names when applying via lazy-create tools)

| Name | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their answer |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos/cold sales; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always solo, always archived |
| Springbranch | `Label_8279485846959165822` | Forwarded from robert@springbranch.partners |
| Archived by Notion Agent | `Label_116` | Audit marker for agent archives |
| Triaged | `Label_123` | **Idempotency anchor** — thread has been through triage |
| Tier 2 Queue | `Label_124` | **Durable queue** — awaiting deep pass |
| Tier 2 Done | `Label_121` | Deep pass completed |
| Tier 3 Done | `Label_122` | Intel pass consumed this thread |
| Signal | `Label_120` | Contains extracted goal-relevant signal |

Label combination rules (unchanged from the legacy agent):
- Reply / Follow Up / Action may coexist.
- Marketing and Newsletters are always solo and always archived.
- Solo FYI is archived; FYI + an actionable label stays in the inbox.
- `Archived by Notion Agent` and the workflow markers (`Triaged`, `Tier 2 Queue`, …)
  are process markers, not categories — they can coexist with anything.

## Priority context (hard gate)

At the start of every routine, run this single query against the Life Goals data source
(`collection://35f01712-9793-80d9-a30a-000b32d3c152`):

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render it as a compact one-line-per-domain block, dated. Do **not** read goal pages, and
do **not** reuse a block from a previous run — goal names drift.

**Hard gate:** content that can't be mapped (sender/domain/subject only — never read the
body to decide the gate) to at least one Active or Maintenance goal gets
label-and-archive treatment only: no enrichment, no queueing for deep work, no DB writes.
Maintenance goals pass the gate for relationship upkeep (Touchpoints, People updates)
but not for aggressive newsletter mining.

If the Life Goals query fails, **abort the run and send a failure notification**. Never
touch email without priority context loaded.

## Family senders (always high-signal, skip the gate)

- Barbara McKay — `barbaraluciam@gmail.com`
- Frank Avellone — `FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`,
  `frankavellonelaw@gmail.com`

Family threads: label `Reply` + `Tier 2 Queue`. Never log family Touchpoints to the CRM.

## Gmail API discipline

- **Never issue Gmail calls in parallel.** Sequential tool calls only.
- On HTTP 429: wait ~30s, retry once; if it persists, stop cleanly (label-based state
  means an interrupted run is safe) and mention it in the run's notification if one is
  sent.
- Metadata/minimal views wherever possible; full `get_thread` only where a routine
  explicitly calls for it.

## Safety rails (all routines)

- **Never send email.** Drafts only.
- **Never write to People / Organizations / Touchpoints / Literary Agents / Job
  Applications except where a routine explicitly allows it** (currently: Touchpoints for
  exact-email-match People in the deep pass, pending Robert's confirmation of that
  policy). Everything else is staged in the notification/digest for approval.
- **Mark as spam sparingly** (clear phishing only) and always report it.
- Cold recruiter outreach is never Marketing and never archived: label `Reply` +
  Gmail `IMPORTANT`, queue for deep pass, and call it out in the notification.
- Cold sales/vendor pitches are Marketing even when they ask for a meeting.

## Notification policy

Routines run unattended; the notification is the product. Send one when:
- a family email, recruiter outreach, or gate-passed Reply/Action item arrived (triage);
- drafts are ready for review (deep pass);
- the weekly digest is ready (intel);
- the run failed or aborted (any routine).

Stay silent when a run processes only junk — an "all quiet" ping costs attention.
Lead with the most actionable sentence; include enough detail to act without opening
the session.

## Learning loop

When a run notices a repeat sender (3+ occurrences, uniform type) that the model had to
classify, propose adding it to `rules/senders.yaml` in the notification — include the
exact YAML line so Robert can paste-merge it. High-volume offenders (daily blasts) should
instead be proposed as native Gmail filters (zero tokens); the MCP server can't create
filters, so list them for manual creation.
