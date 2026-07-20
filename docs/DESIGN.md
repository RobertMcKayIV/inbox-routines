# Email Triage Migration — Design

**Date:** 2026-07-20
**Status:** Proposed (nothing scheduled yet, no mailbox writes made)

Migrates the Notion Custom Agent → Cowork staged email workflow (Tier 1 / Tier 2 /
Newsletter Intel) into Claude Code cloud routines. Source material: the four Notion
skill pages plus the legacy Custom Agent instructions.

---

## 1. What changed since those instructions were written

| Then | Now | Consequence |
|---|---|---|
| Two Gmail accounts (personal + Workspace) | One inbox: `rjmckayiv@gmail.com`; `robert@springbranch.partners` forwards in via ForwardEmail | All dual-account logic (cross-account parallelism, per-account sequencing, account loops) is deleted |
| Cowork scheduled runs on a laptop that might be off | Cloud routines that always fire | Missed-run pile-up is mostly gone — but the design still assumes gaps can happen |
| `applyUserLabelsWithLazyCreate` batch API (5 threads/call) | MCP Gmail tools: one call per thread (`label_thread`), archive = `unlabel_thread` INBOX | Sequential per-thread calls; batching guidance becomes "never parallelize, cap per run" |
| Ephemeral `gate_passed` list in chat + `last_run_date` config in a Notion page | **Gmail labels as the only state** | See §3 — this is the core fix |
| Draft-from-alias assumed available | `create_draft` has **no From field** | Rely on Gmail's "reply from the address the message was sent to" setting for in-thread drafts (`replyToMessageId`); verify on first Tier 2 run |
| Goals hardcoded in examples ("Query Fear Algo", "Land Operator/CoS Role") | Live query shows those are gone; "Write and Publish Novels" etc. are current | Confirms: query Life Goals live every run, one SQL call, never trust cached examples |

Also observed in the mailbox today: the label taxonomy already exists (`Triaged`,
`Tier 2 Queue`, `Tier 2 Done`, `Tier 3 Done`, `Signal`, `Springbranch`, plus the
category labels), and a Gmail filter is already stamping `Springbranch` on forwarded
mail. We inherit all of it — no setup needed.

## 2. Options considered

**A. One mega-routine that does everything, managing context via subagents.**
Rejected. The three stages have different natural cadences (hours / daily / weekly),
different cost profiles, and different risk levels (labeling vs. drafting vs. DB
writes). One routine couples them: a Tier 3 newsletter binge delays cheap triage,
and one failure takes down everything. It also recreates the context-sprawl problem
the split was designed to fix.

**B. Three routines sharing a label-based state machine.** ✅ Chosen. Each run is
small, bounded, and independently schedulable/killable. A routine that dies mid-run
loses nothing — unprocessed threads simply still lack the label that marks them done.

**C. Fully deterministic scripts (raw Gmail API from bash).**
Rejected as the backbone: would need its own OAuth credential outside the MCP
connector, and classification genuinely needs judgment. But determinism is used
everywhere it's free — see §5.

## 3. Core idea: Gmail labels are the entire state machine

No timestamps, no `last_run_date`, no state files, no cross-session memory.

```
in:inbox -label:Triaged          ← Tier 1's work queue
label:"Tier 2 Queue"             ← Tier 2's work queue
label:Signal -label:"Tier 3 Done" ← Tier 3's newsletter queue
```

Properties that fix the old failure modes:

- **Idempotent.** Re-running after a crash re-finds only unfinished threads.
  Labeling the same thread twice is a no-op.
- **Backlog-proof.** If runs are missed, the queue grows but behavior doesn't
  change: each run drains at most its cap (Tier 1: 40 threads, Tier 2: 10) and
  leaves the rest for next run. A jammed context window is structurally impossible.
- **Inspectable.** Robert can see every queue in the Gmail UI, and can manually
  enqueue a thread for deep processing by applying `Tier 2 Queue` himself.
- **No clock skew / aborted-run detection needed.** The whole `run_status =
  in_progress` machinery from Tier 1 is deleted.

## 4. The three routines

Full prompts live in `routines/` (self-contained, label IDs embedded). Summary:

### Tier 1 — Triage (`routines/tier1-triage.md`) — 3×/day
Metadata only (sender/subject/snippet — never a body read). One Notion SQL call for
priority context, one Gmail search, then per-thread: classify via the decision tree,
label, archive bulk mail, stamp `Triaged`. Gate-passed newsletters get `Signal` and
are archived; Reply/gate-passed-Action threads get `Tier 2 Queue` and stay in the
inbox. Ends with a Reply-label hygiene sweep (drop Reply where Robert answered
last). Notifies only when something demands attention (family, recruiter, deadline,
error) — silent otherwise.

