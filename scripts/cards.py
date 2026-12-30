"""The project cards, and the file that draws every card into cards/.

The README is one tmux session: hero, upstream, usage, projects, stack and bye are
its windows, and a project is a pane. Each card is drawn wide (1180px, shown at the
README column's 846) and small (480px, stacked, for phones). A project card's right
side shows how that system works; the records, boards and shifts are examples.
"""

from pathlib import Path

import rows
import windows
from draw import Canvas, width, wrap
from term import BAR, SMALL, WIDE, frame, status

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "cards"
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
    c.text(422, 27, "append only", "mono", 14, "muted", "end")
    c.path("M0 42H440", "border", 1)
    for i, (at, what, tag, color, t0) in enumerate(rows):
        y = 67 + i * 35
        cls = c.enter(t0, loop, "rise")
        c.text(18, y, at, "mono", 14, "muted", cls=cls)
        c.text(116, y, what, "sans", 15, cls=cls)
        w = width(tag, "sansb", 14) + 40
        c.rect(422 - w, y - 17, w, 25, 12.5, "none", color, cls=cls)
        c.text(410, y, tag, "sansb", 14, color, "end", cls=cls)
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
            ink = "tiletext" if m == "." else "on"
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
        c.text(x0, y0 + 115, note, "sansb", 14, "green" if "solved" in note else "muted", cls=done)


