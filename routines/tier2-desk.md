# Tier 2 — Desk (scheduled daily, early morning)

Deep pass over threads Tier 1 queued. Reads full bodies, stages reply drafts in Gmail
Drafts, matches senders against the Notion CRM, auto-logs Touchpoints for exact matches,
and **proposes** everything else in the daily digest. Never sends mail. Never creates
People/Organization records. Always ends with a digest notification.

Read first: `config/labels.yaml`, `config/settings.yaml` (tier2 + notion + family
blocks), `routines/shared/priority-context.md` (run Load now; abort + notify on failure).

## 1. Build the queue

`search_threads`: `label:<tier2_queue.id> -label:<tier2_done.id>`, metadata view.
Process oldest-first, up to `tier2.max_full_reads_per_run` full reads. Note any
overflow count for the digest.

## 2. Per thread (one at a time, never parallel)

`get_thread` (FULL_CONTENT). Then:

**a. Reply-from address.** Springbranch label present or `To:` contains the alias →
reply should come from `robert@springbranch.partners`. The draft tool cannot set From,
so flag these drafts in the digest: "⚠ flip From before sending."

**b. Draft (Reply-labeled threads only).** `create_draft` with
`replyToMessageId = <latest inbound message id>` and `to = [<its sender>]`. If the
thread has multiple non-Robert participants, draft to the primary sender only and note
"consider reply-all" in the digest — never silently reply-all. Tone: warm, direct,
concise; match the thread's formality.

Family threads (senders in `settings.family`) — Barbara McKay and Frank Avellone:
- Goal: make them feel heard; at most one gentle redirect per reply, away from
  rage-consumption toward civic action.
- Climate/clean-energy news → enthusiasm, "saved to my reading list."
- Doomerism → acknowledge, pivot to solutions and local action.
- Non-actionable outrage → brief agreement, note doom-scrolling is counterproductive,
  redirect to what can be done. Actionable civic content → engaged encouragement.
- AI topics: Robert shares education/inequality concerns, is positive on economic
  potential, opposes moratoria except as leverage for constructive concessions.
- Short and direct. Never log family Touchpoints.

Cold recruiters: short, courteous, noncommittal — thank them, ask for comp band and
remote policy if absent, no call commitments.

**c. CRM match (gate-passed, non-family threads).** Targeted SQL against People —
never load the whole database:

```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "<people_ds>"
WHERE lower("Email") = lower('<sender email>') LIMIT 3
```

Miss → retry on LinkedIn URL from signature if present; then
`WHERE lower("Name") LIKE '%<last name>%' LIMIT 5` (treat any hit as fuzzy).

- **Exact (email/LinkedIn) match:** fill blank Email/LinkedIn fields only (never
  overwrite); if `tier2.touchpoints_auto_log`, create a Touchpoint
  (`"<first name> — email <date>"`, date of latest message, one-line note, linked to
  the person).
- **Fuzzy name match:** propose in digest, write nothing.
- **No match + gate passed + a real human:** stage a proposed People record (name,
  email, LinkedIn, role, org from signature/domain) in the digest; check Organizations
  by name and propose the org create alongside if absent. Write nothing.

## 3. Housekeeping (cheap, once per run)

- **Reply resolution:** `search_threads label:<reply.id>`; where Robert authored the
  last message, remove Reply and apply Follow Up instead.
- **Stale replies:** Reply threads whose latest inbound is older than
  `tier2.stale_reply_days` with no existing draft → list in digest (sender, subject,
  age). Do not draft, do not demote.
- **Filter suggestions:** senders hitting `tier2.filter_suggestion_threshold` in
  archived categories → digest, with the ready-made `rules/senders.yaml` entry or
  native Gmail filter query.

Mark each fully processed thread `Tier 2 Done` and remove `Tier 2 Queue`.

## 4. Digest (always notify)

Order: ⚠ flip-From drafts and recruiter/family items first, then drafts ready for
review (sender | subject | first line), Touchpoints logged, proposed creates and fuzzy
matches awaiting confirmation, stale replies, overflow count, filter suggestions.
Written so Robert can act from the email alone. Confirmations happen in a live
session ("approve the Jane Doe record", "add rule X") — never assume them.
