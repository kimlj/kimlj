"""The session's own windows: hero, upstream, stack, bye, and the link buttons."""

import datetime as dt

from draw import Canvas, width, wrap
from term import BAR, SMALL, WIDE, frame, prompt, status

# Five by seven, because a contribution calendar is seven rows too: every square
# in the name stays on the weekday it came from.
PIXELS = {
    "K": "10001 10010 10100 11000 10100 10010 10001", "I": "111 010 010 010 010 010 111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "J": "00111 00010 00010 00010 00010 10010 01100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "L": "10000 10000 10000 10000 10000 10000 11111",
    "O": "01110 10001 10001 10001 10001 10001 01110", "N": "10001 11001 10101 10011 10001 10001 10001",
    "G": "01110 10001 10000 10111 10001 10001 01110", "B": "11110 10001 10001 11110 10001 10001 11110",
    "A": "01110 10001 10001 11111 10001 10001 10001", "Y": "10001 10001 01010 00100 00100 00100 00100",
}

# EWD498, "How do we tell truths that might hurt?", 1975
QUOTE, QUOTE_BY = "Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"

ROLE = "Full-stack, AI & automation developer"

# Each line is backed by a project below; the figures match its card.
WHOAMI = ["TypeScript, Postgres and LLMs, in production",
          "timekeeping 15 people use every workday",
          "a word game 40 to 70 people play on a given day",
          "a job pipeline that runs 24/7, rules before AI",
          "fixes merged into mastra, recharts and codeburn"]


def pixels(word, x0, y0, pitch):
    """{weekday: [(x, y), ...]} for the lit squares of `word`, left to right."""
    rows, col = {r: [] for r in range(7)}, 0
    for ch in word:
        if ch == " ":
            col += 2
            continue
        grid = PIXELS[ch].split()
        for r, line in enumerate(grid):
            rows[r] += [(x0 + (col + i) * pitch, y0 + r * pitch) for i, on in enumerate(line) if on == "1"]
        col += len(grid[0]) + 1
    return rows, x0 + (col - 1) * pitch


def mix(a, b, k):
    pair = zip(bytes.fromhex(a[1:]), bytes.fromhex(b[1:]))
    return "#" + "".join(f"{round(p + (q - p) * k):02x}" for p, q in pair)


def calendar_name(c, weeks, small, loop, y0):
    """A year of days that leaves the calendar and spells the name, then goes back."""
    if small:
        pitch, size = 6.75, 5.6
        first, _ = pixels("KIM", 20, y0, pitch)
        second, right = pixels("JULONGBAYAN", 20, y0 + 9 * pitch, pitch)
        slots = {r: first[r] + second[r] for r in range(7)}
        cal, cy = 8.3, y0 + 26
        cursor = [(20 + 19 * pitch + i * pitch, 0) for i in range(3)]
    else:
        pitch, size = 12.4, 10.4
        slots, right = pixels("KIM JULONGBAYAN", 32, y0, pitch)
        cal, cy = 17.6, y0 - 20
        cursor = [(right + (1 + i) * pitch, 0) for i in range(3)]
    grow = cal / pitch
    cx = 20 if small else (WIDE - len(weeks) * cal) / 2
    a, b, d, e = (100 * t / loop for t in (2.0, 3.3, 6.6, 7.9))
    c.css["day"] = (
        f"@keyframes day{{0%,{a:.2f}%,{e:.2f}%,100%{{transform:none;fill:var(--n);opacity:var(--o)}}"
        f"{b:.2f}%,{d:.2f}%{{transform:translate(var(--x),var(--y)) scale({grow:.3f});fill:var(--f);opacity:1}}}}"
        f".day{{transform-box:fill-box;animation:day {loop}s cubic-bezier(.65,0,.3,1) infinite}}")
    levels = [c.t["track"]] + [mix("#1d2606", c.t["accent"], k) for k in (.3, .55, .8, 1)]
    span = (430 if small else right - 32)
    for r in range(7):
        days = [(w, lv, n) for w, week in enumerate(weeks) for wd, lv, n in week if wd == r]
        # The name is spelled by the busiest days; the quiet ones become the cursor.
        busy = sorted(sorted(days, key=lambda q: -q[2])[:len(slots[r])])
        quiet = [q for q in days if q not in busy]
        spots = [(p, q, 1) for p, q in zip(slots[r], busy)]
        for i, q in enumerate(quiet):
            col = min(i, len(cursor) - 1)
            spots.append(((cursor[col][0], y0 + r * pitch), q, 2 if i < len(cursor) else 0))
        for (x, y), (week, lv, _), kind in spots:
            fill = c.t["accent"] if kind != 1 else mix(c.t["accent"], c.t["accent2"], min(1, (x - 20) / span))
            dx, dy = cx + week * cal - x, cy + r * cal - y
            delay = -loop * c.hold + .5 * week / len(weeks)
            c.add(f'<rect class="day" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{size / 6:.1f}" '
                  f'fill="{fill}"{"" if kind else " opacity=\"0\""} style="--x:{dx:.1f}px;--y:{dy:.1f}px;'
                  f'--f:{levels[lv]};--n:{fill};--o:{int(kind > 0)};animation-delay:{delay:.2f}s"/>')


