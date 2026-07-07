# Tier 1 — Triage (header-only label & archive)

Read `runbooks/shared.md`, `config/labels.json`, `config/senders.yaml`, and
`config/priority-context.md` first. Never fetch a full thread body in this runbook.

**Hard cap: 50 threads per run.** Oldest first if you must choose.

## 1. Fetch the queue

```
search_threads  query: in:inbox -label:Triaged   view: THREAD_VIEW_MINIMAL   pageSize: 50
```

One page only. If a `nextPageToken` comes back, there's backlog — note it, don't fetch it.
Each result gives you sender, recipients, existing labels, subject, snippet. That is all you
get to use.

## 2. Classify each thread

First check `senders.yaml` — a match decides the thread with no further thought (subject to
the escape hatch noted in that file). Otherwise walk this tree, choosing category labels
(Reply / Follow Up / Action may coexist; Marketing / Newsletters / solo-FYI are solo):

1. Clear spam or phishing → `SPAM`, done (report it later).
2. Family sender (see senders.yaml) → **Reply** + **Tier 2 Queue** + `IMPORTANT`, stays in inbox.
3. Needs Robert to write words (direct question, intro, meeting request, deliverable,
   decision) → **Reply** + **Tier 2 Queue**, stays in inbox.
4. Cold recruiter outreach (job/role/search) → **Reply** + **Tier 2 Queue** + `IMPORTANT`,
   stays in inbox, and goes in the notification. Never Marketing, never archived.
5. Cold sales / vendor pitch / promo outreach — even if it asks for a meeting → **Marketing**,
   archive.
6. Robert sent the last message and awaits an answer → **Follow Up**, stays in inbox.
7. Notification needing a click or decision (approval, deadline, access) → **Action**, stays
   in inbox; add **Tier 2 Queue** only if the priority gate passes.
8. Newsletter (recognizable sender, digest format, bulk) → **Newsletters**; gate pass adds
   **Signal**; archive either way.
9. Receipt, confirmation, system alert, CC-only, everything else → **FYI**, archive.

When torn between Reply and Action: words → Reply, clicks → Action. If a thread already has
category labels from a prior pass (it resurfaced via a new message), just refresh: does the
new message change the category? Update labels accordingly; if it's a new inbound on a Reply
thread that's already `Tier 2 Done`, remove `Tier 2 Done` so Tier 2 revisits it.

## 3. Apply

Per thread, strictly sequential (see shared.md rate rules):
1. `label_thread` with the category label ID(s) + `Triaged` (+ `Tier 2 Queue` / `Signal` /
   `IMPORTANT` where applicable) — one call.
2. If archiving (Marketing, Newsletters, solo FYI): `label_thread` the Archived-marker
   (`Archived by Notion Agent`), then `unlabel_thread(["INBOX"])`.

Never archive anything carrying Reply, Follow Up, Action, or Tier 2 Queue.

## 4. Finish

- Tally what you did (counts per label, archived count, backlog remaining).
- Filter candidates: any sender hit 3+ times this run that isn't already in `senders.yaml` —
  add it to `senders.yaml`, commit with message `triage: add <sender> to deterministic rules`,
  and push. If it's high-volume enough to deserve a real Gmail filter, say so in a
  notification per the policy below.
- Notify ONLY if: recruiter outreach, clearly urgent/deadline items, anything marked SPAM,
  the backlog grew vs. what the queue search implied last section, or the run was blocked.
  Otherwise end silently — the labels are the record.
