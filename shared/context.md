# Shared Context — Email Triage System

Load this file first in every routine run. It is the single source of truth for
accounts, labels, senders, gate rules, and API discipline.

## Accounts

- **Gmail account (only one):** `rjmckayiv@gmail.com`
- `robert@springbranch.partners` mail is **forwarded into this account** via
  ForwardEmail (the Google Workspace account is sunset). Springbranch mail is
  identified by `to:`/`deliveredto:` headers containing `@springbranch.partners`
  or by the `Springbranch` label (ideally applied by a Gmail filter).
- All legacy "two accounts, process sequentially" logic is obsolete. One account.

## Gmail label IDs (hardcoded — do NOT call list_labels unless a label is missing)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied, awaiting their response |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; solo FYI is archived |
| Marketing | `Label_114` | Promos/cold sales; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always solo, always archived |
| Springbranch | `Label_8279485846959165822` | Forwarded from robert@springbranch.partners |
| Archived by Notion Agent | `Label_116` | Audit marker for agent-archived threads (legacy name, keep) |
| Signal | `Label_120` | Gate-passed newsletter → Tier 3 queue |
| Triaged | `Label_123` | Tier 1 idempotency marker — thread has been triaged |
| Tier 2 Queue | `Label_124` | Gate-passed, awaiting Tier 2 deep processing |
| Tier 2 Done | `Label_121` | Tier 2 finished with this thread |
| Tier 3 Done | `Label_122` | Tier 3 finished with this thread |

Machine-readable copy incl. runtime-created IDs: `shared/labels.json`.

`search_threads` `label:` queries take **label IDs**, not names.
Archive = `unlabel_thread` removing `INBOX`. Spam = `label_thread` with `SPAM`.

## Label combination rules

- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived. If a thread
  genuinely needs an actionable label, it is not Marketing or a Newsletter.
- Solo FYI is archived. FYI + Action/Reply stays in the inbox.
- Triaged / Tier 2 Queue / Tier 2 Done / Tier 3 Done / Signal / Archived by
  Notion Agent are process markers, never categories; they coexist with anything.

## Known senders

- **Family (always Reply, flag for Tier 2, never CRM/Touchpoints):**
  - Barbara McKay — `barbaraluciam@gmail.com`
  - Frank Avellone — `FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`, `frankavellonelaw@gmail.com`
- **Cold recruiter outreach:** never Marketing, never archived. Label Reply +
  `IMPORTANT`, queue for Tier 2 draft.
- **Cold sales / vendor pitches:** Marketing + archive, even if they ask for a meeting.

## Priority Context (Life Goals hard gate)

Query fresh at the start of every run — goals change; never hardcode them:

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render as a compact one-line-per-domain Priority Context Block. **Hard gate:**
content that maps to no Active/Maintenance goal gets label-and-archive only —
no Tier 2 queue, no CRM writes, no newsletter mining. Gate decisions use
sender + subject only, never body reads. Maintenance goals pass the gate for
relationship/contact purposes but not for aggressive newsletter mining.
If the Life Goals query fails, abort the run and notify — never triage blind.

## Notion data sources

| DB | Collection |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

Match People by **targeted SQL, one sender at a time** (email exact-lowercase
first, then name). Never load the whole People DB into context.

## API discipline (Gmail)

- Label/unlabel calls are per-thread. Issue them in small batches of **≤3
  concurrent** (validated 2026-07-06), never more — the historical 429 storms
  came from ~60+ concurrent requests.
- `search_threads` pages of ≤50, `THREAD_VIEW_MINIMAL` for triage
  (subject+snippet), `METADATA_ONLY` for sweeps, `get_thread FULL_CONTENT`
  only in Tier 2/3 and only for threads that earned it.
- On HTTP 429: stop, wait for the indicated resume time, continue sequentially.
- Hard cap per run (see each tier's runbook). Leftovers are picked up next
  run by design — never blow the cap to "finish".

## Safety rails (all tiers)

- **Never send email.** Drafts only (`create_draft` with `replyToMessageId`).
- **Never create/modify People, Organizations, or status fields without
  Robert's confirmation.** Exception: Touchpoints for exact-email-matched
  existing People records may be logged automatically (never for family).
- Mark spam sparingly; always report it in the run notification.
- Notify (PushNotification) when a run produces something Robert must see:
  Reply items, drafts ready, proposals awaiting confirmation, spam marked,
  high-priority flags, or any abort/error. Stay silent on pure-bulk runs.

## Learning loop

Robert's feedback lands as edits to these repo files (git history = audit
trail). If a run repeatedly hits the same ambiguity, propose a specific runbook
edit in the notification rather than silently deviating.