def hero(data, small):
    # Opens on the finished name, holds it, then shows where the squares came from.
    loop = 18
    c = Canvas(hold=12.8 / loop)
    w, x = (SMALL, 20) if small else (WIDE, 32)
    top = 34
    c.path(f"M0 {top}H{w}", "border", 1)
    for i, color in enumerate(("accent", "accent2", "line")):
        c.circle(20 + i * 19, top / 2, 5, color)
    c.text(w / 2, top / 2 + 5, "kim@kimlj.dev: ~", "mono", 14, "muted", "middle")

    py = top + (36 if small else 42)
    cmds = [("git log --since=1.year", 0.4, 0, 5.2, False), ("figlet kim julongbayan", 5.3, 5.2, loop, True)]
    for cmd, at, a, b, rest in cmds:
        cls = c.during(a, b, loop, rest)
        c.add(f'<g class="{cls}">')
        px = prompt(c, x, py, cmd, at, loop, small)
        c.add("</g>")
    note = c.during(2.6, 6.9, loop, False)
    if not small:
        c.text(w - 32, py, "one square per day of my last year on GitHub", "mono", 15, "muted", "end", note)

    y0 = py + (28 if small else 38)
    calendar_name(c, data["weeks"], small, loop, y0)

    y = y0 + (136 if small else 132)
    end = x + c.text(x, y, f'"{QUOTE}"', "mono", 15 if small else 18)
    if small:
        y += 21
    c.text(x if small else end + 14, y, f"-- {QUOTE_BY}", "mono", 14 if small else 15, "muted")
    y += 38 if small else 50
    c.text(x, y, ROLE, "monob", 19 if small else 25)
    y += 30 if small else 34
    size, slot = 14 if small else 17, loop / len(WHOAMI)
    gx = x + c.text(x, y, "> ", "monob", size, "accent")
    for i, line in enumerate(WHOAMI):
        # The clock opens at 12.8s, so the first line owns the slot around it.
        k = (i + 3) % len(WHOAMI)
        c.typed(gx, y, line, k * slot + .15, loop, size, fill="muted", cps=26,
                cls=c.during(k * slot, (k + 1) * slot, loop, i == 0))
    stats = [(f"{data['commits']:,}", "commits this past year"),
             (str(len(data["merged"])), "open source pull requests merged"),
             ("3", "years of professional work")]
    sx, sy, step = (x, y + 52, 152) if small else (WIDE - 32 - 3 * 164, y - 32, 170)
    for i, (value, label) in enumerate(stats):
        c.text(sx + i * step, sy, value, "monob", 30 if small else 34, "accent")
        for k, line in enumerate(wrap(label, "sans", 14, 130)):
            c.text(sx + i * step, sy + 22 + k * 17, line, "sans", 14, "muted")
    h = sy + 39 + 22 + BAR
    status(c, w, h, "home", small)
    frame(c, w, h)
    return c.svg(w, h, f"Kim Julongbayan. \u201c{QUOTE}\u201d {QUOTE_BY}. {ROLE} in Quezon City, Philippines. "
                 + ". ".join(WHOAMI) + ". " + ". ".join(f"{v} {n}" for v, n in stats)
                 + ". The name is spelled with one square per day of the past year's GitHub contributions.")


def stars(n):
    return f"{n // 1000:,},000+" if n >= 1000 else str(n)


def by_repo(merged):
    """[(repo, stars, [prs oldest first])], most-starred repo first."""
    groups = {}
    for pr in merged:
        groups.setdefault(pr["repo"], []).append(pr)
    return sorted(((r, p[0]["stars"], sorted(p, key=lambda x: (x["merged"], x["number"])))
                   for r, p in groups.items()), key=lambda g: -g[1])


