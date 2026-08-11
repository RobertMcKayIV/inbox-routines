# Email Triage Migration — Design

**Status:** Proposed (built 2026-08-11, awaiting Robert's go-ahead on schedules)
**Origin:** Migration of the Notion Custom Agent → Cowork skill stack (Tier 1 / Tier 2 / Newsletter Intel / Life Goals Loader) into Claude Code cloud routines.

## Why the Cowork version broke, and what's different here

| Cowork failure mode | Root cause | Fix in this design |
|---|---|---|
| Scheduled runs skipped (laptop off) → backlog pile-up | Local execution | Cloud routines run regardless of any device |
| Backlog jammed the context window on the next run | Time-window queries (`newer_than:<last_run_date>`) make missed runs compound | **Label-based state**: query `in:inbox -label:Triaged`, hard cap per run. A missed run just means the next run picks up where the label frontier is. No window math, no `run_status`, no aborted-run detection needed. |
| Tier 1 → Tier 2 handoff was ephemeral (post-run summary text) | State lived in chat context | **Durable handoff via Gmail labels**: `Tier 2 Queue` and `Signal` labels ARE the queue. Any run, any day, can consume them. (These labels already exist from the Cowork era.) |
| Expensive: LLM classified every thread | No deterministic layer | `rules/senders.yaml` — known senders are classified by rule, zero judgment tokens. The LLM only sees unmatched senders. Each run proposes new rules for repeat senders, so the deterministic share grows over time. |
| Two Gmail accounts, cross-account interleaving | Workspace account existed | Sunset: everything lands in rjmckayiv@gmail.com; Springbranch mail arrives via ForwardEmail already carrying the `Springbranch` label. One account, strictly sequential calls. |

## Architecture: three routines, one config repo

Gmail labels are the **state store**. This repo is the **config store** (rules, label IDs, caps, instructions). Chat context carries nothing between runs.

```
                 ┌─────────────────────────────────────────────┐
                 │ Gmail (rjmckayiv@gmail.com)                 │
   Tier 1 ──────▶│ in:inbox -label:Triaged   (the work queue)  │
   3×/day        │   → category labels, archive, +Triaged      │
   headers only  │   → gate-passed Reply/Action: +Tier 2 Queue │
                 │   → gate-passed Newsletters: +Signal        │
                 └─────────────────────────────────────────────┘
   Tier 2 ──────▶  label:"Tier 2 Queue"  → full read, drafts,
   1×/day          enrichment proposals → +Tier 2 Done
   ≤10 threads
   Tier 3 ──────▶  label:Signal -label:"Tier 3 Done" + workstream
   weekly          searches → digest → +Tier 3 Done
```

Every routine starts with the same **Step 0**: one SQL query against the Life Goals data source (verified working from this environment) to build the Priority Context Block — the hard gate for enrichment and newsletter mining.

### Why three routines instead of one

- Each stays comfortably inside a single context window at its cap (Tier 1: 40 threads of headers ≈ small; Tier 2: 10 full threads; Tier 3: bounded weekly set).
- Different cadences match different costs: cheap pass runs often, expensive passes run rarely.
- A failure in one doesn't strand the others — the label queues persist.

### Rate-limit posture (Gmail 429s)

- All label/archive calls strictly sequential, one thread at a time. No parallel MCP calls to Gmail.
- Per-run caps (40 / 10 / 25) keep total API calls per run far below the concurrent-request ceiling that bit the Notion agent (~60-70 concurrent).
- MCP call round-trip latency naturally provides the 100-200ms spacing the old runbook enforced manually.
- On a 429: stop labeling, note the frontier (unprocessed threads still lack `Triaged`), end the run. The next run resumes automatically — that's the point of label-based state.

### Token budget posture

- Tier 1 never fetches bodies — `search_threads` THREAD_VIEW_MINIMAL (subject + snippet + sender) is the entire input. Rules resolve the majority; the LLM classifies the remainder from headers alone.
- Tier 2 reads ≤10 full threads/run and uses **per-sender SQL lookups** (`WHERE Email = ?`) instead of loading the whole People DB into context (the old match-map pattern pulled every record into the run).
- Tier 3 reads only gate-passed newsletter bodies; gate is applied on sender/subject before any body fetch.
- Backlog burn: the current ~200-thread inbox backlog drains at ≤40/run over ~5 Tier 1 runs (< 2 days at 3×/day) without any run exceeding its budget.

## Alternatives considered

1. **One mega-routine with subagents** — rejected as the default: a single schedule re-couples the cheap and expensive passes, and a mid-run failure loses the whole cycle. Tier 2 *does* use subagents per thread if a thread is huge, but as an internal tactic, not the architecture.
2. **Make.com deterministic pre-pass** (Make MCP is connected) — a scenario could label/archive known senders at zero LLM cost before Tier 1 even runs. Deferred: adds a second system to maintain; the rules file gets most of the win. Revisit if Tier 1 volume stays high.
3. **Gmail native filters** — the best long-term home for stable rules (zero tokens, zero API calls, instant). No MCP tool can create filters, so: each Tier 1 run accumulates filter suggestions in `rules/proposed.yaml`; Robert applies the good ones in Gmail settings ~monthly, and those senders then never reach the routine at all.

## Adaptations for unattended runs

The Cowork skills assumed Robert in the chat. Scheduled runs can't ask mid-flight, so:

- **Multi-participant reply-all question** → draft to the primary sender only; flag the thread in the notification so Robert can adjust before sending.
- **Stale-Reply multi-select poll** → replaced by a weekly stale-Reply section in the Tier 3 digest (list only, never auto-demote).
- **Backlog approval gate** → replaced by the hard per-run cap; no run can blow up regardless of backlog size.
- **All Notion DB writes remain propose-only** (except Touchpoints on exact-email-match People, which were already approved as autonomous). Proposals land in the run notification; Robert approves in any live session.
- **Drafts are never sent.** Same as always.
- **Notifications are the interface**: Tier 1 notifies only when something needs Robert (new Reply/recruiter/high-priority items, or the run failed); silent when it's all bulk mail. Tier 2 notifies with drafts-ready summary. Tier 3 delivers the digest.

## Proposed schedules (need Robert's confirmation)

| Routine | Cadence | Suggested time |
|---|---|---|
| Tier 1 Triage | 3×/day | 13:00 / 17:00 / 22:00 UTC (≈ 9a / 1p / 6p ET) |
| Tier 2 Deep Pass | daily | 10:00 UTC (≈ 6a ET — drafts ready with morning coffee) |
| Tier 3 Newsletter & Workstream Intel | weekly | Sunday 22:00 UTC |

Each cron prompt is one line — `Read routines/<name>.md in this repo and execute it.` — so the real instructions stay versioned in git and can be iterated by PR.

## Open questions for Robert

1. Confirm cadences/times above.
2. Tier 1 notification threshold: notify on every run with ≥1 new Reply item, or bundle into a single daily summary?
3. The 7 threads already sitting in `Tier 2 Queue` from the Cowork era — process on first Tier 2 run, or clear and start fresh?
4. Where should the Tier 3 digest live: notification only, or also appended to a Notion page?
5. Draft-from alias: verify the Gmail connector honors the `robert@springbranch.partners` send-as alias on drafts for Springbranch-labeled threads (first Tier 2 run will test and report).
