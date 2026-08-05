# Priority context & the hard gate

Load this at the start of any routine run. One SQL query, no page reads.

## Load

```
notion-query-data-sources (SQL):
SELECT "Name", "Life Domain", "Status"
FROM "collection://35f01712-9793-80d9-a30a-000b32d3c152"
WHERE "Status" IN ('Active', 'Maintenance')
ORDER BY "Life Domain", "Name"
```

If the query fails, **abort the run and send a notification** — never triage without
priority context. Do not cache results across runs; always query live (it's one cheap call).

Render mentally as one line per Life Domain, e.g. (snapshot 2026-08-05, will drift):

```
Entrepreneurial: Build Springbranch Partners
Literary:        Write and Publish Novels
Personal:        Be an Active Citizen | Enjoy Nature & Culture |
                 Nurture Personal Relationships | Replace Compulsive Behavior…
Professional:    Advance Climate Career
```

## Hard gate

Used to decide whether content earns deeper processing (Tier 2 enrichment, Signal label).
Input is **sender + subject only** — never read a body to run the gate.

Question: does this sender or topic map to an Active or Maintenance goal?

Mapping hints (use judgment, not exhaustive):
- Climate tech / clean energy / operator & CoS roles → Advance Climate Career
- Fractional / consulting / Springbranch-adjacent → Build Springbranch Partners
- Literary agents, publishing, noir/crime fiction → Write and Publish Novels
- Civic orgs, DSA, local politics (substantive, not fundraising blasts) → Be an Active Citizen
- Family (see `rules/sender_rules.json` → `family`) → Nurture Personal Relationships

Gate fails → label-and-archive only; no Tier 2 Queue, no Signal, no DB writes ever.
Gate passes → record which goal triggered it (feeds run summary / notification).
Maintenance goals pass a softer gate: contact enrichment yes, aggressive newsletter
mining no.

## Notion data source IDs (for Tier 2 / Tier 3)

| DB | data source |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |
