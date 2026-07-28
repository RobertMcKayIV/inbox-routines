# inbox-routines

Claude Code migration of the Notion/Cowork email-triage workflow for
`rjmckayiv@gmail.com` (+ `robert@springbranch.partners` via ForwardEmail).

- `ARCHITECTURE.md` — design rationale, options considered, open questions
- `routines/triage.md` — Tier 1 + Tier 2 routine (4×/day)
- `routines/intel.md` — Tier 3 newsletter/workstream routine (weekly)
- `rules/senders.yaml` — deterministic sender rules (checked before any model reasoning)
- `docs/gmail-labels.md` — label-ID map + query cookbook
- `docs/notion-sources.md` — pinned Notion collection IDs + hard-gate rule

State lives in Gmail labels (`Triaged`, `Tier 2 Queue`, `Tier 2 Done`,
`Tier 3 Done`), never in this repo or a run-date. See ARCHITECTURE.md.
