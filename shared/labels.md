# Label Taxonomy & IDs

Canonical Gmail labels for rjmckayiv@gmail.com. Use the IDs below directly in `label:`
queries and label calls — only call `list_labels` if a label operation errors (IDs are stable).

## Category labels

| Label | ID | Meaning |
|---|---|---|
| Reply | `Label_8246006494034532062` | Needs Robert's written response |
| Follow Up | `Label_8150903034372384094` | Robert replied; awaiting their response |
| Action | `Label_117` | No reply needed, but a click/decision/task is |
| FYI | `Label_109` | Review-only; automated mail, system alerts |
| Marketing | `Label_114` | Ads, promos, cold sales pitches |
| Newsletters | `Label_118` | Non-promotional newsletters |
| Springbranch | `Label_8279485846959165822` | Delivered to @springbranch.partners (via ForwardEmail) |

## State labels

| Label | ID | Meaning |
|---|---|---|
| Triaged | `Label_123` | Tier 1 processed this thread |
| Tier 2 Queue | `Label_124` | Flagged for Tier 2 deep processing |
| Tier 2 Done | `Label_121` | Tier 2 processed |
| Tier 3 Done | `Label_122` | Tier 3 processed |
| Archived by Notion Agent | `Label_116` | Audit marker: the agent archived this |
| Signal | `Label_120` | Tier 3 found goal-relevant signal in this thread |

## Combination rules

- **Reply / Follow Up / Action may coexist** on one thread when more than one applies.
- **Marketing and Newsletters are always solo and always archived.** Never combined with
  actionable labels — if a thread genuinely needs action, it isn't Marketing or a Newsletter.
- **FYI is archived when solo.** If FYI coexists with Reply or Action, it **stays in the inbox**.
- **Springbranch and all state labels stack with anything.**
- When in doubt between Reply and Action: if Robert must write words → Reply;
  if he must click or decide → Action.

## Mechanics

- **Archive** = `unlabel_thread` removing `INBOX`. Always also apply `Label_116` (audit marker) when archiving.
- **Spam** = `mark_thread_spam`. Use sparingly (clear spam/phishing only) and always report it in the run notification. Cold recruiter outreach is NEVER spam.
- All label operations strictly sequential — never parallel calls against Gmail.
