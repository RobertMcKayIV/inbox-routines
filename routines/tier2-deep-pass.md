# Tier 2 — Deep Pass (scheduled, daily)

Full-content processing of threads Tier 1 queued. Drafts replies (never sends), proposes contact enrichment (never writes to Notion without prior approval, except exact-match Touchpoints), and clears the queue.

Load `config/config.yaml` and `config/labels.json` first.

## Step 0 — Priority Context
Same single Life Goals SQL query as Tier 1. Abort with a failure notification if it fails.

## Step 1 — Pull the queue
```
label:<Tier 2 Queue id> -label:<Tier 2 Done id>
```
Cap at `tier2_threads_per_run` (10), oldest first. Report remainder in the summary.

## Step 2 — Process one thread at a time (never parallelize)
For each thread, `get_thread` for full content. If a thread is very long (>20 messages), spawn a subagent to read it and return a compact JSON summary (participants, latest inbound message, what's being asked, signature details) instead of loading it all into this context.

### 2a. Reply-from
If the thread carries the `Springbranch` label or `robert@springbranch.partners` appears in To:, the reply should come from the Springbranch alias; otherwise the main address. If `create_draft` doesn't support setting the from-alias, note it on the draft summary so Robert flips it manually before sending.

### 2b. Draft (Reply-labeled threads)
- Set `to:` explicitly to the most recent inbound sender. Multi-participant threads: draft to the primary sender only and **flag** in the summary ("N other participants — reply-all?"). Never silently reply-all.
- Tone: warm, direct, professional, concise; match the incoming formality. Robert's voice is not verbose.
- **Barbara McKay / Frank Avellone** (addresses in config `family:`): make them feel heard; one gentle redirect per reply max. Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge, pivot to solutions/local action. Non-actionable political outrage → brief agreement, note doom-scrolling is counterproductive, redirect to what can be done. Actionable civic content → encouraging. AI topics → agrees on education/inequality concerns, positive on economic potential, opposed to moratoria except as leverage for constructive concessions (clean energy, DR, grid investment). Short and direct.
- **Cold recruiters**: short, courteous, noncommittal — thank them, ask compensation band and remote policy if unstated, no call commitment.
- Introductions/meeting requests: confirm interest or politely decline; if confirming, suggest availability.

### 2c. Contact enrichment (gate-passed threads only)
Per sender, use targeted SQL lookups — do NOT load the whole People DB:
```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "<notion.people>" WHERE lower("Email") = lower(?)
```
Fallback: exact name match; then a LIKE query on last name for fuzzy candidates (flag only, never auto-match).
- **Exact match**: fill blank Email/LinkedIn fields only (never overwrite), and log a Touchpoint in `<notion.touchpoints>`: Name `[first name] — email [date]`, Date = latest message, one-sentence Notes, linked to the People record. (Pre-approved autonomous action. Never for family threads.)
- **Fuzzy candidate / no match worth adding** (a real person tied to an active goal): stage a proposed People record (+ Organization if a clear company signal and no existing Org row) in the summary. No creation without approval.

### 2d. Mark done
`label_thread` Tier 2 Done, `unlabel_thread` Tier 2 Queue. Sequential Gmail calls only; on 429, stop Gmail work and jump to Step 3 — unfinished threads remain queued.

## Step 3 — Report
Always notify (this run exists to hand Robert work-product):
- Drafts ready: sender — subject — from-address — first line of draft; flags (reply-all questions, alias issues).
- Touchpoints logged, field updates made.
- Proposed creates / fuzzy matches awaiting approval.
- Queue depth remaining.
Approvals happen in a live session; this routine never asks and waits.
