"""Rewrite the generated parts of README.md, each between its own two markers.

A newly merged pull request appears with its own title. To word it better, add a
line to data/pr-notes.json under "owner/repo#number".
"""

import html
import json
import re

import rows
from cards import PROJECTS, ROOT, alt, save, slug
from windows import by_repo

README = ROOT / "README.md"
NOTES = ROOT / "data" / "pr-notes.json"
# Phones, and the widths where GitHub's sidebar squeezes the README column.
NARROW = "(max-width: 640px), (min-width: 768px) and (max-width: 1000px)"


def describe(pr, notes):
    known = notes.get(f"{pr['repo']}#{pr['number']}")
    if known:
        return known
    title = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", pr["title"])
    return title[:1].upper() + title[1:]


def picture(name, text, url=None):
    # Kept tight: GitHub's parser splits a link from a picture across a blank line.
    pic = (f'<picture><source media="{NARROW}" srcset="cards/{name}-small.svg">'
           f'<img alt="{html.escape(text)}" src="cards/{name}.svg" width="100%"></picture>')
    return f'<a href="{html.escape(url)}">{pic}</a>' if url else pic


def upstream(data):
    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    out, i = [], 0
    for lane, (repo, _, prs) in enumerate(by_repo(data["merged"])):
        for p in reversed(prs):
            words, name = describe(p, notes), f"pr-{slug(repo)}-{p['number']}"
            for small in (False, True):
                save(name, small, rows.pull(p, words, lane, i, small))
            out.append(picture(name, f"{repo} #{p['number']}, merged: {words.replace('`', '')}", p["url"]))
            i += 1
    note = picture("codex", f"openai/codex, diagnosis. {rows.CODEX}", rows.CODEX_URL)
    return "<p>\n" + "\n".join(out) + "\n</p>\n\n<p>" + note + "</p>"


def projects(_):
    out = []
    for key, p in PROJECTS.items():
        links = "\n".join(f'<a href="{url}"><img src="cards/btn-{slug(label)}.svg" height="30" '
                          f'alt="{p["name"]}: {label}"></a>' for label, url in p["links"])
        out.append(f"<p>{picture(key, alt(key), p['links'][0][1])}</p>\n\n<p>\n{links}\n</p>")
    return "\n\n".join(out)


def update(data):
    text = README.read_text(encoding="utf-8")
    for name, make in (("upstream", upstream), ("projects", projects)):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
            raise RuntimeError(f"README.md must hold one {name}:start and one {name}:end marker")
        head, rest = text.split(start)
        text = f"{head}{start}\n\n{make(data)}\n\n{end}{rest.split(end)[1]}"
    README.write_text(text, encoding="utf-8", newline="\n")
