# Native Gmail Filter Candidates (Layer 0)

Senders whose mail is so predictable it should never cost a token: Robert creates a Gmail
filter (**apply label, skip inbox**) and the routines simply never see it. MCP cannot create
filters, so this file is the staging list. Tier 1 proposes additions when a sender hits 3+
threads in one run with uniform content.

Once a filter is live, move the row to "Filtered" below and (if present) drop the sender from
`rules/senders.md`.

## Proposed (from 2026-07-09 inbox snapshot)

| Filter criteria | Action | Rationale |
|---|---|---|
| from:venmo@venmo.com | label FYI, skip inbox | 4 payment notices in one day |
| from:noreply@robinhood.com | label FYI, skip inbox | recurring account notices |
| from:USPSInformeddelivery@email.informeddelivery.usps.com | label FYI, skip inbox | daily digest |
| from:notifications-noreply@linkedin.com | label FYI, skip inbox | social noise |
| from:ebay@ebay.com | label Marketing, skip inbox | promos |
| from:calendar-notification@google.com | label FYI, skip inbox | reminders already on calendar |

Caution: do NOT filter senders that occasionally carry action-required mail (banks, PayPal
disputes, Zoom billing). Those stay in the token pipeline where the security/failed-payment
exception can catch them.

## Filtered (live in Gmail)

| Filter criteria | Action | Since |
|---|---|---|
| to:robert@springbranch.partners (ForwardEmail) | label Springbranch | pre-migration |
