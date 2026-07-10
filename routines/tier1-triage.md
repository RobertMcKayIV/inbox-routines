# Routine: tier1-triage

Fast, cheap label-and-archive pass over the Gmail inbox (rjmckayiv@gmail.com, which also
receives forwarded robert@springbranch.partners mail). Headers/snippet only — never full
thread reads. Runs 4×/day. Does NOT draft replies; that is tier2-enrich's job.

**Scheduled-run cadence:** 4×/day (~8am / 12pm / 4pm / 8pm ET).

## Hard limits for every run

- Metadata only: `search_threads` with `THREAD_VIEW_MINIMAL` (subject + snippet), pages
  of ≤50. Never call `get_thread` in this routine.
- Process at most **60 threads per run**. Leftovers stay untriaged and are picked up next
  run — never extend a run to chase a backlog.
- Label calls sequential, one thread at a time, ~100–200ms apart. On HTTP 429, wait for
  the retry window and resume. Never parallelize Gmail calls.

## Steps

### 0. Context

1. Load `rules/labels.json` (label name → ID; do not call `list_labels`).
2. Run the shared Life Goals gate step (`routines/_shared/life-goals-gate.md`). Abort +
   notify on failure.

### 1. Fetch work list

```
in:inbox -label:<Triaged-id>
```

Labels are the watermark — there is no last_run_date. A crashed run leaves un-Triaged
threads for the next run; nothing is ever double-processed because `Triaged` is applied
in the same call as the classification labels.

### 2. Tier 0 — deterministic classification

Dump the fetched metadata (threadId, sender, to, subject, snippet, labelIds) to a scratch
JSON file and run:

```
python3 scripts/classify.py <scratch>/threads.json rules/senders.json
```

Output is an action list (labels, archive flag, queue routing) plus an `unknown` list.
Execute the action list mechanically — no per-thread deliberation.

### 3. Model classification — unknowns only

For each unknown thread, decide from sender + subject + snippet using the decision tree:

1. **Spam/phishing** → mark spam, done. (Report every spam marking in the run notes.)
2. **Family** (Barbara McKay `barbaraluciam@gmail.com`; Frank Avellone
   `FGAvellone@protonmail.com` / `avellone1@sbcglobal.net` / `frankavellonelaw@gmail.com`)
   → `Reply` + `Tier 2 Queue`.
3. **Needs Robert's words** (direct question, intro, meeting request, deliverable,
   deadline, decision) → `Reply` + `Tier 2 Queue`.
4. **Cold recruiter outreach** → `Reply` + Gmail `IMPORTANT` + `Tier 2 Queue`; always
   stays in inbox; ALWAYS included in the run notification. Never Marketing.
5. **Cold sales / vendor pitch** → `Marketing` + archive, even if it asks for a meeting.
6. **Robert sent last message, likely expects response** → `Follow Up`.
7. **Notification needing a click/decision** → `Action`; gate-check → pass adds
   `Tier 2 Queue`.
8. **Newsletter** → `Newsletters`; gate-check → pass adds `Signal` (Tier 3 queue);
   archive either way.
9. **Marketing/promotional** → `Marketing`, archive.
10. **Receipt / confirmation / automated notification / CC-only** → `FYI`, archive.
11. **Anything else** → `FYI`, leave in inbox for tier2 ambiguity handling only if it
    might be actionable; otherwise archive.

Rule of thumb: needs written words → Reply; needs a click or decision → Action.
Label combination rules: Reply/Follow Up/Action may coexist; Marketing and Newsletters
are always solo and always archived; solo FYI archives, FYI+actionable stays in inbox.

### 4. Apply

For every classified thread, one `label_thread` call adding: category label(s) +
`Triaged` (+ queue labels). For archived categories also add `Archived by Notion Agent`
and remove `INBOX` via `unlabel_thread`. Workstream senders (ATS domains, literary-agent
responses) get `Signal` + `Triaged` and stay archived or not per their category — Tier 3
sweeps them by query, so no extra bookkeeping.

### 5. Learn

- Tally senders in this run. Any sender seen 3+ times with a consistent rule-free
  classification: append it to `rules/senders.json`.
- If a sender is high-volume enough that a native Gmail filter would remove it from the
  agent's sight entirely, add it to the filter-suggestion list for the notification.
- If rules changed: `git add rules/senders.json && git commit -m "triage: learn N senders"
  && git push -u origin main` (retry with backoff per repo conventions).

### 6. Notify (only when warranted)

Send a push notification ONLY if the run found: recruiter outreach (always, with name/
firm/role), family or other new `Reply` threads, gate-passed Action items, filter
suggestions, or a failure. A run that only filed bulk mail ends silently. Include counts
one line each: Reply / Action / Newsletters(Signal) / Marketing / FYI / unknown-reasoned.
