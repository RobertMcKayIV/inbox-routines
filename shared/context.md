# Shared Context — Email Routines

Load this file at the start of every tier run. It is the single source of truth for
accounts, labels, the priority gate, and drafting voice. The Notion "AI Agent
Instructions & Skills" pages are legacy — do not load them.

## Accounts

- **rjmckayiv@gmail.com** — the only connected Gmail account. Personal mail arrives here
  directly; professional mail to **robert@springbranch.partners** is forwarded here by
  ForwardEmail (the sole-prop Google Workspace account is sunset).
- Springbranch mail arrives pre-labeled **Springbranch** (a Gmail filter applies it — do
  not re-derive it).
- Drafted replies on Springbranch threads should go out as robert@springbranch.partners.
  Gmail's "reply from the same address the message was sent to" setting handles the From
  address; the draft tool does not need to (and cannot) set it.

## Canonical labels (use IDs, not names — search and label tools require IDs)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written reply. Stays in inbox. |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their response. |
| Action | `Label_117` | Needs a click/decision, not prose. Stays in inbox. |
| FYI | `Label_109` | Automated mail needing review only. Solo FYI → archive. |
| Marketing | `Label_114` | Promos, cold sales. Always solo, always archived. |
| Newsletters | `Label_118` | Non-promotional newsletters. Always solo, always archived. |
| Springbranch | `Label_8279485846959165822` | Applied automatically by Gmail filter. |
| Triaged | `Label_123` | **State marker**: Tier 1 has processed this thread. |
| Tier 2 Queue | `Label_124` | **Queue**: awaiting Tier 2 (drafts/enrichment). |
| Tier 2 Done | `Label_121` | Tier 2 has processed this thread. |
| Signal | `Label_120` | **Queue**: gate-passed newsletter awaiting Tier 3. |
| Tier 3 Done | `Label_122` | Tier 3 has processed this thread. |
| Archived by Notion Agent | `Label_116` | Audit marker applied whenever a routine archives. |

Label combination rules:

- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived — if a thread genuinely
  needs an actionable label, it is not Marketing or a Newsletter.
- Solo FYI is archived; FYI + (Action|Reply) stays in the inbox.
- "Archive" always means: apply `Label_116`, then remove `INBOX`. Never trash.

## Priority Context (the hard gate)

Run this one query at the start of every run (never cache across runs — goals drift):

```
notion-query-data-sources, SQL mode, data source collection://35f01712-9793-80d9-a30a-000b32d3c152
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render as a compact one-line-per-domain block. **If this query fails, abort the run and
send a notification** — never triage without the gate.

**Hard gate rule** (evaluated on sender + subject only, never body): content that does
not map to at least one Active/Maintenance goal fails the gate → label-and-archive only,
no queues, no DB writes. Maintenance goals pass the gate for relationship/contact
purposes but not for aggressive newsletter mining.

Family senders always map to Nurture Personal Relationships and always get **Reply**:

- Barbara McKay — `barbaraluciam@gmail.com`
- Frank Avellone — `FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`, `frankavellonelaw@gmail.com`

## Drafting voice (Tier 2 only)

- Warm, direct, professional; match the incoming formality; concise — Robert is not verbose.
- Set the `to` field explicitly to the most recent inbound sender. Use `replyToMessageId`.
- Multi-participant threads: draft to the primary sender only, and flag in the run
  notification that reply-all may be wanted — never silently reply-all.
- Never send. Drafts only.
- **Family (Barbara / Frank):** make them feel heard; one gentle redirect per reply max —
  away from rage-consumption, toward concrete civic/solution-oriented action. Climate
  news → enthusiasm; doomerism → pivot to solutions; AI → agrees on education/inequality
  concerns, positive on economic potential, opposed to moratoria except as leverage for
  constructive concessions.
- **Cold recruiters:** short, courteous, noncommittal — thank them, ask compensation band
  and remote policy if unstated, no call commitments.

## Notification etiquette

Every routine run ends silent unless there is something Robert would want on his phone:
new Reply/Action items, recruiter outreach, drafts ready for review, proposed DB
updates, or a run that could not complete. Use `<routine_summary>` tags; lead with the
single most important line. "Ran fine, nothing new" = no notification.
