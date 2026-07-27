# Shared Context — Email Routines

Reference constants for all routines in this repo. Read this file first in every run.
If this file or the Life Goals query cannot be loaded, **abort the run and send a
notification** — never touch email without instructions and priority context.

## Account

- One mailbox: **rjmckayiv@gmail.com** (personal).
- **robert@springbranch.partners** (professional, sole prop Springbranch Partners) is an
  alias: its DNS mail routes through ForwardEmail into the same mailbox. Threads addressed
  to it carry (or should carry) the `Springbranch` label; fallback signal is
  `deliveredto:robert@springbranch.partners` / the To: header.
- Drafts replying on Springbranch threads must set the From alias to
  `robert@springbranch.partners`; everything else replies from `rjmckayiv@gmail.com`.

## Gmail labels (name → ID)

Search queries must use label **IDs** (`label:Label_123`), not names.

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their response |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos/cold sales; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always solo, archived |
| Springbranch | `Label_8279485846959165822` | Forwarded from robert@springbranch.partners |
| Triaged | `Label_123` | **State:** Tier 1 has processed this thread |
| Tier 2 Queue | `Label_124` | **State:** awaiting deep pass |
| Tier 2 Done | `Label_121` | **State:** deep pass finished |
| Tier 3 Done | `Label_122` | **State:** intel digest has mined this thread |
| Archived by Notion Agent | `Label_116` | Audit marker on anything a routine archives |
| Signal | `Label_120` | High-signal marker (used by intel digest) |

Label combination rules:
- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived — never combined with an
  actionable label. If it genuinely needs action, it isn't Marketing/Newsletter.
- Solo FYI is archived; FYI + (Action|Reply) stays in the inbox.
- To archive: remove the `INBOX` label (`unlabel_thread`) and add `Archived by Notion
  Agent`.

## Gmail API discipline

- **All Gmail mutations strictly sequential** — one call at a time, never parallel.
- On HTTP 429: stop, wait for the indicated resume time, continue sequentially.
- Respect the routine's per-run thread cap; report the remainder count instead of
  exceeding it.

## Life Goals gate (Priority Context)

At the start of every run, execute one Notion query (data source
`collection://35f01712-9793-80d9-a30a-000b32d3c152`):

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render as a compact one-line-per-domain Priority Context Block. Do not read goal pages.
Do not cache across runs.

**Hard gate:** content that cannot be mapped (by sender/domain/subject alone) to at least
one Active or Maintenance goal gets label-and-archive treatment only — no enrichment, no
mining, no DB writes. Maintenance goals pass the gate for contact enrichment but not for
newsletter mining. Record which goal triggered each pass.

Mapping hints (judgment, not exhaustive): climate tech / clean energy / MCJ → climate
career goals; operator/CoS roles → operator-role goal; fractional/consulting → Springbranch;
literary agents / publishing / noir-crime → literary goals; civic orgs / local politics →
civic goal; family senders → relationships.

## Family senders (always Reply + Tier 2 Queue, never CRM)

- Barbara McKay — `barbaraluciam@gmail.com`
- Frank Avellone — `FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`,
  `frankavellonelaw@gmail.com`

Never log Touchpoints for family threads.

## Notion data sources

| DB | Data source |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

## Autonomy boundaries (all routines)

- Never send email. Drafts only.
- Never create People/Organization records or change workstream statuses autonomously —
  stage them for approval in the run summary/digest.
- Touchpoints for **exact-match** existing People records may be logged autonomously.
- Spam marking allowed, always reported in the notification.
- Notify only when something needs Robert (see each routine's policy); healthy quiet runs
  are silent.
