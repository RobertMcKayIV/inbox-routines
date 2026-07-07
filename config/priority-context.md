# Priority Context Block

Snapshot date: **2026-07-07**. If today is more than 14 days past the snapshot date, attempt
the refresh procedure below before using this block; on failure, use it anyway and note the
staleness in your run summary.

```
PRIORITY CONTEXT [2026-07-07]
Professional:     Advance Climate Career (Active)
Entrepreneurial:  Build Springbranch Partners (Active)
Literary:         Write and Publish Novels (Active)
Personal:         Replace Compulsive Behavior with High-Quality Substitutes (Active)
                  Nurture Personal Relationships (Maintenance)
                  Enjoy Nature & Culture (Maintenance)
```

Excluded (fails gate): Find Best Use in Civic Engagement — status moved to **Backlog**
(2026-06-18). Civic/DSA content no longer passes on its own; it passes only where it clearly
serves Nurture Personal Relationships.

## Gate mapping hints (judgment, not exhaustive)

- Climate tech, clean energy, MCJ Collective, climate funds/jobs → Advance Climate Career
- Fractional/consulting work, operator networks, Springbranch-adjacent → Build Springbranch Partners
- Literary agents, publishing industry, QueryTracker, noir/crime fiction → Write and Publish Novels
- Family (Barbara McKay, Frank Avellone), close friends → Nurture Personal Relationships
- NYC arts/outdoors events worth attending → Enjoy Nature & Culture (soft pass: no mining, no queues)

## Refresh procedure

1. Try one SQL query (60s timeout — it has been timing out from Claude Code as of 2026-07-07):
   `SELECT "Name", "Life Domain", "Status" FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152" WHERE "Status" IN ('Active','Maintenance')`
2. Fallback: `notion-search` scoped to that data source (returns all goal pages; the DB is
   small), then `notion-fetch` each returned page — Status/Life Domain are in page properties.
   Skip the template page "Life Priority Reflection".
3. Rewrite the block above with the new snapshot date, commit, and push. If you cannot push,
   include the fresh block in your run summary so it isn't lost.
