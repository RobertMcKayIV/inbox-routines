# Tier 2 — Deep pass (drafts, enrichment, Touchpoints)

Daily full-read pass over threads Tier 1 queued. Creates Gmail **drafts** (never
sends), auto-logs Touchpoints for exact People matches, stages everything else
for approval. Uses subagents so full thread bodies never accumulate in the
orchestrator's context.

Label IDs: see `routines/tier1-triage.md`. Cap: **25 threads** per run.

## Procedure

1. **Load state & context.**
   - `state/tier2.json`, `state/pending-approvals.json`.
   - Priority Context Block: query the Life Goals data source
     (`collection://35f01712-9793-80d9-a30a-000b32d3c152`) for Active +
     Maintenance goals (Name, Life Domain, Status only), format the compact
     block, and overwrite `state/priority-context.md` with it (dated). If Notion
     is unreachable, use the cached file and note its age; if the cache is older
     than 14 days, skip all enrichment this run (drafts still proceed) and flag
     it in the notification.

2. **Build the queue:** `label:Label_124` (Tier 2 Queue). Standalone sweep for
   stragglers: `in:inbox {label:Label_8246006494034532062 label:Label_117}
   -label:Label_121` (Reply or Action, not Tier 2 Done). Oldest first, up to cap.

3. **Build the People match map once** (only if enrichment is enabled this run):
   query the People data source (ID in `docs/notion-ids.md`) for url, Name,
   Email, LinkedIn;
   paginate; write to a scratchpad JSON file keyed by lowercased email, normalized
   LinkedIn URL, and lowercased name. Never re-query People per thread.

4. **Process threads in batches of ≤5 via one subagent per batch**, batches
   sequential. Each subagent receives: thread IDs, the Priority Context Block,
   the relevant match-map slice (senders' addresses looked up by the
   orchestrator first), drafting rules below, and returns per thread a compact
   JSON: `{threadId, sender: {name, email, title, org, linkedin}, action_taken:
   draft|none, draft_id, reply_from, gate: {passed, goal}, enrichment_proposal,
   touchpoint, flags}`.

   Subagent tasks per thread:
   a. **Read the full thread** (`get_thread`).
   b. **Reply-from:** if the thread has the `Springbranch` label or a
      `@springbranch.partners` recipient, drafts send from
      robert@springbranch.partners (Gmail alias); else rjmckayiv@gmail.com.
   c. **Draft** (Reply-labeled threads only) with `create_draft`, explicitly
      setting `to:` to the latest inbound sender. Tone: warm, direct, concise;
      match the thread's formality. Multi-participant threads: draft to the
      primary sender only and flag `reply_all_question: true` — never
      silently reply-all.
      - **Family (Barbara McKay / Frank Avellone):** warm, never dismissive, at
        most one gentle redirect: climate news → enthusiasm + saved to reading
        list; doomerism → acknowledge, pivot to solutions/local action;
        non-actionable outrage → brief agreement, doom-scrolling is
        counterproductive, redirect to what can be done; actionable civic →
        encouraging. AI topics: agrees on education/inequality concerns,
        positive on economic potential, opposed to moratoria except as leverage
        for constructive concessions.
      - **Cold recruiters:** short, courteous, noncommittal; ask comp band and
        remote policy if absent; no call commitments.
      - **Intros / meeting requests:** confirm interest or politely decline;
        suggest Calendly or ask for availability.
   d. **Extract sender identity** from headers/signature (name, email, title,
      org, LinkedIn, phone). Calendly/intake caveat: text after a question
      colon in invite descriptions is Robert's answer, not the visitor's info.

5. **Enrichment (orchestrator, using subagent output + match map):** apply the
   Life Goals hard gate (sender/subject vs Priority Context Block; Maintenance
   goals pass for contact enrichment only).
   - Exact email/LinkedIn match → fill blank fields only; **auto-log a
     Touchpoint** (`collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`): name
     `[first name] — email [date]`, date of latest message, one-sentence note,
     linked to the People record. Never for family threads.
   - Fuzzy name match (≥0.80) → stage in `state/pending-approvals.json`, no writes.
   - No match + gate passed + real human correspondent → stage a proposed
     People (+ Organization if clear company signal) create. No writes.

6. **Bookkeeping per processed thread:** remove `Tier 2 Queue`, add `Tier 2 Done`.

7. **Reply resolution sweep:** for threads labeled Reply where Robert sent the
   last message → remove Reply, add Follow Up. Reply threads with newest inbound
   older than 7 days: list as stale in the run record; never auto-demote.

8. **Finish:** update `state/tier2.json` (counters, stale-reply list), commit +
   push state (pull --rebase first). **Notify** with: drafts ready (sender |
   subject | first line), reply-all questions, staged approvals awaiting Robert,
   stale Reply threads, Touchpoints logged. If the queue was empty and nothing
   was staged, stay silent.
