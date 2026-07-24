# Email Routine — Shared Invariants

Every routine in this repo operates on one Gmail account: **rjmckayiv@gmail.com**.
Mail to **robert@springbranch.partners** is forwarded here via ForwardEmail and
carries the `Springbranch` label (applied by a Gmail filter — do not re-derive it).

## Safety rails (apply to every run)

- **Never send email.** Drafts only, via `create_draft` with `replyToMessageId`.
- **Never delete email.** Archiving = removing the `INBOX` label, nothing more.
- **Spam sparingly.** Only clear phishing/spam, via `apply_sensitive_thread_label`;
  always list what was marked in the run report. Cold recruiter outreach is never spam.
- **Never write to Notion CRM databases without staging** (exception: Touchpoint
  logging for exact-match People, per Tier 2 spec).
- **Respect per-run caps.** Caps are the context-window defense. When the queue
  exceeds the cap, process the cap and stop — the label-based queue carries the
  remainder to the next run. Never raise a cap mid-run to "finish the job".

## State model

All state lives in Gmail labels — no timestamps, no state files. Runs are
idempotent and missed runs cannot jam anything; they just leave a longer queue.

| Label | ID | Meaning |
|---|---|---|
| Triaged | `Label_123` | Tier 1 has processed this thread |
| Tier 2 Queue | `Label_124` | Awaiting Tier 2 deep processing |
| Tier 2 Done | `Label_121` | Tier 2 finished (removes Tier 2 Queue) |
| Signal | `Label_120` | Gate-passed newsletter awaiting Tier 3 |
| Tier 3 Done | `Label_122` | Tier 3 has mined this thread |
| Archived by Notion Agent | `Label_116` | Audit marker: agent archived this |

## Category labels

| Label | ID | Disposition |
|---|---|---|
| Reply | `Label_8246006494034532062` | Stays in inbox; Tier 2 drafts a reply |
| Follow Up | `Label_8150903034372384094` | Stays in inbox |
| Action | `Label_117` | Stays in inbox |
| FYI | `Label_109` | Archive if solo; keep in inbox if combined with Reply/Action |
| Marketing | `Label_114` | Always solo, always archive |
| Newsletters | `Label_118` | Always solo, always archive (Signal label if gate-passed) |
| Springbranch | `Label_8279485846959165822` | Origin marker, set by Gmail filter |

Combination rules: Reply/Follow Up/Action may coexist. Marketing and Newsletters
never combine with anything. FYI yields to actionable labels (keep in inbox).

If a label ID errors, fall back to `list_labels` and correct this table via commit.

## Rate limiting

Single account. All Gmail mutation calls strictly sequential — never parallel.
On HTTP 429: stop mutations, wait out the window, resume where you left off.
Per-run caps keep total API calls well under Gmail's concurrency limits.

## Priority context

`context/priority-context.md` is the cached Life Goals snapshot used for the
hard gate. If its date is more than 7 days old, refresh it at the start of the
run (single SQL query against `collection://35f01712-9793-80d9-a30a-000b32d3c152`,
Status IN ('Active','Maintenance')), rewrite the file, and commit at end of run.

**Hard gate rule:** content that cannot be mapped to a goal in the snapshot gets
label-and-archive treatment only — no Tier 2 queueing, no Notion writes, no mining.

## Known people

Family (always Reply, flag family, Tier 2 queue; never CRM/Touchpoints):
- Barbara McKay — barbaraluciam@gmail.com
- Frank Avellone — FGAvellone@protonmail.com, avellone1@sbcglobal.net, frankavellonelaw@gmail.com

## End of run

1. Commit and push any changes to `rules/senders.yaml`, `context/priority-context.md`,
   and the run log (`logs/`) to the working branch.
2. Notify Robert **only** when the run surfaced something that needs him
   (see each routine's notification policy) or when the run itself failed.
   Silence on healthy-and-empty runs.
