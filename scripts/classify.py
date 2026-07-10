#!/usr/bin/env python3
"""Tier 0 deterministic classifier.

Usage: classify.py <threads.json> <senders.json>

threads.json: [{"threadId": ..., "sender": ..., "subject": ..., "snippet": ...,
                "labelIds": [...]}, ...]

Prints a JSON object:
  actions:  [{"threadId", "sender", "label", "archive", "queue", "note"}, ...]
  unknown:  threads with no sender rule match (the model classifies these)
  tally:    per-sender counts across this input, for the learning loop
"""
import json
import sys
from collections import Counter
from email.utils import parseaddr


def sender_address(raw):
    return parseaddr(raw or "")[1].lower().strip()


def match(addr, rules):
    if addr in {k.lower(): k for k in rules.get("exact", {})}:
        for k, v in rules["exact"].items():
            if k.lower() == addr:
                return v
    domain = addr.split("@", 1)[1] if "@" in addr else ""
    parts = domain.split(".")
    # longest-suffix domain match: mail.cb2.com matches "mail.cb2.com" then "cb2.com"
    for i in range(len(parts) - 1):
        candidate = ".".join(parts[i:])
        for k, v in rules.get("domains", {}).items():
            if k.lower() == candidate:
                return v
    return None


def main():
    threads = json.load(open(sys.argv[1]))
    rules = json.load(open(sys.argv[2]))
    actions, unknown, tally = [], [], Counter()

    for t in threads:
        addr = sender_address(t.get("sender"))
        tally[addr] += 1
        rule = match(addr, rules) if addr else None
        if rule:
            actions.append({
                "threadId": t["threadId"],
                "sender": addr,
                "label": rule["label"],
                "archive": bool(rule.get("archive")),
                "queue": rule.get("queue"),
                "note": rule.get("note", ""),
            })
        else:
            unknown.append(t)

    print(json.dumps({
        "actions": actions,
        "unknown": unknown,
        "tally": {k: v for k, v in tally.most_common() if v >= 2},
        "stats": {"total": len(threads), "matched": len(actions),
                  "unknown": len(unknown)},
    }, indent=1))


if __name__ == "__main__":
    main()
