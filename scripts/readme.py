"""Rewrite the merged-upstream list in README.md, between its two markers.

A newly merged pull request appears with its own title. To word it better, add a
line to data/pr-notes.json under "owner/repo#number".
"""

import json
import re

from cards import ROOT, by_repo, stars

README = ROOT / "README.md"
NOTES = ROOT / "data" / "pr-notes.json"
START, END = "<!-- upstream:start -->", "<!-- upstream:end -->"


def describe(pr, notes):
    known = notes.get(f"{pr['repo']}#{pr['number']}")
    if known:
        return known
    title = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", pr["title"])
    return title[:1].upper() + title[1:]


def listing(data):
    # A list, not a table: three columns do not fit on a phone.
    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    rows = []
    for repo, count, prs in by_repo(data["merged"]):
        rows.append(f"- **[{repo}](https://github.com/{repo})** · {stars(count)} stars")
        rows += [f"  - [#{p['number']}]({p['url']}) {describe(p, notes)}" for p in reversed(prs)]
    return "\n".join(rows)


def update(data):
    text = README.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise RuntimeError("README.md must hold one upstream:start and one upstream:end marker")
    head, rest = text.split(START)
    tail = rest.split(END)[1]
    README.write_text(f"{head}{START}\n\n{listing(data)}\n\n{END}{tail}", encoding="utf-8",
                      newline="\n")
