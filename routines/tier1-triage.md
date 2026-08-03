# Tier 1 — Triage (scheduled ~4x/day)

Fast label-and-archive pass. Headers only — never fetch a thread body in this tier.
Never create drafts. Never write to Notion. State lives entirely in Gmail labels:
a thread is done when it carries `Triaged`; the queue is whatever doesn't.

Read first: `config/labels.yaml` (label IDs), `config/settings.yaml` (tier1 block),
`routines/shared/priority-context.md` (run its Load step now; abort + notify on failure).

## 1. Fetch the queue

`search_threads` with `query = tier1.queue_query + " " + tier1.recency_guard`,
`view = THREAD_VIEW_MINIMAL`, `pageSize = tier1.page_size`. Paginate until you have
`tier1.max_threads_per_run` threads or the queue is exhausted. If threads remain
beyond the cap, note the count — later runs will drain them; that is by design, do
not raise the cap yourself.

## 2. Deterministic pre-pass

Write the fetched metadata (threadId, from, to, cc, subject) to a scratchpad JSON and
run `python3 scripts/rules_engine.py < threads.json`. Its `decided` list is final —
do not second-guess it. Only `ambiguous` threads get model judgment.

## 3. Classify the ambiguous remainder

From subject + sender + snippet only, pick exactly one category per thread:

1. Clear spam/phishing → `spam`
2. Needs Robert's written response (direct question, meeting request, intro,
   deliverable, deadline, decision) → `reply`
3. Robert sent the last message and likely awaits an answer → `follow_up`
4. Notification needing a click/decision but not prose → `action`
5. Newsletter (recognizable sender, digest format, bulk send) → `newsletter`
6. Promotional / cold sales / vendor pitch (even if it asks for a meeting) → `marketing`
7. Automated notification, receipt, confirmation, analytics, CC'd-only → `fyi`
8. Genuinely unclear → `fyi` (Tier 2 or Robert will catch it; do not fetch the body)

Special cases:
- **Cold recruiter outreach** (job/role/search): always `reply`, plus add `IMPORTANT`,
  and it always triggers a notification (see §6). Never marketing, never archived.
- When torn between reply and action: words → reply; clicks → action.

If the ambiguous set exceeds 30 threads, classify in chunks of `tier1.subagent_chunking`
via haiku subagents (Agent tool, model: haiku) that receive only the metadata rows and
return category verdicts — keep this orchestrating context small.

## 4. Gate check (newsletter + action only)

Apply the hard gate from `shared/priority-context.md` (sender/domain + subject only):
- `newsletter` gate-pass → will get `Tier 2 Queue` (Tier 3 mines it); gate-fail → archive
- `action` gate-pass → also gets `Tier 2 Queue`
- `reply` and `reply_family` always get `Tier 2 Queue`

## 5. Apply labels + archive

Strictly sequential; at most `tier1.label_batch_size` threads per burst, brief pause
between bursts; on HTTP 429 wait and resume. Per category (IDs from `config/labels.yaml`):

| Category | label_thread | Also | unlabel INBOX? |
|---|---|---|---|
| reply / reply_family | Reply, Tier 2 Queue, Triaged | family: nothing else; recruiter: IMPORTANT | no |
| follow_up | Follow Up, Triaged | | no |
| action | Action, Triaged (+ Tier 2 Queue if gate-passed) | | no |
| newsletter gate-passed | Newsletters, Tier 2 Queue, Triaged | | no |
| newsletter gate-failed | Newsletters, archived-marker, Triaged | | yes |
| marketing | Marketing, archived-marker, Triaged | | yes |
| fyi | FYI, archived-marker, Triaged | | yes |
| spam | — use `apply_sensitive_thread_label` (SPAM) | always list in notification | n/a |

Every `springbranch: true` thread additionally gets the Springbranch label (until the
native Gmail filter exists). Marketing/Newsletters/FYI are always solo categories;
Reply/Follow Up/Action may coexist if genuinely warranted.

## 6. Finish

Tally: processed / per-category counts / gate passes / queue remainder. Senders
archived 3+ times this run → note as native-filter candidates.

**Notify only if** a `tier1.notify_when` condition fired (family thread, recruiter
outreach, ≥3 replies, or failure). Lead with the items needing Robert (sender, subject,
one-line why), then counts, then filter candidates. **Otherwise end silently** — the
daily Desk digest covers routine summaries. Never notify "all quiet."
