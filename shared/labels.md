# Gmail Label Taxonomy & State Machine

Account: `rjmckayiv@gmail.com` (also receives `robert@springbranch.partners` via ForwardEmail).
Label IDs verified live on 2026-07-09 via `list_labels`. **Gmail search queries must use the
IDs, not the display names** (the MCP `search_threads` tool matches `label:` on IDs).

## Category labels (what a thread *is*)

| Label | ID | Meaning | Inbox? |
|---|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response | stays |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their answer | stays |
| Action | `Label_117` | Needs a click/decision, not words | stays |
| FYI | `Label_109` | Automated/system mail needing review only | archived if solo |
| Marketing | `Label_114` | Ads, promos, cold sales pitches | archived, always solo |
| Newsletters | `Label_118` | Non-promotional newsletters | archived, always solo |
| Springbranch | `Label_8279485846959165822` | Forwarded from robert@springbranch.partners (applied automatically by an existing Gmail filter — do not apply manually) | n/a |

### Combination rules
- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo and always archived. If a thread genuinely needs an
  actionable label, it is not Marketing or a Newsletter.
- Solo FYI is archived after labeling. FYI + (Action or Reply) stays in the inbox — never
  archive it.
- When in doubt between Reply and Action: needs words → Reply; needs a click/decision → Action.

## State labels (where a thread is in the pipeline)

| Label | ID | Set by | Meaning |
|---|---|---|---|
| Triaged | `Label_123` | Tier 1 | Tier 1 has processed this thread |
| Tier 2 Queue | `Label_124` | Tier 1 | Queued for deep processing |
| Tier 2 Done | `Label_121` | Tier 2 | Deep processing complete |
| Signal | `Label_120` | Tier 1 | Gate-passed newsletter / workstream mail queued for Tier 3 |
| Tier 3 Done | `Label_122` | Tier 3 | Intel extraction complete |
| Archived by Notion Agent | `Label_116` | Tier 1 | Audit marker: this agent archived the thread (legacy name kept to avoid churn) |

## Queue queries (canonical)

```
Tier 1 work:  in:inbox -label:Label_123
Tier 2 work:  label:Label_124 -label:Label_121
Tier 3 work:  label:Label_120 -label:Label_122
```

## Mechanics

- **Archive** = `unlabel_thread` with `["INBOX"]`.
- **Spam** = `apply_sensitive_thread_label` — obvious phishing only; borderline → Marketing.
- Apply all of a thread's labels in **one** `label_thread` call (labels + state + audit marker
  together), then archive if applicable. Strictly sequential across threads; on HTTP 429, wait
  and retry — never parallelize label operations.
- `Notes` (`Label_119`) is not part of this workflow. Leave it alone.
