# Routine: Deep Pass (Tier 2)

Full-content processing of threads Tier 1 queued. Drafts replies (never sends), enriches
contacts, logs Touchpoints for exact matches, stages everything else for approval.

**Cap: 8 threads per run**, oldest first (don't let queued threads rot). Full email bodies
are read **only inside per-thread subagents** — the orchestrator handles verdict JSON only.

## Steps

1. **Load context.** Read `routines/context.md`. Run the Life Goals query. On failure:
   abort + notify.

2. **Fetch queue.** `search_threads` query `label:Label_124 -label:Label_121`
   (Tier 2 Queue, not Tier 2 Done), view MINIMAL. Take up to 8, oldest first. Report
   remainder in the summary if any.

3. **Per thread — spawn one subagent** with: the thread ID, the Priority Context Block,
   the drafting rules below, and the family-sender list. The subagent:
   - Fetches the full thread (`get_thread`).
   - Determines reply-from: `Springbranch` label or springbranch.partners in To/Delivered-To
     → alias `robert@springbranch.partners`; else `rjmckayiv@gmail.com`.
   - If Reply-labeled: creates a Gmail draft (`create_draft`) on the thread with the `to`
     field explicitly set to the most recent inbound sender. **Multi-participant threads:
     reply to the most recent sender only, and flag the participant list in its output.**
   - Extracts sender identity: name, email, title, company, LinkedIn, phone (from
     signature/headers). For Calendly/intake confirmations: text after a question colon is
     Robert's intake answer, never the visitor's info.
   - Returns compact JSON: `{threadId, draftId|null, replyFrom, oneLineSummary,
     sender: {...}, multiParticipant: bool, gateGoal}`.
   Run subagents **sequentially** (Gmail mutation discipline).

4. **Contact matching (orchestrator, per sender, targeted queries — no full-table pulls).**
   Skip family senders and automated senders entirely.
   - Query People: `WHERE lower("Email") = '<sender email>'`; if no hit, exact
     lowercased name.
   - **Exact match:** fill blank Email/LinkedIn fields only (never overwrite); log a
     Touchpoint (`Name: "<first name> — email <date>", Date, one-line note, relation to
     the People record`).
   - **No match & gate passed:** stage a proposed People record (+ linked Organization if
     a clear company signal; query Organizations by exact name first). A person is
     stage-worthy only if a real human wrote a real email to Robert.
   - **Ambiguous/near matches:** stage for confirmation, write nothing.

5. **Close out each thread:** add `Tier 2 Done` (`Label_121`), remove `Tier 2 Queue`
   (`Label_124`).

6. **Stale-Reply sweep:** search `label:Label_8246006494034532062 in:inbox older_than:7d`,
   view MINIMAL. List any stale Reply threads (sender, subject, age) in the notification
   for Robert to pick draft candidates — never auto-demote, never auto-draft stale threads.

7. **Report.** Notify whenever drafts were created or approvals are staged. Lead with
   drafts ready for review (sender | subject | reply-from | first line), then Touchpoints
   logged, staged creates/matches needing a yes/no, stale-Reply list, queue remainder.
   If the queue was empty and nothing staged: end silently.

## Drafting rules

- Warm, direct, concise; match the incoming formality. Robert's voice is not verbose.
- **Family (Barbara, Frank):** make them feel heard; at most one gentle redirect per reply
  away from rage-consumption toward solutions/civic action. Climate news → enthusiasm,
  saved to reading list. Doomerism → acknowledge, pivot to what can be done. AI topics →
  Robert shares education/inequality concerns, is positive on economic potential, opposes
  moratoria except as leverage for constructive concessions. Short and warm.
- **Cold recruiters:** short, courteous, noncommittal — thank them, ask compensation band
  and remote policy if unstated, no call commitments.
- **Intros/meeting requests:** confirm interest or politely decline; if confirming,
  suggest Calendly or ask availability.
- **Job-related:** professional, engaged; consult Job Applications DB context if relevant.
