# Design: Migrating the Email Triage Workflow to Claude Code Routines

*2026-07-17. Source material: the four Notion skills (Tier 1, Tier 2, Newsletters/Signal,
Life Goals Context Loader) plus the legacy monolith agent instructions.*

## What broke before, and why

The Cowork version failed for one structural reason: **schedule reliability was coupled to
the laptop being on**, and **run scope was coupled to elapsed time** (`last_run_date`).
Missed runs made the next window huge, the big window blew the context budget, the run
died partway, and the inbox decayed. Everything else (labels, gate, tiering) worked.

Cloud routines fix the first coupling for free — this container runs whether the laptop is
on or not. The second coupling we fix by design:

**Decision 1 — no timestamps. Gmail labels are the only state.**
Tier 1 processes `in:inbox -label:Triaged`, capped at N threads per run. A missed run
changes nothing about correctness; the backlog just drains N at a time on subsequent runs.
There is no `last_run_date` to corrupt, no `run_status` flag, no re-processing risk
(labeling is idempotent), and no context blowup (the cap bounds every run regardless of
backlog size). The current 201-thread backlog needs no special "approved backlog mode" —
it drains automatically in ~2 days at 3 runs/day × 40 threads.

**Decision 2 — queues are labels, not chat summaries.**
The old `gate_passed` list was ephemeral ("lives in the post-run summary message only").
Here Tier 1 *applies* `Tier 2 Queue` and `Signal` labels; Tier 2 and Tier 3 consume those
labels whenever they run. Handoffs survive any gap between runs. (These labels already
exist in the account from the Cowork iteration — we inherit them.)

**Decision 3 — three routines, not one.**
- Different cadences: triage wants 2–3×/day; drafting wants 1×/day; newsletter mining wants 1×/week.
- Different context shapes: Tier 1 is wide-and-shallow (headers only), Tier 2/3 are
  narrow-and-deep (full bodies). Mixing them in one session is exactly the sprawl the
  original page title warns about.
- Different risk: Tier 1 is autonomous label/archive; Tier 2 stages drafts; Tier 3 proposes
  CRM writes. Separate sessions keep the blast radius of each small.

A single routine spawning subagents was considered and rejected: it saves nothing (each
routine already gets a fresh context) and adds orchestration failure modes.

**Decision 4 — a deterministic layer that grows.**
`rules/senders.yaml` maps known senders to dispositions with zero model inference. Tier 1
consults it first and only reasons about unknowns. When a sender recurs ≥3 times with the
same classification, Tier 1 appends a rule and commits it — so token cost per run *falls
over time*. The end state for the noisiest senders is a **native Gmail filter** (zero
tokens, zero API calls); Tier 1 keeps surfacing filter candidates in its reports, as the
legacy instructions required. Make.com was considered for this layer and rejected for now:
senders.yaml + Gmail filters achieve the same determinism with no third platform.

**Decision 5 — priority context: live query with committed fallback.**
Each run makes one SQL query against the Life Goals data source (the Context Loader
pattern, unchanged — it costs almost nothing). The formatted block is also committed to
`context/priority-context.md`. If Notion is unreachable, the run uses the committed
snapshot and flags its date, rather than aborting the whole run (the old abort rule made
sense when a stale gate could trigger bad DB writes; here Tier 1 does no DB writes at
all, so a dated fallback is strictly better than a dead inbox).
Justification that live refresh matters: today's live query returned a goal set that
already differs from the examples hardcoded in the Notion skills (civic engagement and
CoS-role goals are gone; "Write and Publish Novels" and "Replace Compulsive Behavior" are
new). Hardcoded examples rot; the query doesn't.

**Decision 6 — no interactive gates; notifications and staged files instead.**
Routines can't run multi-select polls or "confirm before reply-all." Every such
interaction becomes either:
- a **notification** (recruiter outreach, drafts ready, weekly digest, stale-Reply list), or
- a **staged artifact**: CRM creates/status updates go to `state/pending-crm.md`; drafts go
  to the Gmail Drafts folder (inherently unsent). Robert acts by reviewing drafts in Gmail
  or by opening a session and saying "apply the pending CRM proposals."
Nothing is ever sent, and no Notion CRM record is ever created/status-changed
autonomously. Exception, carried over from Tier 2's own rules: Touchpoint logging and
fill-blank field updates for *exact-email-match* People records remain autonomous — they
were explicitly no-confirmation in the source skill and are low-risk/append-only.

## Rate limits and quota

The old 429 playbook assumed dozens of concurrent `applyUserLabels` calls across two
accounts. Here: one account (Workspace sunset; ForwardEmail → Gmail with the
`Springbranch` label already applied by filter), one `label_thread` call per thread,
strictly sequential, ≤ ~90 Gmail calls per Tier 1 run. That is far below concurrency
limits; the caps are the rate limiter. On any 429: wait ~30s, halve the remaining batch,
continue; if it repeats, stop and let the next run pick up the remainder (label-state makes
that free).

Claude usage: Tier 1 is headers-only and mostly rule-matched (~small); Tier 2 reads ≤8
full threads; Tier 3 reads ≤12 newsletters + workstream matches, weekly. Roughly 22
sessions/week, each bounded. This is the "multiple times a day without burning limits"
profile.

## Known limitations / open questions for Robert

1. **Alias sending.** The Gmail draft tool here cannot set a `From:` address, so
   Springbranch replies are drafted under the default identity. Mitigations: (a) in Gmail
   settings, set send-as default behavior to "Reply from the same address the message was
   sent to" — then fixing From is one click at send time; (b) Tier 2 prefixes the draft
   report with `reply-from: springbranch` flags so you know which drafts to check.
   If this grates, the fix is a tiny Apps Script or ForwardEmail SMTP hook later.
2. **Run overlap.** Two routines touching the same thread simultaneously is theoretically
   possible; schedules are spaced to avoid it, and because all operations are idempotent
   label ops, the worst case is a duplicate label application.
3. **Repo writes from runs.** Runs commit rule additions, state stats, and pending-CRM
   proposals to `main` (or their branch), best-effort. If a push races another run, the
   run drops its commit — Gmail labels remain the source of truth, so nothing breaks.
4. **Spam marking** stays in the workflow but each occurrence is reported by notification,
   per the legacy rule.
5. **Stale-Reply poll** (the old multi-select chat poll) becomes: Tier 2 lists Reply
   threads >7 days old with no draft in its notification; you reply by opening a session
   and naming the ones to draft.

## Cutover plan

1. Merge this branch; create the three routines per README (Tier 1 ×3/day, Tier 2 daily,
   Tier 3 weekly).
2. Let Tier 1 drain the 201-thread backlog over the first ~2 days (or kick one interactive
   session: "run the Tier 1 routine repeatedly until the backlog is clear").
3. After a week, review `rules/senders.yaml` growth and Tier 1's filter suggestions;
   create 3–5 native Gmail filters for the worst offenders (Luma calendar spray, political
   fundraising, receipts).
4. Then retire the Notion-side scheduled agent (the pages stay as documentation of record;
   this repo is now the operating copy).
