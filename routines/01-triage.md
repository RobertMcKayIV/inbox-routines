# Routine 1 — Triage (Tier 1)

Cheap label-and-archive pass. **Headers only — never fetch a thread body in this
routine.** Suggested schedule: 3x/day (8am / 1pm / 6pm ET).

Read `routines/00-shared.md` first. Load the priority context (abort on failure).

## Step 1 — Fetch untriaged inbox threads

```
in:inbox -label:Label_123 newer_than:14d
```

Use `THREAD_VIEW_MINIMAL` (gives sender, subject, snippet — everything triage needs).
**Cap: 50 threads per run**, oldest first if paginating. More than 50 is a backlog;
process 50, mention the remainder count in the notification, and let the next run
continue. Never widen the fetch to "catch up" in one run.

`-label:Triaged` is the idempotency anchor: interrupted runs re-evaluate safely, and no
run-state needs to be written anywhere.

## Step 2 — Deterministic rules first

Load `rules/senders.yaml`. For each thread whose sender email or domain matches a rule,
apply the rule's label + archive action directly — no model judgment, no gate check
(rules encode the decision already). Track rule-hits for the run tally.

## Step 3 — Classify the residue

For threads no rule matched, classify from sender + subject + snippet only, one label
set per thread, using this decision tree:

1. Clear spam/phishing → mark spam, report in notification.
2. Family sender (see shared file) → `Reply` + `Tier 2 Queue`.
3. Needs Robert's written response (direct question, intro, meeting request,
   deliverable, deadline, decision) → `Reply`; gate-check; if gate passes or it's a real
   1:1 human email → also `Tier 2 Queue`.
4. Cold recruiter outreach → `Reply` + `IMPORTANT` + `Tier 2 Queue` (never Marketing).
5. Robert sent the last message and likely expects an answer → `Follow Up`.
6. Notification needing a click/decision → `Action`; gate-check; pass → `Tier 2 Queue`.
7. Newsletter → `Newsletters`; gate-check; **pass or fail it archives** (gate-passed
   ones are found by the intel routine via `label:Newsletters newer_than:7d`).
8. Marketing / promo / cold sales → `Marketing`, archive.
9. Automated notification, receipt, confirmation, CC-only → `FYI`, archive.
10. Genuinely ambiguous → `FYI`, keep in inbox, flag in notification.

When torn between Reply and Action: words → Reply; clicks → Action.

## Step 4 — Apply labels and archive

Sequentially, one thread at a time:
- apply the category label(s) + `Triaged` to every processed thread;
- for Marketing / Newsletters / solo-FYI: also apply `Archived by Notion Agent` and
  archive (remove from inbox).

## Step 5 — Reply hygiene (cheap, metadata only)

Search `label:Label_8246006494034532062 in:inbox` (cap 20). For threads where the most
recent message is from Robert: remove `Reply`, add `Follow Up` if he plausibly awaits an
answer. Never auto-demote stale Reply threads — list any Reply thread older than 7 days
with no draft in the notification instead.

## Step 6 — Notify (per shared policy)

Notify only if the run surfaced family mail, recruiter outreach, gate-passed
Reply/Action items, ambiguous threads, spam markings, a backlog remainder, or a failure.
Include: counts per label, the queued-for-deep-pass list (sender | subject | goal),
and any proposed `senders.yaml` additions (exact YAML lines).
