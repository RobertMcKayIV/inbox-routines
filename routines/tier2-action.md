# Tier 2 — Action (drafts, enrichment, touchpoints)

Deep pass over threads Tier 1 queued. Runs daily (early morning, before Robert's day).
Reads full threads, creates **unsent** drafts, logs Touchpoints for known contacts,
proposes (never auto-creates) new CRM records.

**First: load `shared/context.md`** and run the Priority Context query. Abort + notify
on failure.

## Queue

```
search_threads  query: "label:Label_124 -label:Label_121"
                view: THREAD_VIEW_MINIMAL   pageSize: 20
```

Process at most **10 threads per run**, oldest first (FIFO — nothing queued may starve).
If more remain, say so in the notification.

## Context containment — the one structural rule

Full thread bodies never enter the main session. For each queued thread, spawn one
subagent (Agent tool, `general-purpose`) that does all of the below and returns a
compact JSON summary (≤150 words). The main session only orchestrates, aggregates
summaries, and applies queue labels.

Each subagent receives: the thread ID, the Priority Context Block, and the drafting
rules from `shared/context.md` (paste them into the prompt — the subagent should not
re-read the repo or re-query Notion for goals).

### Subagent tasks per thread

1. **Read** the full thread (`get_thread`, FULL_CONTENT).
2. **Draft** (Reply-labeled threads only): create a draft per the drafting voice rules —
   explicit `to`, `replyToMessageId` set, never send. Multi-participant → draft to
   primary sender only and set `"flag_reply_all": true` in the summary.
3. **Enrich** (gate-passed threads from a real person only — skip automated senders):
   - Exact-match the sender by email against People
     (`collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf`, SQL:
     `SELECT url, "Name", "Email", "LinkedIn" FROM "<ds>" WHERE lower("Email") = lower(?)`).
     One query per sender — do **not** bulk-load the People table.
   - **Exact match** → fill blank Email/LinkedIn fields only (never overwrite), and log
     a Touchpoint in `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8`
     (Name: `[first name] — email [date]`, Date: latest message date, Notes: one
     sentence, relation → the People record). Exception: never log Touchpoints for
     Barbara or Frank — family is not CRM.
   - **No exact match** → do not write anything. Return a proposal in the summary:
     name, email, role/org from signature, which goal gates it in. Name-only fuzzy
     matches are proposals too, never writes.
4. **Return JSON**: `{threadId, sender, subject, draft_id|null, flag_reply_all,
   touchpoint_logged, proposal|null, one_line_summary}`.

Run subagents **sequentially or at most 2 at a time** — they share the Gmail account's
concurrency budget.

## After each subagent returns

`label_thread` → add `Label_121` (Tier 2 Done); `unlabel_thread` → remove `Label_124`
(Tier 2 Queue). The thread keeps Reply/Action and stays in the inbox — Robert clears it
by acting on it.

## Notify

Tier 2 almost always notifies (its whole output is review work for Robert):

- Drafts ready: sender | subject | first sentence of draft, plus any reply-all flags.
- Proposed new People/Org records and fuzzy matches — clearly marked "not yet written;
  reply in a session to apply."
- Touchpoints logged (count only).
- Queue depth remaining.

If the queue was empty: end silent, no notification.
