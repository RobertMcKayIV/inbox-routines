# inbox-routines

Scheduled Claude Code routines that keep rjmckayiv@gmail.com (+ forwarded
robert@springbranch.partners mail) triaged, drafted, and mined for signal — the cloud
migration of the Notion/Cowork email workflow.

- **`docs/DESIGN.md`** — architecture, rationale, and migration plan. Start here.
- **`routines/`** — the three routine prompts:
  - `tier1-triage.md` — 4×/day header-only label/archive pass (Gmail labels are the
    queue and the watermark; no state file)
  - `tier2-enrich.md` — daily full-read pass: reply drafts, contact enrichment,
    Touchpoints, staged approvals
  - `tier3-intel.md` — weekly newsletter signal + literary/job workstream status pass
  - `_shared/life-goals-gate.md` — the Life Goals priority context + hard gate every
    run loads first
- **`rules/`** — deterministic layer: `labels.json` (pinned Gmail label IDs),
  `senders.json` (Tier 0 sender rules, grown by the learning loop via commits)
- **`scripts/classify.py`** — Tier 0 classifier: bulk mail is filed by rule; only
  unknown senders reach model reasoning
