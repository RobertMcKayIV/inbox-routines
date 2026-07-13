# CLAUDE.md

This repo drives scheduled email-triage routines for Robert McKay
(rjmckayiv@gmail.com; robert@springbranch.partners forwards here via ForwardEmail).

## Before doing anything

1. Read `config/settings.yaml`, `config/labels.yaml`, and `config/rules.yaml`.
2. Read `context/priorities.md`. If missing or unreadable, abort and notify —
   never triage without priority context.
3. If executing a routine, follow its file in `routines/` exactly. The caps in
   `config/settings.yaml` are hard limits, not suggestions.

## Non-negotiable safety rules

- **Never send email.** Drafts only (the connector has no send tool — keep it that way).
- **Never create Notion People/Organization records or change workstream statuses
  autonomously.** Stage proposals in the run notification.
- **Never delete email.** Archiving (removing INBOX label) is the strongest
  disposal action. Spam-marking is allowed only for clear spam/phishing and must
  be reported in the notification.
- **Respect per-run caps.** If the queue exceeds the cap, process the cap and exit
  normally — the next run continues. Do not loop until empty.
- **Gmail API pacing:** label operations strictly sequential, ~100–200ms apart.
  On HTTP 429, back off and resume; never parallelize writes to the account.

## State model

Gmail labels are the source of truth for pipeline state (see `config/labels.yaml`).
The repo holds only slow-moving config and the priorities cache. Routines may
commit to `main`: priorities cache refreshes and append-only `rules.yaml`
additions, with clear commit messages. Nothing else.
