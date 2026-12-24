"""The profile cards: a banner, one card per project, and the merged-upstream lanes.

Each card is drawn four ways: light and dark, and wide (846px, the README column)
or small (480px, stacked, for phones). A project card's right side shows how that
system works; the records, boards and shifts in the drawings are examples.
"""

import datetime as dt
from pathlib import Path

from draw import Canvas, width, wrap

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WIDE, SMALL = 846, 480
ART_W, ART_H = 440, 248


# --- art, each in a 440 x 248 box ---------------------------------------------

def art_ledger(c):
    """Rows are only ever added; the missed punch is fixed by a new, signed row."""
    loop = 11
    rows = [
        ("08:00:04", "clock in", "stamped", "cyan", 0.6),
        ("16:31:40", "clock out", "stamped", "cyan", 1.7),
        ("--:--:--", "missed clock in", "requested", "amber", 3.0),
        ("08:02:00", "correction", "approved", "green", 5.0),
    ]
    c.rect(0, 0, 440, 190, 10, "panel", "border")
    c.text(18, 27, "time records", "monob", 13)
    c.text(422, 27, "append only", "mono", 13, "muted", "end")
    c.path("M0 42H440", "border", 1)
    for i, (at, what, tag, color, t0) in enumerate(rows):
        y = 67 + i * 35
        cls = c.enter(t0, loop, "rise")
        c.text(18, y, at, "mono", 14, "muted", cls=cls)
        c.text(116, y, what, "sans", 15, cls=cls)
        w = width(tag, "sansb", 13) + 40
        c.rect(422 - w, y - 17, w, 25, 12.5, "none", color, cls=cls)
        c.text(410, y, tag, "sansb", 13, color, "end", cls=cls)
        if color == "amber":
            c.circle(422 - w + 15, y - 4.5, 3.5, color, cls=cls)
        else:
            c.tick(422 - w + 10, y - 4, color, cls, 0.85)
        if i < 3:
            c.path(f"M18 {y + 13}H422", "border", 1)
    for x, label in ((0, "timesheet"), (150, "payroll"), (300, "client invoice")):
        cls = c.enter(6.4 + x / 500, loop, "rise")
        c.path(f"M{x + 70} 190V212", "cyan", 1.5, cls=cls)
        c.rect(x, 212, 140, 34, 8, "none", "cyan", cls=cls)
        c.text(x + 70, 234, label, "sansb", 14, "text", "middle", cls=cls)


def art_board(c):
    """A real finished board from the App Store screenshots, beside three opponents."""
    loop, size, gap = 12, 36, 5
    rows = [("LARVA", "y...."), ("SALET", "..yyy"), ("TWEAK", "g.y.."),
            ("TELLY", "gy.g."), ("THOLE", "g..gg"), ("TITLE", "ggggg")]
    fills = {"g": "green", "y": "amber"}
    for r, (word, marks) in enumerate(rows):
        for i, (ch, m) in enumerate(zip(word, marks)):
            x, y = i * (size + gap), 3 + r * (size + gap)
            cls = c.enter(0.5 + r * 1.35 + i * 0.13, loop, "flip")
            c.rect(x, y, size, size, 5, "void")
            c.rect(x, y, size, size, 5, fills.get(m, "tile"), cls=cls)
            ink = "tiletext" if m == "." else ("#ffffff" if c.theme == "light" else "#111113")
            c.text(x + size / 2, y + 25, ch, "sansb", 20, ink, "middle", cls=cls)
    minis = [
        (238, 3, [".y...", "y.g..", "..ggg", ".gggg", "ggggg"], "solved in 5", 0.9),
        (346, 3, [".y...", "..y..", ".yyy.", "ggggg"], "solved in 4", 1.5),
        (238, 130, [".y...", "...yy", ".ggg.", ".ggg.", "ggggg"], "solved in 5", 1.2),
        (346, 130, ["y....", ".y..g", "g..gg", "g.ggg"], "still guessing", 1.9),
    ]
    s, g = 14, 3
    for x0, y0, marks, note, start in minis:
        for r in range(6):
            for i in range(5):
                x, y = x0 + i * (s + g), y0 + r * (s + g)
                m = marks[r][i] if r < len(marks) else None
                c.rect(x, y, s, s, 2.5, "void")
                if m:
                    c.rect(x, y, s, s, 2.5, fills.get(m, "tile"),
                           cls=c.enter(start + r * 1.25, loop, "flip"))
        done = c.enter(start + len(marks) * 1.25, loop)
        c.text(x0, y0 + 115, note, "sansb", 12, "green" if "solved" in note else "muted", cls=done)


