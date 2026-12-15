"""Drawing kit for round-3 icons: every icon is one object drawn entirely in code (paths, gradients), at 256 units.
READ docs/ICON-DESIGN-GUIDE.md first (incl. § Quality directives 2026-11-25; use kit2.py helpers, check with `python3 -m drafts.qa`): what the approved designs (Expanding file = file-manager b since 2026-11-25, help c, terminal c) do, and the rules.

Rules (the user, 2026-11-13):
  * three variants = three different designs from scratch, each with its own idea, never recolours of one drawing;
  * everything is vector code: no raster, no SVG filters (QtSvg rasterises filtered elements at the file's own size, which
    looked soft and jagged when enlarged), no <text> (fonts differ per machine): letters and symbols are drawn as paths
    made for that icon, never the shared 24-grid glyphs;
  * depth from gradients, a soft contact shadow under the object and gloss highlights; edges defined by a dark rim
    outside and a thin light rim inside, so they stay crisp at any size.
"""
from __future__ import annotations
import math

U = 256          # drawing units per side


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Icon:
    def __init__(self):
        self.defs: list[str] = []
        self.body: list[str] = []
        self._n = 0

    # -- paint servers -------------------------------------------------------------------------------------------
    def _id(self, p):
        self._n += 1
        return f"{p}{self._n}"

    @staticmethod
    def _stops(stops):
        out = []
        for s in stops:
            o, c = s[0], s[1]
            a = f' stop-opacity="{f(s[2])}"' if len(s) > 2 else ""
            out.append(f'<stop offset="{f(o)}" stop-color="{c}"{a}/>')
        return "".join(out)

    def lin(self, stops, x1, y1, x2, y2) -> str:
        i = self._id("l")
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" '
                         f'y2="{f(y2)}">{self._stops(stops)}</linearGradient>')
        return f"url(#{i})"

    def rad(self, stops, cx, cy, r, fx=None, fy=None, sx=1.0, sy=1.0) -> str:
        """Radial gradient; sx/sy squash it into an ellipse around (cx, cy)."""
        i = self._id("r")
        fx = cx if fx is None else fx
        fy = cy if fy is None else fy
        tr = ""
        if sx != 1 or sy != 1:
            tr = f' gradientTransform="translate({f(cx)} {f(cy)}) scale({f(sx)} {f(sy)}) translate({f(-cx)} {f(-cy)})"'
        self.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" '
                         f'fx="{f(fx)}" fy="{f(fy)}"{tr}>{self._stops(stops)}</radialGradient>')
        return f"url(#{i})"

    # -- drawing --------------------------------------------------------------------------------------------------
    def add(self, el: str):
        self.body.append(el)

    def path(self, d, fill="none", stroke=None, sw=None, op=None, extra=""):
        s = f' stroke="{stroke}" stroke-width="{f(sw)}"' if stroke else ""
        o = f' opacity="{f(op)}"' if op is not None else ""
        self.body.append(f'<path d="{d}" fill="{fill}"{s}{o}{extra}/>')

    def solid(self, d, fill, rim, rw=1.3, extra=""):
        """Guide rule 5: a dark rim just outside the shape (a round-joined stroke under it), then the shape's own fill."""
        self.path(d, fill=rim, stroke=rim, sw=rw * 2, extra=' stroke-linejoin="round"' + extra)
        self.path(d, fill=fill, extra=extra)

    def group(self, op=None, transform=None) -> "Group":
        return Group(self, op, transform)

    def contact(self, cx, cy, rx, ry, op=0.5):
        """The soft shadow on the floor under an object (radial gradient squashed to an ellipse)."""
        g = self.rad([(0, "#000", op), (0.5, "#000", op * 0.5), (1, "#000", 0)], cx, cy, rx, sy=ry / rx)
        self.body.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{g}"/>')

    def svg(self, size=128) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {U} {U}">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')


class Group:
    def __init__(self, ic: Icon, op, transform):
        self.ic, self.attrs = ic, ""
        if op is not None:
            self.attrs += f' opacity="{f(op)}"'
        if transform:
            self.attrs += f' transform="{transform}"'

    def __enter__(self):
        self.mark = len(self.ic.body)
        return self

    def __exit__(self, *a):
        inner = self.ic.body[self.mark:]
        del self.ic.body[self.mark:]
        self.ic.body.append(f"<g{self.attrs}>{''.join(inner)}</g>")


