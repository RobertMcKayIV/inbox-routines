# Setup checklist

What Robert needs to do once to turn this repo on. Everything else runs itself.

## 1. Merge this branch

The scaffolding lives on `claude/optimistic-carson-ih3qia`. Review, merge to `main`.
Scheduled routines should run against `main`.

## 2. Create the Routines (claude.ai/code scheduled tasks)

Cloud scheduling is what fixes the laptop-off problem — sessions run in Anthropic's
infra regardless of your machine. Create four schedules on this repo, each with a
one-line stored prompt (the repo file is the real program, so prompt edits are just
commits — no need to touch the schedule again):

| Routine | Suggested cadence | Stored prompt |
|---|---|---|
| Tier 1 triage | 3x/day, e.g. 7:40am / 12:40pm / 5:40pm | `Read routines/tier1-triage.md in this repo and execute it exactly.` |
| Tier 2 deep | daily, e.g. 6:20am | `Read routines/tier2-deep.md in this repo and execute it exactly.` |
| Tier 3 intel | weekly, Sunday evening | `Read routines/tier3-intel.md in this repo and execute it exactly.` |
| Backlog burndown | every 2–3h until drained, then **delete** | `Read routines/backlog-burndown.md in this repo and execute it exactly.` |

Notes:
- Off-peak minutes (`:40`, `:20`) are deliberate — avoid :00/:30 stampedes.
- Order matters slightly: run Tier 2 before the day's first Tier 1 so it consumes
  yesterday's queue, or after — either is fine, the label queue makes ordering safe.
- The routine that generated this migration (the "reflect and ideate" prompt) should be
  **retired or repurposed** into the Tier 1 schedule — otherwise it will re-run the
  migration design every time it fires.
- Each schedule needs the same connectors this session had: **Gmail** and **Notion**
  (Tier 1/2/3), Gmail only for burndown. GitHub access to this repo comes with the
  environment.

## 3. Verify Gmail plumbing

- [x] `Springbranch` label auto-applied to ForwardEmail traffic — confirmed working
      during migration recon (2026-07-30).
- [ ] Confirm `robert@springbranch.partners` is configured as a **send-as alias** in
      Gmail (Settings → Accounts) so replies to Springbranch mail can come from the
      right address. The MCP draft tool may not set From; drafts will carry a
      `[SEND FROM springbranch alias]` marker when it matters — check before sending.
- [ ] Optional but high-leverage: create the Gmail filters the Tier 1 notifications
      suggest. Each one permanently removes a sender from the token budget.

## 4. Decide the backlog question

~805 unread inbox threads predate the migration. Options:
- **Recommended**: enable the burndown routine (2–3 days at 75 threads/run, headers
  only, no drafts). It also seeds `config/rules.json` fast, which makes everything
  cheaper afterward.
- Alternative: declare email bankruptcy on everything older than some date (a manual
  one-time archive sweep in Gmail: `in:inbox is:unread before:2026/06/01` → archive
  all), then burn down only the recent remainder.

## 5. Periodically (monthly-ish, interactive)

Open a session on this repo and run `routines/approvals.md` — it applies staged Notion
writes and doubles as the maintenance visit (review auto-promoted rules, stale Reply
list, filter suggestions).

## Known limitations / honest caveats

- **Marking spam**: the Gmail MCP toolset has label tools but marking-as-spam may be
  limited; Tier 1 will report suspected spam even when it can't move it.
- **No filter creation via API** — filter suggestions are copy-paste manual.
- **Reply-all** decisions are never made autonomously; drafts go to the primary sender
  and the notification asks.
- **Nothing is ever sent, deleted, or written to Notion CRM records autonomously**,
  except Touchpoints on exact People matches (grandfathered from the legacy Tier 2
  design). If even that feels too much, flip it to staged in `tier2-deep.md` Step 2b.
