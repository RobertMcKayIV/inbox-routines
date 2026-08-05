# Tier 3 — Newsletter Signal & Workstream Intelligence (scheduled, weekly, Sun evening)

Mines gate-passed newsletters for goal-relevant signal and sweeps workstream mail
(literary agent responses, job-application ATS mail). Digest goes out as the notification;
**DB status updates are proposed, never written without confirmation.**
Read `shared/labels.md` and `shared/priority-context.md` first.

## Step 1 — Build queues

**Newsletters:** `label:Label_120 -label:Label_122` (Signal minus Tier 3 Done), cap 15,
oldest first. These already passed the gate in Tier 1.

**Workstream (14-day lookback, gate exempt):**
```
(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d
```
```
from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d
```

## Step 2 — Workstream first (full reads, one at a time)

**Literary agents** — match sender against Literary Agents DB
(`collection://734bb170-b247-48c0-9196-90432af742e9`, exclude Status Passed / Signed /
Decided Not to Submit). Signal → proposed status: pass language → **Passed**; full or
partial request → **Full Request** + ⚑ HIGH PRIORITY at top of digest; bare
acknowledgment → no change; anything needing a reply → surface only. No match →
"unknown agent" flag.

**Job applications** — match sender domain/company against Job Applications DB
(`collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`, exclude terminal statuses).
Form rejection → **Rejected**; interview language → **Interview** ⚑; offer → **Offer**
⚑ HIGH PRIORITY; "application received" → skip entirely.

## Step 3 — Newsletters (fan out)

Spawn subagents, ~5 newsletters each; each returns only extracted items:
Type (Person/Org/Opportunity/Resource/Event) · What (one sentence) · Why (which goal,
why actionable not just interesting) · Action (reach out / check job board / attend /
none yet) · Source. Extract nothing that doesn't map to an Active/Maintenance goal; skip
general trend news, stats without an action path, anything stale.

## Step 4 — Mark and report

Apply `Label_122` (Tier 3 Done) to every processed Signal thread.

Notification = the digest: ⚑ flags first (full requests, interviews, offers), then
proposed status updates ("reply 'apply' or handle in a live session — nothing written
yet"), then newsletter signal grouped by goal, then unmatched workstream flags. Empty
week (no flags, no signal, no proposals) → no notification.