def art_loop(c):
    """Build, check, review, send back, then a person approves."""
    loop = 10
    nodes = [("Build", "one agent", "blue"), ("Check", "tests, no AI", "cyan"),
             ("Review", "2nd agent", "violet"), ("Approve", "me", "green")]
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
        c.text(x + w / 2, top + 48, sub, "sans", 14, "muted", "middle")
    # Two passes: the first review finds something, the second is clean.
    c.traveller("M48 78H260C260 18 48 18 48 78H392", 6, "accent", loop,
                (0, .04, .28, .5, .8, .86, 1), (0, 0, .235, .62, 1, 1, 1),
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
    c.text(197, 126, "no AI", "sans", 14, "muted", "middle")
    c.text(197, 240, "misfits dropped", "sans", 14, "muted", "middle")
    for x, name, sub in ((244, "extract", "AI reads it"), (346, "score", "vs resume")):
        c.rect(x, 82, 84, 60, 10, "bg", "line", sw=1.5)
        c.text(x + 42, 109, name, "sansb", 16, "text", "middle")
        c.text(x + 42, 128, sub, "sans", 14, "muted", "middle")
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
    c.text(440, 14, "break owed", "mono", 14, "muted", "end")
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

# Numbered like the windows in the status bar.
SECTIONS = {1: "open source contributions", 2: "this month", 3: "what I'm building", 4: "stack"}

PROJECTS = {
    "mdspro": dict(
        about="Timekeeping and billing for a US nursing company. Postgres stamps every punch, so nobody can change their own recorded time, and a fix is a new row with the approver's name on it. The nurses clock in from a Chrome extension side panel.",
        links=[("demo", 'https://kimlj.dev/hub#mdspro')],
        built=("TypeScript", "Fastify", "Supabase"),
        name="MDS Pro", status="in production, client work", color="cyan", art=art_ledger,
        facts=[("15", "people use it every workday"), ("0", "time records edited in place")],
        label="MDS Pro. Used by 15 people every workday. Time records are append-only: a missed "
              "clock in becomes a request, then a new approved row, and the timesheet, payroll and "
              "client invoice are built from those rows."),
    "wordwarz": dict(
        about="Real-time multiplayer word game, with ELO-matched bots so a lobby is never empty. One codebase for web, iOS and Android. 1,045 multiplayer matches since launch and 40 to 70 players on a given day, all by word of mouth (Sep 2026).",
        links=[('wordwarz.io', 'https://wordwarz.io'), ('App Store', 'https://apps.apple.com/us/app/word-warz-royale/id6758613687'), ('Google Play', 'https://play.google.com/store/apps/details?id=io.wordwarz.royale')],
        built=("React, Capacitor", "Node.js", "Socket.IO"),
        name="WordWarz.io", status="live on web, iOS, Android", color="green", art=art_board,
        facts=[("40 to 70", "people play on a given day"), ("570", "players since launch")],
        label="WordWarz.io, live on web, iOS and Android. 40 to 70 people play on a given day, 570 "
              "players since launch. A finished five-letter board beside three opponents' boards."),
    "cockpit": dict(
        about="A local control plane for coding agents. The agent that builds never reviews its own work, and nothing is checkpointed until I approve it. I can give a live walkthrough.",
        links=[('film, made with Claude Code', 'https://kimlj.dev/cockpit')],
        built=("Claude Code", "Codex", "DeepSeek Harness"),
        name="Cockpit", status="not public yet", color="blue", art=art_loop,
        facts=[("2", "agents on every task"), ("1", "person who can approve it")],
        label="Cockpit, not public yet. One agent builds, tests check with no AI, a second agent "
              "reviews and sends problems back, then I approve and a checkpoint is saved."),
    "jobsift": dict(
        about="Job pipeline that reads boards' own APIs and alert emails before it ever touches HTML. Applications are drafted by separate roles: one reads the posting and never sees me, one writes, and one checks every claim against the evidence without seeing the posting.",
        links=[('source', 'https://github.com/kimlj/jobsift')],
        built=("Python", "SQLite", "Telegram"),
        name="Jobsift", status="open source, on a VPS", color="green", art=art_funnel,
        facts=[("24/7", "unattended, as a service"), ("3", "AI roles behind every draft")],
        label="Jobsift, running 24/7 on a VPS. Board APIs, alert emails and, last, HTML feed plain "
              "rules that drop misfits before any AI call. The rest are extracted, scored against "
              "my resume and sent to Telegram."),
    "shiftops": dict(
        about="Did every shift comply with the law where that person works? The law is a table, so adding a country is adding a row. Built across n8n, Apps Script, Make, Power Automate, Zapier and Looker Studio.",
        links=[('source', 'https://github.com/kimlj/shift-ops-console')],
        built=("n8n", "Apps Script", "Make, Zapier"),
        name="Shift Ops Console", status="simulated data", color="violet", art=art_shifts,
        facts=[("9", "sites, one rules table"), ("6", "automation platforms")],
        label="Shift Ops Console, simulated data. The same nine-hour shift owes a 60-minute break "
              "in the Philippines, 45 in Singapore, 30 in India, 20 in the UK and none under US "
              "federal law."),
}


def place(c, draw, x, y):
    start = len(c.body)
    draw(c)
    inner = "".join(c.body[start:])
    del c.body[start:]
    c.add(f'<g transform="translate({x} {y})">{inner}</g>')


def facts(c, x, y, items, small):
    """Side by side above the art on a phone, stacked in their own column otherwise."""
    for i, (value, label) in enumerate(items):
        fx, fy = (x + i * 220, y) if small else (x, y + i * 92)
        c.text(fx, fy, value, "monob", 30 if small else 34, "accent")
        c.text(fx, fy + 24, label, "sans", 14 if small else 16, "muted")


def alt(key):
    return f"{PROJECTS[key]['label']} {PROJECTS[key]['about']}"


def slug(s):
    return "-".join("".join(ch if ch.isalnum() else " " for ch in s.lower()).split())


def project(key, small):
    p, c = PROJECTS[key], Canvas()
    x, top = (20, 42) if small else (32, 40)
    c.text(x, top + (30 if small else 44), p["name"], "monob", 25 if small else 27)
    y = top + (56 if small else 74)
    c.circle(x + 5, y - 5, 4.5, p["color"])
    c.text(x + 18, y, p["status"], "mono", 14 if small else 15, "muted")
    if small:
        facts(c, x, top + 106, p["facts"], True)
        place(c, p["art"], 20, top + 154)
        w, h = SMALL, top + 154 + ART_H + 22
    else:
        c.text(x, top + 166, "built with", "monob", 14, "accent2")
        for i, tool in enumerate(p["built"]):
            c.text(x, top + 190 + i * 23, tool, "mono", 15, "muted")
        facts(c, 400, top + 46, p["facts"], False)
        place(c, p["art"], WIDE - ART_W - 28, top + 12)
        w, h = WIDE, top + 12 + ART_H + 20
    # What it is, in the same pane, under a rule.
    size, lead = (17, 24) if small else (20, 29)
    c.path(f"M{x} {h}H{w - x}", "border", 1)
    lines = wrap(p["about"], "sans", size, w - 2 * x)
    for i, line in enumerate(lines):
        c.text(x, h + 34 + i * lead, line, "sans", size)
    h += 34 + (len(lines) - 1) * lead + 24
    if key == list(PROJECTS)[-1]:  # the panes share one window, so one bar, under the last
        h += BAR
        status(c, w, h, "projects", small)
    frame(c, w, h, f"~/projects/{key}")
    return c.svg(w, h, alt(key))


def write_all(data):
    ASSETS.mkdir(exist_ok=True)
    makers = {"hero": lambda s: windows.hero(data, s),
              "upstream": lambda s: windows.upstream(data, s),
              "stack": windows.stack, "bye": windows.bye, "codex": rows.codex}
    makers |= {f"head-{slug(t)}": (lambda s, n=n, t=t: rows.heading(n, t, s))
               for n, t in SECTIONS.items()}
    makers |= {k: (lambda s, k=k: project(k, s)) for k in PROJECTS}
    for name, make in makers.items():
        for small in (False, True):
            save(name, small, make(small))
    labels = [label for p in PROJECTS.values() for label, _ in p["links"]]
    buttons = windows.buttons() | {slug(n): windows.button(n, n) for n in labels}
    for name, svg in buttons.items():
        (ASSETS / f"btn-{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def save(name, small, svg):
    out = ASSETS / f"{name}{'-small' if small else ''}.svg"
    out.write_text(svg, encoding="utf-8", newline="\n")
