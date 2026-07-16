# Tier 2 — Deep Actioning (scheduled, 1×/day)

Deep pass over threads Tier 1 queued. Reads full content, stages reply drafts in
Gmail, does light CRM enrichment, and maintains Reply/Follow Up hygiene.

Everything risky stays staged: **drafts are never sent; new People/Organization
records are never created without Robert's confirmation** (they are proposed in
the run report). Touchpoint logging for exact-match existing contacts is the one
sanctioned autonomous Notion write.

**Read `prompts/shared/context.md` and `rules/sender_rules.json` first.** Abort
per the failure protocol if unavailable.

## Hard caps (per run)

- Max **15 threads** deep-processed, oldest first. The queue label persists, so
  overflow simply waits for the next run.
- Full-thread reads only for queued threads — nowhere else.

## Step 0 — Priority context

Life Goals query per shared context. Abort + notify on failure.

## Step 1 — Fetch the queue

```
mcp__Gmail__search_threads
  query: "label:Label_124"
  pageSize: 50
```

Take the 15 oldest. For each, `get_thread` with FULL_CONTENT.

## Step 2 — Per thread (one at a time, never parallel)

### 2a. Draft a reply (Reply-labeled threads only)

`create_draft` with `replyToMessageId` = the most recent inbound message, and
`to` = that sender's address explicitly. Never send.

- **Tone:** warm, direct, professional; match the incoming formality; concise —
  Robert's voice is not verbose.
- **Springbranch threads** (label or To-header): note in the report that the
  reply should go out as robert@springbranch.partners so Robert can check the
  From line before sending.
- **Multi-participant threads:** draft to the primary sender only; flag the other
  participants in the report so Robert can add Cc before sending (headless runs
  never decide reply-all).
- **Family — Barbara McKay & Frank Avellone** (addresses in rules file): goal is
  to make them feel heard, gently redirect from rage-consumption toward civic
  action. Warm, never dismissive; max one gentle redirect per reply.
  - Climate/clean-energy news → enthusiasm, "saved to my reading list"
  - Climate doomerism → acknowledge, pivot to solutions and local action
  - Non-actionable political outrage → brief agreement, note doom-scrolling is
    counterproductive, redirect to what can be done
  - Actionable civic content → encouraging, engaged
  - AI topics → Robert shares education/inequality concerns, is positive on
    economic potential, opposes moratoria except as leverage for constructive
    concessions (clean energy, demand response, grid investment)
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask for comp
  band and remote policy if absent; no call commitments.
- **Intros/meeting requests:** confirm interest or politely decline; suggest
  Calendly or ask for availability.

### 2b. Contact enrichment (hard-gate-passed threads only)

Per unique sender, one targeted Notion query (no full-DB match maps):

```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf"
WHERE lower("Email") = lower('<sender email>')
```

Fallback: same query with `WHERE lower("Name") LIKE '%<last name>%'` and judge
the candidates.

- **Exact email match:** fill blank Email/LinkedIn fields only (never overwrite);
  log a Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` —
  Name `"<first name> — email <YYYY-MM-DD>"`, date of latest message, one-sentence
  note, linked to the People record. **Never log Touchpoints for family.**
- **Name-only / fuzzy match:** propose in the report; write nothing.
- **No match:** if a real person (not automated/vendor) and the gate passed,
  extract name/email/LinkedIn/role/org from signature and **propose** a People
  record (plus Organization if a clear company signal and no existing Org row —
  check `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` by name). Write nothing.

### 2c. Mark done

`unlabel_thread Label_124`, `label_thread Label_121` (Tier 2 Done).

## Step 3 — Reply/Follow Up hygiene

Search `label:Label_8246006494034532062` (Reply), metadata view. Where the most
recent message is from Robert (SENT): remove `Reply`, add `Follow Up`. Where the
newest inbound is >7 days old with no draft: list as stale in the report — never
auto-demote.

## Step 4 — Report & notify

Maintain a Notion page titled **"Email Agent — Run Reports & Approvals"**
(search for it; create it as a private page if missing). Prepend a dated section:

- Drafts ready for review (sender | subject | from-address note | first line)
- Touchpoints logged; fields filled on existing records
- **Proposed** new People/Org records and fuzzy matches awaiting confirmation
- Stale Reply threads; multi-participant flags

Notify per shared protocol whenever drafts or proposals exist. Robert approves
proposals by telling any interactive Claude session to action them from that page.
