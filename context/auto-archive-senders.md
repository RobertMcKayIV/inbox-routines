# Auto-archive sender list (deterministic — no LLM deliberation)

Tier 1 matches the **exact sender address** against this list before any other rule.
Match → apply the listed label + `Archived by Notion Agent` + `Triaged`, archive, done.

Maintained by Robert via commits. Routines may *propose* additions (in notifications /
Tier 3 digests) but never edit this file. High-volume entries here should eventually
graduate to native Gmail filters (zero tokens); Tier 3 suggests those.

Seeded 2026-07-15 from unambiguous bulk senders observed in the backlog — prune freely:

| Sender | Label |
|---|---|
| noreply@rockstargames.com | Marketing |
| info@mail.joinleland.com | Marketing |
| kristen@marketing.speechify.com | Marketing |
| info@m.techstars.com | Newsletters |
| newsletters-noreply@linkedin.com | Newsletters |
| survey@customerfeedback.wellsfargo.com | FYI |
| no-reply@research.amtrak.com | FYI |
| USPSInformeddelivery@email.informeddelivery.usps.com | FYI |