def art_loop(c):
    """Build, check, review, send back, then a person approves."""
    loop = 10
    nodes = [("Build", "one agent", "blue"), ("Check", "tests, no AI", "cyan"),
             ("Review", "second agent", "violet"), ("Approve", "me", "green")]
    w, gap, top = 95, 20, 78
    c.path("M260 78C260 18 48 18 48 78", "amber", 1.5, dash="4 5")
    c.path("M43 72l5 7l5-7", "amber")
    c.text(154, 22, "problems go back", "sansb", 14, "amber", "middle")
    for i, (name, sub, color) in enumerate(nodes):
        x = i * (w + gap)
        if i < 3:
            c.path(f"M{x + w + 3} {top + 31}h{gap - 7}", "line")
            c.arrow(x + w + gap - 3, top + 31)
        c.rect(x, top, w, 62, 10, "panel", color, sw=1.5)
        c.text(x + w / 2, top + 28, name, "sansb", 17, "text", "middle")
        c.text(x + w / 2, top + 48, sub, "sans", 13, "muted", "middle")
    # Two passes: the first review finds something, the second is clean.
    c.traveller("M48 78H260C260 18 48 18 48 78H392", 6, "amber" if c.theme == "light" else "accent",
                loop, (0, .04, .28, .5, .8, .86, 1), (0, 0, .235, .62, 1, 1, 1),
                (0, 1, 1, 1, 1, 0, 0))
    c.path("M8 190H432", "line")
    for x, label, color, at, anchor in ((8, "first pass", "amber", 2.8, "start"),
                                        (220, "clean pass", "violet", 6.6, "middle"),
                                        (432, "checkpoint", "green", 8.0, "end")):
        cls = c.enter(at, loop)
        c.circle(x, 190, 7, "bg", "line")
        c.circle(x, 190, 7, color, cls=cls)
        c.text(x - (7 if anchor == "start" else -7 if anchor == "end" else 0), 220, label,
               "sans", 14, "muted", anchor, cls=cls)


def art_funnel(c):
    """Most postings are dropped by plain code before any model is called."""
    loop = 9
    sources = [("board APIs", 40), ("alert emails", 112), ("HTML, last resort", 184)]
    for i, (label, y) in enumerate(sources):
        c.text(0, y - 9, label, "sansb", 14)
        c.path(f"M0 {y + 4}H168", "line", dash="1 6")
    c.path("M226 112H346M388 142V164", "line")
    # Evenly spaced round the loop, so postings are always on their way in. One
    # in five gets through. They pass behind the boxes, which are drawn after.
    for n in range(15):
        y, phase = sources[n % 3][1] + 4, n / 15
        if n % 5 == 1:
            c.traveller(f"M4 {y}H197L215 112H388V170", 4.5, "green", loop,
                        (0, .05, .35, .9, 1), (0, .03, .45, 1, 1), (0, 1, 1, 1, 0), phase)
        else:
            c.traveller(f"M4 {y}H197V222", 4, "muted", loop,
                        (0, .05, .35, .5, .56, 1), (0, .03, .6, 1, 1, 1), (0, 1, 1, .9, 0, 0), phase)
    c.rect(168, 16, 58, 192, 10, "panel", "green", sw=1.5)
    c.text(197, 106, "rules", "sansb", 16, "text", "middle")
    c.text(197, 126, "no AI", "sans", 13, "muted", "middle")
    c.text(197, 240, "misfits dropped", "sans", 14, "muted", "middle")
    for x, name, sub in ((244, "extract", "AI reads it"), (346, "score", "vs resume")):
        c.rect(x, 82, 84, 60, 10, "bg", "line", sw=1.5)
        c.text(x + 42, 109, name, "sansb", 16, "text", "middle")
        c.text(x + 42, 128, sub, "sans", 13, "muted", "middle")
    c.arrow(342, 112)
    c.rect(298, 164, 142, 44, 10, "bg", "green", sw=1.5)
    c.text(369, 191, "Telegram alert", "sansb", 15, "text", "middle")


