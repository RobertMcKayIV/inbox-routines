# Tier 1 — Label & archive pass (headers only)

Cheap, frequent, bounded. Classifies every new inbox thread from sender/subject/snippet alone, applies labels, archives bulk mail, and queues the few threads that deserve deep processing. **Never fetch a thread body in this playbook. Never draft. Never write to Notion databases.**

## Setup

1. Read `playbooks/shared.md`, `config/rules.yaml`, `config/priority-context.md`.
2. Load priority context per shared.md (query with retries; fall back to the cached file).

## Fetch

Search: `in:inbox -label:Label_123` with `THREAD_VIEW_MINIMAL`, `pageSize: 50`.

**Cap: process at most 40 threads this run** (take the first page; newest-first keeps today's mail fresh). If the result estimate exceeds the cap, note the leftover count — the next scheduled run continues automatically; no approval needed, and no notification needed just for a backlog.

## Classify each thread

First check `config/rules.yaml` (exact sender match, then domain match; first hit wins). A rule hit is final — apply it and move on, no reasoning.

No rule hit → decide from headers alone:

1. **Clear spam/phishing** → mark spam (`apply_sensitive_thread_label`), report in notification. Use sparingly.
2. **Family sender** (see shared.md) → `Reply` + `Tier 2 Queue`.
3. **Needs Robert's written response** (direct question, intro, meeting request, deliverable, deadline, real human 1:1) → `Reply` + `Tier 2 Queue`.
4. **Cold recruiter outreach** → `Reply` + `IMPORTANT` + `Tier 2 Queue` (never Marketing).
5. **Robert sent the last message in the thread** → `Follow Up`.
6. **Needs a click/decision, no prose** (approval, access request, expiring deadline) → `Action`; if it maps to a goal (hard gate), also `Tier 2 Queue`.
7. **Newsletter** → `Newsletters`; run the hard gate: pass → also `Signal`. Archive either way.
8. **Promo / cold sales pitch** (even if it asks for a meeting) → `Marketing`, archive.
9. **Automated notification, receipt, confirmation, CC-only** → `FYI`, archive.
10. **Genuinely ambiguous** → `FYI`, leave in inbox (Tier 2 is not for mysteries; Robert will see it).

When torn between Reply and Action: words → Reply, clicks → Action.

## Apply

Per thread, sequentially: one `label_thread` with all category labels + `Label_123` (Triaged) + `Label_116` (Archived by Notion Agent, only if archiving); then `unlabel_thread` `INBOX` if archiving. Archive: solo Marketing / Newsletters / FYI-per-rule-or-step-9. Never archive anything carrying Reply, Follow Up, or Action.

## Learn

Senders classified by judgment (not rules) 2+ times this run, or obviously mechanical one-offs (noreply@, order confirmations): append proposed entries to `config/rules-proposed.yaml` (create if missing) with the same schema as rules.yaml plus a `# seen: <what>` comment. Commit and push per shared.md. If any single rules.yaml sender keeps appearing (Gmail filter candidate), mention it in the notification once — Robert graduating it to a native Gmail filter makes it free forever.

## Report

Notify (per shared.md policy) only if there are: Reply/Action items now sitting in the inbox, recruiter outreach, spam marked, gate-passed queue additions worth a heads-up, or errors. One line per item: `sender — subject (label)`. If everything was bulk/archived and nothing needs Robert: no notification.
