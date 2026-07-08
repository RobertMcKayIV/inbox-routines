# Setup & Go-Live Checklist

## 1. One-time Gmail housekeeping (manual, in Gmail settings)
- [ ] **Springbranch filter** (replaces the old two-account logic): filter on
  `deliveredto:robert@springbranch.partners` → apply label `Springbranch`, never spam.
  Zero-token identification of professional mail forever after.
- [ ] Confirm send-as alias robert@springbranch.partners is configured in Gmail
  (Settings → Accounts) so drafts can be flipped to it before sending.
- [ ] Optional: retire the old "Archived by Notion Agent" label once `Agent/Archived`
  takes over (keep it for history; nothing here touches it).
- [ ] As Tier 1 suggests high-volume senders, graduate them to real Gmail filters
  (skip-inbox + label) — the cheapest rung of the determinism ladder.

## 2. Merge
Routines run in fresh sessions that clone the **default branch**. Merge the PR branch
(`claude/optimistic-carson-0ovpkh`) into `main` before scheduling anything.

## 3. Create the schedules (Claude Code → this repo → scheduled sessions)
Times below are suggestions — adjust to your timezone/rhythm.

| Routine | Cadence | Prompt |
|---|---|---|
| Tier 1 Triage | Daily 07:00, 12:30, 17:30 | `Read and follow routines/tier1-triage.md.` |
| Tier 2 Deep Pass | Weekdays 07:45 | `Read and follow routines/tier2-deep.md.` |
| Tier 3 Intel | Sundays 18:00 | `Read and follow routines/tier3-intel.md.` |

Each scheduled session must have the Gmail and Notion connectors enabled (and
network access for them). Tier 1 before Tier 2 in the morning is deliberate — Tier 2
drains the queue Tier 1 just filled, so drafts are ready with coffee.

## 4. Dry-run validation (ships enabled)
`config/settings.json → "mode": "dry-run"` — every run reports exactly what it would
do (notification prefixed `[DRY RUN]`) and touches nothing. Let Tier 1 dry-run once
or twice, sanity-check the classifications, then:
- [ ] Flip `"mode"` to `"live"` and commit to main.
- [ ] Set `notify_on_clean_run` to `false` once you trust it (Tier 1 goes silent on
  uneventful runs; Tier 2/3 always report).

## 5. Clear the current backlog
Start an interactive session in this repo and say: **"Run routines/backlog-blitz.md."**
It confirms scope with you, sweeps the pile in resumable pages of 25, and hands the
high-signal remainder to the scheduled Tier 2 run.

## 6. Later / optional
- Set `notion.proposals_page` to a Notion page ID to collect staged People/Org
  proposals there instead of notification-only.
- Set `notion.digest_parent_page` for durable weekly Tier 3 digests in Notion.
- `auto_learn_rules: true` lets routines commit new sender-rules themselves
  (default off: they suggest, you approve).
- If volume grows: port `config/sender-rules.json` to Make.com scenarios so rung-2
  determinism costs zero tokens too.
