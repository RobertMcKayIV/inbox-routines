# Shared Step — Priority Context & Hard Gate

Run this before touching email in any tier. If the query fails, **abort the run and
send a failure notification** — never triage without priority context.

## Load

One Notion query (`notion-query-data-sources`), no page reads:

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Condense to one line per Life Domain (the Priority Context Block). Query live every
run — do not reuse a block from a previous run.

## Hard gate

Given **sender name/domain + subject only** (never a body), ask: does this map to an
Active or Maintenance goal? Mapping examples (judgment, not exhaustive):

- Climate tech / clean energy / MCJ-adjacent → climate-career goals
- Operator, CoS, COO roles or job postings → operator-role goal
- Fractional / consulting / Springbranch-adjacent → Springbranch goal
- Literary agents, publishing, noir/crime fiction → querying/drafting goals
- Civic orgs, local politics → civic goal
- Family senders (see `config/settings.yaml`) → relationships goal

**Fail** → label-and-archive only; no Tier 2 Queue, no DB writes, no further analysis.
**Pass** → record which goal triggered it (feeds run summaries and the Tier 2 Queue).
Maintenance goals pass for contact/relationship purposes but not for aggressive
newsletter mining.
