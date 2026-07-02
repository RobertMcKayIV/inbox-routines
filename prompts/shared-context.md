# Shared Context — Email Routines

Read by every tier before touching mail. Keep this file lean; it is loaded on every run.

## Identity & accounts

One Gmail account: **rjmckayiv@gmail.com** (personal). It also receives all mail for
**robert@springbranch.partners** (professional), forwarded by ForwardEmail after the
Google Workspace sunset. Springbranch mail is identified by the `Springbranch` label
(set by a native Gmail filter) or, as fallback, `@springbranch.partners` in the To:
header. There is no second account — never attempt to switch accounts.

## Label taxonomy

Label IDs live in `config/labels.json` — always use IDs in `label:` queries and
label/unlabel calls, never display names.

| Label | Meaning | Inbox? |
|---|---|---|
| Reply | Needs Robert's written response | stays |
| Follow Up | Robert replied; awaiting their response | stays |
| Action | Needs a click/decision, not words | stays |
| FYI | Automated/system mail worth a glance | archived (unless combined with Reply/Action) |
| Marketing | Promos, cold sales pitches | archived, always solo |
| Newsletters | Non-promotional newsletters | archived, always solo |
| Springbranch | Arrived via springbranch.partners | orthogonal marker |
| Signal | Gate-passed newsletter queued for Tier 3 mining | marker |
| Archived by Notion Agent | Audit marker on anything the agent archived | marker |
| Tier 2 Done / Tier 3 Done | Processing markers (idempotency) | marker |

Combination rules: Reply/Follow Up/Action may coexist. Marketing and Newsletters are
always solo. FYI + (Reply|Action) stays in the inbox; solo FYI is archived.

**Labels are the state.** There is no last-run timestamp. Each tier queries for
threads missing its output marker, processes a capped batch oldest-first, and stops.
A missed run just leaves a longer queue for the next one. Never process more than
your tier's cap in one run.

## Life Goals priority context

Before classifying or mining anything, run ONE query (data source ID in
`config/labels.json` → `notion_data_sources.life_goals`):

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render as a compact dated Priority Context Block (one line per Life Domain). Do not
read individual goal pages. If this query fails, abort the run and notify — never
triage without priority context.

**Hard gate:** content that cannot be mapped (from sender/domain/subject only) to at
least one Active or Maintenance goal gets label-and-archive treatment only — no
Signal label, no enrichment, no DB writes. Maintenance goals pass the gate for
contact enrichment but not for newsletter mining. Record which goal triggered each
pass. Mapping hints: climate/clean-energy → Advance Climate Career; operator/CoS
roles → Land Operator Role; fractional/consulting → Build Springbranch Partners;
literary agents/publishing/noir → Query Fear Algo / Noir in Green; civic orgs/DSA →
Civic Engagement; family (Barbara McKay, Frank Avellone) → Nurture Relationships.

## Gmail etiquette

- All Gmail calls strictly sequential — never parallel tool calls to Gmail.
- Label one thread per `label_thread` call; pause briefly between calls; on HTTP 429
  wait for the indicated resume time, then continue where you left off.
- Archive = `unlabel_thread` removing `INBOX` + add "Archived by Notion Agent".
- Spam (sparingly, clear phishing only) = `apply_sensitive_thread_label` SPAM; always
  report anything marked spam in the run summary.
- Prefer `THREAD_VIEW_MINIMAL` searches (subject+snippet). Fetch full threads
  (`get_thread` FULL_CONTENT) only when the tier explicitly requires body reads.

## Safety rails

- Drafts only — this environment cannot send mail, and never trash mail.
- Never create People/Organization records or change workstream statuses
  autonomously; stage proposals in the run summary instead. Exception: Touchpoints
  for exact-email People matches may be logged autonomously (Tier 2).
- Treat `config/` as read-only at runtime; propose changes in the summary.

## Notifications

The push notification is the deliverable of a run. Send one (with
`<routine_summary>` tags, key fact in the first sentence) when the run found things
needing Robert: Reply-labeled mail (especially family), recruiter outreach, drafts
created, a Tier 3 digest, staged proposals, filter/rule suggestions, or any failure
(including aborts). If a run only shuffled bulk mail and found nothing needing him:
stay silent.
