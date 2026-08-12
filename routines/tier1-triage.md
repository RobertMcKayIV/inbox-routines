# Tier 1 — Triage (metadata-only label-and-archive)

Cheap, frequent pass. **Never fetch a thread body in this routine** — subject + sender +
snippet from `search_threads` is sufficient for every decision here. No drafts, no DB writes.

Read first: `shared/labels.md`, `shared/priority-context.md`, `rules/senders.tsv`.

## Caps (hard limits — leftovers wait for the next run)

- Max **50 threads** processed per run.
- `search_threads` with `pageSize: 25`, max 2 pages.
- All label calls strictly sequential.

## Steps

1. **Load priority context** per `shared/priority-context.md`. On failure: abort + notify.
2. **Fetch queue:** `search_threads` query `in:inbox -label:Label_123 newer_than:3d`,
   view MINIMAL. Oldest first if orderable; otherwise process as returned.
   (The 3-day window keeps this routine fast; anything older is the burn-down routine's job.)
3. **Classify each thread from metadata only:**
   a. **Deterministic first:** if the sender matches a row in `rules/senders.tsv`, apply that
      disposition mechanically — no judgment.
   b. Otherwise, decision tree (first match wins; Reply/Action may stack per `shared/labels.md`):
      1. Clear spam/phishing → `mark_thread_spam`; count it; done.
      2. Family sender (see `shared/priority-context.md`) → **Reply** + Tier 2 Queue.
      3. Needs Robert's response (direct question, meeting request, intro, deliverable,
         deadline, decision) → **Reply** + Tier 2 Queue.
      4. Cold recruiter outreach (job/role/search) → **Reply** + IMPORTANT + Tier 2 Queue.
         Never Marketing, never spam.
      5. Robert sent the last message, likely expects a response → **Follow Up**.
      6. Notification needing an action/decision → **Action**; + Tier 2 Queue only if the
         Life Goals gate passes.
      7. Newsletter → **Newsletters**, archive. (Tier 3 finds gate-worthy ones later; do not
         gate-evaluate newsletters here.)
      8. Marketing / promo / cold sales pitch (even if it asks for a meeting) → **Marketing**, archive.
      9. Automated notification, receipt, confirmation, analytics, CC'd-not-primary → **FYI**, archive.
      10. Anything else / genuinely ambiguous → **FYI**, leave in inbox (Tier 2 can catch it later).
4. **Apply, per thread, one sequential pass:**
   - `label_thread` once with all category IDs + `Label_123` (Triaged)
     (+ Springbranch `Label_8279485846959165822` if any recipient is @springbranch.partners).
   - If archiving (Marketing, Newsletters, solo FYI): add `Label_116`, then
     `unlabel_thread` removing `INBOX`. Never archive a thread carrying Reply or Action.
5. **Filter suggestions:** any sender appearing 3+ times this run with a uniform disposition →
   propose (in the notification) a native Gmail filter and/or a `rules/senders.tsv` row.

## Finish

Silent by default. **Notify only if:** a family email or recruiter outreach arrived, something
looks urgent (same-day deadline, interview, offer), spam was marked, a filter suggestion
emerged, or the run errored/aborted. Include counts per label and the Tier 2 Queue additions
(sender | subject | goal) when you do notify. Routine Tier 2 Queue additions alone are NOT
notification-worthy — Tier 2's daily digest covers them.
