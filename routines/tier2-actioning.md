# Tier 2 — Deep Processing (Drafts + CRM Enrichment)

Full-content pass over threads Tier 1 queued. Runs once daily (morning).
Output is **drafts and staged proposals** — nothing is sent, nothing is
committed to CRM databases without Robert's confirmation, except Touchpoint
logging for exact-match People.

**Per-run cap: 8 threads**, oldest first. Overflow stays queued.

## Steps

1. **Load context.** `context/priority-context.md` (refresh if stale) and the
   CRM data source IDs below.

2. **Fetch queue.** `search_threads` query `label:Label_124 -label:Label_121`,
   oldest first, up to cap.

3. **Per thread** (one at a time, never parallel):
   1. `get_thread` FULL_CONTENT.
   2. **Reply-from awareness:** if the thread has the Springbranch label or was
      addressed to `@springbranch.partners`, note in the run report that the
      reply should go from `robert@springbranch.partners`. (The draft tool
      cannot set the From alias — flag these drafts so Robert checks the From
      line before sending.)
   3. **Draft reply** (Reply-labeled threads): `create_draft` with
      `replyToMessageId` = latest inbound message, `to` = actual reply
      recipient. Warm, direct, concise; match the thread's formality.
      - Multi-participant threads: draft to the primary sender only and note
        "reply-all?" as an open question in the report — never silently reply-all.
      - Family (Barbara, Frank): warm, never dismissive, one gentle redirect max.
        Climate news → enthusiasm; doomerism → pivot to solutions/local action;
        non-actionable outrage → brief agreement, redirect to what's doable;
        AI → agrees on education/inequality concerns, positive on economic
        potential, opposed to moratoria except as leverage for constructive
        concessions.
      - Cold recruiters: short, courteous, noncommittal; ask comp band and
        remote policy if absent; no call commitments.
   4. **Contact enrichment** (gate-passed, non-family, real humans only):
      per-sender parameterized SQL against People
      (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`) by email, then
      LinkedIn URL, then exact name.
      - Exact match → fill blank Email/LinkedIn fields only; log a Touchpoint in
        `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
        ("[first name] — email [date]", one-sentence note, linked to the person).
      - Fuzzy/no match → stage a proposed People (+Organization,
        `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`) create in the run
        report. **Do not write.**
   5. Remove `Tier 2 Queue` (Label_124), add `Tier 2 Done` (Label_121).

4. **Reply hygiene** (cheap, header-only): search `label:Label_8246006494034532062 in:inbox`;
   remove the Reply label from threads where Robert sent the last message.
   Threads with Reply older than 7 days and no draft: list as stale in the
   report — never auto-demote.

5. **Finish.** Run report to `logs/` (drafts created w/ one-line previews +
   from-alias flags, Touchpoints logged, staged proposals, stale Reply list).
   Commit and push.

## Notification policy

Notify whenever drafts were created (list sender | subject | one-line preview,
plus any from-alias flags and staged CRM proposals needing confirmation).
Silent when the queue was empty.
