"""Geometry helpers for the round-3 objects that kit.py does not have (added for the Dialogs parts, 2026-11-13).

QtSvg ignores clip-path, so anything that must stay inside a parent (stripes on a board, roads on a map panel) is cut to
the parent's outline here, in code, before it is written out.
"""
from __future__ import annotations
import math

from .kit import f


def clip_poly(pts, x0=None, x1=None, y0=None, y1=None):
    """Cut a convex or concave polygon to an axis-aligned box (Sutherland–Hodgman, one side at a time)."""
    def cut(poly, inside, cross):
        out = []
        for i, p in enumerate(poly):
            q = poly[i - 1]
            if inside(p):
                if not inside(q):
                    out.append(cross(q, p))
                out.append(p)
            elif inside(q):
                out.append(cross(q, p))
        return out

    def at_x(x):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

    def at_y(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

    poly = list(pts)
    if x0 is not None and poly:
        poly = cut(poly, lambda p: p[0] >= x0, at_x(x0))
    if x1 is not None and poly:
        poly = cut(poly, lambda p: p[0] <= x1, at_x(x1))
    if y0 is not None and poly:
        poly = cut(poly, lambda p: p[1] >= y0, at_y(y0))
    if y1 is not None and poly:
        poly = cut(poly, lambda p: p[1] <= y1, at_y(y1))
    return poly


def round_poly(pts, r) -> str:
    """A closed polygon with every corner rounded by radius ~r (quadratic corners: true curves, crisp at any size)."""
    n = len(pts)
    d = ""
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        a = _towards(p1, p0, r)
        b = _towards(p1, p2, r)
        d += (f"M{f(a[0])} {f(a[1])}" if i == 0 else f"L{f(a[0])} {f(a[1])}") + f"Q{f(p1[0])} {f(p1[1])} {f(b[0])} {f(b[1])}"
    return d + "Z"


def _towards(p, q, r):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1
    r = min(r, L / 2.2)
    return p[0] + dx / L * r, p[1] + dy / L * r


def offset_poly(pts, d):
    """Move every edge of a convex polygon outwards by d (inwards for d < 0): rims and inner faces of signs."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        if (a[0] - cx) * nx + (a[1] - cy) * ny < 0:
            nx, ny = -nx, -ny
        lines.append(((a[0] + nx * d, a[1] + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + u[0] * t, p[1] + u[1] * t))
    return out


def mix(top: str, under: str, a: float) -> str:
    """The solid colour `top` at opacity `a` would show over `under` (repeated details stay opaque, guide rule 4)."""
    t, u = top.lstrip("#"), under.lstrip("#")
    t = "".join(c * 2 for c in t) if len(t) == 3 else t
    u = "".join(c * 2 for c in u) if len(u) == 3 else u
    ch = [round(int(t[i:i + 2], 16) * a + int(u[i:i + 2], 16) * (1 - a)) for i in (0, 2, 4)]
    return "#" + "".join(f"{c:02x}" for c in ch)


def ellipse(cx, cy, rx, ry) -> str:
    return (f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx + rx)} {f(cy)}"
            f"A{f(rx)} {f(ry)} 0 1 0 {f(cx - rx)} {f(cy)}Z")


def post(ic, cx, y0, y1, w=14):
    """A galvanised sign post: a pipe with cylinder shading and a concrete collar at the foot."""
    from .kit import rrect
    ic.path(rrect(cx - w / 2 - 1.3, y0, w + 2.6, y1 - y0 + 1.3, 2), fill="#1c1f23")
    ic.path(rrect(cx - w / 2, y0, w, y1 - y0, 1.5), fill=ic.lin(
        [(0, "#6d737a"), (0.28, "#e6e9ec"), (0.55, "#a8aeb5"), (1, "#4a4f55")], cx - w / 2, 0, cx + w / 2, 0))
    ic.path(ellipse(cx, y1, w * 1.9, 5.5), fill="#2a2c2e")
    ic.path(f"M{f(cx - w * 1.9 + 1.2)} {f(y1)}A{f(w * 1.9 - 1.2)} 4.3 0 0 0 {f(cx + w * 1.9 - 1.2)} {f(y1)}V{f(y1 - 1)}"
            f"A{f(w * 1.9 - 1.2)} 4.3 0 0 1 {f(cx - w * 1.9 + 1.2)} {f(y1 - 1)}Z", fill="#8d9095")
    ic.path(ellipse(cx, y1 - 1, w * 1.9 - 1.2, 4.3), fill=ic.lin([(0, "#c9cbcd"), (1, "#8f9296")], 0, y1 - 5, 0, y1 + 3))
    ic.path(ellipse(cx, y1 - 1, w / 2 + 0.6, 2.2), fill="#3a3d41")


def bolt(ic, cx, cy, r=4.2):
    """A round-headed bolt: dark rim, domed head lit from the top-left, a pin-point highlight."""
    from .kit import circle
    ic.path(circle(cx, cy, r + 1.1), fill="#1b1d20")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#ffffff"), (0.35, "#c9cdd2"), (1, "#5d636a")], cx - r * 0.4, cy - r * 0.45, r * 1.5))
