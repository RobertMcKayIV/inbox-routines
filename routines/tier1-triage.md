# Tier 1 — Email Triage (metadata-only label & archive pass)

Fast, cheap pass over the Gmail inbox. Uses sender + subject + snippet ONLY — never
fetch full thread bodies in this routine. Applies category labels, archives bulk
mail, and enqueues high-signal threads for Tier 2. Runs on a schedule several times
a day; safe to re-run at any time.

## Hard rules

- **Never read a thread body** (`get_thread`/`get_message`). Metadata only. If a
  thread is genuinely ambiguous from metadata, label `FYI`, stamp `Triaged`, leave
  it in the inbox, and move on — Tier 2 or Robert will catch it.
- **Never send email.** This routine creates no drafts and sends nothing.
- **Never parallelize Gmail calls.** All label/archive operations strictly
  sequential, one thread at a time.
- **Cap: 40 threads per run.** If the queue is larger, process the 40 oldest and
  report the remainder — the next run continues automatically.
- Label application is idempotent; when in doubt whether a thread was already
  processed, processing it again is safe.

## Label reference (name → Gmail label ID)

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied, awaiting their answer |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promos/cold sales; always archived |
| Newsletters | `Label_118` | Non-promotional newsletters; always archived |
| Springbranch | `Label_8279485846959165822` | Applied by existing Gmail filter — do not manage |
| Triaged | `Label_123` | **State: Tier 1 done.** Stamp on every processed thread |
| Tier 2 Queue | `Label_124` | **State: awaiting Tier 2 deep pass** |
| Signal | `Label_120` | **State: gate-passed newsletter awaiting Tier 3** |
| Archived by Notion Agent | `Label_116` | Audit marker on anything this routine archives |

Archive = `unlabel_thread` with system label `INBOX`.

## Step 1 — Priority context (one query)

Query Notion Life Goals — single SQL call, no page reads:

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Condense into a one-line-per-domain Priority Context Block. If the query fails,
fall back to `reference/priority-context-fallback.md`, note the fallback in the
end-of-run notification, and continue.

## Step 2 — Fetch the work queue

```
search_threads  query: "in:inbox -label:Label_123"  view: THREAD_VIEW_MINIMAL  pageSize: 50
```

Take up to 40 threads, oldest first (paginate if needed to find the oldest).

## Step 3 — Classify each thread (metadata only)

Apply the first matching rule:

1. **Clear spam/phishing** → note it for the run report; do NOT auto-mark spam from
   metadata alone — label `FYI` + `Triaged`, leave in inbox, list it in the
   notification for Robert to confirm.
2. **Family** — sender is Barbara McKay (`barbaraluciam@gmail.com`) or Frank
   Avellone (`FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`,
   `frankavellonelaw@gmail.com`) → `Reply` + `Tier 2 Queue`. Flag as family in the
   run report.
3. **Needs Robert's words** (direct question, meeting request, introduction,
   deliverable, deadline, decision from a real person) → `Reply` + `Tier 2 Queue`.
   *Exception — cold sales/vendor/agency pitch with no prior relationship:*
   `Marketing`, archive. A cold pitch asking for a meeting is still Marketing.
   *Exception — cold recruiter outreach (job/role/search):* `Reply` + `Tier 2
   Queue` + Gmail `IMPORTANT`; never Marketing, never archive; list under
   "Recruiter outreach" in the notification.
4. **Robert sent the last message and likely expects an answer** → `Follow Up`.
5. **Notification requiring an action** (approval, deadline, access request) →
   `Action`; if it maps to a goal in the Priority Context Block (sender/subject
   only), also `Tier 2 Queue`.
6. **Newsletter** (recognizable newsletter sender, digest format, bulk send) →
   `Newsletters`; if it maps to a goal → also `Signal`. Archive either way.
7. **Marketing/promotional** → `Marketing`, archive.
8. **Automated notification, receipt, confirmation, calendar noise, CC-only** →
   `FYI`, archive.
9. **Anything else** → `FYI`, leave in inbox.

Reply vs Action tiebreak: needs written words → Reply; needs a click/decision →
Action. Actionable labels may coexist; Marketing/Newsletters/solo-FYI are always
solo and always archived. Never archive anything labeled Reply, Follow Up, or
Action.

## Step 4 — Apply, sequentially

For each thread, in order: apply category label(s) + `Triaged` (+ `Tier 2 Queue` /
`Signal` where decided); if archiving, also apply `Archived by Notion Agent`
(`Label_116`) then `unlabel_thread` INBOX. One thread fully finished before the
next. On an HTTP 429: stop 60s, then continue where you left off.

## Step 5 — Reply-label hygiene (metadata only)

Search `label:Label_8246006494034532062 in:inbox` (cap 25). For any thread whose
most recent message was sent by Robert (`rjmckayiv@gmail.com` or
`robert@springbranch.partners`), remove `Reply` and `Tier 2 Queue`, add
`Follow Up`. Do not demote stale unanswered threads — just count them.

## Step 6 — Report (notify only when warranted)

Send a push notification ONLY if at least one of: family email, recruiter outreach,
a deadline/interview/offer-looking item, an error/fallback occurred, a
filter-suggestion sender hit 3+ occurrences this run, or suspected spam needs
confirmation. Lead with the most important item; include counts (processed /
remaining backlog / queued for Tier 2) and any filter suggestions.

If none of those: end silently. A clean routine run needs no notification.
