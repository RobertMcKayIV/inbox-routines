# Email Triage Migration — Design Notes

Migration of the Notion Custom Agent / Claude Cowork email workflow to
scheduled Claude Code Routines running against this repo. Written 2026-07-23
after reading all four source instruction sets in Notion and running a live
15-thread pilot.

## Why the old setup failed

The Cowork split (Tier 1 / Tier 2 / Tier 3 + Life Goals loader) had the right
*shape* — the failures were all in the runtime, not the design:

1. **Laptop-dependent scheduling.** Cowork runs silently skipped when the
   laptop was off, backlogs piled up, and the next run tried to swallow the
   whole pile in one context window and jammed.
2. **Fragile state.** `last_run_date` / `run_status` lived in a Notion table
   and had to be updated transactionally at the end of a run. Any crash left
   the checkpoint wrong in one direction or the other.
3. **Ephemeral handoff.** The `gate_passed` list existed only in a post-run
   chat summary. If Tier 2 didn't run in the same session, the handoff died —
   which is why Tier 3 never launched.
4. **Confirmation-gated steps** (backlog approval polls, DB-write
   confirmations) assumed a human present, so scheduled runs stalled or
   over-asked.

## Core decisions

### 1. Cloud Routines, one per tier

Scheduled tasks on claude.ai run server-side — the laptop problem disappears
outright. Three separate Routines rather than one mega-routine because the
tiers want different cadences, different caps, and isolated failure domains.
A wedged Tier 2 must not stop cheap Tier 1 triage. Stored prompts are one
line each; all real logic lives in this repo, version-controlled and editable
without touching the schedules.

(Considered and rejected: a single routine that spawns subagents per tier.
It couples cadences, makes one context window the failure domain again, and
saves nothing — the tiers share no in-flight state anymore.)

### 2. Gmail labels ARE the state machine

The single biggest simplification. No timestamps, no run_status, no aborted-run
detection, no cross-session queue files:

| Query | Meaning |
|---|---|
| `in:inbox -label:Triaged` | Tier 1's work queue |
| `label:"Tier 2 Queue" -label:"Tier 2 Done"` | Tier 2's work queue |
| `label:Signal -label:"Tier 3 Done"` | Tier 3's work queue |

Every operation is idempotent (re-labeling is a no-op) and every marker is
applied per-thread at the moment of processing, so a crash mid-run loses
nothing and re-runs are always safe. A missed run just means a longer queue,
which the per-run caps drain over subsequent runs. The `Tier 2 Queue` and
`Signal` labels replace the ephemeral `gate_passed` list with a handoff that
survives sessions by living where the data lives. (The Cowork iteration was
already reaching for this — the labels existed but weren't yet the mechanism.)

### 3. Caps replace confirmation gates

The legacy "pause and confirm if >30 threads" guardrail assumed a human in
chat. Routines instead run with hard caps (Tier 1: 40 threads, Tier 2: 8,
Tier 3: 12+15) and *never* try to clear a backlog in one run. The 201-thread
disaster inbox clears in ~5 Tier 1 runs (< 2 days at 3 runs/day) with no
single run at risk of context exhaustion. Caps also bound Gmail API traffic
per run (~2 calls/thread), keeping each run far below rate-limit territory
and spreading load across the day.

### 4. Deterministic-first classification

`rules/senders.yml` maps recurring senders straight to a treatment with zero
model reasoning. In the pilot, 8 of 15 threads would have matched rules. The
escalation ladder for cutting tokens over time:

    model judgment → senders.yml rule → actual Gmail filter (zero tokens)

Tier 1 suggests promotions up the ladder in its notifications (senders seen
3+/run). The MCP can't create Gmail filters, so the last step is Robert's,
but it's a one-click payoff each time.

### 5. Autonomy boundaries: safe-by-construction writes only

No live user means the old confirm-before-write pattern maps to:

- **Autonomous:** labeling/archiving (audit-labeled, reversible), Gmail
  drafts (inert until sent), Touchpoints on exact-matched People
  (append-only), filling blank CRM fields.
- **Staged as proposals** (in notifications + the weekly digest page): new
  People/Org records, fuzzy-match resolutions, workstream status changes,
  Gmail filters, stale-Reply drafting (the old multi-select poll becomes a
  notification list Robert can act on in a live session).

### 6. Live Life Goals, always

The pilot proved why the loader must query live and never cache: the goal set
has materially changed since the Notion instructions were written ("Query
Fear Algo" and "Land Operator/CoS Role" are gone; "Write and Publish Novels"
and "Replace Compulsive Behavior" are Active). Hardcoded examples in the old
pages would have mis-gated. One SQL query per run costs almost nothing;
every goal-mapping example in this repo is labeled as illustrative only.

### 7. Single account

The Google Workspace sunset (ForwardEmail → Gmail with the `Springbranch`
label auto-applied) removed the dual-account choreography entirely: no
cross-account parallelism, no per-account sequencing. The only Springbranch
remnant is the reply-from rule in Tier 2 (Springbranch-labeled thread →
draft as robert@springbranch.partners).

## What was preserved unchanged

Label taxonomy and combination rules; the Reply/Action "writes words vs
clicks" heuristic; cold-pitch-is-Marketing and recruiter-always-kept rules;
family (Barbara/Frank) tone guidance verbatim; sequential small-batch label
application; the hard gate concept; workstream status-signal mappings; the
never-send-never-overwrite CRM discipline.

## Pilot results (2026-07-23, 15 newest threads)

12 archived (5 Marketing, 4 FYI, 3 Newsletters — 2 gate-passed → Signal),
3 kept (1 Reply + Tier 2 Queue: eBay buyer question; 1 Action: time-sensitive
building notice; 1 ambiguous FYI: personal CC'd letter). Verified: label-ID
queries, multi-label single-call application, archive = INBOX removal, live
goals query, gate behavior on a civic newsletter with no Active civic goal.

## Failure modes

| Failure | Behavior |
|---|---|
| Routine misses a run | Queue grows; caps drain it over later runs. No state to repair. |
| Crash mid-run | Processed threads carry `Triaged`/`Tier 2 Done`; untouched threads re-enter the queue. |
| Gmail 429 | Stop labeling, report, resume naturally next run. |
| Life Goals query fails | Abort with notification — never triage ungated. |
| Label deleted/renamed | Ops fail loudly; re-run `list_labels`, fix `rules/labels.yml`, commit. |

## Open questions for Robert

1. Civic mail (DSA et al.) currently gate-fails because no civic goal is
   Active — the pilot archived a DSA event invite on that basis. Reactivate a
   civic goal in Life Goals if that's wrong; the gate follows automatically.
2. Tier 2's autonomous Touchpoint logging — comfortable, or proposal-only?
3. Cadences below are defaults — tune freely; the design doesn't care.
4. Legacy multi-table Roles/Relationships linking was dropped (Cowork Tier 2
   had already simplified to People/Org/Touchpoints). Worth resurrecting?
