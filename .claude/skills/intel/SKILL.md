---
name: intel
description: Tier 3 weekly sweep of newsletters and workstream email (job-application ATS, literary-agent submissions) for goal-relevant signal. Produces a digest notification and stages proposed Notion status updates on the Agent Approvals page. Read-only against Gmail bodies; no unapproved DB writes.
---

# Signal & Workstream Intel — Tier 3 (weekly)

Two input streams, workstream first. Cap: 15 newsletter sources/run.

## Step 0 — Context

Run the **goals-context** skill. The goal list drives everything here: only
mine signal that maps to a current Active goal (Maintenance goals: contact
signal only). Read `rules/labels.json` for IDs.

## Step 1 — Queues

- **Newsletters:** `search_threads` for `label:Label_120 newer_than:7d`
  (Signal = gate-passed newsletters marked by triage). Fallback sweep:
  `label:Label_118 newer_than:7d` gate-checked by sender/subject.
- **Workstream:** two searches, `newer_than:14d`, ignore the goals gate
  (active submissions always qualify while their goal is Active):
  - literary: `subject:(query OR submission OR manuscript OR "full request" OR "partial request")`
  - ATS: senders in `rules/senders.json → workstream_domains`.

## Step 2A — Workstream (deterministic status mapping)

One thread at a time, full read. Match against Notion DBs
(literary agents `collection://734bb170-b247-48c0-9196-90432af742e9`, job
applications `collection://38fe6a14-1e05-4f43-a1ed-9679118ef9f6`; open
statuses only).

Status mapping (form-email phrases): pass/"not the right fit" → **Passed** /
**Rejected**; full or partial request → **Full Request** ⚑ high priority;
interview/next round → **Interview** ⚑; offer → **Offer** ⚑⚑; bare
acknowledgment → no change. Unmatched sender → flag "unmatched — new record
or misfiled?".

Proposed status updates are **staged on the Agent Approvals page**, never
written directly. High-priority flags go in the notification headline.

## Step 2B — Newsletters (subagent per source)

For each gate-passed source, spawn a subagent: it reads the newsletter body
and returns only items mapping to an Active goal, each as
`Type (Person/Org/Opportunity/Resource/Event) | what (one sentence) | which
goal & why actionable | action | source, date`. No general trend news, no
stats without an action path, nothing stale.

After processing a thread: add `Tier 3 Done` (Label_122), remove `Signal`.

## Step 3 — Digest — always notify

Order: ⚑ workstream flags → proposed status updates → newsletter signal
grouped by goal → sources reviewed with no signal (one line each). Close with
"check items on the Agent Approvals page to apply" — the deep-pass run
executes checked items.
