# Tier 2 — Deep processing (drafts + enrichment)

Reads full threads that Tier 1 queued, drafts replies, and proposes CRM enrichment. **Drafts are never sent. Notion People/Organization records are never created without Robert's confirmation — propose in the notification.** Touchpoints on exact-matched existing People are the one permitted autonomous write.

## Setup

1. Read `playbooks/shared.md`; load priority context per shared.md.
2. Search: `label:Label_124 -label:Label_121` (`Tier 2 Queue` minus `Tier 2 Done`), `THREAD_VIEW_MINIMAL`, `pageSize: 50`.
3. **Cap: 8 threads per run, oldest first.** Leftovers wait for tomorrow — they're already labeled and safe.

## Per thread (strictly one at a time)

Fetch the full thread (`get_thread`).

### Draft (threads carrying Reply)

- Reply to the most recent inbound sender; set `to` explicitly; use `replyToMessageId`.
- **Multi-participant threads:** draft to the primary sender only and flag `[reply-all? N others]` in the notification — never silently reply-all.
- **Springbranch threads** (label present or To: contains `@springbranch.partners`): flag `[send from springbranch alias]` in the notification; the draft tool can't set From.
- Tone: warm, direct, professional, concise; match the thread's formality. Robert is not verbose.
- **Family (Barbara / Frank):** goal is to make them feel heard and gently redirect from rage-consumption toward agency — one gentle redirect per reply, max. Climate news → enthusiasm, saved to reading list. Doomerism → acknowledge, pivot to solutions/local action. Non-actionable political outrage → brief agreement, note doom-scrolling is counterproductive, point at what can actually be done. Actionable civic content → encouraging. AI topics: Robert shares education/inequality concerns, is positive on economic potential, opposes development moratoria except as leverage for constructive concessions (clean energy, demand response, grid investment). Short and direct.
- **Cold recruiters:** short, courteous, noncommittal. Thank them; ask for comp band and remote/in-person policy if unstated; Robert will follow up if it's a fit. Never commit to a call.
- **Intros / meeting requests:** confirm interest or politely decline; if confirming, ask for availability.

### Enrich (gate-passed human senders only; skip family, skip automated)

1. Extract sender name, email, and signature details (title, company, LinkedIn, phone).
2. Look up People by exact email (parameterized SQL, one query per sender):
   `SELECT url, "Name", "Email", "LinkedIn" FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf" WHERE lower("Email") = ?`
3. **Match** → fill blank Email/LinkedIn fields only (never overwrite), and log a Touchpoint in the Touchpoints data source: Name `"<first name> — email <YYYY-MM-DD>"`, date of latest message, one-sentence note, relation to the Person. (Fetch the Touchpoints schema once per run before the first write.) No Touchpoints for family.
4. **No match** → if the sender maps to an active goal and is a real person Robert interacted with directly, stage a proposed People record (name, email, LinkedIn, role, org) in the notification. Do not create it. If an Organization is implied, check `Organizations` by exact name and include it in the proposal if absent.

### Close out

`label_thread` → add `Label_121` (Tier 2 Done); `unlabel_thread` → remove `Label_124` (Tier 2 Queue).

## Reply hygiene sweep (cheap, headers only)

Search `label:Label_8246006494034532062 in:inbox` (Reply), `THREAD_VIEW_MINIMAL`. For any thread whose last message is from Robert (rjmckayiv@gmail.com or robert@springbranch.partners): remove `Reply`, add `Follow Up`. Cap 25 threads; no body reads.

## Report

Notify whenever drafts or proposals exist — that is the product of this run:

```
N drafts ready in Gmail:
  - sender — subject [flags]
Proposed new contacts (reply 'approve …' in a session to write):
  - name | email | org | goal
Touchpoints logged: N; Reply→Follow Up swept: N
```

Queue empty and nothing swept → no notification.
