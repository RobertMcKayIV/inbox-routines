# Priority Context Block (cached)

Compact snapshot of Active/Maintenance Life Goals, used as the hard gate (see
`shared/policy.md`). **Refreshed by the weekly intel routine** — it re-runs the query below
against the live Life Goals DB, rewrites the block, updates the date, and commits.

Triage runs read this file as-is and must NOT query Notion. If `snapshot_date` is more than
14 days old, triage proceeds but flags the staleness in its notification.

## Block

```
PRIORITY CONTEXT [snapshot_date: 2026-06-01]  ⚠ seeded from Notion loader example — first
intel run must refresh before trusting for mining decisions
Professional:      Advance Climate Career | Land Operator / CoS Role
Entrepreneurial:   Build Springbranch Partners
Literary:          Complete Noir in Green (drafting) | Query Fear Algo (on submission)
Personal:          Nurture Relationships | Find Best Use in Civic Engagement
```

## Gate mapping hints (judgment, not exhaustive)

- Climate tech, clean energy policy, MCJ Collective → Advance Climate Career
- COO/CoS posting, operator role, chief-of-staff newsletter → Land Operator / CoS Role
- Fractional work, consulting, Springbranch-adjacent → Build Springbranch Partners
- Literary agents, publishing, noir/crime fiction → Query Fear Algo / Complete Noir in Green
- Civic orgs, DSA, local politics → Find Best Use in Civic Engagement
- Family email (Barbara, Frank) → Nurture Relationships

## Refresh procedure (weekly intel routine, Step 0)

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

via `mcp__Notion__notion-query-data-sources`. One line per domain, Active goals first,
Maintenance goals annotated `(maintenance)`. Known issue: this query has been observed to
time out (~60s); retry up to 3 times with backoff. If all retries fail, keep the existing
block, note the failed refresh in the digest, and continue — a ≤2-week-old snapshot is
acceptable for gating.
