# Tier 1 — Triage (label & archive)

Fast, cheap pass over new inbox mail. Headers only — **never fetch full bodies**.
No Notion access in this tier. Never drafts replies. Never sends anything.

## Constants

Account: rjmckayiv@gmail.com (also receives robert@springbranch.partners via
ForwardEmail; those threads carry the `Springbranch` label).

Gmail label IDs (search queries must use IDs, not names):

| Name | ID |
|---|---|
| Reply | Label_8246006494034532062 |
| Follow Up | Label_8150903034372384094 |
| Action | Label_117 |
| FYI | Label_109 |
| Marketing | Label_114 |
| Newsletters | Label_118 |
| Springbranch | Label_8279485846959165822 |
| Archived by Notion Agent | Label_116 |
| Triaged | Label_123 |
| Tier 2 Queue | Label_124 |
| Tier 2 Done | Label_121 |
| Tier 3 Done | Label_122 |

Caps: process at most **60 threads** per run. Leftovers roll to the next run.

## Procedure

1. **Load** `state/tier1.json` and `rules/senders.yaml`. If `run_status` is
   `in_progress`, a prior run died mid-way; proceed normally (labels make
   re-processing idempotent) and mention it in the run record. Set
   `run_status: in_progress` (local file only; commit happens at the end).

2. **Fetch the untriaged inbox** with `search_threads`, view
   `THREAD_VIEW_MINIMAL`, pageSize 50:
   - Primary: `in:inbox -label:Label_123`
   - Secondary (new activity on already-triaged threads): `in:inbox
     label:Label_123 newer_than:2d`, keeping only threads whose latest message is
     newer than `last_run` and inbound (not from Robert). Re-classify those.
   If the primary query returns more than the cap, process the **oldest** first.

3. **Classify each thread** — rules first, judgment second:
   a. If the From address matches a rule in `senders.yaml` (including
      `proposed: true` rules), apply its action verbatim. Done.
   b. Otherwise classify from sender + subject + snippet only:
      1. Unambiguous spam/phishing → mark spam (sparingly; record it).
      2. Needs Robert's written response (direct question, intro, meeting
         request, deliverable, deadline) → **Reply** + **Tier 2 Queue**.
      3. Robert sent the last message and likely awaits a response → **Follow Up**.
      4. Notification needing a click/decision → **Action** + **Tier 2 Queue**.
      5. Newsletter → **Newsletters**, archive.
      6. Promo/cold sales pitch → **Marketing**, archive. Cold *recruiter*
         outreach is never Marketing: → **Reply** + **Tier 2 Queue** + Gmail
         `IMPORTANT`, and list it in the run record.
      7. Automated notification / receipt / confirmation / CC'd-only → **FYI**, archive.
      8. Ambiguous → **FYI**, leave in inbox (Tier 2 standalone sweep will catch it).
      When in doubt between Reply and Action: words → Reply; clicks → Action.
   Label semantics: Reply/Follow Up/Action may coexist; Marketing/Newsletters are
   solo and always archived; FYI archives only when solo — FYI + an actionable
   label stays in the inbox.

4. **Apply** labels sequentially (never in parallel): category label(s) +
   `Triaged` on every processed thread. For archived threads also apply
   `Archived by Notion Agent`, then archive. Pause briefly every ~5 operations;
   on HTTP 429 wait and resume.

5. **Health check:** any bounce involving `fe-bounces.springbranch.partners` or
   `mailer-daemon` → include a forwarding-health alert in the notification.

6. **Learning loop:** for unknown senders seen **3+ times this run** with a
   consistent classification, append a `proposed: true` rule to
   `rules/senders.yaml`. Senders now rule-matched 3+ runs in a row (track counts
   in state) go on the `filter_candidates` list in state — these deserve native
   Gmail filters.

7. **Finish:**
   - Update `state/tier1.json`: `last_run` (ISO, now), `run_status: complete`,
     per-label counters, `filter_candidates`, recruiter/family items seen.
   - `git pull --rebase origin main`, commit state + any rules changes with
     message `tier1: run YYYY-MM-DDTHH:MM`, push (retry with backoff).
   - **Notify only if warranted:** family mail, recruiter outreach,
     forwarding-health alert, spam marked, or run failure. Include the tally and
     Tier 2 Queue count. Otherwise stay silent.
