# inbox-routines

Scheduled email-triage playbooks for Robert McKay's Gmail. If you were launched by a Routine, your prompt names one playbook — read `playbooks/shared.md` plus that playbook and execute it exactly; nothing else in the repo is needed at runtime.

- `playbooks/tier1.md` — frequent header-only label/archive pass (≤40 threads)
- `playbooks/tier2.md` — daily drafts + CRM enrichment (≤8 threads)
- `playbooks/tier3.md` — weekly newsletter/workstream digest (≤12 bodies)
- `config/rules.yaml` — deterministic sender routing, checked before any judgment
- `config/priority-context.md` — cached Life Goals snapshot (fallback when Notion SQL times out)

Hard invariants: never send email, never delete, drafts only, no Notion People/Org creation without confirmation, per-run caps are not negotiable, notifications only when something needs Robert. See README.md for architecture and design rationale.
