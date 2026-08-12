# Priority Context Loader

Run this at the start of every tier before touching email. **If the query fails, abort the
run and send a notification saying triage was skipped** — never triage without context.

## Query (one call, no page reads)

Query the Life Goals data source via Notion MCP (`notion-query-data-sources`):

- Data source: `collection://35f01712-9793-80d9-a30a-000b32d3c152`
- Select: Name, Life Domain, Status
- Filter: Status IN ('Active', 'Maintenance')

Render as a compact block, one line per domain, dated. Do not read individual goal pages.
Do not cache across runs — goal status is live data.

## Hard gate

**Input:** sender name/domain + subject line only (never the body).
**Question:** does this sender or topic map to at least one goal in the block?

Mapping examples (judgment, not exhaustive):
- Climate tech, clean energy policy, MCJ Collective → climate career goals
- COO/CoS/operator roles, chief-of-staff content → operator role goals
- Fractional work, consulting → Springbranch Partners
- Literary agents, publishing, noir/crime fiction → literary goals
- Civic orgs, local politics → civic engagement
- Family (Barbara McKay: barbaraluciam@gmail.com; Frank Avellone: FGAvellone@protonmail.com,
  avellone1@sbcglobal.net, frankavellonelaw@gmail.com) → relationships (always passes)

**Gate fails** → label-and-archive only; no Tier 2 queue, no DB writes, no further analysis.
**Gate passes** → record which goal triggered it (feeds run notifications).
Maintenance goals pass for contact enrichment but not for aggressive newsletter mining.