def art_shifts(c):
    """The same nine-hour shift, with the break each place requires drawn to scale."""
    loop = 9
    # apps-script/05-jurisdictions.gs in shift-ops-console
    rows = [("Philippines", 60), ("Singapore", 45), ("India", 30), ("United Kingdom", 20),
            ("US federal law", 0)]
    x0, w = 122, 220
    c.text(0, 14, "same nine-hour shift", "monob", 13)
    c.text(440, 14, "break owed", "mono", 13, "muted", "end")
    for i, (place, mins) in enumerate(rows):
        y = 32 + i * 43
        c.text(0, y + 20, place, "sans", 15)
        c.rect(x0, y, w, 30, 6, "track", "line")
        bw = w * mins / 540
        cls = c.enter(0.6 + i * 0.7, loop, "rise")
        if mins:
            c.rect(x0 + w / 2 - bw / 2, y, bw, 30, 2, "violet", cls=cls)
        c.text(440, y + 21, f"{mins} min" if mins else "none", "sansb", 16,
               "violet" if mins else "muted", "end", cls=cls)


# --- cards --------------------------------------------------------------------

PROJECTS = {
    "mdspro": dict(
        name="MDS Pro", status="in production", color="cyan", art=art_ledger,
        facts=[("15", "people use it every workday"), ("0", "time records edited in place")],
        label="MDS Pro. Used by 15 people every workday. Time records are append-only: a missed "
              "clock in becomes a request, then a new approved row, and the timesheet, payroll and "
              "client invoice are built from those rows."),
    "wordwarz": dict(
        name="WordWarz.io", status="live on web, iOS, Android", color="green", art=art_board,
        facts=[("40 to 70", "people play on a given day"), ("570", "players since launch")],
        label="WordWarz.io, live on web, iOS and Android. 40 to 70 people play on a given day, 570 "
              "players since launch. A finished five-letter board beside three opponents' boards."),
    "cockpit": dict(
        name="Cockpit", status="not public yet", color="blue", art=art_loop,
        facts=[("2", "agents on every task"), ("1", "person who can approve it")],
        label="Cockpit, not public yet. One agent builds, tests check with no AI, a second agent "
              "reviews and sends problems back, then I approve and a checkpoint is saved."),
    "jobsift": dict(
        name="Jobsift", status="running on a VPS", color="green", art=art_funnel,
        facts=[("24/7", "unattended, as a service"), ("3", "AI roles behind every draft")],
        label="Jobsift, running 24/7 on a VPS. Board APIs, alert emails and, last, HTML feed plain "
              "rules that drop misfits before any AI call. The rest are extracted, scored against "
              "my resume and sent to Telegram."),
    "shiftops": dict(
        name="Shift Ops Console", status="simulated data", color="violet", art=art_shifts,
        facts=[("9", "sites, one rules table"), ("6", "automation platforms")],
        label="Shift Ops Console, simulated data. The same nine-hour shift owes a 60-minute break "
              "in the Philippines, 45 in Singapore, 30 in India, 20 in the UK and none under US "
              "federal law."),
}


def frame(c, w, h):
    c.body.insert(0, f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1:.0f}" rx="14" '
                     f'fill="{c.t["bg"]}" stroke="{c.t["border"]}"/>')


def place(c, draw, x, y):
    start = len(c.body)
    draw(c)
    inner = "".join(c.body[start:])
    del c.body[start:]
    c.add(f'<g transform="translate({x} {y})">{inner}</g>')


def facts(c, x, y, items, small):
    """Stacked beside the art, or side by side above it on a phone."""
    for i, (value, label) in enumerate(items):
        fx, fy = (x + i * 220, y) if small else (x, y + i * 80)
        c.text(fx, fy, value, "serif", 42)
        c.text(fx, fy + 22, label, "sans", 15 if not small else 14, "muted")


