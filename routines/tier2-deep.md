# Tier 2 — Deep Processing (scheduled daily, weekday mornings)

Consumes the `Tier 2 Queue` label: full thread reads, reply drafts, contact enrichment.
Read `CLAUDE.md` first. Drafts are never sent; CRM creates are never autonomous.

**Cap:** `MAX_DEEP = 8` threads per run, oldest first. Leftovers keep their queue label.

## Steps

1. **Context.** Priority-context query (CLAUDE.md protocol). Fetch queue:
   `search_threads` `label:Label_124`, minimal view. If empty: check stale Replies
   (step 5) and exit silently if nothing there either.

2. **People match map — once per run, only if any queued thread is a real-person email.**
   One SQL query, paginate if needed:
   ```sql
   SELECT url, "Name", "Email", "LinkedIn"
   FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf" LIMIT 500
   ```
   Build email→record (primary), linkedin→record, lowercased-name→record maps in-session.
   Never re-query per thread.

3. **Per thread, one at a time** (get_thread for full content):
   - **Reply-from flag:** `Springbranch` label present or To: contains
     `@springbranch.partners` → flag draft as `reply-from: springbranch` in the report
     (the draft tool can't set From; Robert flips it at send time — see DESIGN.md §1).
   - **Draft** (Reply-labeled only) via `create_draft` with `replyToMessageId` and
     explicit `to:` (most recent inbound sender). Tone: warm, direct, concise; match the
     thread's formality.
     - *Family (Barbara/Frank):* warm, never dismissive, max one gentle redirect.
       Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge, pivot to
       solutions/local action. Non-actionable outrage → brief agreement, doom-scrolling is
       counterproductive, redirect to what can be done. Actionable civic → encouraging.
       AI → agrees on education/inequality concerns, positive on economic potential,
       opposed to moratoria except as leverage for constructive concessions.
     - *Cold recruiter:* short, courteous, noncommittal — thank them, ask comp band and
       remote policy if unstated, "will follow up if it's a fit." Never commit to a call.
     - *Multi-participant threads:* draft to the primary sender only and flag
       "possible reply-all needed" in the report — never silently reply-all.
     - *Intros/meeting requests:* confirm interest or politely decline; suggest scheduling.
   - **Enrichment** (gate-passed, real-person senders only):
     - Exact email match → fill blank Email/LinkedIn/Role fields (never overwrite), log a
       Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
       (Name: `[first name] — email [date]`; one-sentence note; link to People record).
       No Touchpoints for family.
     - Fuzzy name match (≥0.80) → stage in `state/pending-crm.md`, write nothing.
     - No match + gate pass + real person → stage a proposed People (+ Organization if
       clear company signal, checked against
       `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`) create in pending-crm.md.
   - **Finish thread:** remove `Tier 2 Queue` (Label_124), add `Tier 2 Done` (Label_121).

4. **Stale Replies.** `search_threads` `label:Label_8246006494034532062 in:inbox older_than:7d`.
   List sender/subject/age for any without an existing draft (check `list_drafts`).
   Do not draft these and do not demote them — the list goes in the notification and
   Robert picks (replaces the old chat poll).

5. **Close out.** Update pending-crm.md and state.json; commit best-effort. **Notify**
   (always, if anything was processed): drafts ready (sender | subject | reply-from flag |
   first line), Touchpoints logged, staged proposals count, stale-Reply list. To act on
   proposals Robert opens a session: "apply the pending CRM proposals" (an interactive
   session reads pending-crm.md, confirms item by item, writes, clears the file).
