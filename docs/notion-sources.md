# Notion Data Source Pin List

Pinned collection IDs so routines never need `notion-search` to find a
database. All queries go through `notion-query-data-sources` (SQL).

| Database | Collection ID |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

## Priority Context Block (Life Goals Context Loader, unchanged)

One query per run, no page reads:

```sql
SELECT "Name", "Life Domain", "Status", url
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

Render one line per domain, dated. If this query fails, **abort the run and
notify** — never triage without priority context (hard-gate rule preserved
from the original instructions).

**Hard gate:** content that maps to no Active/Maintenance goal gets
label-and-archive treatment only — no DB enrichment, no Tier 2 queueing for
Newsletters/Action items, no newsletter mining. Maintenance goals pass a
softer gate: contact enrichment yes, aggressive newsletter mining no.

## Staging page

New People/Organization proposals and fuzzy-match confirmations are appended
to the Notion page **"Email Agent — Pending Approvals"** (create on first use
under Robert's private pages; record its page ID here once created).
