#!/usr/bin/env python3
"""Sender-to-People matching for the deep-pass skill.

The skill queries the Notion People data source and dumps rows to a JSON file
(list of {url, Name, Email, LinkedIn}); this module builds the match map and
resolves senders against it. Email exact match is primary, LinkedIn URL
secondary, exact name tertiary; fuzzy name >= 0.80 is flagged for human
confirmation, never auto-matched.

Usage:
  python3 scripts/match_people.py people.json senders.json
  # senders.json: [{"email": "...", "name": "...", "linkedin": "..."}]
"""
import json
import re
import sys
from difflib import SequenceMatcher


def norm_url(raw):
    if not raw or not isinstance(raw, str):
        return ""
    u = re.sub(r"[?#].*$", "", raw.strip()).rstrip("/").lower()
    u = re.sub(r"^http://", "https://", u)
    u = re.sub(r"^https://linkedin\.com/", "https://www.linkedin.com/", u)
    return u


def build_maps(people_rows):
    by_email, by_linkedin, by_name = {}, {}, {}
    for row in people_rows:
        e = (row.get("Email") or "").lower().strip()
        li = norm_url(row.get("LinkedIn") or "")
        n = (row.get("Name") or "").lower().strip()
        if e:
            by_email.setdefault(e, row)
        if li:
            by_linkedin.setdefault(li, row)
        if n:
            by_name.setdefault(n, row)
    return by_email, by_linkedin, by_name


def match_sender(sender, by_email, by_linkedin, by_name):
    e = (sender.get("email") or "").lower().strip()
    li = norm_url(sender.get("linkedin") or "")
    n = (sender.get("name") or "").lower().strip()

    if e and e in by_email:
        return by_email[e], "email"
    if li and li in by_linkedin:
        return by_linkedin[li], "linkedin"
    if n and n in by_name:
        return by_name[n], "name_exact"

    best, best_row = 0.0, None
    if n:
        for pname, prow in by_name.items():
            score = SequenceMatcher(None, n, pname).ratio()
            if score > best:
                best, best_row = score, prow
    if best >= 0.80:
        return best_row, f"fuzzy:{best:.2f}"  # needs confirmation, never auto
    return None, "no_match"


def main():
    people = json.loads(open(sys.argv[1]).read())
    senders = json.loads(open(sys.argv[2]).read())
    maps = build_maps(people)
    out = []
    for s in senders:
        row, how = match_sender(s, *maps)
        out.append({"sender": s, "match": how, "person_url": (row or {}).get("url")})
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
