# Gmail labels & API practices

Account: rjmckayiv@gmail.com (also receives robert@springbranch.partners via ForwardEmail).

## Label IDs

Gmail search and label tools take **IDs, not names**. Canonical table (verified 2026-08-05
via `list_labels` — re-verify only if a call errors):

| Name | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied, awaiting their answer |
| Action | `Label_117` | Needs a click/decision, not prose |
| FYI | `Label_109` | Automated, review-only |
| Marketing | `Label_114` | Promos, cold sales, fundraising blasts |
| Newsletters | `Label_118` | Non-promotional newsletters |
| Springbranch | `Label_8279485846959165822` | Forwarded from robert@springbranch.partners |
| Archived by Notion Agent | `Label_116` | Audit marker for agent-archived threads |
| Triaged | `Label_123` | **Tier 1 done-marker (the work-queue anchor)** |
| Tier 2 Queue | `Label_124` | Handoff: needs Tier 2 (draft / enrichment) |
| Tier 2 Done | `Label_121` | Tier 2 done-marker |
| Signal | `Label_120` | Gate-passed newsletter, pending Tier 3 |
| Tier 3 Done | `Label_122` | Tier 3 done-marker |

System labels by name: `INBOX`, `UNREAD`, `IMPORTANT`, `SPAM`.

## Label combination rules

- Reply / Follow Up / Action may coexist on one thread.
- Marketing and Newsletters are always solo among category labels, and always archived.
- Solo FYI is archived; FYI + an actionable label stays in the inbox.
- Every thread Tier 1 touches gets `Triaged`, whatever else happens.
- Archiving = `unlabel_thread` with `["INBOX"]`, plus apply `Label_116` as audit marker.

## API practices (validated live)

- **Concurrency:** at most 4 Gmail calls in flight; issue batches of ≤4, wait for each
  batch to return before the next. Never fan out label calls across dozens of threads at
  once — Gmail's per-user concurrent-request limit (~60) also counts other clients.
- **On HTTP 429:** stop, wait ~30s, resume where you left off. Label application is
  idempotent, so re-running a batch is safe.
- **Searches:** use `view: THREAD_VIEW_MINIMAL` (subject + snippet) for triage;
  never fetch full threads in Tier 1. `pageSize` ≤ 50.
- **Caps are hard.** If a queue is larger than the run's cap, process the cap and report
  the remainder count — never extend a run to "finish".
