---
name: goals-context
description: Load Robert's current Life Goals from Notion and produce the Priority Context Block used as a hard gate by the triage, deep-pass, and intel skills. One SQL query, no page reads. Run at the start of any email-processing session.
---

# Life Goals Context Loader

Produces a compact, dated **Priority Context Block** from the live Life Goals
database. Downstream skills use it as a hard gate before any enrichment or
signal extraction.

**If this query fails, abort the calling run and send a notification.** Never
process email without fresh priority context. Never reuse a block from a
previous session — goal status is live data and demonstrably drifts.

## Step 1 — Query

One call to `mcp__Notion__notion-query-data-sources`:

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Do not read individual goal pages. Row properties are sufficient.

## Step 2 — Format

Group by Life Domain, one line per domain, dated:

```
PRIORITY CONTEXT [YYYY-MM-DD]
Entrepreneurial: Build Springbranch Partners
Literary:        Write and Publish Novels
...
```

Omit domains with no Active/Maintenance goals.

## Step 3 — Hard gate rule

When a downstream skill asks "does this email/newsletter map to a goal?":

- **Input is sender name/domain + subject only.** Never read a body to decide
  the gate.
- **Gate passes** if the sender or topic plausibly maps to at least one goal
  in the block (climate org → climate goal; literary agent/publishing → novels
  goal; fractional/consulting → Springbranch; family sender → relationships).
- **Gate fails** → label-and-archive only; no queueing, no DB writes, no
  signal extraction.
- **Maintenance goals pass a softer gate:** contact enrichment yes, aggressive
  newsletter mining no.
- Record which goal triggered each pass — it feeds the run summary.
