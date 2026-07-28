# Gmail Label ID Map

Search queries via the Gmail MCP tools require label **IDs**, not display
names. Canonical map (verified 2026-07-28 via `list_labels`). If a label is
missing at runtime, re-run `list_labels` rather than trusting this file
blindly — but do not re-list labels on every run; this map changes rarely.

| Label name | Label ID | Role |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied, awaiting response |
| Action | `Label_117` | Needs a click/decision, not words |
| FYI | `Label_109` | Review-only; archived when solo |
| Marketing | `Label_114` | Promotional; always solo, always archived |
| Newsletters | `Label_118` | Non-promotional bulk; archived after gate check |
| Springbranch | `Label_8279485846959165822` | Arrived via robert@springbranch.partners forward (applied by Gmail filter) |
| Triaged | `Label_123` | **State:** Tier 1 has processed this thread |
| Tier 2 Queue | `Label_124` | **State:** awaiting Tier 2 deep processing |
| Tier 2 Done | `Label_121` | **State:** Tier 2 finished |
| Tier 3 Done | `Label_122` | **State:** newsletter mined by intel routine |
| Signal | `Label_120` | High-signal item surfaced by intel routine |
| Archived by Notion Agent | `Label_116` | Audit marker for automated archiving |
| Notes | `Label_119` | (unused by routines) |

System labels `INBOX`, `UNREAD`, `IMPORTANT`, `SPAM` are used by ID directly.

## Query cookbook

- Tier 1 fetch: `in:inbox -label:Label_123` (newest first, capped)
- Tier 2 queue: `label:Label_124 -label:Label_121`
- Intel newsletter queue: `label:Label_118 -label:Label_122 newer_than:7d`
- Archive audit: `in:inbox label:Label_114 -label:Label_116` and
  `in:inbox label:Label_118 -label:Label_116`
- Reply resolution: `in:inbox label:Label_8246006494034532062`
