---
name: deep-pass
description: Tier 2 email deep-processing for rjmckayiv@gmail.com. Scheduled daily (evening). Consumes the Tier 2 Queue label - full thread reads, Gmail reply drafts, contact enrichment proposals, Touchpoint logging. Never sends mail; never creates People/Org records without a checked approval.
---

# Email Deep Pass — Tier 2 (scheduled)

Processes threads carrying the **Tier 2 Queue** label (Label_124). Cap: 10
threads/run, one at a time, oldest first. Context discipline: never hold more
than one full thread in the conversation — for long threads (>10 messages) or
heavy newsletters, spawn a subagent that reads the thread and returns a
compact summary + proposed draft text.

## Step 0 — Context

1. Run the **goals-context** skill (abort + notify on failure).
2. Read `rules/labels.json` for label IDs.
3. Check the Notion **Agent Approvals** page for checked items from prior
   runs → execute them (create the approved People/Org records, apply the
   approved workstream status updates), then delete the executed lines.
4. Build the People match map ONCE: query
   `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` for url, Name, Email,
   LinkedIn (paginate; SELECT with LIMIT/OFFSET). Normalize per the matcher
   in `scripts/match_people.py` conventions: email exact (lowercased) →
   LinkedIn URL → exact name → fuzzy name ≥0.80 flags for confirmation only.

## Step 1 — Fetch queue

`search_threads` query `label:Label_124` oldest-first, take ≤10.

## Per-thread processing

1. **Read the full thread** (`get_thread`), or via subagent for long ones.
2. **Reply-from address:** thread has `Springbranch` label (Label_8279…822)
   or a `To:` at `@springbranch.partners` → send-as
   `robert@springbranch.partners`; otherwise `rjmckayiv@gmail.com`.
3. **Draft** (Reply-labeled threads): `create_draft` on the thread, `to:` set
   explicitly to the most recent inbound sender (single recipient by default;
   if the thread has multiple non-Robert participants, still draft to the
   primary sender and note "consider reply-all" in the digest — never ask
   mid-run). Tone: warm, direct, concise, match the thread's formality.
   - **Family (Barbara / Frank):** warm, never dismissive, one gentle
     redirect max — enthusiasm for climate/clean-energy news; doomerism →
     pivot to solutions and local action; outrage → brief agreement, redirect
     to what's actionable; AI → agrees on education/inequality concerns,
     positive on economic potential.
   - **Recruiters:** short, courteous, noncommittal; ask compensation band
     and remote policy if unstated; no call commitments.
4. **Enrichment** (gate-passed, non-family, real humans only):
   - Exact match → fill blank Email/LinkedIn fields only, log a Touchpoint in
     `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
     (`[first name] — email [date]`, one-sentence note, linked to the person).
   - Fuzzy match or no match worth adding → stage on the **Agent Approvals**
     page as an unchecked checkbox item with extracted details (name, email,
     role, org, triggering goal). No DB creates in this run.
   - Organization link: exact-name lookup in
     `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`; unknown orgs are
     staged with the person, never created separately.
5. **Close out:** remove `Tier 2 Queue`, add `Tier 2 Done` (Label_121). If
   the draft, once sent, will likely await a response, note the thread in the
   digest as a Follow Up candidate.

## Finish — always notify

Digest leads with what needs Robert: drafts ready (sender | subject |
one-line preview | from-address), then approvals staged, touchpoints logged,
queue depth remaining. Executed approvals from Step 0 are reported at the
bottom.
