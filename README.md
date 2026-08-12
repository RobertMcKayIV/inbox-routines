# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (+ forwarded robert@springbranch.partners),
migrated from Notion/Cowork custom agents. Full rationale in [`docs/DESIGN.md`](docs/DESIGN.md).

## Layout

```
routines/   one file per scheduled routine — the executable prompt
shared/     labels & IDs, priority-context loader, drafting rules
rules/      senders.tsv — deterministic sender → disposition table
docs/       design doc
```

## How it works in one paragraph

Gmail **labels are the state** (`Triaged`, `Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`), so
missed runs never pile up — the queue query just returns whatever's left, and per-run caps
bound every run's context. Tier 1 runs every few hours on metadata only (no thread bodies);
Tier 2 runs daily reading only the small gate-passed queue, drafting replies and enriching
contacts; Tier 3 runs weekly over newsletters and workstream mail. A deterministic sender
table and native Gmail filters absorb repeat traffic so the model judges less over time.

## Wiring the schedules (do this in claude.ai → Routines)

Create one scheduled routine per row. Stored prompt template:

> Read `routines/<FILE>` in the robertmckayiv/email-routine repo and execute it exactly.
> Follow its caps and notification policy strictly.

| Routine | File | Suggested schedule |
|---|---|---|
| Email Tier 1 — Triage | `routines/tier1-triage.md` | every 3h, 7am–10pm (`23 7-22/3 * * *`) |
| Email Tier 2 — Actioning | `routines/tier2-actioning.md` | daily 8:41am |
| Email Tier 3 — Intel | `routines/tier3-intel.md` | Sundays 5:07pm |
| Backlog burn-down (temp) | `routines/backlog-burndown.md` | every 4h until done, then delete |

## One-time setup checklist

- [ ] Bulk-archive ancient inventory (Gmail UI): search
      `in:inbox older_than:6m -label:Reply -label:Action -is:starred` → select all → archive
- [ ] Gmail filter: `to:(robert@springbranch.partners)` → apply label **Springbranch**
- [ ] Gmail setting: "Reply from the same address the message was sent to" (for the
      Springbranch alias on drafts)
- [ ] Create the four routines above
- [ ] After a week: tune caps/cadences in the routine files (they're just markdown — edit, commit)
