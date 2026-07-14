# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (which also receives robert@springbranch.partners via ForwardEmail). This repo is the migration target for the Notion Custom Agent → Cowork "Email Triage" workflow, redesigned to run unattended in Claude cloud sessions multiple times a day without context blowups or Gmail rate-limit trouble.

## Why the redesign

The Cowork version failed for structural reasons, not logic reasons:

1. **Laptop-bound scheduling.** Runs were skipped when the machine was off, backlogs piled up, and the next run drowned in context. → Fixed by running as cloud Routines (sessions run regardless of any device).
2. **Fragile state.** `last_run_date` / `run_status` lived in a Notion page and required aborted-run detection. → Replaced entirely by **Gmail labels as the state machine**. A missed run just means more unprocessed mail waiting; nothing jams.
3. **Unbounded runs.** A big backlog meant one giant run. → Every playbook has a **hard per-run cap**. Backlogs drain across runs automatically; no run ever needs a big context window.
4. **Everything cost tokens.** → A **deterministic rules table** (`config/rules.yaml`) classifies known senders with zero judgment. Model reasoning is spent only on unknown senders, and only on headers in Tier 1.

## Architecture

Three independent Routines, connected only through Gmail labels (durable, idempotent handoffs — no shared session, no shared files needed at runtime):

```
                        ┌─────────────────────────────────────────────┐
 in:inbox -Triaged ──►  │ TIER 1  (3-4×/day, headers only, ≤40/run)   │
                        │ rules.yaml match → else judgment            │
                        │ label + archive bulk; priority gate         │
                        └──────┬──────────────────────┬───────────────┘
                               │ +Tier 2 Queue        │ +Signal (archived)
                               ▼                      ▼
      ┌────────────────────────────────┐   ┌─────────────────────────────┐
      │ TIER 2  (daily, ≤8 threads)    │   │ TIER 3  (weekly, ≤12 items) │
      │ full read, draft replies,      │   │ newsletter signal mining +  │
      │ contact enrichment proposals   │   │ workstream status matching  │
      │ → +Tier 2 Done                 │   │ → +Tier 3 Done, digest page │
      └────────────────────────────────┘   └─────────────────────────────┘
```

Every tier starts by loading `playbooks/shared.md` (label IDs, Notion data sources, priority-context loader, Gmail API discipline) and ends with a push notification **only if something needs Robert** — silence on empty runs.

### State machine (Gmail labels)

| Label | Meaning |
|---|---|
| `Triaged` | Tier 1 has processed this thread. Tier 1 only ever looks at `in:inbox -label:Triaged`. |
| `Tier 2 Queue` | Gate-passed actionable thread awaiting deep processing. |
| `Tier 2 Done` | Tier 2 finished (drafted / enriched). |
| `Signal` | Gate-passed newsletter, archived, awaiting Tier 3 mining. |
| `Tier 3 Done` | Tier 3 consumed it. |
| `Archived by Notion Agent` | Audit marker on anything the agent archived. |

Category labels (`Reply`, `Follow Up`, `Action`, `FYI`, `Marketing`, `Newsletters`, `Springbranch`) keep their original semantics — see `playbooks/shared.md`.

This is idempotent by construction: re-running any tier over an already-processed thread is a no-op because the query excludes it.

## Setting up the Routines

`CronCreate` inside a session is session-bound (dies with the session, 7-day cap), so scheduling lives in **claude.ai Routines / Claude Code scheduled sessions tied to this repo's environment**. Create three:

| Routine | Schedule (ET, off-peak minutes on purpose) | Prompt |
|---|---|---|
| Email Tier 1 | 07:20, 12:40, 17:10, 21:30 daily | `Read playbooks/tier1.md in this repo and execute it exactly. It is the complete task.` |
| Email Tier 2 | 06:50 daily | `Read playbooks/tier2.md in this repo and execute it exactly. It is the complete task.` |
| Email Tier 3 | Sunday 18:20 | `Read playbooks/tier3.md in this repo and execute it exactly. It is the complete task.` |

Notes:
- Tier 2 runs *before* the morning Tier 1 on purpose: drafts from yesterday's queue are ready when Robert checks email; the 07:20 Tier 1 then handles overnight arrivals.
- All caps are tuned so a single run stays small: Tier 1 ≈ 40 header-only threads; Tier 2 ≈ 8 full threads; Tier 3 ≈ 12 newsletter bodies. At 4×/day, a 200-thread backlog clears in under two days with no intervention.
- Frequency can go up safely — cost per Tier 1 run scales with *new mail since last run*, not schedule density.

## Token & rate-limit budget

- **Gmail:** All calls sequential, ≥150 ms apart. Worst-case Tier 1 run ≈ 1 search + ~2 calls/thread ≈ 85 calls over ~15 s — far below the concurrent-request 429 threshold that plagued the original. On any 429: wait, halve pace, resume.
- **Tokens:** Tier 1 never fetches a body (`THREAD_VIEW_MINIMAL` gives sender/subject/snippet). Rules-matched threads consume near-zero reasoning. Tier 2/3 read bodies but are capped and read one thread at a time.
- **Zero-token endgame:** Tier 1 proposes new `rules.yaml` entries when it sees repeat senders, and periodically nominates the most frequent rules as **native Gmail filters** (label+archive at delivery, no agent involvement at all). The rules table is the staging area; Gmail filters are the graduation.

## Learning loop

- Tier 1 appends proposed sender rules to `config/rules-proposed.yaml`, commits, and pushes. Review, move keepers into `config/rules.yaml`, delete the rest — or ask any session to do it.
- Feedback on drafts/classifications → edit the relevant playbook directly; it's version-controlled now.

## What deliberately changed from the Notion originals

- **Single account.** The Google Workspace account is sunset; Springbranch mail arrives via ForwardEmail already carrying the `Springbranch` label (Gmail filter). All dual-account logic is gone.
- **`last_run_date` / `run_status` config** → replaced by the `Triaged` label (see above).
- **Ephemeral `gate_passed` list** → durable `Tier 2 Queue` / `Signal` labels.
- **"Abort if Life Goals query fails"** → resilient fallback: retry, then use the cached snapshot in `config/priority-context.md` (refreshed on every successful run), and if that's stale, gate over-inclusively. Observed behavior: the Notion SQL endpoint times out cold and succeeds warm, so the retry matters.
- **Mid-run chat questions (backlog approval, reply-all polls, stale-Reply polls)** → impossible unattended. Converted to: caps (no approval needed), draft-to-primary-sender with a flag in the notification, and a weekly stale-Reply report in Tier 3.
- **Draft From-address:** the Gmail MCP `create_draft` can't set a From alias. Replies on Springbranch threads are created with `replyToMessageId` (Gmail usually picks the alias on reply if "reply from same address" is enabled) and flagged in the notification so Robert checks the From line before sending.
