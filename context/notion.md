# Notion reference (data sources, queries, write policies)

## Pages

| Page | ID / URL |
|---|---|
| Pending Approvals (staged writes) | `39e01712979381bcaa58de39782b74d0` |
| Intel Digests | `39e01712979381d3bfe2e60db6ac836b` |

## Data sources

| Database | Data source URL |
|---|---|
| Life Goals | `collection://35f01712-9793-80d9-a30a-000b32d3c152` |
| People | `collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf` |
| Organizations | `collection://37743ee8-aebd-499f-9cd2-c36cb3b8c134` |
| Touchpoints | `collection://9ca6df13-01dc-4e96-857e-626c077fd8d8` |
| Literary Agents | `collection://734bb170-b247-48c0-9196-90432af742e9` |
| Job Applications | `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6` |

## Canonical queries (use `notion-query-data-sources`, SQL mode)

People match map (paginate by 500 until empty):

```sql
SELECT url, "Name", "Email", "LinkedIn"
FROM "collection://d0fba696-df81-4ae9-b43d-ed2bc674edbf" LIMIT 500 OFFSET 0
```

Normalization for the match maps: emails lowercased/trimmed; LinkedIn URLs stripped of
query/fragment/trailing slash, `http→https`, bare `linkedin.com` → `www.linkedin.com`;
names lowercased. Email is the primary key, LinkedIn secondary, exact name tertiary;
fuzzy name (SequenceMatcher ≥ 0.80) is flag-only, never auto-matched.

Open literary agents:

```sql
SELECT url, "Name", "Status", "Email"
FROM "collection://734bb170-b247-48c0-9196-90432af742e9"
WHERE "Status" NOT IN ('Passed', 'Signed', 'Decided Not to Submit')
```

Open job applications:

```sql
SELECT url, "Job Title", "Status"
FROM "collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6"
WHERE "Status" NOT IN ('Hired', 'Declined', 'Rejected', 'Ghosted', 'Missed Deadline',
 'Decided Against')
```

## Write policies

**Allowed without approval** (exact-matched existing People only, never family):

- Touchpoint: Name `[first name] — email [date]`, Date = newest message date, Notes =
  one-sentence summary, linked to the People record via the Touchpoints relation.
- Blank-field fills on People (Email/LinkedIn) — fill blanks only, never overwrite.

**Staged on the Approvals page, executed only after Robert checks the item:**

- New People records (include: name, email, LinkedIn, role/title, org, which goal passed
  the gate).
- New Organizations (staged inside the People item that needs them; when created, also
  create the reusable "Employer" role + Employment relationship per the legacy
  multi-table pattern: person's Role page in Roles DB, Employment Relationship linking
  person-role to company's Employer role).
- Fuzzy-match confirmations ("[email name] → possible match [Notion name] (0.XX)").
- Literary agent / job application status updates (old → new, with the quoted signal).

Approvals page item format (one to-do per item, self-contained enough to execute without
the original session):

```
[] CREATE PERSON: Jane Roe — jane@acme.com — Head of GTM — Acme (new org) — gate: Advance Climate Career — from thread "subject" 2026-07-14
[] STATUS: Literary Agents / Jane Agent — Queried → Full Request — "we'd love to read the full manuscript" (2026-07-13)
```
