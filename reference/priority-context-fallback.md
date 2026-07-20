# Priority Context — Fallback Snapshot

**Use only when the live Life Goals query fails.** Refreshed whenever a human
session touches this repo. Always note in the run report when this fallback was
used.

```
PRIORITY CONTEXT [snapshot 2026-07-20]
Entrepreneurial: Build Springbranch Partners (Active)
Literary:        Write and Publish Novels (Active)
Personal:        Nurture Personal Relationships (Maint) | Enjoy Nature & Culture (Maint) | Replace Compulsive Behavior with High-Quality Substitutes (Active)
Professional:    Advance Climate Career (Active)
```

Gate rule: content must map to at least one goal above (sender/domain/subject
judgment — climate tech → Advance Climate Career; fractional/consulting →
Springbranch; literary agents/publishing/craft → Write and Publish Novels; civic
orgs/DSA/local politics and family → Nurture Personal Relationships; arts/culture/
outdoors events → Enjoy Nature & Culture). Maintenance goals pass a softer gate:
contact enrichment yes, aggressive newsletter mining no. No mapping → gate fails →
label-and-archive only.

Live query (Life Goals DB):

```sql
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```
