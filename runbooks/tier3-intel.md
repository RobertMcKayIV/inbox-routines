# Tier 3 — Intel (newsletter signal + workstream status)

Read `runbooks/shared.md`, `config/labels.json`, and `config/priority-context.md` first.
Weekly pass. Two streams; workstream first. All DB status changes are propose-only.

**Caps: 15 newsletters, 15 workstream threads per run.**

## 1. Build queues (searches may run in parallel — reads only)

**Newsletters:** `label:Signal -label:"Tier 3 Done"` — already gate-passed by Tier 1.

**Workstream** (auto-pass, no gate):
- Literary: `(subject:query OR subject:submission OR subject:manuscript OR subject:"full request" OR subject:"partial request" OR subject:QueryManager) newer_than:14d`
- Jobs: `(subject:application OR subject:"your application" OR subject:interview OR subject:"next steps" OR subject:"moving forward" OR subject:position) from:(greenhouse.io OR lever.co OR workday.com OR icims.com OR taleo.net OR jobvite.com OR smartrecruiters.com OR myworkdayjobs.com) newer_than:14d`

Skip workstream threads already labeled `Tier 3 Done`.

## 2. Workstream stream (full reads, one at a time)

**Literary responses** — match sender against Literary Agents DB
(`collection://734bb170-b247-48c0-9196-90432af742e9`, targeted notion-search per sender; SQL
times out). Status signals, propose-only:
- "not the right fit" / "pass" / "won't be moving forward" → **Passed**
- full request → **Full Request**, ⚑ HIGH PRIORITY at top of digest
- partial request → **Full Request** + ⚑
- form acknowledgment ("received your query") → no change, skip
- anything needing a reply → surface in digest; also label **Reply** + **Tier 2 Queue**

**Job application emails** — match company against Job Applications DB
(`collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`):
- form rejection → **Rejected**;  interview/next round → **Interview** ⚑;
  offer → **Offer** ⚑ HIGH PRIORITY;  "application received" → skip.

Unmatched workstream email → flag "unmatched — new record or misfiled?" in digest.
Label each processed thread `Tier 3 Done`.

## 3. Newsletter stream (fan out to subagents)

Group queued newsletters into batches of ~5 thread IDs. For each batch, spawn a subagent
(Agent tool, run in background, batches concurrently is fine — they only read):

> Fetch these Gmail threads (FULL_CONTENT, sequentially): [ids]. Against this Priority
> Context: [paste block + mapping hints], extract ONLY items that map to a listed goal and
> have an action path. Per item return: type (Person|Org|Opportunity|Article|Event), what
> (one sentence), which goal, why actionable, suggested action (reach out / check job board /
> attend / add to Media / none yet), source newsletter + date. Return compact JSON, nothing else.
> Noise rules: no general trend news without a specific person/org to engage, no stats without
> an action path, nothing stale >1 month.

Orchestrator merges results, dedupes, labels each processed thread `Tier 3 Done`.

## 4. Digest

Assemble: workstream updates first (⚑ items on top), then newsletter signal grouped by goal,
then no-signal sources one-line each. Send ONE notification with the ⚑ items and counts up
front and proposed status updates spelled out (agent/company | old → new status). If the week
was empty: one-liner "Intel run: no signal, N newsletters reviewed." Write nothing to Notion
except via explicit confirmation in a later interactive session.