# -- geometry ---------------------------------------------------------------------------------------------------------
def rrect(x, y, w, h, r) -> str:
    """A rounded rectangle as a path (true arcs, so the corners stay round at any size)."""
    r = min(r, w / 2, h / 2)
    return (f"M{f(x + r)} {f(y)}H{f(x + w - r)}A{f(r)} {f(r)} 0 0 1 {f(x + w)} {f(y + r)}V{f(y + h - r)}"
            f"A{f(r)} {f(r)} 0 0 1 {f(x + w - r)} {f(y + h)}H{f(x + r)}A{f(r)} {f(r)} 0 0 1 {f(x)} {f(y + h - r)}"
            f"V{f(y + r)}A{f(r)} {f(r)} 0 0 1 {f(x + r)} {f(y)}Z")


def rrect_top(x, y, w, h, r) -> str:
    """Rounded top corners, square bottom: a band along the top inside a rounded rectangle of radius r."""
    return (f"M{f(x)} {f(y + h)}V{f(y + r)}A{f(r)} {f(r)} 0 0 1 {f(x + r)} {f(y)}H{f(x + w - r)}"
            f"A{f(r)} {f(r)} 0 0 1 {f(x + w)} {f(y + r)}V{f(y + h)}Z")


def top_sheet(x, y, w, r, right_drop, left_drop) -> str:
    """A diagonal reflection that follows the rounded top of a rectangle: the right edge drops right_drop, the left left_drop."""
    return (f"M{f(x)} {f(y + left_drop)}V{f(y + r)}A{f(r)} {f(r)} 0 0 1 {f(x + r)} {f(y)}H{f(x + w - r)}"
            f"A{f(r)} {f(r)} 0 0 1 {f(x + w)} {f(y + r)}V{f(y + right_drop)}Z")


def inset(x, y, w, h, r, d):
    return rrect(x + d, y + d, w - 2 * d, h - 2 * d, max(0.0, r - d))


def circle(cx, cy, r) -> str:
    return f"M{f(cx - r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx + r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx - r)} {f(cy)}Z"


def ring(cx, cy, ro, ri) -> str:
    """An annulus (even-odd fill)."""
    return circle(cx, cy, ro) + " " + circle(cx, cy, ri)


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def ring_sector(cx, cy, ro, ri, a0, a1) -> str:
    """A band of an annulus between angles a0..a1 (degrees, clockwise from 3 o'clock)."""
    x0, y0 = polar(cx, cy, ro, a0); x1, y1 = polar(cx, cy, ro, a1)
    x2, y2 = polar(cx, cy, ri, a1); x3, y3 = polar(cx, cy, ri, a0)
    big = 1 if (a1 - a0) % 360 > 180 else 0
    return (f"M{f(x0)} {f(y0)}A{f(ro)} {f(ro)} 0 {big} 1 {f(x1)} {f(y1)}L{f(x2)} {f(y2)}"
            f"A{f(ri)} {f(ri)} 0 {big} 0 {f(x3)} {f(y3)}Z")


def poly(pts, close=True) -> str:
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return d + ("Z" if close else "")


def shade(hexc: str, k: float) -> str:
    """Lighten (k > 0, towards white) or darken (k < 0, towards black) a #rrggbb colour."""
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (round(v + (255 - v) * k) for v in (r, g, b))
    else:
        r, g, b = (round(v * (1 + k)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def mix(top: str, under: str, a: float) -> str:
    """The solid colour `top` at opacity `a` would show over `under`: repeated details stay opaque (guide rule 4)."""
    t, u = top.lstrip("#"), under.lstrip("#")
    if len(t) == 3:
        t = "".join(c * 2 for c in t)
    if len(u) == 3:
        u = "".join(c * 2 for c in u)
    ch = [round(int(t[i:i + 2], 16) * a + int(u[i:i + 2], 16) * (1 - a)) for i in (0, 2, 4)]
    return "#" + "".join(f"{c:02x}" for c in ch)
