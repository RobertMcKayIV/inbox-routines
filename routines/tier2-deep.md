# Tier 2 — Deep Pass (scheduled, weekday mornings)

Full-content processing of threads Tier 1 queued. Creates Gmail reply drafts, logs
Touchpoints for known contacts, stages enrichment proposals. **Never sends mail,
never creates People/Org records** — output is drafts + a digest for Robert's review.

Read `CLAUDE.md` and `config/settings.json` first. Honor the mode gate.

## Step 0 — Setup
1. Settings, label map (as Tier 1), Priority Context (abort + notify on failure).
2. Queue: `label:<Agent/Tier2 id> -label:<Agent/Tier2 Done id>`, oldest first, cap
   `tier2.max_threads_per_run`. Exclude Newsletters-labeled threads (those are Tier 3
   input, not Tier 2). If the queue is empty: end silently (no notification).

## Step 1 — Fan out to subagents (context isolation)
Split the queue into batches of `tier2.threads_per_subagent`; run at most
`tier2.max_concurrent_subagents` agents at once. Full thread bodies must only ever
exist inside subagents. Each subagent gets: the thread IDs, the Priority Context
block, the drafting rules below, the mode, and returns per thread compact JSON:

```
{ threadId, sender: {name, email, title?, org?, linkedin?, phone?},
  classification_check: "confirmed" | "should be <label> because <one line>",
  springbranch: bool,            // Springbranch label present or To:/Delivered-To: @springbranch.partners
  draft_created: bool, draft_summary: "one sentence",
  participants_other_than_robert: N,
  enrichment: {gate_goal, worth_adding: bool, extracted_fields} | null,
  workstream_signal: "lit-agent" | "ats" | null }
```

Subagent instructions:
- `get_thread` FULL_CONTENT, one at a time, sequentially.
- **Reply-labeled threads: create the reply draft** (live mode only) via
  `create_draft` with `replyToMessageId` = latest inbound message, `to:` = its sender
  explicitly. Multi-participant threads (>1 non-Robert participant): draft to the
  primary sender only; report the count so the digest can flag possible reply-all.
- Do not draft for Follow Up / Action / workstream-signal threads.

### Drafting rules
- Warm, direct, professional; match the incoming formality; concise — Robert is not verbose.
- **Family (Barbara McKay, Frank Avellone):** goal is to make them feel heard, gently
  redirect from rage-consumption toward civic action; one gentle redirect max, never
  dismissive. Climate/clean-energy news → enthusiasm, "saved to my reading list."
  Doomerism → acknowledge, pivot to solutions and local action. Non-actionable
  political outrage → brief agreement, note doom-scrolling is counterproductive,
  redirect to what can be done. Actionable civic content → encouraging. AI topics →
  Robert shares education/inequality concerns, is positive on economic potential,
  opposes development moratoria except as leverage for constructive concessions
  (clean energy, DR, grid investment). Short and direct. No CRM Touchpoints for family.
- **Cold recruiters:** short, courteous, noncommittal — thank them, ask compensation
  band and remote/in-person policy if unstated, "will follow up if it's a fit."
  Never commit to a call.
- **Intros / meeting requests:** confirm interest or politely decline; if confirming,
  suggest Calendly or ask availability.

## Step 2 — Contact enrichment (main session, live mode only)
For each returned sender that passed the gate (skip family, skip automated senders):
1. Exact-email query against People (`notion.people_ds`, lowercase email). One
   targeted query per sender — do not pull the whole People table.
2. No email hit → name query; treat non-exact name hits as fuzzy (stage, never write).
3. **Exact match:** fill blank Email/LinkedIn fields only (never overwrite), and log a
   Touchpoint (`notion.touchpoints_ds`): Name `[first name] — email [date]`, date of
   latest message, one-sentence note, linked to the People record.
4. **No match + worth adding** (real person, direct interaction, maps to a goal):
   stage a proposed People record (+ Organization if a clear company signal and no
   existing Org — check by name against `notion.organizations_ds`).
5. Staged proposals go to the Notion page at `notion.proposals_page` if set
   (append a dated section); otherwise into the notification digest only.

## Step 3 — Stale Reply sweep
Search `label:<Reply id>`:
- Robert sent the last message → remove Reply (and add Follow Up if he likely expects
  a response).
- Still-Reply threads older than `tier2.stale_reply_age_days` with no existing draft →
  list in the digest as "stale — want a draft?". Never auto-demote.

## Step 4 — Mark done & report
Live mode: add `Agent/Tier2 Done` and remove `Agent/Tier2` on every processed thread.

**Always notify** (unless the queue was empty): drafts ready for review (sender |
subject | one-line preview | ⚑ send-as-Springbranch flag | reply-all flag),
Touchpoints logged, fields updated, staged proposals and fuzzy matches awaiting
confirmation, classification corrections, stale Reply list. Dry-run: same digest,
`[DRY RUN]` prefix, nothing was written.
