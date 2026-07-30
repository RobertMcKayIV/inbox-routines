# Tier 3 — Newsletter signal & workstream intelligence (scheduled, weekly)

Mines gate-passed newsletters for goal-relevant signal and processes workstream status
emails (literary agent responses, job-application ATS mail). Digest is the product; all
Notion status updates are staged, never written. Previously designed in Cowork but never
run — this is its first production incarnation.

## Step 0 — Load context

Read `config/settings.json`, `state/state.json`, `state/pending-approvals.json`.
Query the Priority Context Block (same Life Goals query as Tier 1). Abort + notify if
Notion is unreachable.

## Step 1 — Build two queues

**Workstream queue** (processed FIRST; the Life Goals gate does NOT apply — active
submissions auto-pass):
- Literary: settings `workstream_queries.literary`
- Jobs: settings `workstream_queries.job_applications`, restricted to senders whose
  domain suffix-matches `settings.ats_domains`
- Plus anything Tier 2 flagged as workstream in its notifications this week.
- Skip threads already carrying `Tier 3 Done`.

**Newsletter queue**: `label:<Newsletters-ID> -label:<Tier 3 Done-ID> newer_than:7d`
(archived included — Tier 1 archives newsletters). Apply the hard gate on sender +
subject only; discard failures without reading. Cap gate-passers at
`caps.tier3_max_newsletters_per_run`, newest first; note discards and overflow.

## Step 2A — Workstream emails (one at a time, full read)

**Literary**: fetch open agents —
`SELECT url, "Name", "Status", "Email" FROM "<literary_agents>" WHERE "Status" NOT IN
('Passed', 'Signed', 'Decided Not to Submit')`. Match sender email/domain, then sender
name. Status mapping (form-email language):
| Signal | Proposed status |
|---|---|
| "not the right fit" / "pass" / "won't be moving forward" / "wish you the best" | Passed |
| full manuscript request | Full Request — ⚑ HIGH PRIORITY |
| partial / "first X pages" | Full Request — ⚑ |
| bare query acknowledgment | no change; stage Touchpoint only |
| anything needing an actual reply | surface in digest, no status change |

**Jobs**: fetch open applications —
`SELECT url, "Job Title", "Status" FROM "<job_applications>" WHERE "Status" NOT IN
('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline', 'Decided Against')`.
Match by sender domain / company name in subject.
| Signal | Proposed status |
|---|---|
| form rejection language | Rejected |
| interview / next round | Interview — ⚑ |
| offer language | Offer — ⚑ HIGH PRIORITY |
| "application received" | skip entirely (noise) |

Matched → stage `literary_status_update` / `job_status_update` in
`state/pending-approvals.json` with the evidence quote. Unmatched → "unmatched
workstream" section of the digest. A form rejection still gets staged — it's a real
status change.

## Step 2B — Newsletters (subagent per newsletter)

For each gate-passed newsletter, spawn a subagent with the Priority Context Block that
reads the full body and returns only extracted signal items:
`{type: Person|Organization|Opportunity|Article|Event, what (1 sentence), why_signal
(which goal + why actionable), action (reach out / add to Media / check job board /
attend / none yet), source}`.

Extract nothing that doesn't map to a goal. Noise to reject: trend news with no one to
engage, stats with no action path, anything stale within a month.

Apply `Tier 3 Done` to every processed newsletter (and to gate-failed ones from this
window, so next week's search shrinks). Sequential mutations, standard spacing.

## Step 3 — Digest and finish

1. Write the digest to `reports/<YYYY-MM-DD>-intel.md`: workstream section first
   (flagged items on top), then newsletter signal grouped by goal domain, then
   no-signal list with one-line reasons.
2. Stamp `state.tier3`, commit (`tier3: <date> digest`), pull-rebase, push with retries.
3. Notify (always): lead with ⚑ flags (full requests, interviews, offers), then top 3
   signal items, staged-update count, and a pointer to the digest file. Remind about
   `routines/approvals.md` if anything was staged.
