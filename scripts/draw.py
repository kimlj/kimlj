"""Drawing helpers for the profile cards.

An SVG shown through <img> cannot load a web font, so text is drawn as glyph
outlines from the fonts kimlj.dev uses. Every visitor then sees the same letters
at the same width, whatever is installed on their machine.
"""

import functools
import html
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS = Path(__file__).resolve().parent / "fonts"
FILES = {
    "serif": ("instrument-serif-latin-normal-400-5eb09b5ac0.woff2", None),
    "sans": ("dm-sans-latin-normal-300-9fea608a94.woff2", 400),
    "sansb": ("dm-sans-latin-normal-300-9fea608a94.woff2", 650),
    "mono": ("jetbrains-mono-latin-normal-400-83c005d49d.woff2", 400),
    "monob": ("jetbrains-mono-latin-normal-400-83c005d49d.woff2", 700),
}

# kimlj.dev's own dark tokens. A terminal stays dark on a light page, so there is
# one palette. The product colours come from the products themselves: the game's
# tiles, the client dashboard's cyan, Cockpit's palette.
COLORS = {"bg": "#0a0a0b", "panel": "#141416", "border": "#2a2a2e", "line": "#3a3a40",
          "text": "#f4f4f5", "muted": "#a1a1aa", "track": "#1d1d20",
          "accent": "#c8ff00", "accent2": "#00ffc8", "on": "#0a0a0b",
          "cyan": "#22d3ee", "blue": "#7aa7ff", "violet": "#a78bfa", "amber": "#f5b429",
          "green": "#2fc163", "tile": "#3a424a", "tiletext": "#9aa3ab", "void": "#22272b"}


@functools.lru_cache(maxsize=None)
def font(name):
    file, weight = FILES[name]
    f = TTFont(FONTS / file)
    if weight:
        f = instancer.instantiateVariableFont(f, {"wght": weight})
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


@functools.lru_cache(maxsize=None)
def glyph(name, ch):
    _, glyphs, cmap, _ = font(name)
    if ord(ch) not in cmap:
        raise ValueError(f"{name} has no glyph for {ch!r}")
    g = glyphs[cmap[ord(ch)]]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.0f}")
    g.draw(pen)
    return pen.getCommands(), g.width


def width(s, name, size):
    return sum(glyph(name, c)[1] for c in s) * size / font(name)[3]


def wrap(s, name, size, limit):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, name, size) > limit:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


