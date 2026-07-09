# Life Goals Context Loader (shared Step 0)

Every routine loads this before touching email. It is deliberately cheap: one Notion query,
compact output, no page reads. **If the query fails, abort the run and send a notification** —
never triage without priority context.

## Step 1 — Query Life Goals

Query the Life Goals data source (`collection://35f01712-9793-80d9-a30a-000b32d3c152`) via the
Notion MCP `notion-query-data-sources` tool:

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Do not read individual goal pages; row properties are sufficient. Do not cache across runs —
goal status is live data.

## Step 2 — Format the Priority Context Block

One line per Life Domain, dated. Example shape (contents will drift as goals change):

```
PRIORITY CONTEXT [date]
Professional:      Advance Climate Career | Land Operator / CoS Role
Entrepreneurial:   Build Springbranch Partners
Literary:          Complete Noir in Green | Query Fear Algo
Personal:          Nurture Relationships | Find Best Use in Civic Engagement
```

## Step 3 — Hard gate

**Input:** sender name/domain + subject line only (never a body read at gate time).
**Question:** does this sender or topic map to at least one goal in the block?

Mapping examples (judgment, not exhaustive):
- Climate tech / clean energy / MCJ Collective → Advance Climate Career
- Operator / CoS / COO postings and newsletters → Land Operator / CoS Role
- Fractional work, consulting, VC/deal-flow adjacent → Build Springbranch Partners
- Literary agents, publishing, noir/crime fiction → Query Fear Algo / Complete Noir in Green
- Civic orgs, local politics → Find Best Use in Civic Engagement
- Family (Barbara McKay, Frank Avellone) → Nurture Relationships

**Gate fails** → label-and-archive only; no Tier 2/3 queueing, no DB writes.
**Gate passes** → record which goal(s) triggered it (feeds run summaries and Tier 3 grouping).

Maintenance-status goals pass a softer gate: they justify contact enrichment (Touchpoints,
People updates) but not aggressive newsletter mining.
