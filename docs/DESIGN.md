# Email Triage Migration — Design

**Status:** Proposed (awaiting Robert's review before scheduling routines)
**Date:** 2026-08-13
**Source material:** four Notion instruction pages — "Organize Email Inboxes" (legacy custom agent), "Email Triage — Tier 1", "Email Triage — Tier 2", "Email Newsletters — Signal & Workstream Intelligence", plus "Life Goals Context Loader".

## What changed since those instructions were written

1. **Single account.** The Google Workspace account is sunset. `robert@springbranch.partners` now forwards via ForwardEmail into `rjmckayiv@gmail.com`. All cross-account logic (sequential per-account processing, cross-account 429 recovery) is dead weight — deleted. The existing `Springbranch` Gmail label is already auto-applied to forwarded mail (verified 2026-08-13), so professional-mail detection is free.
2. **Cloud execution.** Claude Code routines run in the cloud on schedule — the laptop-off problem that caused missed runs and backlog pileup is gone. But the design below assumes runs *will* still occasionally be missed, and is built so that missed runs cost nothing.
3. **Durable state exists.** The Cowork sessions had no memory between runs (`gate_passed` list lived in a chat message). Here we have two persistence layers: **Gmail labels** (the state machine) and **this git repo** (config, learned rules, run log, digests).

## Core design decisions

### 1. Labels are the state machine; timestamps are dead

The legacy flow keyed off `last_run_date` / `newer_than:2h`. When runs were missed, the window logic broke and backlogs jammed the context window.

New invariant: **a thread's labels fully describe its processing state.**

| State | Gmail query |
|---|---|
| Needs Tier 1 triage | `in:inbox -label:Triaged` |
| Awaiting Tier 2 | `label:"Tier 2 Queue"` |
| Tier 2 finished | `label:"Tier 2 Done"` |
| Newsletter with signal, awaiting Tier 3 | `label:Signal -label:"Tier 3 Done"` |

Every run picks up exactly the unprocessed set, no matter how long since the last run. Missed runs change nothing except queue depth. Label application is idempotent, so a crashed run mid-way is safe — the next run re-derives its work list from labels.

All labels already exist in the account (verified), including the audit label `Archived by Notion Agent` (kept for continuity — Gmail search history and Notion Mail views depend on it).

### 2. Hard caps instead of scope confirmation

The legacy agent paused to ask Robert before processing big backlogs. A routine can't ask mid-run. Instead every routine has a **hard per-run cap** (see `config/config.json`): Tier 1 processes at most 50 threads per run, oldest-first, and simply stops when the cap is hit. The remainder is picked up by the next scheduled run. Context window use is therefore bounded and constant, forever. A cap-hit is noted in the run log; three consecutive cap-hits at normal cadence = notify Robert that inflow exceeds drain rate.

### 3. A deterministic rules layer eats the bulk mail before the model thinks

`config/sender_rules.json` maps exact senders/domains to `{labels, archive}`. Tier 1 applies these mechanically — no classification reasoning, no body reads, just label calls. In the 50-thread sample pulled today, roughly half the inbox was from a dozen repeat bulk senders (political fundraising blasts, bank alerts, Venmo, Zoom, calendar notifications). Rules turn those from LLM judgments into single tool calls.

**Learning loop:** Tier 1 tallies unruled senders in `state/sender_counts.json`. When a sender has been LLM-classified identically 3+ times into a passive category (Marketing / FYI / Newsletters), the rule is auto-adopted, committed, and listed in the next notification so Robert can veto. Actionable categories (Reply / Action) are never auto-ruled.

**Zero-token tier:** `docs/suggested-filters.md` lists native Gmail filters for the worst offenders. Filters run inside Gmail at no cost to anything. The MCP server can't create filters, so these are copy-paste suggestions; Tier 1 keeps regenerating candidates as new repeat senders emerge.

Classification-by-headers-only is preserved from Tier 1's design: subject + sender + snippet, never full bodies. Full reads happen only in Tier 2/3 on the gated subset.

### 4. Three routines, not one

Splitting by cost profile and cadence, mirroring the tiers that already worked:

| Routine | Cadence (proposed) | Cap | Cost profile |
|---|---|---|---|
| **Tier 1 — Triage** (`routines/tier1-triage.md`) | 4×/day (07:00, 11:00, 15:00, 19:00 CT) | 50 threads | Headers only; most threads resolved by rules |
| **Tier 2 — Deep pass** (`routines/tier2-deep.md`) | 1×/day (16:00 CT) | 12 threads | Full thread reads, drafts, Notion enrichment |
| **Tier 3 — Signal & workstream** (`routines/tier3-intel.md`) | Weekly (Sun 17:00 CT) | 15 newsletters | Full newsletter reads, workstream DB matching |
| **Backlog burner** (`routines/backlog-burner.md`) | Hourly, *temporary* | 50 threads | Same as Tier 1; delete once backlog drained |

Why not one mega-routine with subagents: Gmail's per-user concurrent-request limit punishes parallelism, and the tiers have genuinely different cadences and risk profiles (Tier 1 is safe to run autonomously at high frequency; Tier 2 creates drafts and proposes DB writes and deserves a once-daily reviewable batch). Separate small sessions also mean each run starts with a clean context window — the sprawl problem cannot recur by construction.

**Backlog:** ~1,120 unread threads currently in the inbox. The backlog burner (hourly, cap 50) drains that in roughly a day of runs, mostly via sender rules, then gets deleted. It processes oldest-first and its notifications are batched (one per day, not per run).

### 5. Notion usage is minimized and read-mostly

- **Priority Context** (Life Goals gate): still loaded fresh each run — it's one SQL query via `notion-query-data-sources`, cheap enough that caching isn't worth the staleness risk. Unchanged from the Context Loader skill.
- **Instructions no longer live in Notion.** The routine prompts live in this repo, versioned. Notion pages get a pointer note (that's the migration's "learning loop" home now: edit the repo, not the page).
- **Tier 2 DB writes** keep the legacy consent model, adapted for autonomy: exact-match Touchpoint logging happens automatically (as the legacy skill allowed); everything else (new People/Org records, fuzzy matches, workstream status updates) is **staged as proposals** in `state/pending-confirmations.md` and surfaced in the notification. Robert approves by replying to the routine session, or handles items manually.

### 6. Rate-limit posture

- All Gmail MCP calls strictly sequential; no subagent fan-out against Gmail.
- One `label_thread` call per thread (it accepts multiple label IDs at once — batch the labels, not the threads).
- Caps bound total calls per run: Tier 1 worst case ≈ 1 search + 50 label calls + a handful of header fetches — far below anything that has ever triggered 429s.
- On 429: stop the current pass, log the position; the next run resumes automatically via the label state machine (no `resumeAfter` bookkeeping needed).

### 7. Notification policy (routines are silent by default)

- **Tier 1:** notify only for (a) new Reply-labeled threads from real humans, (b) recruiter outreach (legacy rule preserved), (c) failures/anomalies (cap-hit streak, auth errors). A run that just filed newsletters says nothing.
- **Tier 2:** one daily notification: drafts ready for review + pending confirmations.
- **Tier 3:** one weekly digest notification; full digest committed to `digests/`.

## What was deliberately dropped

- **Cross-account logic** — single account now.
- **`last_run_date` / `run_status` config in Notion** — replaced by the label state machine.
- **Mid-run polls** (stale-Reply multi-select, reply-all questions) — routines can't block on input. Stale-Reply triage and multi-participant reply-all questions become notification items; drafts for multi-participant threads default to single-recipient (primary sender) with a note in the draft body's top line? No — drafts default to single-recipient, and the notification flags any thread where reply-all might be wanted.
- **Contact enrichment in Tier 1** — was already Tier 2's job; stays there.

## Open questions for Robert

1. **Political fundraising blasts** (Abdul for Michigan, Conrad Cable, Zohran) are seeded as Marketing→archive. Civic engagement is a life goal — veto if you want these kept.
2. **Send-as alias:** with Workspace gone, confirm Gmail has `robert@springbranch.partners` configured as a send-as alias (via ForwardEmail SMTP) so Tier 2 drafts on Springbranch threads can go out from the right address. The MCP draft tool may not set the From header — first Tier 2 run will verify and report.
3. **Cadences and caps** above are proposals — tune freely in `config/config.json`.
4. **Enablement:** nothing is scheduled yet. Approve and the four crons get created (backlog burner first, then the steady-state three).
