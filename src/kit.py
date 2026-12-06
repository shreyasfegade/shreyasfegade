"""Shared kit for the profile SVGs: themes, embedded fonts, text measuring, an SVG builder.

Every SVG embeds a subset of the fonts it uses (only the glyphs it draws), so the
typography renders identically on GitHub without any external request.
"""
from __future__ import annotations

import base64
import io
import os
from collections import defaultdict
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

# ---------------------------------------------------------------- themes
# "Pearl on ink": warm neutrals, one iridescent gradient (peach -> rose -> periwinkle).
DARK = dict(
    name="dark",
    bg="#0B0A09", bg2="#12110F", bg3="#191714",
    hair="#211F1B", hair2="#2F2B26",
    ink="#F2ECE2", ink2="#ABA397", ink3="#716A60",
    p1="#F4D3B0", p2="#E5A2B8", p3="#A8B5EC",
    em="#F0C9A6", glow=0.10,
)
LIGHT = dict(
    name="light",
    bg="#F8F4ED", bg2="#F0EBE1", bg3="#E7E0D3",
    hair="#E3DBCC", hair2="#D3C9B7",
    ink="#1B1916", ink2="#5F584E", ink3="#968D80",
    p1="#D98A57", p2="#BF5E82", p3="#5B6EC6",
    em="#A4532F", glow=0.16,
)
THEMES = [DARK, LIGHT]

# ---------------------------------------------------------------- fonts
FAMILY = {  # key -> (css family, file, variable-axis pin)
    "serif": ("Is", "InstrumentSerif.ttf", None),
    "serifi": ("Ii", "InstrumentSerif-Italic.ttf", None),
    "sans": ("Mr", "Manrope-400.ttf", None),
    "sansl": ("Ml", "Manrope-300.ttf", None),
    "sansm": ("Mm", "Manrope-500.ttf", None),
    "mono": ("Gm", "GeistMono-Regular.woff2", None),
}
_raw: dict[str, bytes] = {}
_tt: dict[str, TTFont] = {}


def _load(key: str) -> TTFont:
    if key in _tt:
        return _tt[key]
    _, fn, pin = FAMILY[key]
    f = TTFont(os.path.join(FONT_DIR, fn))
    if pin:
        f = instancer.instantiateVariableFont(f, pin)
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    _raw[key] = buf.getvalue()
    _tt[key] = TTFont(io.BytesIO(_raw[key]))
    return _tt[key]


def ttf_path(key: str) -> str:
    """A plain TTF on disk (for Pillow rasterising)."""
    _load(key)
    p = os.path.join(HERE, ".cache", f"{key}.ttf")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(_raw[key])
    return p


def measure(text: str, key: str, size: float, ls: float = 0.0) -> float:
    f = _load(key)
    cmap = f.getBestCmap()
    hm = f["hmtx"].metrics
    upm = f["head"].unitsPerEm
    w = 0
    for ch in text:
        g = cmap.get(ord(ch))
        w += hm[g][0] if g else upm * 0.5
    return w * size / upm + ls * max(len(text) - 1, 0)