def project(key, theme, small):
    p, c = PROJECTS[key], Canvas(theme)
    x = 20 if small else 32
    c.text(x, 50 if small else 62, p["name"], "serif", 38)
    y = 78 if small else 92
    c.circle(x + 5, y - 5, 4.5, p["color"])
    c.text(x + 18, y, p["status"], "mono", 14, "muted")
    if small:
        facts(c, x, 132, p["facts"], True)
        place(c, p["art"], 20, 184)
        w, h = SMALL, 184 + ART_H + 24
    else:
        facts(c, x, 166, p["facts"], False)
        place(c, p["art"], WIDE - ART_W - 28, 28)
        w, h = WIDE, 28 + ART_H + 28
    frame(c, w, h)
    return c.svg(w, h, p["label"])


def portrait(c, x, y, size, cols=74):
    """The kimlj.dev headshot as a halftone: one dot per cell, sized by tone."""
    from PIL import Image
    im = Image.open(Path(__file__).parent / "portrait.webp").convert("RGBA")
    im = im.crop((56, 8, 472, 424)).resize((cols, cols), Image.LANCZOS)
    step, tiers = size / cols, {}
    for j in range(cols):
        for i in range(cols):
            r, g, b, a = im.getpixel((i, j))
            if a < 120:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            tone = 0.13 + 0.87 * lum ** 0.9 if c.theme == "dark" else 0.10 + 0.90 * (1 - lum) ** 0.9
            tiers.setdefault(max(1, round(tone * 9)), []).append(
                f"M{(i + .5) * step:.1f} {(j + .5) * step:.1f}h0")
    c.defs.append(f'<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" '
                  f'x2="{size * .5:.0f}" y2="{size}"><stop stop-color="{c.t["accent"]}"/>'
                  f'<stop offset="1" stop-color="{c.t["accent2"]}"/></linearGradient>')
    # Drawn top to bottom once, then left alone.
    c.defs.append(f'<clipPath id="wipe"><rect class="wipe" width="{size}" height="{size}"/></clipPath>')
    c.css["wipe"] = ("@keyframes wipe{from{transform:scaleY(0)}}"
                     ".wipe{animation:wipe 1.8s cubic-bezier(.3,.1,.2,1) both}")
    dots = "".join(f'<path d="{"".join(d)}" stroke-width="{step * 1.02 * k / 9:.2f}"/>'
                   for k, d in sorted(tiers.items()))
    c.add(f'<g transform="translate({x} {y})" clip-path="url(#wipe)" stroke="url(#ink)" '
          f'stroke-linecap="round" fill="none">{dots}</g>')


# EWD498, "How do we tell truths that might hurt?", 1975
QUOTE, QUOTE_BY = "Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"


def banner(data, theme, small):
    c = Canvas(theme)
    merged = len(data["merged"])
    stats = [(f"{data['commits']:,}", "commits this past year"),
             (str(merged), "pull requests merged upstream"),
             ("3", "years of professional work")]
    if small:
        portrait(c, 130, 16, 220, 62)
        c.path("M0 236H480", "border", 1)
        c.text(20, 290, "Kim Julongbayan", "serif", 50)
        y = 322
        for line in wrap(f"\u201c{QUOTE}\u201d", "sans", 19, 440):
            c.text(20, y, line, "sans", 19)
            y += 26
        c.text(20, y, QUOTE_BY, "mono", 14, "muted")
        y += 60
        for i, (value, label) in enumerate(stats):
            x = 20 + i * 152
            c.text(x, y, value, "serif", 38, "accent")
            for k, line in enumerate(wrap(label, "sans", 14, 128)):
                c.text(x, y + 22 + k * 18, line, "sans", 14, "muted")
        w, h = SMALL, y + 62
    else:
        portrait(c, 520, 26, 300)
        c.text(32, 98, "Kim Julongbayan", "serif", 66)
        y = 138
        for line in wrap(f"\u201c{QUOTE}\u201d", "sans", 20, 450):
            c.text(34, y, line, "sans", 20)
            y += 27
        c.text(34, y, QUOTE_BY, "mono", 14, "muted")
        for i, (value, label) in enumerate(stats):
            x = 34 + i * 158
            c.text(x, 246, value, "serif", 42, "accent")
            for k, line in enumerate(wrap(label, "sans", 14.5, 130)):
                c.text(x, 270 + k * 19, line, "sans", 14.5, "muted")
        w, h = WIDE, 326
    frame(c, w, h)
    return c.svg(w, h, f"Kim Julongbayan. \u201c{QUOTE}\u201d {QUOTE_BY}. " + ". ".join(f"{v} {n}" for v, n in stats) + ".")


