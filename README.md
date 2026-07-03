# inbox-routines

Cloud-scheduled email triage for rjmckayiv@gmail.com (+ forwarded robert@springbranch.partners).
Migrated from Notion/Cowork custom agents — rationale and decisions in `docs/DESIGN.md`.

## Layout

```
docs/DESIGN.md              why it's built this way, autonomy boundaries, open questions
routines/triage.md          Routine A — 3×/day label/archive/draft pass (Gmail only)
routines/intel.md           Routine B — weekly newsletter signal + workstream + enrichment
shared/policy.md            labels, decision tree, drafting voice, family handling
shared/priority-context.md  cached Life Goals gate, refreshed weekly by Routine B
config/senders.json         deterministic sender rules; grows over time
```

## One-time setup (Robert)

1. **Gmail filters** (Settings → Filters — zero-token deterministic layer):
   - `to:robert@springbranch.partners` → apply label `Springbranch`, never send to spam
   - As triage runs suggest repeat bulk senders, add: `from:<sender>` → apply label
     `Marketing` (or `Newsletters`), skip inbox
2. **Gmail alias behavior:** Settings → Accounts → *"Reply from the same address the
   message was sent to"* — makes Springbranch reply drafts pick the right From when opened.
3. **Scheduled routines** (Claude Code cloud, this repo):
   - **Triage** — 3×/day (suggested 07:00 / 12:00 / 17:00 CT):
     `Read routines/triage.md and execute it end to end. Scheduled run — obey all caps.`
   - **Intel** — weekly Sunday 18:00 CT:
     `Read routines/intel.md and execute it end to end. Scheduled run.`
4. **Backlog drain** (first time / after any long outage): in an interactive session say
   `Run routines/triage.md in backlog mode` and watch it drain.

## Operating principles (short version)

- Gmail labels are the only state (`Agent/Triaged` marker); runs are idempotent and
  backlogs drain across runs under hard caps.
- Scheduled runs label, archive, and create drafts. They never send email and never write
  to CRM databases without confirmation (full table: `docs/DESIGN.md` D6).
- Notifications only when there's something to act on.
