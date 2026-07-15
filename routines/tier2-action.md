# Tier 2 — Action (scheduled 1×/day)

Deep pass over threads Tier 1 queued. Reads full content, drafts replies, enriches
contacts, logs Touchpoints, stages DB writes for approval. Safe to run unattended because
its outputs are inherently review-gated: drafts are never sent, and DB creates/updates
(beyond the narrow exceptions in conventions) wait for Robert's checkbox.

Load `routines/_conventions.md`, the Life Goals priority context, `context/drafting-voice.md`,
and `context/notion.md` first.

## Step 1 — Execute previously approved items

Fetch the [Pending Approvals page](https://app.notion.com/p/39e01712979381bcaa58de39782b74d0).
For every **checked** to-do under "Pending your approval": execute the write exactly as
described (create People/Organization records, apply workstream status updates, confirm
fuzzy matches), then move the line to "Executed" with today's date. Move unchecked items
older than 30 days to "Expired / declined". Uncheck nothing yourself.

## Step 2 — Fetch the queue

```
search_threads  query: "label:Label_124 -label:Label_121"  view: THREAD_VIEW_MINIMAL
```

Oldest first. **Cap: 12 threads per run.** Remainder waits for tomorrow (or a manual run).

## Step 3 — Build the People match map (once per run)

Per `context/notion.md`: pull all People rows (url, Name, Email, LinkedIn) with paginated
SQL, build email → row (primary), normalized-LinkedIn → row, lowercased-name → row maps.
Do not re-query People per thread.

## Step 4 — Process each thread, one at a time (never parallel)

For each queued thread:

1. **Read it**: `get_thread` full content.
2. **Reply-from**: thread has `Springbranch` label or was delivered to
   `@springbranch.partners` → the reply must go out as `robert@springbranch.partners`.
   The Gmail "reply from same address" setting handles this automatically for reply
   drafts; note the intended from-address in the run summary for spot-checking.
3. **Draft** (Reply-labeled threads): `create_draft` with `replyToMessageId` = newest
   inbound message, `to` = its sender explicitly. Voice and special-case rules (family,
   recruiters, intros, multi-participant threads) are in `context/drafting-voice.md`.
4. **Enrich** (gate-passed threads, real humans only — skip automated senders):
   - Exact match (email, then LinkedIn, then exact name) → fill blank Email/LinkedIn
     fields only (never overwrite), and log a Touchpoint per `context/notion.md`.
     Not for family threads — family stays out of the CRM.
   - Fuzzy name match (≥0.80 similarity) → stage "confirm match?" on the Approvals page.
   - No match + gate passed → stage a proposed People record (name, email, LinkedIn,
     role/title, organization from domain/signature) on the Approvals page; if the
     company is new, stage the Organization in the same item.
5. **Mark done**: apply `Tier 2 Done` (and remove nothing else).

## Step 5 — Reply hygiene (whole label, not just queue)

- `search_threads label:Label_8246006494034532062` (metadata view): remove `Reply` from
  threads where Robert sent the last message; if he likely awaits an answer there, apply
  `Follow Up` instead.
- Threads still Reply-labeled whose newest inbound message is >7 days old and have no
  draft: list them in the notification as **stale** (sender, subject, age). Never
  auto-demote them; Robert decides.

## Step 6 — Summary

```
Tier 2 run — [datetime]
Approved items executed: N | Threads processed: N of M queued
Drafts ready: [sender — subject — from-address — first line]
Touchpoints logged: N | Blank-fills: N
Staged for approval: N items (link to Approvals page)
Stale Reply threads: [list or none]
```

Always notify when drafts or staged approvals exist — that's the review handoff. Otherwise
follow the conventions policy.