### Tier 2 — Action (`routines/tier2-action.md`) — 1×/day
Drains `Tier 2 Queue` (cap 10, oldest first). **One subagent per thread** reads the
full thread and returns a compact structured summary + creates the reply draft
in-thread — full bodies never enter the coordinating context. Contact enrichment is
inverted from the old design: instead of paginating the whole People DB into a match
map, each sender gets one targeted `WHERE Email = ?` query (≤10 tiny queries/run).
Autonomy boundary: Gmail drafts yes (human sends), Touchpoints for exact matches yes
(append-only), new People/Org records **proposed only** via notification. Always
notifies when drafts are waiting.

### Tier 3 — Intel (`routines/tier3-intel.md`) — weekly, Sunday evening
Two streams, workstream first: deterministic searches for literary-agent and ATS
mail (14d lookback) matched against the Literary Agents and Job Applications DBs
with the fixed status-mapping tables; then per-newsletter subagents extract
goal-mapped signal from the `Signal` queue. Output is a dated Notion digest page +
a notification carrying the flags (full request / interview / offer at top). Status
updates are staged in the digest, not written — Robert reviews and tells any session
"apply the digest".

## 5. Determinism ladder (cost control)

1. **Gmail filters — zero tokens.** The biggest lever. In today's 50-thread inbox
   sample, well over half the volume is ~10 automated senders. Recommended first
   batch of filters (label + skip inbox): `luma-mail.com` (FYI), `venmo.com`,
   `donotreply@upwork.com`, `jobs-noreply@linkedin.com`,
   `security-noreply@linkedin.com`, `calendar-notification@google.com`,
   `no.reply.alerts@chase.com`, `welcome.americanexpress.com`,
   `noreply@robinhood.com`, `capitaloneshopping.com`, `mail.granola.ai` (all FYI or
   Marketing per taste). Tier 1 keeps suggesting new ones whenever a sender shows up
   3+ times in a run. Filtered mail should still get `Triaged` via the filter's
   label action or is simply excluded by `-in:inbox`.
2. **Deterministic Gmail searches** for workstream mail (Tier 3) — the queries and
   status tables are rules, not judgment.
3. **Metadata-only LLM classification** (Tier 1) — the cheapest possible inference.
4. **Full-read subagents, hard-capped** (Tier 2/3) — the expensive step, bounded
   and isolated per thread.

Rate limiting: every MCP Gmail tool call is a single API request, all routines
process strictly sequentially (no parallel Gmail calls), and per-run caps keep any
run under ~100 Gmail requests — far below the concurrency limits that caused the old
429 storms. The whole 429-recovery playbook reduces to "you won't hit it; if you do,
stop and retry after a minute."

Rough cost per day at 3× Tier 1 + 1× Tier 2: each Tier 1 run reads ~40 metadata
rows (~10–20k tokens in, small out); Tier 2 spawns ≤10 bounded subagents. Well
within multiple-runs-per-day budget, and shrinking as Gmail filters absorb volume.

## 6. Backlog drain (current state: ~201 inbox threads)

No special mode. Tier 1's cap means the first ~5 runs (≈2 days at 3×/day) chew
through it automatically, oldest last. If Robert wants it gone today: run Tier 1
manually in a session and tell it "loop until the queue is empty" — same prompt,
lifted cap, supervised.

## 7. Open questions for Robert

1. **Go live?** Nothing is scheduled yet. Say the word and a session creates the
   three crons (suggested: Tier 1 at 07:30/12:30/17:30 ET; Tier 2 at 18:00 ET;
   Tier 3 Sunday 18:00 ET).
2. **Alias check.** First Tier 2 run must confirm in-thread drafts on Springbranch
   threads adopt the `robert@springbranch.partners` From (Gmail setting: "Reply from
   the same address the message was sent to"). If ForwardEmail's send-as SMTP isn't
   configured in Gmail, drafts will go out from the personal address.
3. **Touchpoint autonomy.** Design says auto-log Touchpoints for exact People
   matches (append-only, was already semi-auto). Downgrade to propose-only if that
   feels too loose.
4. **Gmail filters.** Approve the §5 starter batch? (Filters must be created in the
   Gmail UI — the MCP connector can't create them.)
5. **`Archived by Notion Agent` label** is kept as the audit marker for
   agent-archived mail (name kept for continuity; rename to `Archived by Agent`
   anytime — it's cosmetic).
