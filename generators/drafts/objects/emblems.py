"""Emblems: the small badges Dolphin lays on files (link, locked, mounted, version-control state, ratings …).
Three badge styles; every emblem name gets its own mark and colour (MARKS below), drawn by tools/build.py at install time.
a  Enamel badge — a round enamel disc in a polished rim, the mark in white enamel, a gloss arc over the top.
b  Wax seal — a seal of coloured wax with a ragged edge, the mark pressed up out of its centre.
c  Glass lamp — an indicator lamp: chrome bezel, a lit glass lens with the mark printed dark on it.
The review drawing (no arguments) shows four marks side by side; ratings draw the star itself in the badge's material.
Marks are filled outlines with designed geometry (guide rule 8), never <text> or stroked polylines.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, ring_sector, poly, shade, f
from .shapes import round_poly, clip_poly, ellipse

TITLES = {"a": "Enamel badge", "b": "Wax seal", "c": "Glass lamp"}

GREEN, RED, AMBER, BLUE = "#3aa04a", "#d0342c", "#e8a01e", "#2a7ad0"
SLATE, GOLD, ORANGE, GREY, TEAL = "#5a6a7e", "#e8b020", "#e8701e", "#8a8f96", "#2a9a9c"

# every name the part covers: (mark, colour)
MARKS = {
    "checkmark": ("check", GREEN), "emblem-checked": ("check", GREEN), "emblem-success": ("check", GREEN),
    "emblem-added": ("plus", GREEN), "emblem-remove": ("minus", RED), "emblem-error": ("cross", RED),
    "emblem-warning": ("bang", AMBER), "emblem-important": ("bang", ORANGE), "emblem-information": ("info", BLUE),
    "emblem-question": ("question", BLUE), "emblem-favorite": ("star", GOLD),
    "emblem-locked": ("lock", SLATE), "emblem-encrypted-locked": ("lock", SLATE), "emblem-readonly": ("lock", GREY),
    "emblem-unlocked": ("unlock", GREEN), "emblem-encrypted-unlocked": ("unlock", GREEN),
    "emblem-mounted": ("dot", GREEN), "emblem-unmounted": ("ring", GREY), "emblem-pause": ("pause", AMBER),
    "emblem-shared": ("share", TEAL), "emblem-symbolic-link": ("link", SLATE), "emblem-unavailable": ("noentry", RED),
    "rating": ("star", GOLD), "rating-half": ("halfstar", GOLD), "rating-half-rtl": ("halfstar-rtl", GOLD), "rating-unrated": ("star", GREY),
    "vcs-normal": ("check", GREEN), "vcs-added": ("plus", BLUE), "vcs-removed": ("minus", RED), "vcs-conflicting": ("bolt", RED),
    "vcs-locally-modified": ("pen", AMBER), "vcs-locally-modified-unstaged": ("pen", ORANGE), "vcs-update-required": ("down", BLUE),
}
SAMPLER = (("check", GREEN), ("lock", SLATE), ("star", GOLD), ("link", SLATE))


# -- marks: lists of (path, fill-rule) inside a box of half-size s around (cx, cy) ------------------------------------------
def _pts(cx, cy, s, pts):
    return [(cx + x * s, cy + y * s) for x, y in pts]


def _star_pts(cx, cy, s, ro=1.0, ri=0.45):
    return [(cx + (ro if k % 2 == 0 else ri) * s * math.cos(math.radians(-90 + k * 36)),
             cy + 0.06 * s + (ro if k % 2 == 0 else ri) * s * math.sin(math.radians(-90 + k * 36))) for k in range(10)]


def _bar(cx, cy, s, ang, half_len, half_w):
    a = math.radians(ang)
    ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    return [(cx + (ux * l + vx * w) * s, cy + (uy * l + vy * w) * s) for l, w in ((-half_len, -half_w), (half_len, -half_w), (half_len, half_w), (-half_len, half_w))]


def mark(name: str, cx: float, cy: float, s: float):
    if name == "check":
        return [(round_poly(_pts(cx, cy, s, [(-0.72, 0.02), (-0.44, -0.26), (-0.14, 0.04), (0.46, -0.56), (0.74, -0.28), (-0.14, 0.6)]), s * 0.08), "nonzero")]
    if name in ("plus", "minus", "cross"):
        t = 0.2
        if name == "minus":
            return [(rrect(cx - 0.68 * s, cy - t * s, 1.36 * s, 2 * t * s, t * s * 0.5), "nonzero")]
        p = [(-t, -0.68), (t, -0.68), (t, -t), (0.68, -t), (0.68, t), (t, t), (t, 0.68), (-t, 0.68), (-t, t), (-0.68, t), (-0.68, -t), (-t, -t)]
        if name == "cross":
            c, sn = math.cos(math.radians(45)), math.sin(math.radians(45))
            p = [(x * c - y * sn, x * sn + y * c) for x, y in p]
        return [(round_poly(_pts(cx, cy, s, p), s * 0.05), "nonzero")]
    if name == "bang":
        return [(round_poly(_pts(cx, cy, s, [(-0.2, -0.72), (0.2, -0.72), (0.13, 0.22), (-0.13, 0.22)]), s * 0.08), "nonzero"),
                (circle(cx, cy + 0.5 * s, 0.17 * s), "nonzero")]
    if name == "info":
        return [(circle(cx, cy - 0.5 * s, 0.17 * s), "nonzero"), (rrect(cx - 0.16 * s, cy - 0.2 * s, 0.32 * s, 0.9 * s, 0.06 * s), "nonzero")]
    if name == "question":
        return [(ring_sector(cx, cy - 0.3 * s, 0.46 * s, 0.18 * s, 190, 440), "nonzero"),
                (rrect(cx - 0.14 * s, cy - 0.02 * s, 0.28 * s, 0.32 * s, 0.04 * s), "nonzero"),
                (circle(cx, cy + 0.58 * s, 0.16 * s), "nonzero")]
    if name == "star":
        return [(round_poly(_star_pts(cx, cy, s * 0.86), s * 0.04), "nonzero")]
    if name in ("halfstar", "halfstar-rtl"):
        pts = _star_pts(cx, cy, s * 0.86)
        half = clip_poly(pts, x1=cx) if name == "halfstar" else clip_poly(pts, x0=cx)
        return [(poly(half), "nonzero")]
    if name in ("lock", "unlock"):
        sh = [(ring_sector(cx + (0.34 * s if name == "unlock" else 0), cy - 0.16 * s, 0.4 * s, 0.22 * s, 180, 360), "nonzero")]
        lx = cx + (0.34 * s if name == "unlock" else 0)
        sh.append((rrect(lx - 0.4 * s, cy - 0.17 * s, 0.18 * s, 0.24 * s if name == "lock" else 0.02 * s + 0.01, 0.0), "nonzero"))
        sh.append((rrect(lx + 0.22 * s, cy - 0.17 * s, 0.18 * s, 0.24 * s, 0.0), "nonzero"))
        sh.append((rrect(cx - 0.62 * s, cy + 0.04 * s, 1.24 * s, 0.72 * s, 0.12 * s), "nonzero"))
        return sh
    if name == "dot":
        return [(circle(cx, cy, 0.5 * s), "nonzero")]
    if name == "ring":
        return [(ring(cx, cy, 0.58 * s, 0.34 * s), "evenodd")]
    if name == "pause":
        return [(rrect(cx - 0.5 * s, cy - 0.6 * s, 0.34 * s, 1.2 * s, 0.08 * s), "nonzero"),
                (rrect(cx + 0.16 * s, cy - 0.6 * s, 0.34 * s, 1.2 * s, 0.08 * s), "nonzero")]
    if name == "share":
        a, b, c = (cx - 0.46 * s, cy), (cx + 0.42 * s, cy - 0.46 * s), (cx + 0.42 * s, cy + 0.46 * s)
        out = []
        for q in (b, c):
            ang = math.degrees(math.atan2(q[1] - a[1], q[0] - a[0]))
            L = math.hypot(q[0] - a[0], q[1] - a[1]) / s / 2
            out.append((poly(_bar((a[0] + q[0]) / 2, (a[1] + q[1]) / 2, s, ang, L, 0.1)), "nonzero"))
        out += [(circle(p[0], p[1], 0.26 * s), "nonzero") for p in (a, b, c)]
        return out
    if name == "link":
        return [(ring_sector(cx + 0.4 * s, cy + 0.5 * s, 0.98 * s, 0.7 * s, 180, 268), "nonzero"),
                (poly(_pts(cx, cy, s, [(0.3, -0.84), (0.78, -0.36), (0.3, 0.12)])), "nonzero")]
    if name == "noentry":
        return [(ring(cx, cy, 0.7 * s, 0.46 * s), "evenodd"), (poly(_bar(cx, cy, s, 45, 0.6, 0.12)), "nonzero")]
    if name == "bolt":
        return [(round_poly(_pts(cx, cy, s, [(0.12, -0.8), (-0.46, 0.1), (-0.04, 0.1), (-0.16, 0.8), (0.46, -0.14), (0.04, -0.14)]), s * 0.04), "nonzero")]
    if name == "pen":
        return [(poly(_bar(cx + 0.1 * s, cy - 0.1 * s, s, -45, 0.5, 0.18)), "nonzero"),
                (poly(_pts(cx, cy, s, [(-0.34, 0.08), (-0.08, 0.34), (-0.58, 0.58)])), "nonzero")]
    if name == "down":
        return [(round_poly(_pts(cx, cy, s, [(-0.18, -0.72), (0.18, -0.72), (0.18, 0.0), (0.5, 0.0), (0, 0.66), (-0.5, 0.0), (-0.18, 0.0)]), s * 0.05), "nonzero")]
    raise KeyError(name)


def _mark(ic: Icon, name, cx, cy, s, fill, under=None, dy=0.0):
    for d, rule in mark(name, cx, cy + dy, s) if under else ():
        ic.path(d, fill=under, extra=f' fill-rule="{rule}"')
    for d, rule in mark(name, cx, cy, s):
        ic.path(d, fill=fill, extra=f' fill-rule="{rule}"')


# -- badge styles: one badge at (cx, cy) radius R -----------------------------------------------------------------------
def _enamel(ic: Icon, cx, cy, R, m, col):
    if m.startswith("star") or m.startswith("half"):
        return _star_object(ic, cx, cy, R, m, col, "enamel")
    ic.contact(cx, cy + R * 0.94, R * 0.8, R * 0.08, 0.45)
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#ffffff"), (0.45, "#c3c7cc"), (1, "#5a5f66")], cx - R, cy - R, cx + R, cy + R), "#1d1f22", R * 0.012 + 0.6)
    ic.path(circle(cx, cy, R * 0.84), fill=ic.rad([(0, shade(col, 0.35)), (0.7, col), (1, shade(col, -0.35))], cx - R * 0.2, cy - R * 0.3, R * 1.1))
    ic.path(circle(cx, cy, R * 0.84), stroke=shade(col, -0.55), sw=R * 0.02)
    _mark(ic, m, cx, cy, R * 0.6, "#ffffff", shade(col, -0.5), R * 0.05)
    ic.path(f"M{f(cx - R * 0.62)} {f(cy - R * 0.36)}A{f(R * 0.72)} {f(R * 0.72)} 0 0 1 {f(cx + R * 0.2)} {f(cy - R * 0.7)}", stroke="#fff", sw=R * 0.07, op=0.5, extra=' stroke-linecap="round"')


def _wax(ic: Icon, cx, cy, R, m, col):
    if m.startswith("star") or m.startswith("half"):
        return _star_object(ic, cx, cy, R, m, col, "wax")
    pts = []
    for k in range(28):
        a = math.radians(k * 360 / 28)
        r = R * (0.94 + 0.06 * math.sin(k * 2.7) + (0.05 if k % 4 == 0 else 0))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ic.contact(cx, cy + R * 0.94, R * 0.8, R * 0.08, 0.45)
    ic.solid(round_poly(pts, R * 0.08), ic.rad([(0, shade(col, 0.3)), (0.7, col), (1, shade(col, -0.45))], cx - R * 0.3, cy - R * 0.3, R * 1.2), shade(col, -0.7), R * 0.012 + 0.6)
    ic.path(circle(cx, cy, R * 0.72), fill=ic.lin([(0, shade(col, -0.3)), (1, shade(col, 0.12))], 0, cy - R * 0.72, 0, cy + R * 0.72))
    ic.path(circle(cx, cy, R * 0.72), stroke=shade(col, 0.35), sw=R * 0.025)
    _mark(ic, m, cx, cy, R * 0.5, shade(col, 0.35), shade(col, -0.6), R * 0.035)
    ic.path(f"M{f(cx - R * 0.8)} {f(cy - R * 0.2)}A{f(R * 0.86)} {f(R * 0.86)} 0 0 1 {f(cx - R * 0.2)} {f(cy - R * 0.84)}", stroke="#fff", sw=R * 0.05, op=0.4, extra=' stroke-linecap="round"')


def _lamp(ic: Icon, cx, cy, R, m, col):
    if m.startswith("star") or m.startswith("half"):
        return _star_object(ic, cx, cy, R, m, col, "lamp")
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#f4f5f7"), (0.5, "#9aa0a7"), (1, "#3a3d42")], cx - R, cy - R, cx + R, cy + R), "#0b0c0e", R * 0.012 + 0.6)
    ic.path(circle(cx, cy, R * 0.86), fill="#16171a")
    ic.path(circle(cx, cy, R * 0.78), fill=ic.rad([(0, shade(col, 0.75)), (0.5, shade(col, 0.2)), (1, shade(col, -0.45))], cx, cy - R * 0.1, R * 0.85))
    _mark(ic, m, cx, cy, R * 0.52, shade(col, -0.62))
    ic.path(ellipse(cx - R * 0.26, cy - R * 0.44, R * 0.3, R * 0.16), fill="#fff", op=0.7)


def _star_object(ic: Icon, cx, cy, R, m, col, kind):
    """Ratings: the star is the object, in the style's material (unrated = the same star in grey)."""
    s = R * 1.06
    outline = round_poly(_star_pts(cx, cy, s), s * 0.06)
    ic.contact(cx, cy + R * 0.96, R * 0.7, R * 0.07, 0.45)
    base = col if m == "star" else GREY
    if kind == "enamel":
        fill = ic.lin([(0, shade(base, 0.45)), (0.5, base), (1, shade(base, -0.35))], cx - s, cy - s, cx + s, cy + s)
        rim = shade(base, -0.65)
    elif kind == "wax":
        fill = ic.rad([(0, shade(base, 0.3)), (0.7, base), (1, shade(base, -0.45))], cx - s * 0.3, cy - s * 0.3, s * 1.2)
        rim = shade(base, -0.7)
    else:
        fill = ic.rad([(0, shade(base, 0.75)), (0.5, shade(base, 0.2)), (1, shade(base, -0.45))], cx, cy - s * 0.1, s)
        rim = "#0b0c0e"
    ic.solid(outline, fill, rim, R * 0.012 + 0.8)
    if m.startswith("half"):
        g = ic.lin([(0, shade(col, 0.45)), (0.5, col), (1, shade(col, -0.35))], cx - s, cy - s, cx + s, cy + s)
        for d, rule in mark(m, cx, cy, s / 0.86):
            ic.path(d, fill=g, extra=f' fill-rule="{rule}"')
    inner = round_poly(_star_pts(cx, cy, s * 0.62), s * 0.04)
    ic.path(inner, stroke="#fff", sw=R * 0.03, op=0.35)


STYLE = {"a": _enamel, "b": _wax, "c": _lamp}


def draw(style: str, mark_name: str, colour: str) -> str:
    ic = Icon()
    STYLE[style](ic, 128, 124, 110, mark_name, colour)
    return ic.svg()


def for_name(style: str, icon_name: str) -> str:
    """The emblem tools/build.py writes for one icon name."""
    m, col = MARKS[icon_name]
    return draw(style, m, col)


def _sampler(style: str) -> str:
    ic = Icon()
    for i, (m, col) in enumerate(SAMPLER):
        cx, cy = 66 + (i % 2) * 124, 64 + (i // 2) * 126
        STYLE[style](ic, cx, cy, 54, m, col)
    return ic.svg()


def a() -> str:
    return _sampler("a")


def b() -> str:
    return _sampler("b")


def c() -> str:
    return _sampler("c")


DESIGNS = {"a": a, "b": b, "c": c}