def stars(n):
    return f"{n // 1000:,},000+" if n >= 1000 else str(n)


def by_repo(merged):
    """[(repo, stars, [prs oldest first])], most-starred repo first."""
    groups = {}
    for pr in merged:
        groups.setdefault(pr["repo"], []).append(pr)
    return sorted(((r, p[0]["stars"], sorted(p, key=lambda x: (x["merged"], x["number"])))
                   for r, p in groups.items()), key=lambda g: -g[1])


def upstream(data, theme, small):
    """One lane per project on a shared time axis; each merge curves into its main."""
    c, groups = Canvas(theme), by_repo(data["merged"])
    w = SMALL if small else WIDE
    x0, x1 = (24, w - 24) if small else (262, w - 48)
    days = [dt.date.fromisoformat(p["merged"]) for p in data["merged"]]
    first = min(days).replace(day=1)
    end = max(days) + dt.timedelta(days=21)
    span = (end - first).days
    colors = ["accent", "violet", "amber", "cyan", "green", "blue"]
    lane = 104 if small else 84
    y = 78 if small else 60
    for n, (repo, count, prs) in enumerate(groups):
        color = colors[n % len(colors)]
        owner, name = repo.split("/")
        if small:
            c.text(x0, y - 34, name, "sansb", 18)
            c.text(x1, y - 34, f"{stars(count)} stars", "mono", 14, "muted", "end")
        else:
            c.text(32, y + 2, name, "sansb", 19)
            c.text(32, y + 22, f"{stars(count)} stars", "mono", 13, "muted")
        c.path(f"M{x0} {y}H{x1}", "line", 2)
        # Merges on one day share a node, with one branch each.
        by_day, edge = {}, x0 - 1
        for p in prs:
            by_day.setdefault(p["merged"], []).append(p["number"])
        for day, numbers in by_day.items():
            at = x0 + 46 + (x1 - x0 - 60) * (dt.date.fromisoformat(day) - first).days / span
            for k in range(len(numbers)):
                dip, back = 12 + k * 8, 40 + k * 12
                c.path(f"M{at - back:.0f} {y}C{at - back + 14:.0f} {y} {at - back + 6:.0f} {y + dip} "
                       f"{at - back / 2:.0f} {y + dip}C{at - 6:.0f} {y + dip} {at - 14:.0f} {y} "
                       f"{at:.0f} {y}", color, 2)
            c.circle(at, y, 6, color)
            label = " ".join(f"#{n}" for n in numbers)
            half = width(label, "mono", 13) / 2
            mid = min(max(at, x0 + half), x1 - half)
            clear = mid - half > edge + 8      # else tuck it under the lane
            c.text(mid, y - 13 if clear else y + 42, label, "mono", 13, "text", "middle")
            edge = mid + half if clear else edge
        y += lane
    y -= lane - 44
    month = first
    while month <= end:
        x = x0 + 46 + (x1 - x0 - 60) * (month - first).days / span
        if x < x1 - 20:
            c.text(x, y + 14, month.strftime("%b"), "mono", 13, "muted", "middle")
        month = (month + dt.timedelta(days=32)).replace(day=1)
    h = y + 34
    frame(c, w, h)
    return c.svg(w, h, "Merged pull requests by project: " + "; ".join(
        f"{r}, {stars(s)} stars, " + ", ".join(f"#{p['number']}" for p in ps) for r, s, ps in groups))


def write_all(data):
    ASSETS.mkdir(exist_ok=True)
    makers = {"banner": lambda t, s: banner(data, t, s),
              "upstream": lambda t, s: upstream(data, t, s)}
    makers |= {k: (lambda t, s, k=k: project(k, t, s)) for k in PROJECTS}
    for name, make in makers.items():
        for theme in ("light", "dark"):
            for small in (False, True):
                out = ASSETS / f"{name}-{theme}{'-small' if small else ''}.svg"
                out.write_text(make(theme, small), encoding="utf-8", newline="\n")
