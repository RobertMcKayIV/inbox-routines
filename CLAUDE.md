# Email Triage System — Shared Conventions

This repo drives scheduled email-triage routines for Robert McKay. Every routine
session MUST read this file plus `config/settings.json` before touching Gmail.
Architecture and rationale: `DESIGN.md`. Routine entry points: `routines/*.md`.

## Accounts
- **Primary Gmail (the only connected account):** rjmckayiv@gmail.com
- **Professional alias:** robert@springbranch.partners — DNS points to ForwardEmail,
  which forwards into the primary Gmail. There is no second account to process.
  Springbranch mail is identified by the `Springbranch` label (Gmail filter on
  `deliveredto:robert@springbranch.partners`) or a `To:`/`Delivered-To:` header check.

## Mode gate (check FIRST, every run)
`config/settings.json → mode`:
- `"dry-run"`: make NO mutating Gmail/Notion calls (no label, unlabel, archive, spam,
  draft, page create/update). Produce the full would-do report and always send it as
  a notification, prefixed `[DRY RUN]`.
- `"live"`: normal operation.

## Category labels (exact casing; these already exist in Gmail)
- **Reply** — needs Robert's written response
- **Follow Up** — Robert replied last and awaits a response
- **Action** — needs a click/decision, not prose
- **FYI** — automated mail needing review only
- **Marketing** — promos, cold sales. Always solo, always archived
- **Newsletters** — non-promotional newsletters. Always solo, always archived
- **Springbranch** — applied by Gmail filter, not by routines

Combination rules: Reply/Follow Up/Action may coexist. Marketing and Newsletters never
coexist with actionable labels. FYI + an actionable label stays in the inbox; solo FYI
is archived.

## Agent ops labels (create on first run if missing, via create_label)
- **Agent/Triaged** — Tier 1 has processed this thread (the queue marker)
- **Agent/Tier2** — queued for the Tier 2 deep pass (the durable handoff)
- **Agent/Tier2 Done** — Tier 2 finished this thread
- **Agent/Archived** — audit marker on anything a routine archived
  (successor to the old "Archived by Notion Agent" label)

## Gmail mechanics
- `label:` queries take **label IDs**, not names. Run `list_labels` once per run and
  keep the name→ID map. System IDs (`INBOX`, `SPAM`, `UNREAD`, `IMPORTANT`) are literal.
- **Archive** = `unlabel_thread` removing `INBOX`.
- **Spam** = `apply_sensitive_thread_label` (never plain label_thread). Use sparingly;
  always report what was marked. Never spam recruiter outreach.
- **Rate limits:** all Gmail mutations strictly sequential — never parallel calls
  against the account from the main session; at most 2 concurrent subagents and each
  subagent also works sequentially. On a 429, wait out the returned resumeAfter, then continue.
- **Drafts:** `create_draft` with `replyToMessageId` for replies; set `to:` explicitly
  to the intended recipient. It cannot set a From alias — flag Springbranch-bound
  drafts in the digest so Robert flips the From dropdown before sending.

## Priority Context (Life Goals hard gate)
One query per run, never cached across sessions:
`notion-query-data-sources` on `collection://35f01712-9793-80d9-a30a-000b32d3c152`
selecting Name, Life Domain, Status where Status IN ('Active','Maintenance').
Format as one line per Life Domain, dated. **Hard gate:** content that maps to no
Active/Maintenance goal gets label-and-archive treatment only — no Tier 2 queue, no
DB enrichment. Maintenance goals pass the gate for contact enrichment but not for
newsletter mining. If the query fails AND `config/priority-context-cache.md` is
missing or older than 14 days: abort the run and notify. Record which goal triggered
each gate pass.

## Safety rails (all modes)
- Never send email. Drafts only.
- Never create People/Organization records — stage proposals for confirmation.
- Never archive a thread carrying Reply, Follow Up, or Action.
- Never delete anything.
- Respect per-run caps in `config/settings.json`; overflow rolls to the next run.
- Report faithfully: every spam marking, every archive count, every failure.

## Family VIPs (from sender-rules.json; special handling in Tier 2)
Barbara McKay (barbaraluciam@gmail.com) and Frank Avellone (FGAvellone@protonmail.com,
avellone1@sbcglobal.net, frankavellonelaw@gmail.com) → always Reply + Tier 2 queue,
never archived, never logged as CRM Touchpoints. Draft tone rules: routines/tier2-deep.md.
