"""Render this month's codeburn usage as SVG cards (light and dark, wide and small).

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

from cards import ASSETS, ROOT, SMALL, WIDE, frame
from draw import Canvas, width

# The nightly task runs under pythonw; without this every child opens a console.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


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


def card(d: dict, theme: str, small: bool) -> str:
    c, w, pad = Canvas(theme), SMALL if small else WIDE, 20 if small else 32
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
    tools = sorted(d["tools"], key=lambda x: x["calls"], reverse=True)[:6]

    c.text(pad, 50 if small else 46, d["period"], "serif", 32)
    cost = f"${o['cost']:,.0f} at API list prices"
    y = 76 if small else 46
    c.text(pad if small else w - pad, y, cost, "mono", 14, "muted", "start" if small else "end")

    y += 56 if small else 52
    per = 2 if small else 4
    col = (w - 2 * pad) / per
    for i, (value, label) in enumerate(stats):
        x, sy = pad + (i % per) * col, y + (i // per) * 74
        c.text(x, sy, value, "serif", 42, "accent")
        c.text(x, sy + 21, label, "sans", 15, "muted")
    y += ((len(stats) - 1) // per) * 74 + (62 if small else 54)

    c.text(pad, y, "share of model calls", "sans", 15, "muted")
    y += 14
    x, bar = pad, w - 2 * pad
    fades = [1, 0.7, 0.5, 0.35, 0.2]
    c.rect(pad, y, bar, 12, 3, "track")
    for fade, (_, n) in zip(fades, shares):
        c.add(f'<rect x="{x:.1f}" y="{y}" width="{bar * n / calls:.1f}" height="12" '
              f'fill="{c.t["accent"]}" fill-opacity="{fade}"/>')
        x += bar * n / calls
    y += 36
    x = pad
    for fade, (name, n) in zip(fades, shares):
        label = f"{name} {100 * n / calls:.0f}%"
        lw = width(label, "sans", 15) + 18
        if x + lw > w - pad:
            x, y = pad, y + 24
        c.add(f'<rect x="{x:.1f}" y="{y - 10}" width="10" height="10" rx="2" '
              f'fill="{c.t["accent"]}" fill-opacity="{fade}"/>')
        c.text(x + 17, y, label, "sans", 15)
        x += lw + 20

    y += 38 if small else 34
    c.text(pad, y, "top tools, by calls", "sans", 15, "muted")
    y += 26
    per = 2 if small else 6  # one row when there is room
    col = (w - 2 * pad) / per
    for i, tool in enumerate(tools):
        x, ty = pad + (i % per) * col, y + (i // per) * 25
        c.text(x, ty, tool["name"], "mono", 14)
        c.text(x + col - (28 if small else 26), ty, f"{tool['calls']:,}", "mono", 14, "muted", "end")
    h = y + ((len(tools) - 1) // per) * 25 + (28 if small else 22)
    frame(c, w, h)
    return c.svg(w, h, f"codeburn usage for {d['period']}: "
                 + ", ".join(f"{v} {n}" for v, n in stats) + f", {cost}. "
                 + ", ".join(f"{n} {100 * k / calls:.0f}%" for n, k in shares))


def write_cards(data: dict) -> None:
    ASSETS.mkdir(exist_ok=True)
    for theme in ("light", "dark"):
        for small in (False, True):
            path = ASSETS / f"usage-{theme}{'-small' if small else ''}.svg"
            path.write_text(card(data, theme, small), encoding="utf-8", newline="\n")
            if sys.stdout:  # None under pythonw
                print(f"wrote {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codeburn", default="npx -y codeburn")
    ap.add_argument("--json")
    write_cards(load(ap.parse_args()))


if __name__ == "__main__":
    main()
