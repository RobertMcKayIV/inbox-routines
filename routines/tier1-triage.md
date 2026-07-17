# Tier 1 — Triage (scheduled 2–3×/day)

Fast label-and-route pass. Headers only — never fetch full thread bodies. Never draft.
Read `CLAUDE.md` first (labels, rails, gate, notification policy).

**Caps:** `MAX_TRIAGE = 40` threads, `MAX_REPLY_RESOLVE = 15` threads. Never exceed them;
whatever remains is next run's work.

## Steps

1. **Context.** Load `rules/senders.yaml`. Run the priority-context query (protocol in
   CLAUDE.md).

2. **Fetch queue.** `search_threads` with query `in:inbox -label:Label_123`,
   view `THREAD_VIEW_MINIMAL`, pageSize 40. Note `resultCountEstimate` — that (minus the
   cap) is the remaining backlog for your stats.

3. **Classify each thread** (sender + subject + snippet only):
   - First try `rules/senders.yaml`. On match, apply the rule's disposition verbatim.
   - Otherwise use the decision tree:
     1. Clear spam/phishing → mark spam (`apply_sensitive_thread_label`), record for report.
     2. Family — Barbara McKay (`barbaraluciam@gmail.com`) or Frank Avellone
        (`FGAvellone@protonmail.com`, `avellone1@sbcglobal.net`,
        `frankavellonelaw@gmail.com`) → **Reply** + **Tier 2 Queue**.
     3. Cold recruiter outreach (job/role/search pitch from a stranger) → **Reply** +
        **Tier 2 Queue** + `IMPORTANT`. Never Marketing, never archive. Always in
        the notification.
     4. Cold sales / vendor pitch / promotional or fundraising ask → **Marketing**, archive.
        (A cold pitch asking for a meeting is still Marketing.)
     5. Needs Robert's words (direct question, intro, meeting request, deliverable,
        decision) → **Reply** + **Tier 2 Queue**.
     6. Robert sent the last message and likely awaits a response → **Follow Up**.
     7. Notification needing a click/decision → **Action**; if it maps to a goal
        (hard gate), also **Tier 2 Queue**; stays in inbox either way.
     8. Newsletter → **Newsletters**; hard gate: pass → also **Signal**; archive either way.
     9. Receipt, confirmation, automated notice, CC-only, anything else → **FYI**, archive.
   - Every thread additionally gets **Triaged** (`Label_123`). Archives also get
     `Label_116` then INBOX removal. Strictly sequential calls.

4. **Reply resolution.** `search_threads` `label:Label_8246006494034532062 in:inbox`,
   metadata view, up to 15. Where the most recent message is from Robert
   (rjmckayiv@gmail.com / rmckay@* / the Springbranch address), remove **Reply**; add
   **Follow Up** if a response seems expected. Do not demote stale Reply threads — Tier 2
   reports those.

5. **Learning loop.** Any unknown sender classified identically 3+ times (this run, or
   this run + `state/state.json` history) → append a rule to `rules/senders.yaml`. Senders
   hit 5+ times → add to the filter-suggestion list in state for eventual native Gmail
   filters.

6. **Close out.** Update `state/state.json` (date, counts per label, backlog remaining,
   sender tallies); commit/push best-effort per CLAUDE.md. Notify only per the
   notification policy (recruiter/family/urgent/spam/failure — otherwise silent).
