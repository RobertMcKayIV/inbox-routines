# Deterministic Sender Rules (Layer 1)

Applied by Tier 1 **before** any model judgment, from headers alone, with zero deliberation.
Exact-match on sender address or domain (lowercased). A matched thread still gets `Triaged`
and follows normal archive mechanics. Seeded 2026-07-09 from the migrated Notion instructions
plus live inbox observation; grow this file via the learning loop (proposals appear in Tier 1
run notifications — a human commits them).

## Family → Reply + Tier 2 Queue (flag: family)

| Sender | Who |
|---|---|
| barbaraluciam@gmail.com | Barbara McKay |
| FGAvellone@protonmail.com | Frank Avellone |
| avellone1@sbcglobal.net | Frank Avellone |
| frankavellonelaw@gmail.com | Frank Avellone |

## ATS / recruiting platforms → add `Signal` (workstream) in addition to judged category

Domains: greenhouse.io, lever.co (incl. hire.lever.co), workday.com, myworkdayjobs.com,
icims.com, taleo.net, jobvite.com, smartrecruiters.com

Category is still judged (interview request → Reply; rejection → FYI + archive), but the
`Signal` label always goes on so Tier 3 processes the status update.

## Receipts / machine notifications → FYI + archive

| Sender / domain | Note |
|---|---|
| venmo@venmo.com | payment notices |
| service@paypal.com | receipts |
| noreply@robinhood.com | trade/account notices |
| USPSInformeddelivery@email.informeddelivery.usps.com | daily mail preview |
| calendar-notification@google.com | event reminders |
| notifications-noreply@linkedin.com | social notifications |
| googleplay-noreply@google.com | receipts |
| noreply@onecal.io | calendar sync notices |

Exception that overrides this table: subject clearly indicates a security alert, failed
payment, or required action → judge normally instead.

## Promotional → Marketing + archive

| Sender / domain | Note |
|---|---|
| ebay@ebay.com | promos |
| info@mail.joinleland.com | marketing sends (notifications@joinleland.com is judged normally) |

## Known newsletters → Newsletters, then gate check (Signal if passed)

| Sender / domain | Likely goal mapping |
|---|---|
| datadrivenvc@newsletter.datadrivenvc.io | Build Springbranch Partners |
| newsletter@centerforfiction.org | Literary goals |

## Never rule-match

Real humans writing 1:1, and anything ambiguous. When a rule feels wrong for a specific
message, judgment wins — rules exist to save tokens on the obvious, not to override sense.
