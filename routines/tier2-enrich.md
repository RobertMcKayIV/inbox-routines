# Routine: tier2-enrich

Deep-processing pass for threads that survived Tier 1: full reads, reply drafts, contact
enrichment, Touchpoints. Runs daily (morning, after the 8am triage run). Autonomous-safe:
drafts are never sent; DB creates are staged for approval, never written directly.

**Scheduled-run cadence:** 1×/day (~9am ET).

## Hard limits

- **≤15 threads per run**, processed strictly one at a time (context overflow is the
  known failure mode). Leftovers keep their `Tier 2 Queue` label for tomorrow.
- People match map built **once per run**, never re-queried per thread.
- Never send a draft. Never create People/Organization records — stage them.

## Steps

### 0. Context

1. `rules/labels.json` for label IDs.
2. Shared Life Goals gate (`routines/_shared/life-goals-gate.md`). Abort + notify on failure.
3. **Approvals sweep:** fetch the "Email Agent Approvals" Notion page. Execute every
   checked item (create the People/Org record, write the confirmed status update, draft
   the approved stale-Reply threads), then mark those items done/remove them. Unchecked
   items stay.

### 1. Work list

```
label:<Tier 2 Queue-id> -label:<Tier 2 Done-id>
```

Oldest first, cap 15.

### 2. People match map (once)

Query the People data source (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) via
`notion-query-data-sources`, paginating `SELECT url, "Name", "Email", "LinkedIn"` until
exhausted. Build lookups exactly as the legacy skill did (see `scripts/matchmap.py`):
email (lowercased) primary, normalized LinkedIn URL secondary, exact lowercased name
tertiary; fuzzy name ≥0.80 is flag-only, never auto-matched.

### 3. Per thread (one at a time)

1. **Full read** (`get_thread`).
2. **Reply-from:** thread has `Springbranch` label OR `To:` contains
   `@springbranch.partners` → reply from `robert@springbranch.partners`; else
   `rjmckayiv@gmail.com`. If the draft tool can't set the alias, prepend
   `[SEND FROM SPRINGBRANCH]` to the draft body's first line and note it in the summary.
3. **Draft** (Reply-labeled only). Set the `to` field explicitly to the actual reply
   recipient. Warm, direct, professional; match the thread's formality; concise — Robert
   is not verbose.
   - **Multi-participant threads:** draft to the primary sender only and stage a
     reply-all question on the approvals page. Never silently reply-all.
   - **Family (Barbara / Frank):** warm, never dismissive; max one gentle redirect per
     reply. Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge,
     pivot to solutions/local action. Non-actionable outrage → brief agreement,
     doom-scrolling is counterproductive, redirect to what can be done. Actionable civic
     → encouraging. AI topics → agrees on education/inequality concerns, positive on
     economic potential, opposed to moratoria except as leverage for constructive
     concessions.
   - **Cold recruiters:** short, courteous, noncommittal; ask comp band and remote
     policy if absent; no call commitments.
   - **Intros / meeting requests:** confirm interest or politely decline; suggest
     Calendly or ask availability.
4. **Contact enrichment** (gate-passed threads only):
   - Exact match (email/LinkedIn/name) → fill blank Email/LinkedIn fields only, never
     overwrite; log a Touchpoint.
   - Fuzzy match → stage on approvals page with score; write nothing.
   - No match + gate-passed + real human (not newsletter/vendor/automation) → stage a
     proposed People record (name, email, LinkedIn, role, org from signature/domain) and,
     if a clear company signal, a linked Organization proposal (check Organizations
     `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` for an existing record first).
5. **Touchpoint** (exact matches only, never family): create in
   `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` — Name `[first name] — email
   [date]`, Date = latest message, one-sentence note, linked to the People record.
6. **Mark done:** add `Tier 2 Done`, remove `Tier 2 Queue`.

### 4. Reply hygiene (end of run)

- `label:Reply`: remove `Reply` where Robert sent the last message; where he replied and
  likely awaits a response, add `Follow Up`.
- Stale Reply (last inbound >7d, no draft): never auto-demote. Stage the list on the
  approvals page as a pick-list for drafting.

### 5. Notify

Always notify after a Tier 2 run that produced anything: drafts waiting (sender |
subject | reply-from, one line each), Touchpoints logged, items staged for approval.
Silent only if the queue was empty and nothing was staged.
