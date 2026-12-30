"""The terminal around each card: pane border, prompt line and tmux status bar."""

from draw import width

WIDE, SMALL = 1180, 480
WINDOWS = ["home", "open-source", "usage", "projects", "stack", "bye"]
BAR = 34


def frame(c, w, h, title=None):
    """The pane. A title sits in the top border, the way tmux names a pane."""
    c.body.insert(0, f'<rect x=".5" y="{8.5 if title else .5}" width="{w - 1}" '
                     f'height="{h - (9 if title else 1):.0f}" rx="10" '
                     f'fill="{c.t["bg"]}" stroke="{c.t["border"]}"/>')
    if title:
        tw = width(title, "mono", 15)
        c.rect(24, 0, tw + 20, 18, 0, "bg")
        c.text(34, 14, title, "mono", 15, "accent")


def status(c, w, h, active, small):
    """The tmux bar along the bottom, with this card's window lit."""
    y = h - BAR
    c.add(f'<path d="M1 {y}H{w - 1}V{h - 11}a10 10 0 0 1-10 10H11a10 10 0 0 1-10-10z" '
          f'fill="{c.t["track"]}"/>')
    size = 14
    x = 14 if small else 20
    if not small:
        x += c.text(x, y + 22, "[kimlj]", "monob", size, "accent") + 16
    for i, name in enumerate(WINDOWS):
        on = name == active
        # A phone has room for the numbers and the one name that matters.
        label = f"{i}:{name}" if on or not small else str(i)
        tw = width(label, "monob" if on else "mono", size)
        if on:
            c.rect(x, y, tw + 20, BAR - 1, 0, "accent")
        c.text(x + 10, y + 22, label, "monob" if on else "mono", size, "on" if on else "muted")
        x += tw + 20
    c.text(w - (14 if small else 20), y + 22, "GMT+8" if small else "Quezon City, PH  GMT+8",
           "mono", size, "muted", "end")


def prompt(c, x, y, cmd, at, loop, small, path="~", **kw):
    """`~ $ command`, typed. Returns where the command starts."""
    size = 15 if small else 17
    host = f"{path} $ " if small else f"kim@kimlj.dev:{path}$ "
    x += c.text(x, y, host, "monob", size, "accent2")
    c.typed(x, y, cmd, at, loop, size, **kw)
    return x
