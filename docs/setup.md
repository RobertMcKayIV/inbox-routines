# One-time setup

## 1. Verify connectors

Each routine session needs: **Gmail** (rjmckayiv@gmail.com), **Notion**, and
this repo. Labels already exist (verified 2026-07-13 — see `config/labels.yaml`);
no Gmail bootstrap needed.

## 2. Create the three schedules

Create three scheduled routines (times assume America/Chicago — adjust):

| Routine | Suggested schedule | Prompt |
|---|---|---|
| Triage | Daily 7:30am, 12:30pm, 5:30pm | "Clone robertmckayiv/email-routine, read CLAUDE.md, then execute routines/triage.md." |
| Deep pass | Daily 8:15am (after morning triage) | "Clone robertmckayiv/email-routine, read CLAUDE.md, then execute routines/deep-pass.md." |
| Intel digest | Sunday 6:00pm | "Clone robertmckayiv/email-routine, read CLAUDE.md, then execute routines/intel-digest.md." |

Missed runs are harmless by design — the label queues just carry over.

## 3. Recommended native Gmail filters (zero-token tier)

The MCP has no filter API; create these in Gmail → Settings → Filters:

1. **Springbranch tagging** — Matches: `deliveredto:robert@springbranch.partners`
   → Apply label `Springbranch`, never send to spam. (Replaces the old
   Workspace-side handling now that ForwardEmail forwards everything.)
2. Any sender the triage notifications flag as a filter candidate — typically
   `from:<sender>` → apply label (`Marketing`/`Newsletters`/`FYI`) + Skip inbox
   + apply `Triaged` and `Archived by Notion Agent`. Applying `Triaged` in the
   filter takes the sender out of the routine's queue entirely.

## 4. Gmail send-as check

Settings → Accounts → "Send mail as": confirm a
`robert@springbranch.partners` alias still exists after the Workspace sunset
(ForwardEmail offers SMTP credentials for this), and enable **"Reply from the
same address the message was sent to."** Drafts created by the deep pass rely
on this — the API cannot set the From address.

## 5. Clearing the current backlog

Option A (recommended): one interactive session — "read CLAUDE.md and run
routines/triage.md repeatedly until the queue is empty, checking in with me
every 300 threads." Supervised, done in an afternoon.

Option B: let the schedule drain it at ~450 threads/day. Nothing breaks; it
just takes longer, and triage notifications will report remaining backlog.
