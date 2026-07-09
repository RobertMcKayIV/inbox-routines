# Tier 1 — Triage (scheduled, ~every 3 hours)

Fast, cheap label-and-archive pass. **Headers only — never fetch a thread body in this
routine.** No drafts, no Notion writes. You are running unattended: never send email, never
ask questions mid-run; anything needing Robert goes in the end-of-run notification.

Read first: `shared/labels.md` (label IDs, combination rules, mechanics),
`rules/senders.md` (deterministic layer). Use label **IDs** in all queries.

## Step 0 — Priority context

Execute `shared/priority-context.md`. On failure: notify and abort.

## Step 1 — Fetch the queue

```
search_threads  query: in:inbox -label:Label_123   pageSize: 50   view: THREAD_VIEW_MINIMAL
```

- Empty → end the run **silently** (no notification).
- If `resultCountEstimate` exceeds 50, note the remainder for the summary; this run handles 50.

## Step 2 — Classify each thread (headers: sender, subject, snippet)

First check `rules/senders.md`; a rule match decides immediately. Otherwise judge, one label
set per thread:

1. Obvious phishing → spam (via `apply_sensitive_thread_label`), skip further processing.
   Borderline junk is Marketing, not spam. Always list spam actions in the notification.
2. Family sender (see rules file) → **Reply** + **Tier 2 Queue**, flag family.
3. Needs Robert's written response (direct question, meeting request, intro, deliverable,
   deadline, decision) → **Reply** + **Tier 2 Queue**.
4. **Cold recruiter outreach** (job/role/search) → **Reply** + **Tier 2 Queue** + system label
   **IMPORTANT**. Never Marketing, never archived. Gets its own notification section.
5. Robert sent the last message and likely awaits an answer → **Follow Up**.
6. Notification requiring an action (approval, deadline, access request) → **Action**; gate
   check (Step 3) decides Tier 2 Queue.
7. Newsletter → **Newsletters**; gate check decides Signal vs archive.
8. Marketing / promo / cold sales pitch (even if it asks for a meeting) → **Marketing**.
9. Automated notification, receipt, confirmation, analytics, CC-only → **FYI**.
10. Genuinely ambiguous from headers → **FYI** (never guess Reply; Tier 2 or Robert catches it).

ATS-domain mail additionally gets **Signal** regardless of category (workstream handoff).

## Step 3 — Hard gate (Newsletters and Action only)

Apply the gate from `shared/priority-context.md` (sender + subject only).
- Newsletter, gate passes → add **Signal**, still archive.
- Newsletter, gate fails → archive, no Signal.
- Action, gate passes → add **Tier 2 Queue**.

## Step 4 — Apply labels and archive

Per thread, strictly sequential: one `label_thread` call with the full set — category label(s)
+ `Triaged` (`Label_123`) + any state labels + `Archived by Notion Agent` (`Label_116`) if
archiving — then `unlabel_thread ["INBOX"]` for: Marketing, Newsletters, and solo FYI.
Never archive anything carrying Reply, Follow Up, or Action. On 429: wait, retry, stay
sequential.

## Step 5 — Reply hygiene (cap 25 threads)

```
search_threads  query: label:Label_8246006494034532062 in:inbox   view: THREAD_VIEW_MINIMAL
```

- Robert sent the last message → remove **Reply**; add **Follow Up** if an answer is expected.
- Reply-labeled, last inbound >7 days old, no draft on the thread → list as **stale** in the
  notification (never auto-demote, never auto-draft).

## Step 6 — Summary & notification

Tally: processed count, labels applied, archived count, Tier 2 Queue adds, Signal adds, spam,
filter-candidate senders (3+ uniform hits this run), backlog remaining.

**Notify only if** any of: new Reply/Tier 2 Queue items, recruiter outreach, family mail, spam
marked, stale-Reply list non-empty, filter candidates found, backlog remaining above cap, or
errors. A run that only archived noise ends silently. Lead the notification with what needs
Robert (Reply items and recruiters first), keep it phone-banner short up top with detail below.
