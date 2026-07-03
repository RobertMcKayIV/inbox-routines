# Routine A — Inbox Triage

Scheduled 3×/day. Gmail-only: no Notion calls. Read `shared/policy.md` and
`shared/priority-context.md` first; they are the rulebook. Everything here is bounded —
never exceed a cap to "finish the job"; overflow belongs to the next run.

## Caps (hard)

| What | Cap |
|---|---|
| Tier 1 threads classified | 75 per run (pages of 25) |
| Tier 2 full reads + drafts | 8 per run |
| Family drafts | 1 per family member per run |
| Resolution checks (Reply/Follow Up re-scan) | 40 threads |

## Step 0 — Label map

`list_labels` once; build display-name → ID map. Ensure these exist (create if missing):
`Reply`, `Follow Up`, `Action`, `FYI`, `Marketing`, `Newsletters`, `Springbranch`,
`Agent/Triaged`, `Agent/Archived`, `Agent/Tier2 Done`. Search queries use label **IDs**.

## Step 1 — Tier 1: classify from headers

Work query, paged 25 at a time with `search_threads` + `THREAD_VIEW_MINIMAL`:

```
in:inbox -label:<Agent/Triaged id>
```

Per page, in order:
1. **Deterministic pass:** match each thread's sender against `config/senders.json`
   (address first, then domain). A hit fixes the label + action — no judgment needed.
2. **Judgment pass:** classify the rest with the decision tree in `shared/policy.md`,
   headers only. Never fetch a body in Tier 1.
3. **Apply, sequentially** (never parallel Gmail calls):
   - category label(s) via `label_thread`
   - archive cases (`Marketing`, `Newsletters`, solo `FYI`): also add `Agent/Archived`,
     then `unlabel_thread` INBOX
   - recruiter case: also add system `IMPORTANT`
   - every processed thread gets `Agent/Triaged` **in the same call as its category label**
     where possible — the marker is the commit point
4. Record tallies + Tier 2 queue entries (thread ID, sender, subject, reason), then discard
   the page's details before fetching the next page.

If 75 processed and the query still returns threads, stop and note the remainder count.

## Step 2 — Tier 2: drafts (bounded, via subagents)

Queue = Reply-labeled threads from Step 1 (family, recruiter, and direct-ask first), plus
any `label:Reply -label:<Agent/Tier2 Done id> in:inbox` stragglers from prior runs, capped
at 8 total.

Dispatch in batches of ~4 to subagents (Agent tool) so full thread bodies never enter this
context. Each subagent, per thread:
1. `get_thread` FULL_CONTENT.
2. Draft per `shared/policy.md` drafting rules; `create_draft` with `replyToMessageId` and
   explicit `to:`. Multi-participant → draft to primary sender only, flag it.
3. Add `Agent/Tier2 Done` label.
4. Return one line: sender | subject | intended From (gmail vs springbranch alias) |
   first sentence of draft | flags.

## Step 3 — Resolution sweep (headers only, cap 40)

- `label:<Reply id> in:inbox`: if the newest message is from Robert → remove `Reply`, add
  `Follow Up`.
- `label:<Follow Up id> in:inbox`: if the newest message is inbound → remove `Follow Up`,
  add `Reply` (and queue for next run's Tier 2 if it needs words).
- Stale Reply threads (newest inbound >7 days, no draft): never auto-demote; count them and
  list in the notification so Robert can handle interactively.

Use `search_threads` metadata for last-sender detection; only `get_thread` METADATA_ONLY
if genuinely ambiguous.

## Step 4 — Learn senders

Senders archived 3+ times this run (or seen across runs per `config/senders.json`
`candidates` section): promote into `senders.json` `rules`, and add to the notification as
native-Gmail-filter suggestions. Commit and push the change:

```
git add config/senders.json && git commit -m "triage: learn N senders" && git push -u origin <branch>
```

If push fails (race with another run), discard — next run will re-learn.

## Step 5 — Report

Assemble the run summary (tallies per label, drafts list with intended From, recruiter
section, spam list, remainder count, stale-Reply count, filter suggestions).

**Notify (PushNotification) only if** any of: drafts created, recruiter outreach, spam
marked, run truncated/failed, stale priority context (>14d), or stale-Reply pile ≥3.
Lead with the most actionable item ("3 drafts ready — 1 recruiter"). Otherwise end silently;
a clean boring run needs no ping.

## Backlog mode (interactive only)

When invoked with "backlog mode" by Robert in a live session: loop Steps 1–2 until the work
query is empty, raising the Tier 1 cap to 75 per loop iteration and reporting progress every
loop. Never use backlog mode in a scheduled run.