def upstream(data, small):
    """One lane per project on a shared time axis. Branches leave main and merge in date order."""
    loop, c, groups = 16, Canvas(hold=.62), by_repo(data["merged"])
    w = SMALL if small else WIDE
    prompt(c, 20 if small else 32, 36 if small else 40, "git log --graph --merges", 0.2, loop, small, "~/open-source")
    x0, x1 = (24, w - 24) if small else (262, w - 48)
    days = [dt.date.fromisoformat(p["merged"]) for p in data["merged"]]
    first, end = min(days).replace(day=1), max(days) + dt.timedelta(days=21)
    span = (end - first).days
    order = {d: i for i, d in enumerate(sorted({(p["merged"], p["repo"]) for p in data["merged"]}))}
    beat = min(1.5, 7.5 / len(order))
    colors = ["accent", "violet", "amber", "cyan", "green", "blue"]
    lane = 104 if small else 68
    y = 120 if small else 100
    for n, (repo, count, prs) in enumerate(groups):
        color, name = colors[n % len(colors)], repo.split("/")[1]
        if small:
            c.text(x0, y - 34, name, "monob", 17)
            c.text(x1, y - 34, f"{stars(count)} stars", "mono", 14, "muted", "end")
        else:
            c.text(32, y + 2, name, "monob", 18)
            c.text(32, y + 22, f"{stars(count)} stars", "mono", 14, "muted")
        c.path(f"M{x0} {y}H{x1}", "line", 2)
        # Merges on one day share a node, with one branch each.
        by_day, edge = {}, x0 - 1
        for p in prs:
            by_day.setdefault(p["merged"], []).append(p["number"])
        for day, numbers in by_day.items():
            start = 2 + order[(day, repo)] * beat
            at = x0 + 46 + (x1 - x0 - 60) * (dt.date.fromisoformat(day) - first).days / span
            grow, land = c.draws(start, loop), c.enter(start + .9, loop, "pop")
            for k in range(len(numbers)):
                dip, back = 12 + k * 8, 40 + k * 12
                c.path(f"M{at - back:.0f} {y}C{at - back + 14:.0f} {y} {at - back + 6:.0f} {y + dip} "
                       f"{at - back / 2:.0f} {y + dip}C{at - 6:.0f} {y + dip} {at - 14:.0f} {y} "
                       f"{at:.0f} {y}", color, 2, cls=grow, length=1)
            c.circle(at, y, 6, color, cls=land)
            label = " ".join(f"#{n}" for n in numbers)
            half = width(label, "mono", 14) / 2
            mid = min(max(at, x0 + half), x1 - half)
            clear = mid - half > edge + 8      # else tuck it under the lane
            c.text(mid, y - 13 if clear else y + 42, label, "mono", 14, "text", "middle", land)
            edge = mid + half if clear else edge
        y += lane
    y -= lane - (44 if small else 36)
    month = first
    while month <= end:
        x = x0 + 46 + (x1 - x0 - 60) * (month - first).days / span
        if x < x1 - 20:
            c.text(x, y + 14, month.strftime("%b"), "mono", 14, "muted", "middle")
        month = (month + dt.timedelta(days=32)).replace(day=1)
    h = y + 32 + BAR
    status(c, w, h, "open-source", small)
    frame(c, w, h)
    return c.svg(w, h, "Merged pull requests by project: " + "; ".join(
        f"{r}, {stars(s)} stars, " + ", ".join(f"#{p['number']}" for p in ps) for r, s, ps in groups))


# What each tool was used in. The mapping is section 04 of kimlj.dev plus
# jobsift's career.yaml; a tool with no project to name does not go in.
USED_BY = ["mdspro", "wordwarz", "cockpit", "jobsift", "shiftops", "recodeai"]
STACK = {
    "languages": {"TypeScript": "mr", "JavaScript": "wmc", "Python": "j"},
    "interface": {"React": "wcr", "Next.js": "r", "Capacitor": "w", "Tailwind CSS": "wr", "Chrome MV3": "m"},
    "runtime": {"Node.js": "w", "Fastify": "m", "Socket.IO": "w", "Playwright": "w", "Docker": "w"},
    "models": {"Agent orchestration": "c", "Claude API": "mr", "OpenAI API": "j", "MCP servers": "c", "n8n": "js"},
    "data": {"Supabase": "mw", "Postgres RLS": "m", "SQLite": "wj", "Google Sheets API": "mjs", "Apps Script": "ms"},
    "delivery": {"Linux VPS": "mwj", "GitHub Actions": "mw", "Codemagic": "w", "Vercel": "mw"},
}
LETTER = dict(zip("mwcjsr", USED_BY))


