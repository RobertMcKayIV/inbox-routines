#!/usr/bin/env python3
"""Deterministic first-pass email classifier.

Reads a JSON array of thread headers (from Gmail search_threads output) on
stdin or as a file argument, applies rules/senders.json, and prints a JSON
object splitting threads into:

  auto     - rules matched: [{threadId, sender, subject, label, archive}]
  review   - no rule matched or judgment needed; the model classifies these
  skipped  - already Triaged (defense in depth; the query should exclude them)

Input thread shape (extra fields ignored):
  {"id": "...", "sender": "...", "subject": "...", "snippet": "...",
   "labelIds": [...], "to": [...]}

Family / never_auto senders are always routed to review, never auto-handled.
Workstream (ATS/literary) senders are routed to review with a hint so the
model can distinguish acknowledgments from interview/offer/request emails.

Usage: python3 scripts/classify.py headers.json [--rules rules/senders.json]
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TRIAGED_LABEL_ID = json.loads((REPO / "rules" / "labels.json").read_text()).get("Triaged")

NOREPLY_RE = re.compile(r"^(no-?reply|donotreply|do-not-reply|notifications?|mailer-daemon|alerts?)[@.+-]", re.I)
RECEIPT_SUBJECT_RE = re.compile(r"\b(receipt|order confirmation|your order|payment (received|confirmation)|invoice #|statement is (ready|available))\b", re.I)
URGENT_SUBJECT_RE = re.compile(r"\b(interview|offer|next steps|moving forward|full manuscript|partial|deadline|action required|expir)\w*\b", re.I)


def load_rules(path):
    rules = json.loads(Path(path).read_text())
    senders = {k.lower(): v for k, v in rules.get("senders", {}).items()}
    return {
        "never_auto": {s.lower() for s in rules.get("never_auto", [])},
        "senders": senders,
        "workstream_domains": [d.lower() for d in rules.get("workstream_domains", [])],
    }


def sender_address(raw):
    m = re.search(r"<([^>]+)>", raw or "")
    return (m.group(1) if m else (raw or "")).strip().lower()


def match_rule(addr, senders):
    if addr in senders:
        return senders[addr]
    domain = addr.split("@")[-1]
    for pattern, rule in senders.items():
        if pattern.startswith("@") and (domain == pattern[1:] or domain.endswith("." + pattern[1:])):
            return rule
    return None


def classify(threads, rules):
    out = {"auto": [], "review": [], "skipped": []}
    for t in threads:
        addr = sender_address(t.get("sender", ""))
        subject = t.get("subject", "") or ""
        row = {"threadId": t.get("id"), "sender": addr, "subject": subject}

        if TRIAGED_LABEL_ID and TRIAGED_LABEL_ID in (t.get("labelIds") or []):
            out["skipped"].append(row)
            continue
        if addr in rules["never_auto"]:
            out["review"].append({**row, "hint": "family-or-protected: likely Reply; model must handle"})
            continue

        domain = addr.split("@")[-1]
        if any(domain == d or domain.endswith("." + d) for d in rules["workstream_domains"]):
            hint = "workstream (ATS/submission): "
            hint += "URGENT signal in subject" if URGENT_SUBJECT_RE.search(subject) else "likely acknowledgment/status"
            out["review"].append({**row, "hint": hint})
            continue

        rule = match_rule(addr, rules["senders"])
        if rule:
            # Safety valve: a rules-matched bulk sender whose subject screams
            # urgency still goes to the model rather than silently archiving.
            if rule.get("archive") and URGENT_SUBJECT_RE.search(subject):
                out["review"].append({**row, "hint": f"rule says {rule['label']}/archive but subject looks urgent"})
            else:
                out["auto"].append({**row, "label": rule["label"], "archive": bool(rule.get("archive"))})
            continue

        # Conservative heuristics for unknown senders.
        if NOREPLY_RE.search(addr) and RECEIPT_SUBJECT_RE.search(subject):
            out["auto"].append({**row, "label": "FYI", "archive": True})
        else:
            out["review"].append({**row, "hint": "no rule matched"})
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rules_path = REPO / "rules" / "senders.json"
    if "--rules" in sys.argv:
        rules_path = Path(sys.argv[sys.argv.index("--rules") + 1])
    data = json.loads(Path(args[0]).read_text() if args else sys.stdin.read())
    result = classify(data, load_rules(rules_path))
    counts = {k: len(v) for k, v in result.items()}
    print(json.dumps({"counts": counts, **result}, indent=1))


if __name__ == "__main__":
    main()
