# email-routine

Cloud-scheduled email triage for rjmckayiv@gmail.com (+ forwarded
robert@springbranch.partners traffic). Migrated from the Notion/Cowork agent stack —
see `DESIGN.md` for what changed and why, `CLAUDE.md` for the shared operating rules.

## Architecture

```
                       ┌────────────────────────────────────────────┐
 Gmail inbox ──────────►  Tier 1  (2–3×/day, headers only, cap 40)  │
   -label:Triaged      │  senders.yaml first → model for unknowns   │
                       └───┬──────────────┬─────────────────────────┘
                           │ Tier 2 Queue │ Signal            (labels ARE the queues)
                           ▼              ▼
              ┌────────────────────┐  ┌─────────────────────────────┐
              │ Tier 2 (daily,     │  │ Tier 3 (weekly: newsletters │
              │ cap 8): full reads,│  │ cap 12 + workstream ATS/    │
              │ drafts, enrichment │  │ agent searches, cap 15)     │
              └────────┬───────────┘  └──────────┬──────────────────┘
                       ▼                         ▼
              Gmail drafts (unsent)      reports/signal-*.md
              state/pending-crm.md       state/pending-crm.md
              PushNotification           PushNotification
```

State lives in Gmail labels (`Triaged`, `Tier 2 Queue`, `Signal`, `* Done`) — no
timestamps, so missed runs never pile up; backlogs drain at the per-run cap.

## Setup — create three scheduled routines

Point each at this repo (branch `main` after merging). Suggested prompts:

| Routine | Schedule (ET) | Prompt |
|---|---|---|
| Email Tier 1 | 07:00, 12:30, 18:00 daily | `Read CLAUDE.md, then execute routines/tier1-triage.md.` |
| Email Tier 2 | 07:30 weekdays | `Read CLAUDE.md, then execute routines/tier2-deep.md.` |
| Email Tier 3 | 18:00 Sunday | `Read CLAUDE.md, then execute routines/tier3-signal.md.` |

Each routine needs the Gmail and Notion connectors enabled (Tier 1 works Gmail-only if
Notion is down — it falls back to `context/priority-context.md`).

## First-run notes

- ~201-thread backlog as of 2026-07-17 drains automatically in ~2 days, or run an
  interactive session: *"run routines/tier1-triage.md repeatedly until the backlog is clear."*
- After week one, review Tier 1's filter suggestions in `state/state.json` and create
  native Gmail filters for the noisiest senders (zero-token disposal).
- Springbranch drafts: the Gmail API tool can't set the From alias — enable Gmail's
  "reply from the same address the message was sent to" setting and check the From line
  on drafts flagged `reply-from: springbranch`.

## Layout

- `CLAUDE.md` — shared rules: labels + IDs, safety rails, gate protocol, notification policy
- `routines/` — the three executable instruction sets
- `rules/senders.yaml` — deterministic sender dispositions (grows via learning loop)
- `context/priority-context.md` — Life Goals snapshot (fallback; live query wins)
- `state/` — advisory run stats + staged CRM proposals
- `reports/` — weekly signal digests
- `DESIGN.md` — migration rationale, limitations, cutover plan