class Canvas:
    """Collects shapes, the glyphs they use, and one keyframe rule per timing."""

    def __init__(self, hold=0.86):
        self.t = COLORS
        self.hold = hold  # how far into its cycle the card is when it opens
        self.body, self.glyphs, self.css, self.defs = [], {}, {}, []

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, name="sans", size=15, fill="text", anchor="start", cls=""):
        w = width(s, name, size)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k = size / font(name)[3]
        uses, cx = [], 0
        for ch in s:
            d, adv = glyph(name, ch)
            if d:
                gid = self.glyphs.setdefault((name, ch), f"g{len(self.glyphs)}")
                uses.append(f'<use href="#{gid}" x="{cx:.0f}"/>')
            cx += adv
        c = f' class="{cls}"' if cls else ""
        # A class may animate `fill`, so the colour sits on the group that has it.
        self.add(f'<g fill="{self.t.get(fill, fill)}"{c}><g transform="translate({x:.1f} {y:.1f}) '
                 f'scale({k:.4f} -{k:.4f})">{"".join(uses)}</g></g>')
        return w

    def rect(self, x, y, w, h, r=0, fill="none", stroke=None, cls="", sw=1, dash=""):
        s = f' stroke="{self.t.get(stroke, stroke)}" stroke-width="{sw}"' if stroke else ""
        s += f' stroke-dasharray="{dash}"' if dash else ""
        s += f' class="{cls}"' if cls else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
                 f'fill="{self.t.get(fill, fill)}"{s}/>')

    def path(self, d, stroke="line", sw=1.5, fill="none", cls="", dash="", length=None):
        s = f' stroke-dasharray="{dash}"' if dash else ""
        s += f' pathLength="{length}"' if length else ""
        s += f' class="{cls}"' if cls else ""
        self.add(f'<path d="{d}" fill="{self.t.get(fill, fill)}" '
                 f'stroke="{self.t.get(stroke, stroke)}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{s}/>')

    def circle(self, x, y, r, fill="accent", stroke=None, sw=1.5, cls=""):
        s = f' stroke="{self.t.get(stroke, stroke)}" stroke-width="{sw}"' if stroke else ""
        s += f' class="{cls}"' if cls else ""
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" '
                 f'fill="{self.t.get(fill, fill)}"{s}/>')

    def tick(self, x, y, stroke, cls="", s=1.0):
        self.path(f"M{x:.1f} {y:.1f}l{3.5 * s:.1f} {3.8 * s:.1f}l{7 * s:.1f} {-8 * s:.1f}",
                  stroke, 2, cls=cls)

    def arrow(self, x, y, stroke="line"):
        self.path(f"M{x - 5:.1f} {y - 4:.1f}l5 4l-5 4", stroke)

    # --- motion ---------------------------------------------------------------
    # The un-animated state is the finished picture. Reduced motion, and any
    # viewer that ignores CSS animation, shows that. A cycle also opens on it: the
    # clock starts at `hold`, so nobody lands on an empty terminal.
    def clock(self, loop):
        return f"{loop}s linear -{loop * self.hold:.2f}s infinite"

    def enter(self, at, loop, kind="fade"):
        """Class for something that arrives `at` seconds into a `loop`-second cycle."""
        name = f"{kind}{at * 100:.0f}"
        hide = {"fade": "opacity:0", "flip": "opacity:0;transform:scaleY(.05)",
                "rise": "opacity:0;transform:translateY(7px)",
                "pop": "opacity:0;transform:scale(.4)"}[kind]
        show = {"fade": "opacity:1", "flip": "opacity:1;transform:none",
                "rise": "opacity:1;transform:none", "pop": "opacity:1;transform:none"}[kind]
        a, b = 100 * at / loop, 100 * (at + 0.35) / loop
        self.css[name] = (f"@keyframes {name}{{0%,{a:.2f}%{{{hide}}}{b:.2f}%,96%{{{show}}}"
                          f"100%{{{hide}}}}}.{name}{{animation:{name} {loop}s ease-out -{loop * self.hold:.2f}s infinite;"
                          "transform-box:fill-box;transform-origin:center}")
        return name

    def traveller(self, d, r, fill, loop, times, points, fade, phase=None):
        """A dot that rides `d`; `fade` is its opacity at each of `times`."""
        phase = self.hold if phase is None else phase

        def join(v):
            return ";".join(f"{i:g}" for i in v)
        clock = f'dur="{loop}s" begin="-{loop * phase:.2f}s" repeatCount="indefinite"'
        self.add(f'<circle class="mover" r="{r}" fill="{self.t.get(fill, fill)}" opacity="0">'
                 f'<animateMotion path="{d}" {clock} '
                 f'calcMode="linear" keyTimes="{join(times)}" keyPoints="{join(points)}"/>'
                 f'<animate attributeName="opacity" {clock} '
                 f'keyTimes="{join(times)}" values="{join(fade)}"/></circle>')

    def draws(self, at, loop):
        """Class for a path of length 1 that is drawn from its start at `at`."""
        name = f"draw{at * 100:.0f}"
        a, b = 100 * at / loop, 100 * (at + .9) / loop
        self.css[name] = (f"@keyframes {name}{{0%,{a:.2f}%{{stroke-dasharray:0 2;opacity:0}}{a + .01:.2f}%"
                          f"{{stroke-dasharray:0 2;opacity:1}}{b:.2f}%,96%{{stroke-dasharray:1 2;opacity:1}}"
                          f"100%{{stroke-dasharray:1 2;opacity:0}}}}.{name}{{animation:{name} {self.clock(loop)}}}")
        return name

    def fills(self, at, loop, steps):
        """Class for a bar wiped in from the left, `steps` blocks at a time."""
        name = f"fill{at * 100:.0f}"
        a, b = 100 * at / loop, 100 * (at + .8) / loop
        self.css[name] = (f"@keyframes {name}{{0%,{a:.2f}%{{clip-path:inset(0 100% 0 0);"
                          f"animation-timing-function:steps({steps},end)}}{b:.2f}%,100%{{clip-path:inset(0)}}}}"
                          f".{name}{{animation:{name} {self.clock(loop)}}}")
        return name

    def during(self, a, b, loop, rest):
        """Class for something on screen only from `a` to `b`; `rest` is its still state."""
        name = f"d{a * 100:.0f}_{b * 100:.0f}{'' if rest else 'h'}"
        p, q = 100 * a / loop, 100 * b / loop
        before = f"0%,{p:.2f}%{{opacity:0}}" if a else ""
        after = "" if b >= loop else f"{q + .01:.2f}%,100%{{opacity:0}}"
        self.css[name] = (f"@keyframes {name}{{{before}{p + .01:.2f}%,{min(q, 100):.2f}%{{opacity:1}}"
                          f"{after}}}.{name}{{opacity:{int(rest)};animation:{name} {self.clock(loop)}}}")
        return name

    def typed(self, x, y, s, at, loop, size=16, name="mono", fill="text", cps=22, bg="bg",
              cls="", cursor=True):
        """Text typed from `at`. A cover in the background colour steps off it, one
        character at a time, with the cursor on its leading edge."""
        w, cw = width(s, name, size), size * 0.6
        n = f"t{len(self.defs)}"
        a, b = 100 * at / loop, 100 * (at + len(s) / cps) / loop
        self.defs.append(f'<clipPath id="{n}c"><rect x="{x - 1:.1f}" y="{y - size:.1f}" '
                         f'width="{w + cw + 4:.1f}" height="{size * 1.4:.1f}"/></clipPath>')
        self.css[n] = (f"@keyframes {n}{{0%,{a:.2f}%{{transform:none;animation-timing-function:"
                       f"steps({len(s)},end)}}{b:.2f}%,100%{{transform:translateX({w:.1f}px)}}}}"
                       f".{n}{{transform:translateX({w:.1f}px);animation:{n} {self.clock(loop)}}}")
        self.css["blink"] = ("@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}"
                             ".blink{animation:blink 1.1s linear infinite}")
        self.add(f'<g class="{cls}" clip-path="url(#{n}c)">' if cls else f'<g clip-path="url(#{n}c)">')
        self.text(x, y, s, name, size, fill)
        self.add(f'<g class="{n}">')
        self.rect(x, y - size, w + cw + 6, size * 1.4, 0, bg)
        if cursor:
            self.rect(x + 2, y - size * 0.82, cw, size * 1.06, 0, "accent", cls="blink")
        self.add("</g></g>")
        return w

    def svg(self, w, h, label):
        defs = "".join(f'<path id="{i}" d="{glyph(*key)[0]}"/>' for key, i in self.glyphs.items())
        css = "".join(self.css.values()) + (
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}"
            ".mover{display:none}}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h:.0f}" '
                f'viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{html.escape(label)}">'
                f'<title>{html.escape(label)}</title><style>{css}</style>'
                f'<defs>{defs}{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')
