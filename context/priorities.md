# Priority Context Block

**Cache status: STALE — seeded 2026-07-13 from the 2026-06-01 example in the
Notion "Life Goals Context Loader" page because the live SQL query timed out.
The first routine run MUST attempt a refresh before relying on this.**

```
PRIORITY CONTEXT [2026-06-01 — SEED, REFRESH REQUIRED]
Professional:      Advance Climate Career | Land Operator / CoS Role
Entrepreneurial:   Build Springbranch Partners
Literary:          Complete Noir in Green (drafting) | Query Fear Algo (on submission)
Personal:          Nurture Relationships | Find Best Use in Civic Engagement
```

## Refresh procedure (run when cache older than `refresh_after_days`)

Query the Life Goals data source (Notion MCP, SQL mode):

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Rebuild the block (one line per domain, omit empty domains, date it), overwrite
this file, commit to main with message `priorities: refresh <date>`.

**On query failure:** retry once; if still failing, use this cached block and
continue — unless it exceeds `hard_stale_days`, in which case abort and notify.

## Hard gate rule

Content that cannot be mapped (by sender name/domain + subject only — never read
bodies for gating) to at least one goal above: label-and-archive only, no
Tier 2 Queue, no Signal, no DB writes. Mapping hints:

- Climate tech / clean energy / MCJ Collective → Advance Climate Career
- Operator, COO, chief-of-staff roles → Land Operator / CoS Role
- Fractional / consulting / Springbranch-adjacent → Build Springbranch Partners
- Literary agents, publishing, noir/crime fiction → Query Fear Algo / Noir in Green
- Civic orgs, local politics → Find Best Use in Civic Engagement
- Family (Barbara McKay, Frank Avellone) → Nurture Relationships
- Maintenance goals pass a softer gate: contact enrichment yes, aggressive
  newsletter mining no.