def wrap(text: str, key: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if measure(t, key, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def font_face(key: str, chars: set[str]) -> str:
    _load(key)
    f = TTFont(io.BytesIO(_raw[key]))
    opt = subset.Options()
    opt.flavor = "woff2"
    opt.layout_features = ["kern", "liga", "calt", "tnum", "lnum"]
    opt.name_IDs = []
    opt.drop_tables += ["meta", "DSIG"]
    opt.notdef_outline = True
    s = subset.Subsetter(opt)
    s.populate(text="".join(sorted(chars | {" "})))
    s.subset(f)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    fam = FAMILY[key][0]
    return f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


# ---------------------------------------------------------------- svg builder
def r1(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Svg:
    def __init__(self, w: int, h: int, T: dict, label: str):
        self.w, self.h, self.T, self.label = w, h, T, label
        self.parts: list[str] = []
        self.defs: list[str] = []
        self.css: list[str] = []
        self.used: dict[str, set[str]] = defaultdict(set)

    def add(self, *s: str) -> None:
        self.parts.extend(s)

    def text(self, x, y, s, key="sans", size=14, fill=None, anchor="start", ls=0.0,
             cls="", extra="", opacity=None) -> str:
        self.used[key].update(s)
        fam = FAMILY[key][0]
        a = [f'x="{r1(x)}"', f'y="{r1(y)}"', f'font-family="{fam}"', f'font-size="{r1(size)}"',
             f'fill="{fill or self.T["ink"]}"']
        if anchor != "start":
            a.append(f'text-anchor="{anchor}"')
        if ls:
            a.append(f'letter-spacing="{r1(ls)}"')
        if cls:
            a.append(f'class="{cls}"')
        if opacity is not None:
            a.append(f'opacity="{opacity}"')
        if extra:
            a.append(extra)
        return f'<text {" ".join(a)} xml:space="preserve">{escape(s)}</text>'

    def spans(self, x, y, runs, size=14, anchor="start", ls=0.0, cls="", extra="") -> str:
        """runs: list of (text, key, fill) rendered on one line as tspans."""
        out = []
        for s, key, fill in runs:
            self.used[key].update(s)
            out.append(f'<tspan font-family="{FAMILY[key][0]}" fill="{fill}">{escape(s)}</tspan>')
        a = f'x="{r1(x)}" y="{r1(y)}" font-size="{r1(size)}"'
        if anchor != "start":
            a += f' text-anchor="{anchor}"'
        if ls:
            a += f' letter-spacing="{r1(ls)}"'
        if cls:
            a += f' class="{cls}"'
        if extra:
            a += " " + extra
        return f'<text {a} xml:space="preserve">{"".join(out)}</text>'

    def render(self) -> str:
        faces = "".join(font_face(k, v) for k, v in self.used.items() if v)
        rm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        style = f"<style>{faces}{''.join(self.css)}{rm}</style>"
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" fill="none" role="img" aria-label="{escape(self.label)}">'
                f"<title>{escape(self.label)}</title>{style}{defs}{''.join(self.parts)}</svg>")


def card(svg: Svg, x=0.5, y=0.5, w=None, h=None, r=22, fill=None) -> str:
    T = svg.T
    w = w if w is not None else svg.w - 1
    h = h if h is not None else svg.h - 1
    return (f'<rect x="{r1(x)}" y="{r1(y)}" width="{r1(w)}" height="{r1(h)}" rx="{r}" '
            f'fill="{fill or T["bg"]}" stroke="{T["hair"]}"/>')


def grid_pattern(svg: Svg, pid="gp", step=22, r=0.7, color=None, opacity=0.9) -> None:
    c = color or svg.T["hair2"]
    svg.defs.append(
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="1" cy="1" r="{r}" fill="{c}" opacity="{opacity}"/></pattern>')


def path_d(pts) -> str:
    return "M" + "L".join(f"{r1(x)} {r1(y)}" for x, y in pts)


def smooth_d(pts, closed=False) -> str:
    """Catmull-Rom through points, as cubic beziers."""
    n = len(pts)
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    d = f"M{r1(P[1][0] if not closed else pts[0][0])} {r1(P[1][1] if not closed else pts[0][1])}"
    rng = range(n) if closed else range(1, n)
    for i in rng:
        if closed:
            p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else:
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{r1(c1[0])} {r1(c1[1])} {r1(c2[0])} {r1(c2[1])} {r1(p2[0])} {r1(p2[1])}"
    return d + ("Z" if closed else "")


def plen(pts) -> float:
    return sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5
               for i in range(len(pts) - 1))


def grad(svg, gid, T, x1=0, y1=0, x2=1, y2=0, user=False, op=1.0):
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    svg.defs.append(
        f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{units}>'
        f'<stop offset="0" stop-color="{T["p1"]}" stop-opacity="{op}"/>'
        f'<stop offset="0.5" stop-color="{T["p2"]}" stop-opacity="{op}"/>'
        f'<stop offset="1" stop-color="{T["p3"]}" stop-opacity="{op}"/></linearGradient>')


def arrow(x, y, s, color, w=1.3):
    """A north-east arrow drawn as a path (the fonts have no arrow glyph)."""
    return (f'<path d="M{r1(x)} {r1(y+s)}L{r1(x+s)} {r1(y)}M{r1(x+s*0.3)} {r1(y)}H{r1(x+s)}V{r1(y+s*0.7)}" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
