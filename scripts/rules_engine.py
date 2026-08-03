#!/usr/bin/env python3
"""Deterministic pre-pass for Tier 1 triage.

Usage:
    python3 scripts/rules_engine.py < threads.json > verdicts.json

stdin JSON:  {"threads": [{"threadId": "...", "from": "Name <a@b.com>",
                           "to": ["..."], "cc": ["..."], "subject": "..."}]}
stdout JSON: {"decided":   [{"threadId", "category", "rule", "springbranch"}],
              "ambiguous": [{"threadId", "from", "subject", "springbranch"}],
              "counts": {...}}

Threads matched by a rule in rules/senders.yaml never need model judgment.
The springbranch flag is set independently of category (To/Cc contains the alias).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
ALIAS = "robert@springbranch.partners"

EMAIL_RE = re.compile(r"<?([\w.+-]+@[\w.-]+\.[A-Za-z]{2,})>?\s*$")


def sender_email(raw):
    m = EMAIL_RE.search(raw or "")
    return m.group(1).lower() if m else (raw or "").strip().lower()


def domain_matches(email, domains):
    dom = email.rsplit("@", 1)[-1]
    return any(dom == d.lower() or dom.endswith("." + d.lower()) for d in domains)


def field_matches(match, key, value):
    spec = match.get(key)
    if spec is None:
        return None  # field not constrained
    if key == "from_email":
        return value in (e.lower() for e in spec)
    if key == "from_domain":
        return domain_matches(value, spec)
    # regex fields: value is the raw string to search
    return any(re.search(p, value, re.IGNORECASE) for p in spec)


def rule_matches(rule, email, subject):
    match = rule.get("match", {})
    results = [
        field_matches(match, "from_email", email),
        field_matches(match, "from_domain", email),
        field_matches(match, "from_regex", email),
        field_matches(match, "subject_regex", subject or ""),
    ]
    constrained = [r for r in results if r is not None]
    if not constrained:
        return False
    if rule.get("require_all"):
        return all(constrained)
    return any(constrained)


def main():
    rules = yaml.safe_load((REPO / "rules" / "senders.yaml").read_text())["rules"]
    payload = json.load(sys.stdin)

    decided, ambiguous, counts = [], [], Counter()
    for t in payload["threads"]:
        email = sender_email(t.get("from", ""))
        recipients = " ".join((t.get("to") or []) + (t.get("cc") or [])).lower()
        sb = ALIAS in recipients

        verdict = None
        for rule in rules:
            if rule_matches(rule, email, t.get("subject")):
                verdict = {"threadId": t["threadId"], "category": rule["category"],
                           "rule": rule["id"], "springbranch": sb}
                break

        if verdict:
            decided.append(verdict)
            counts[verdict["category"]] += 1
        else:
            ambiguous.append({"threadId": t["threadId"], "from": t.get("from"),
                              "subject": t.get("subject"), "springbranch": sb})
            counts["ambiguous"] += 1

    json.dump({"decided": decided, "ambiguous": ambiguous, "counts": dict(counts)},
              sys.stdout, indent=1)


if __name__ == "__main__":
    main()