def stack(small):
    """grep one project at a time; the tools it was built with stay lit."""
    c, slot = Canvas(hold=0.02), 2.6
    loop = slot * (len(USED_BY) + 1)
    w, x = (SMALL, 20) if small else (WIDE, 32)
    py = 36 if small else 40
    for i, cmd in enumerate(["ls stack/"] + [f"grep -l {p} stack/*" for p in USED_BY]):
        c.add(f'<g class="{c.during(i * slot, (i + 1) * slot, loop, i == 0)}">')
        prompt(c, x, py, cmd, i * slot + .1 if i else -1, loop, small, cps=30)
        c.add("</g>")
    for i, (group, tools) in enumerate(STACK.items()):
        gx = x + (i % 2) * 226 if small else x + i * 189
        gy = py + 42 + (i // 2) * 158 if small else py + 46
        c.text(gx, gy, f"{group}/", "monob", 14, "accent2")
        for k, (tool, used) in enumerate(tools.items()):
            c.text(gx, gy + 25 + k * 23, tool, "mono", 14, cls=lit(c, used, slot, loop))
    h = py + (42 + 2 * 158 + 25 + 4 * 23 if small else 46 + 25 + 4 * 23) + 24 + BAR
    status(c, w, h, "stack", small)
    frame(c, w, h)
    names = {p: [t for g in STACK.values() for t, u in g.items() if k in u] for k, p in LETTER.items()}
    return c.svg(w, h, "Tools, by the project each was used in. "
                 + ". ".join(f"{p}: {', '.join(t)}" for p, t in names.items()) + ".")


def lit(c, used, slot, loop):
    name = "u" + "".join(sorted(used))
    steps = [f"0%,{100 * slot / loop:.2f}%{{fill:{c.t['text']}}}"]
    for i, letter in enumerate("mwcjsr", 1):
        a, b = 100 * (i * slot + .9) / loop, 100 * ((i + 1) * slot) / loop
        steps.append(f"{a:.2f}%,{b:.2f}%{{fill:{c.t['accent'] if letter in used else '#45454c'}}}")
    c.css[name] = f"@keyframes {name}{{{''.join(steps)}}}.{name}{{animation:{name} {c.clock(loop)}}}"
    return name


def bye(small):
    loop, c = 16, Canvas(hold=.35)
    w, x, y = (SMALL, 20, 36) if small else (WIDE, 32, 40)
    size = 17 if small else 24
    prompt(c, x, y, "fortune", .2, loop, small, cursor=False)
    out = c.enter(1.1, loop)
    c.text(x, y + (34 if small else 42), QUOTE, "monob", 15.5 if small else size, cls=out)
    c.text(x, y + (58 if small else 70), f"-- {QUOTE_BY}", "mono", 14 if small else 15, "muted", cls=out)
    y += 92 if small else 106
    prompt(c, x, y, "open https://kimlj.dev", 3, loop, small)
    h = y + 22 + BAR
    status(c, w, h, "bye", small)
    frame(c, w, h)
    return c.svg(w, h, f"\u201c{QUOTE}\u201d {QUOTE_BY}. Open kimlj.dev.")


def button(label, title, main=False):
    c = Canvas()
    w = round(width(label, "monob", 16) + 66)
    c.rect(.75, .75, w - 1.5, 42.5, 8, "accent" if main else "bg", "accent" if main else "line", sw=1.5)
    c.text(13, 28, "$", "monob", 16, "on" if main else "accent")
    c.text(29, 28, label, "monob", 16, "on" if main else "text")
    x = w - 23
    c.path(f"M{x} 27L{x + 9} 18M{x + 1.5} 18H{x + 9}V25.5", "on" if main else "accent", 2)
    return c.svg(w, 44, title)


def buttons():
    return {"site": button("kimlj.dev", "kimlj.dev", True), "demos": button("live demos", "Live demos"),
            "linkedin": button("linkedin", "LinkedIn")}
