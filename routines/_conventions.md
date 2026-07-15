# Shared conventions (load first, every routine)

## Identity

- Account: `rjmckayiv@gmail.com` (personal). Also receives `robert@springbranch.partners`
  (professional) via ForwardEmail; a Gmail filter already applies the `Springbranch` label
  to that mail. One account, one connector — there is no second Gmail account anymore.
- Family senders (special handling, see runbooks): Barbara McKay `barbaraluciam@gmail.com`;
  Frank Avellone `FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`,
  `frankavellonelaw@gmail.com`.

## Label IDs (canonical — pass IDs, not names, to Gmail tools)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied, awaiting their answer |
| Action | `Label_117` | Needs a click/decision, not words |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos, cold sales; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always solo, always archived |
| Springbranch | `Label_8279485846959165822` | Arrived via robert@springbranch.partners (filter-applied) |
| Archived by Notion Agent | `Label_116` | Audit marker on anything a routine archives |
| Triaged | `Label_123` | **State: Tier 1 has processed this thread** |
| Tier 2 Queue | `Label_124` | **State: queued for Tier 2 deep processing** |
| Tier 2 Done | `Label_121` | **State: Tier 2 finished this thread** |
| Tier 3 Done | `Label_122` | **State: Tier 3 mined this thread** |

If a label ID returns an error, re-run `list_labels` and use the current ID for the same
display name; flag the drift in your run summary.

Label combination rules: Reply/Follow Up/Action may coexist. Marketing and Newsletters are
always solo. FYI may pair with an actionable label — then the thread **stays in the inbox**.
Archive = `unlabel_thread` removing `INBOX`; always add `Archived by Notion Agent` when you
archive.

## State model

Gmail labels are the only queue state. Never rely on timestamps, session memory, or files
for "what's been processed." Re-running any routine is always safe: work is defined as
"threads matching the queue query," and finishing a thread always applies its state label
in the same step as the category labels.

## Rate limiting (Gmail)

- All label/archive/draft calls **sequential** within one agent. Never fire parallel Gmail
  writes from the same agent.
- At most **3 subagents** touching Gmail concurrently (keeps concurrent requests far below
  Gmail's ~60 cap).
- On HTTP 429: stop, wait for the indicated resume time (default 60s), continue where you
  left off. State labels make resumption trivial.
- Respect per-run caps in each runbook. Caps are the backpressure that keeps a backlog from
  jamming a context window — when the cap is hit, stop; the next scheduled run continues.

## Priority context (Life Goals)

Query live at the start of every run (never cache across sessions):

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render as a compact one-line-per-domain block. **Hard gate:** content that maps to no
Active/Maintenance goal gets label-and-archive treatment only — no Tier 2 queueing (except
Reply threads, which always queue), no enrichment, no mining. Maintenance goals pass the
gate for relationship/contact purposes but not for aggressive newsletter mining.

If the Life Goals query fails: continue in **label-only mode** (labeling is always safe),
skip all gate-dependent queueing, and say so in the run summary/notification.

## Notification policy

Send a push notification only when the run surfaced something Robert should see:
recruiter outreach, family mail needing a reply, gate-passed high-signal items, drafts
ready for review, pending approvals, spam marked, or a run failure/degraded mode.
A run that only shoveled promos into the archive ends **silently**. Lead the notification
with the single most actionable sentence.

## Safety rails (never override)

- Never send email. Drafts only.
- Never write to Notion databases except: Touchpoints for exact-matched existing People,
  blank-field fills on exact-matched People, and items Robert has explicitly checked on the
  [Pending Approvals page](https://app.notion.com/p/39e01712979381bcaa58de39782b74d0).
- Mark spam sparingly (clear spam/phishing only) and always report it.
- Never archive a thread carrying Reply, Follow Up, or Action.
- Cold recruiter outreach is never Marketing and never archived.
