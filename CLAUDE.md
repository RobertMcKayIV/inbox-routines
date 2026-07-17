# Email Routine — Shared Operating Context

Every session in this repo (scheduled or interactive) reads this first. The three
routines are in `routines/`. Design rationale: `DESIGN.md`.

## Accounts

- Single Gmail account: **rjmckayiv@gmail.com** (personal).
- **robert@springbranch.partners** (professional, sole-prop Springbranch Partners) is a
  DNS-level forward via ForwardEmail into the same inbox. A Gmail filter already applies
  the `Springbranch` label to that traffic — treat that label as the professional-mail
  signal. There is no second account; never try to connect one.

## Canonical labels (use these IDs — do not re-fetch unless an ID errors)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their response |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos/cold sales/fundraising asks; archived |
| Newsletters | `Label_118` | Non-promotional newsletters; archived |
| Springbranch | `Label_8279485846959165822` | Professional-address traffic (set by Gmail filter) |
| Triaged | `Label_123` | **Tier 1 idempotency marker** — thread has been triaged |
| Tier 2 Queue | `Label_124` | Awaiting Tier 2 deep processing |
| Tier 2 Done | `Label_121` | Tier 2 finished this thread |
| Signal | `Label_120` | Gate-passed newsletter awaiting Tier 3 |
| Tier 3 Done | `Label_122` | Tier 3 finished this thread |
| Archived by Notion Agent | `Label_116` | Audit marker applied whenever a routine archives |

"Archive" means: apply `Label_116`, then remove `INBOX` (unlabel_thread with `INBOX`).

### Label combination rules

- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived — if a thread genuinely
  needs an actionable label, it is not Marketing or a Newsletter.
- Solo FYI is archived. FYI + Reply/Action stays in the inbox, never archived.
- Never archive anything carrying Reply, Follow Up, or Action.
- When in doubt between Reply and Action: writing words → Reply; clicking/deciding → Action.

## Hard safety rails (all routines)

1. **Never send email.** Drafts only, always left unsent for review.
2. **Never delete anything.** Archive = remove INBOX label, nothing else.
3. **Spam label sparingly** (clear phishing/spam only, never recruiter outreach), and
   every spam marking is reported in that run's notification.
4. **No Notion CRM creates or status changes without confirmation** — stage proposals in
   `state/pending-crm.md` instead. The only autonomous Notion writes allowed: Touchpoint
   entries and fill-blank field updates for *exact email-match* People records (Tier 2/3),
   never for family threads.
5. Gmail calls are strictly sequential — never parallel label operations. On HTTP 429:
   wait ~30s, halve the remaining batch, continue; on a second 429, stop cleanly (label
   state makes resumption free next run).

## Priority context protocol

At the start of Tier 1/2/3 work, run this single query (nothing else — no page reads):

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Format it as the Priority Context Block (see `context/priority-context.md` for the current
snapshot and goal→topic mapping hints). If the result differs from the committed snapshot,
update the file in your end-of-run commit. If Notion is unreachable, use the committed
snapshot, note its age, and mention the fallback in any notification you send.

**Hard gate rule:** content that maps to no Active/Maintenance goal gets label-and-archive
treatment only — no Tier 2 queueing for Action items, no Signal queueing, no CRM work.
Gate decisions use sender + subject only, never body reads. Maintenance goals pass a
softer gate: contact/relationship enrichment yes, aggressive newsletter mining no.

## Deterministic-first rule

Before classifying any thread with judgment, check `rules/senders.yaml`. A matching rule
is applied verbatim with no further reasoning. Only unknown senders get model
classification. See that file's header for the schema and the learning-loop rule
(3+ consistent sightings → append a rule → include in end-of-run commit).

## Notification policy

Notify (PushNotification) only when something needs Robert:
- Tier 1: recruiter outreach, family email queued, apparent deadline/urgent item, spam
  marked, or the run failed / hit repeated 429s. Otherwise **silent** — the labeled inbox
  is the interface.
- Tier 2: always, when it processed anything — drafts ready is the deliverable. Include
  reply-from flags, staged CRM proposals, and stale-Reply list (>7 days, no draft).
- Tier 3: always — the weekly digest is the deliverable.
- Any routine: notify on failure to run (connector down, auth broken) rather than dying
  silently.

## Repo write conventions

End-of-run, best-effort (never block on git failures; Gmail labels are the real state):
- `state/state.json` — run stats (counts by label, backlog remaining).
- `rules/senders.yaml` — appended learned rules.
- `state/pending-crm.md` — staged CRM proposals awaiting Robert's confirmation.
- `context/priority-context.md` — refreshed snapshot when it changed.
Commit message: `run(tierN): <date> — <threads> threads, <rules added> rules`. If push
fails (race with another run), abandon the commit silently.
