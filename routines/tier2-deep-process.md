# Tier 2 — Deep Processing

Daily pass over threads Tier 1 queued. Reads full content, writes reply
drafts, does light CRM enrichment. Runs as a scheduled Routine once a day
(after the morning Tier 1 run).

**Autonomy boundary — the core adaptation from the Cowork version.** There is
no live user to confirm anything, so this routine only performs writes that
are safe by construction:

- **Gmail drafts** — inert until Robert sends them. Always allowed.
- **Touchpoints for exact-email-matched People** — append-only log entries.
  Allowed.
- **Filling blank Email/LinkedIn fields on an exact-matched People record** —
  fill blanks only, never overwrite. Allowed.

Everything else — new People or Organization records, fuzzy-match
resolutions, any status change in any database — is **staged in the
notification as a proposal**, never written. Robert acts on proposals in a
live session.

## Hard limits

- **Max 8 threads per run**, oldest first. Context overflow is the historical
  failure mode of this tier; the cap is the cure. Leftovers keep their
  `Tier 2 Queue` label and wait.
- One thread at a time, start to finish, then mark it done before the next.
- Never send email. Never delete. Never overwrite non-blank CRM fields.

## Step 0 — Load context (abort with notification if any fails)

1. `rules/labels.yml` from this repo.
2. Priority Context (same live Life Goals query as Tier 1, never cached):
   `collection://35f01712-9793-80d9-a30a-000b32d3c152`, Status IN
   ('Active','Maintenance').

Notion data sources used read-mostly this run:
- People:        `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`
- Organizations: `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134`
- Touchpoints:   `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`

## Step 1 — Fetch the queue

```
search_threads  query: "label:Label_124 -label:Label_121"   (Tier 2 Queue minus Tier 2 Done)
                view: THREAD_VIEW_MINIMAL, pageSize: 8
```

## Step 2 — Per thread, in order

### 2a. Read
`get_thread` with FULL_CONTENT. Note the reply-from rule: if the thread has
the `Springbranch` label or a `To:` at `@springbranch.partners`, the draft
should go out as robert@springbranch.partners (Gmail send-as alias);
otherwise rjmckayiv@gmail.com. If the draft tool can't set the from address,
say which address to pick in the notification line for that draft.

### 2b. Draft (Reply-labeled threads)
`create_draft` on the thread, `to:` explicitly set to the most recent inbound
sender. Tone: warm, direct, professional, concise — match the incoming
formality; Robert is not verbose.

- **Multi-participant threads** (more than one non-Robert participant on
  To/Cc): draft to the primary sender only, and flag "possible reply-all — N
  other participants" in the notification. Never silently reply-all.
- **Family — Barbara McKay, Frank Avellone** (addresses in
  `rules/senders.yml`): goal is to make them feel heard, gently redirect away
  from rage-consumption, nudge toward what can actually be done. Warm, never
  dismissive, at most one gentle redirect per reply. Climate/clean-energy
  news → enthusiasm. Doomerism → acknowledge, pivot to solutions. Outrage
  with no action path → brief agreement, note doom-scrolling is
  counterproductive, redirect to concrete action. AI topics → Robert shares
  education/inequality concerns, is positive on economic potential, opposes
  moratoria except as leverage for constructive concessions. Keep it short.
- **Cold recruiters**: short, courteous, noncommittal. Thank them; ask for
  comp band and remote policy if absent; no call commitments.
- **Intros / meeting requests**: confirm interest or politely decline;
  suggest availability if confirming.

### 2c. Enrich (gate-passed threads with a real human sender)
Targeted queries — never bulk-load the People table:
```sql
SELECT url, "Name", "Email", "LinkedIn" FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf"
WHERE lower("Email") = lower(?)
```
No email hit → try exact name, then `"Name" LIKE ?` for a fuzzy candidate.

- **Exact email/name match** → fill blank Email/LinkedIn from signature if
  present; log a Touchpoint: Name `[first name] — email [YYYY-MM-DD]`, Date =
  newest message date, one-sentence note, linked to the person. (Family
  threads: no Touchpoints — they are not CRM.)
- **Fuzzy candidate** → propose in notification ("[email name] ≈ [Notion
  name]?"), write nothing.
- **No match + sender maps to an Active goal** → propose a People create
  (name, email, title/org from signature; existing Organization link if one
  matches by name — else propose the Organization too). Write nothing.

### 2d. Mark done
`label_thread` add `Tier 2 Done`; `unlabel_thread` remove `Tier 2 Queue`.
Do this immediately after each thread so an interrupted run never repeats
completed work.

## Step 3 — Report

Always notify (this tier's output is the deliverable):

1. Drafts ready — sender | subject | from-address | first line of draft.
   Reply-all questions flagged.
2. Touchpoints logged / blanks filled (what, exactly).
3. Proposals awaiting Robert: new People/Orgs, fuzzy matches.
4. Queue depth remaining (threads still in Tier 2 Queue).

After Robert sends drafts manually he may ask a live session to add
`Follow Up` labels; this routine does not guess about sent mail.
