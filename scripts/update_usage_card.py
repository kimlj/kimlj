"""Render this month's codeburn usage as an SVG card (wide and small).

codeburn reads local session files, so this runs on Kim's machine, not in
GitHub Actions. Usage:

    python scripts/update_usage_card.py                 # runs `npx -y codeburn`
    python scripts/update_usage_card.py --codeburn "node C:/path/to/dist/cli.js"
    python scripts/update_usage_card.py --json month.json   # render a saved export
"""

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

from cards import ASSETS, ROOT, save  # noqa: F401  (nightly reads ROOT from here)
from draw import Canvas, wrap
from term import BAR, SMALL, WIDE, frame, prompt, status

# The nightly task runs under pythonw; without this every child opens a console.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

NOTE = ("My own Claude Code and Codex usage, read from local session files by codeburn "
        "and redrawn every night.")


def load(args) -> dict:
    if args.json:
        return json.loads(Path(args.json).read_text(encoding="utf-8"))
    cmd = shlex.split(args.codeburn, posix=False) + ["month", "--format", "json"]
    run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                         shell=sys.platform == "win32", creationflags=NO_WINDOW)
    if run.returncode != 0:
        sys.exit(f"codeburn failed ({run.returncode}): {run.stderr.strip()[:400]}")
    return json.loads(run.stdout)


def short(n: float) -> str:
    for unit, size in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if n >= size:
            return f"{n / size:.2f}{unit}" if unit == "B" else f"{n / size:.1f}{unit}"
    return f"{n:,.0f}"


def bars(c, x, y, w, title, rows, colour, at, loop):
    """Labelled bars that fill in, one row after another. `rows` is [(name, share, value)]."""
    c.text(x, y, title, "monob", 14, "accent2")
    most = max((share for _, share, _ in rows), default=1) or 1
    bx, end = x + 158, x + w
    room = end - bx - 74
    for i, (name, share, value) in enumerate(rows):
        ry = y + 26 + i * 24
        c.text(x, ry, name, "mono", 14)
        cells, on = int(room // 9), max(1, round(room // 9 * share / most))
        track = "".join(f"M{bx + k * 9:.0f} {ry - 11}h6v12h-6z" for k in range(cells))
        fill = "".join(f"M{bx + k * 9:.0f} {ry - 11}h6v12h-6z" for k in range(on))
        c.add(f'<path d="{track}" fill="{c.t["track"]}"/>')
        c.add(f'<path d="{fill}" fill="{c.t[colour]}" class="{c.fills(at + i * .25, loop, on)}"/>')
        c.text(end, ry, value, "mono", 14, "muted", "end")


def card(d: dict, small: bool) -> str:
    loop, c = 16, Canvas(hold=.35)
    w, pad = (SMALL, 20) if small else (WIDE, 32)
    o, tok = d["overview"], d["overview"]["tokens"]
    total = tok["input"] + tok["output"] + tok["cacheRead"] + tok["cacheWrite"]
    stats = [(f"{o['sessions']:,}", "sessions"), (f"{o['calls']:,}", "model calls"),
             (short(total), "tokens"), (f"{o['cacheHitPercent']}%", "cache hit")]

    # Share of model calls: top four by calls, the rest folded into "other".
    models = sorted(d["models"], key=lambda m: m["calls"], reverse=True)
    calls = sum(m["calls"] for m in models) or 1
    shares = [(m["name"], m["calls"]) for m in models[:4]]
    rest = calls - sum(n for _, n in shares)
    if rest > 0:
        shares.append(("other", rest))
    tools = sorted(d["tools"], key=lambda x: x["calls"], reverse=True)[:5]

    y = 36 if small else 40
    prompt(c, pad, y, "codeburn month", .2, loop, small)
    cost = f"{d['period']}, ${o['cost']:,.0f} at API list prices"
    y += 26 if small else 0
    c.text(pad if small else w - pad, y, cost, "mono", 14, "muted", "start" if small else "end")

    y += 48 if small else 54
    per = 2 if small else 4
    col = (w - 2 * pad) / per
    for i, (value, label) in enumerate(stats):
        x, sy, cls = pad + (i % per) * col, y + (i // per) * 66, c.enter(1.1 + i * .15, loop, "rise")
        c.text(x, sy, value, "monob", 30 if small else 34, "accent", cls=cls)
        c.text(x, sy + 22, label, "sans", 15, "muted", cls=cls)
    y += ((len(stats) - 1) // per) * 66 + 58

    half = w - 2 * pad if small else (w - 2 * pad - 56) / 2
    bars(c, pad, y, half, "share of model calls",
         [(n, k, f"{100 * k / calls:.0f}%") for n, k in shares], "accent", 1.9, loop)
    if small:
        y += 26 + len(shares) * 24 + 14
    bars(c, pad if small else pad + half + 56, y, half, "top tools, by calls",
         [(t["name"], t["calls"], f"{t['calls']:,}") for t in tools], "accent2", 2.4, loop)
    y += 26 + 4 * 24 + 22
    c.path(f"M{pad} {y}H{w - pad}", "border", 1)
    for line in wrap(NOTE, "sans", 16, w - 2 * pad):
        y += 26 if line.startswith("My") else 22
        c.text(pad, y, line, "sans", 16, "muted")
    h = y + 18 + BAR
    status(c, w, h, "usage", small)
    frame(c, w, h)
    return c.svg(w, h, f"codeburn usage for {d['period']}: "
                 + ", ".join(f"{v} {n}" for v, n in stats) + f", {cost}. "
                 + ", ".join(f"{n} {100 * k / calls:.0f}%" for n, k in shares))


def write_cards(data: dict) -> None:
    ASSETS.mkdir(exist_ok=True)
    for small in (False, True):
        save("usage", small, card(data, small))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codeburn", default="npx -y codeburn")
    ap.add_argument("--json")
    write_cards(load(ap.parse_args()))


if __name__ == "__main__":
    main()
