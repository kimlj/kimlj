"""The README's words, drawn as terminal pieces: section tabs, one row per merged
pull request, and the codex pane. Each is its own image, because a link can only
wrap a whole image; the same words go in the alt text."""

import datetime as dt
import re

from draw import Canvas, font, width, wrap
from term import SMALL, WIDE, frame

CODEX = ("Traced focus-stealing terminal windows on Windows to two process-launch lines in the "
         "Codex sandbox. Codex takes no outside code; OpenAI wrote and shipped the fix.")
CODEX_URL = "https://github.com/openai/codex/issues/48074"
LANES = ["accent", "violet", "amber", "cyan", "green", "blue"]


def drawable(s, name="mono"):
    """A PR title is someone's free text; drop what the font has no letter for."""
    return re.sub(r"\s+", " ", "".join(ch for ch in s if ord(ch) in font(name)[2])).strip()


def code_lines(s, size, limit):
    """Wrap text holding `code` spans to [[(word, is_code), ...], ...]."""
    words = [(w, i % 2 == 1) for i, part in enumerate(drawable(s).split("`")) for w in part.split()]
    # Punctuation after a code span belongs to the word before it.
    joined = []
    for w, code in words:
        if joined and w[0] in ",.;:)":
            joined[-1] = (joined[-1][0] + w, joined[-1][1])
        else:
            joined.append((w, code))
    lines, used, step = [[]], 0, width(" ", "mono", size)
    for w, code in joined:
        need = width(w, "mono", size)
        if lines[-1] and used + need > limit:
            lines.append([])
            used = 0
        lines[-1].append((w, code))
        used += need + step
    return lines


def code_text(c, x, y, line, size):
    for w, code in line:
        x += c.text(x, y, w, "monob" if code else "mono", size, "accent2" if code else "text")
        x += width(" ", "mono", size)


def heading(number, title, small):
    c, w, h = Canvas(), SMALL if small else WIDE, 38 if small else 42
    size = 18 if small else 21
    a = c.t["accent"]
    tw = width(f"{number}:{title}", "monob", size) + 32
    c.rect(0, 0, tw, h, 7, a)
    c.text(16, h / 2 + size * .35, f"{number}:{title}", "monob", size, "on")
    c.path(f"M{tw + 14:.0f} {h / 2}H{w - 2}", "#6b6b73", 1.5, dash="2 7")
    return c.svg(w, h, title)


def pull(pr, words, lane, i, small):
    """One merged pull request. Its dot pings in turn down the list."""
    loop, c, color = 9, Canvas(hold=.02), LANES[lane % len(LANES)]
    day = dt.date.fromisoformat(pr["merged"])
    when, repo = f"{day:%b} {day.day}", pr["repo"]
    ping = f"ping{i}"
    a = 100 * (.6 + i * .45) / loop
    c.css[ping] = (f"@keyframes {ping}{{0%,{a:.2f}%{{transform:none;opacity:.9}}{a + 11:.2f}%,100%"
                   f"{{transform:scale(3.2);opacity:0}}}}.{ping}{{opacity:0;transform-box:fill-box;"
                   f"transform-origin:center;animation:{ping} {c.clock(loop)}}}")
    w = SMALL if small else WIDE
    if small:
        lines = code_lines(words, 14.5, w - 40)
        h = 44 + len(lines) * 21
        y, x = 27, 24
        c.circle(x, y - 5, 5, color, cls=ping)
        c.circle(x, y - 5, 5, color)
        x += 16
        x += c.text(x, y, f"#{pr['number']}", "monob", 15, color) + 12
        c.text(x, y, drawable(repo.split("/")[1]), "mono", 14, "muted")
        c.text(w - 20, y, f"merged {when}", "mono", 14, "muted", "end")
        for k, line in enumerate(lines):
            code_text(c, 20, 53 + k * 21, line, 14.5)
    else:
        meta = f"{drawable(repo)}  merged {when}"
        room = w - 150 - 64 - width(meta, "mono", 15)
        lines = code_lines(words, 17, room - 20)
        h = 50 + (len(lines) - 1) * 24
        c.circle(26, 25, 5.5, color, cls=ping)
        c.circle(26, 25, 5.5, color)
        c.text(46, 31, f"#{pr['number']}", "monob", 17, color)
        for k, line in enumerate(lines):
            code_text(c, 138, 31 + k * 24, line, 17)
        c.text(w - 50, 30, meta, "mono", 15, "muted", "end")
        c.path(f"M{w - 33} 30L{w - 23} 20M{w - 31} 20H{w - 23}V28", "accent", 2)
    frame(c, w, h)
    return c.svg(w, h, f"#{pr['number']} {words.replace('`', '')}")


def codex(small):
    c, w, x = Canvas(), SMALL if small else WIDE, 20 if small else 32
    size, lead = (17, 24) if small else (20, 29)
    c.text(x, 46 if small else 50, "openai/codex", "monob", 18 if small else 20)
    tag = "diagnosis"
    tw = width(tag, "mono", 14) + 24
    c.rect(w - x - tw, 27 if small else 30, tw, 27, 13.5, "none", "amber")
    c.text(w - x - tw / 2, 45 if small else 48, tag, "mono", 14, "amber", "middle")
    y = 80 if small else 86
    for line in wrap(CODEX, "sans", size, w - 2 * x):
        c.text(x, y, line, "sans", size, "muted")
        y += lead
    h = y - lead + 24
    frame(c, w, h, "~/open-source/codex")
    return c.svg(w, h, f"openai/codex, diagnosis. {CODEX}")
