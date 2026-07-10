# Life Goals Priority Context + Hard Gate (shared step)

Load at the start of every routine run, before touching email. Live data — never reuse a
prior run's snapshot.

## Query

One SQL query via the Notion MCP (`notion-query-data-sources`), no page reads:

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

If this query fails, **abort the run and send a failure notification** — never triage
without priority context.

## Priority Context Block

Group by Life Domain, one line per domain, dated:

```
PRIORITY CONTEXT [YYYY-MM-DD]
Professional:    Advance Climate Career | Land Operator / CoS Role
Entrepreneurial: Build Springbranch Partners
Literary:        Complete Noir in Green | Query Fear Algo
Personal:        Nurture Relationships | Find Best Use in Civic Engagement
```

## Hard gate

Input: sender name/domain + subject line only. Never read bodies to make a gate decision.

**Question:** does this sender or topic map to any goal in the block? Mapping examples
(judgment, not exhaustive): climate tech / clean energy / MCJ → Advance Climate Career;
operator/CoS roles → Land Operator Role; fractional/consulting → Build Springbranch
Partners; literary agents / publishing / noir → Query Fear Algo / Noir in Green; civic
orgs / local politics → Civic Engagement; family (Barbara McKay, Frank Avellone) →
Nurture Relationships.

- **Gate fails** → label-and-archive only. No DB writes, no queueing, no further analysis.
- **Gate passes** → record which goal(s) triggered it; route to the appropriate queue.
- **Maintenance goals pass a softer gate**: contact enrichment yes, aggressive
  newsletter/Media mining no.
