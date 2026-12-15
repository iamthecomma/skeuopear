"""Label letters drawn as filled outlines (guide rule 8: designed geometry, never <text> or stroked polylines).

A condensed geometric capital set (A–Z, 0–9, + - .): every glyph is built from bars (rectangles), quarter rings (true arcs)
and diagonal bars with square cuts, all the same thickness. All pieces wind clockwise and go into one path, so overlaps union without seams.

File-type drawings put their label inside a marker group so the build can stamp each type's own label into the picked
drawing (tools/build.py):
    <g data-pear-label="XLS" data-geom="cx,cy,h,maxw" data-fill="#rrggbb" data-under="#rrggbb|">…paths…</g>
`label(...)` writes that group; `restamp(svg, text)` replaces every such group's text.
"""
from __future__ import annotations
import math
import re

from .kit import f, ring_sector

T = 0.19          # stroke thickness (cap height = 1)
W = 0.62          # normal glyph width
R = W / 2         # radius of round ends (O, C, D, U …)


def _rect(x, y, w, h):
    return ("rect", x, y, w, h)


def _q(cx, cy, r, quad):
    return ("arc", cx, cy, r, quad)


def _diag(x0, y0, x1, y1):
    """A bar from (x0, y0) to (x1, y1) (x = the bar's centre at that height), cut square to the horizontal."""
    return ("diag", x0, y0, x1, y1)


def _bowl(x0, ytop, ybot, xr):
    """B/P/R bowl: bars from x0 to the arc, a half ring on the right reaching xr."""
    r = (ybot - ytop) / 2
    return [_rect(x0, ytop, xr - r - x0, T), _q(xr - r, ytop + r, r, "tr"), _q(xr - r, ybot - r, r, "br"),
            _rect(x0, ybot - T, xr - r - x0, T)]


def _stadium_top(w, r=None):
    r = R if r is None else r
    return [_q(r, r, r, "tl"), _q(w - r, r, r, "tr"), _rect(r, 0, w - 2 * r, T)]


def _stadium_bot(w, r=None):
    r = R if r is None else r
    return [_q(r, 1 - r, r, "bl"), _q(w - r, 1 - r, r, "br"), _rect(r, 1 - T, w - 2 * r, T)]


def _ringbox(x0, y0, x1, y1):
    """A closed ring with fully round ends (radius = half its width), like an O squeezed into the box."""
    r = (x1 - x0) / 2
    out = [_q(x0 + r, y0 + r, r, "tl"), _q(x0 + r, y0 + r, r, "tr"), _q(x0 + r, y1 - r, r, "bl"), _q(x0 + r, y1 - r, r, "br")]
    if y1 - y0 > 2 * r:
        out += [_rect(x0, y0 + r, T, y1 - y0 - 2 * r), _rect(x1 - T, y0 + r, T, y1 - y0 - 2 * r)]
    return out


def _s_shape(w):
    rc = 0.27
    m0 = 0.5 - T / 2
    return [_q(w - rc, rc, rc, "tr"), _rect(rc, 0, w - 2 * rc, T), _q(rc, rc, rc, "tl"),
            _rect(0, rc, T, max(0.0, m0 + T - rc - rc)), _q(rc, m0 + T - rc, rc, "bl"), _rect(rc, m0, w - 2 * rc, T),
            _q(w - rc, m0 + rc, rc, "tr"), _rect(w - T, m0 + rc, T, max(0.0, 1 - rc - m0 - rc)), _q(w - rc, 1 - rc, rc, "br"),
            _rect(rc, 1 - T, w - 2 * rc, T), _q(rc, 1 - rc, rc, "bl")]


def _glyphs():
    w = W
    c = w / 2
    g = {}
    g["A"] = (w, [_diag(c, 0, T / 2 + 0.02, 1), _diag(c, 0, w - T / 2 - 0.02, 1), _rect(0.12, 0.6, w - 0.24, T * 0.9),
                  _rect(c - 0.1, 0, 0.2, T * 0.7)])
    g["B"] = (w, [_rect(0, 0, T, 1)] + _bowl(0, 0, 0.5 + T / 2, w - 0.04) + _bowl(0, 0.5 - T / 2, 1, w))
    g["C"] = (w, _stadium_top(w) + _stadium_bot(w) + [_rect(0, R, T, 1 - 2 * R)])
    g["D"] = (w, [_rect(0, 0, T, 1), _rect(0, 0, w - R, T), _rect(0, 1 - T, w - R, T), _q(w - R, R, R, "tr"),
                  _q(w - R, 1 - R, R, "br"), _rect(w - T, R, T, 1 - 2 * R)])
    g["E"] = (w * 0.9, [_rect(0, 0, T, 1), _rect(0, 0, w * 0.9, T), _rect(0, 0.5 - T / 2, w * 0.78, T), _rect(0, 1 - T, w * 0.9, T)])
    g["F"] = (w * 0.88, [_rect(0, 0, T, 1), _rect(0, 0, w * 0.88, T), _rect(0, 0.5 - T / 2, w * 0.76, T)])
    g["G"] = (w, _stadium_top(w) + _stadium_bot(w) + [_rect(0, R, T, 1 - 2 * R), _rect(c, 0.5 - T / 2, w - c, T),
                                                     _rect(w - T, 0.5 - T / 2, T, 1 - R - 0.5 + T / 2)])
    g["H"] = (w, [_rect(0, 0, T, 1), _rect(w - T, 0, T, 1), _rect(0, 0.5 - T / 2, w, T)])
    g["I"] = (T, [_rect(0, 0, T, 1)])
    g["J"] = (w * 0.9, [_rect(w * 0.9 - T, 0, T, 1 - w * 0.45)] + [_q(w * 0.45, 1 - w * 0.45, w * 0.45, "bl"),
                                                                  _q(w * 0.45, 1 - w * 0.45, w * 0.45, "br"),
                                                                  _rect(0, 1 - w * 0.45 - 0.1, T, 0.1)])
    g["K"] = (w, [_rect(0, 0, T, 1), _diag(T * 0.8, 0.58, w - T / 2 - 0.01, 0), _diag(0.26, 0.42, w - T / 2 - 0.01, 1)])
    g["L"] = (w * 0.86, [_rect(0, 0, T, 1), _rect(0, 1 - T, w * 0.86, T)])
    mw = 0.84
    g["M"] = (mw, [_rect(0, 0, T, 1), _rect(mw - T, 0, T, 1), _diag(T / 2 + 0.01, 0, mw / 2, 0.66), _diag(mw - T / 2 - 0.01, 0, mw / 2, 0.66)])
    g["N"] = (w, [_rect(0, 0, T, 1), _rect(w - T, 0, T, 1), _diag(T / 2 + 0.01, 0, w - T / 2 - 0.01, 1)])
    g["O"] = (w, _stadium_top(w) + _stadium_bot(w) + [_rect(0, R, T, 1 - 2 * R), _rect(w - T, R, T, 1 - 2 * R)])
    g["P"] = (w, [_rect(0, 0, T, 1)] + _bowl(0, 0, 0.58 + T / 2, w))
    g["Q"] = g["O"][0], g["O"][1] + [_diag(w * 0.62, 0.7, w - T / 2 + 0.02, 1.04)]
    g["R"] = (w, [_rect(0, 0, T, 1)] + _bowl(0, 0, 0.56 + T / 2, w) + [_diag(w * 0.52, 0.56, w - T / 2 - 0.01, 1)])
    g["S"] = (w, _s_shape(w))
    g["T"] = (w, [_rect(0, 0, w, T), _rect(c - T / 2, 0, T, 1)])
    g["U"] = (w, _stadium_bot(w) + [_rect(0, 0, T, 1 - R), _rect(w - T, 0, T, 1 - R)])
    g["V"] = (w, [_diag(T / 2 + 0.01, 0, c, 1), _diag(w - T / 2 - 0.01, 0, c, 1), _rect(c - 0.09, 1 - T * 0.7, 0.18, T * 0.7)])
    ww = 0.9
    g["W"] = (ww, [_diag(T / 2, 0, ww * 0.27, 1), _diag(ww / 2, 0.3, ww * 0.27, 1), _diag(ww / 2, 0.3, ww * 0.73, 1),
                   _diag(ww - T / 2, 0, ww * 0.73, 1)])
    g["X"] = (w, [_diag(T / 2 + 0.01, 0, w - T / 2 - 0.01, 1), _diag(w - T / 2 - 0.01, 0, T / 2 + 0.01, 1)])
    g["Y"] = (w, [_diag(T / 2 + 0.01, 0, c, 0.55), _diag(w - T / 2 - 0.01, 0, c, 0.55), _rect(c - T / 2, 0.5, T, 0.5)])
    g["Z"] = (w, [_rect(0, 0, w, T), _rect(0, 1 - T, w, T), _diag(w - T / 2 - 0.02, T * 0.6, T / 2 + 0.02, 1 - T * 0.6)])
    # digits
    g["0"] = g["O"]
    g["1"] = (w * 0.6, [_rect(w * 0.6 - T, 0, T, 1), _diag(w * 0.6 - T / 2, 0, 0.06, 0.3)])
    g["2"] = (w, [_q(0.29, 0.29, 0.29, "tl"), _rect(0.29, 0, w - 0.58, T), _q(w - 0.29, 0.29, 0.29, "tr"),
                  _q(w - 0.29, 0.29, 0.29, "br"), _diag(w - 0.25, 0.44, T / 2 + 0.02, 1 - T * 0.6), _rect(0, 1 - T, w, T)])
    g["3"] = (w, _bowl(0.04, 0, 0.5 + T / 2, w - 0.04) + _bowl(0, 0.5 - T / 2, 1, w))
    g["4"] = (w, [_diag(w * 0.62, 0, T / 2 + 0.01, 0.66), _rect(0, 0.66, w, T), _rect(w * 0.62, 0.3, T, 0.7)])
    g["5"] = (w, [_rect(0.02, 0, w - 0.02, T), _rect(0.02, 0, T, 0.48)] + _bowl(0.02, 0.4, 1, w))
    g["6"] = (w, _ringbox(0, 0.38, w, 1) + [_rect(0, R, T, 0.38 + R - R + 0.01), _q(R, R, R, "tl"), _rect(R, 0, w - 2 * R, T),
                  _q(w - R, R, R, "tr")])
    g["7"] = (w, [_rect(0, 0, w, T), _diag(w - T / 2 - 0.01, T * 0.6, 0.2, 1)])
    g["8"] = (w, _ringbox(0.03, 0, w - 0.03, 0.5 + T / 2) + _ringbox(0, 0.5 - T / 2, w, 1))
    g["9"] = (w, [(p[0],) + tuple(_flip(p[1:], w)) for p in g["6"][1]])
    g["+"] = (w, [_rect(0.08, 0.5 - T / 2, w - 0.16, T), _rect(c - T / 2, 0.22, T, 0.56)])
    g["-"] = (w * 0.7, [_rect(0, 0.5 - T / 2, w * 0.7, T)])
    g["."] = (T, [_rect(0, 1 - T, T, T)])
    g[" "] = (w * 0.5, [])
    return g


def _flip(args, w):
    """Rotate a primitive's arguments 180° inside a glyph of width w (6 → 9)."""
    a = list(args)
    if len(a) == 4 and isinstance(a[3], str):            # arc: cx, cy, r, quad
        cx, cy, r, q = a
        return [w - cx, 1 - cy, r, {"tl": "br", "tr": "bl", "bl": "tr", "br": "tl"}[q]]
    if len(a) == 4:                                       # rect or diag
        return a  # never used for 6/9 diagonals
    return a


def _flip_rect(x, y, w_, h, w):
    return w - x - w_, 1 - y - h, w_, h


GLYPHS = None


def _prim_path(p, ox, oy, s) -> str:
    kind = p[0]
    if kind == "rect":
        _, x, y, w, h = p
        if w <= 0 or h <= 0:
            return ""
        x0, y0 = ox + x * s, oy + y * s
        return f"M{f(x0)} {f(y0)}H{f(x0 + w * s)}V{f(y0 + h * s)}H{f(x0)}Z"
    if kind == "arc":
        _, cx, cy, r, q = p
        a0 = {"tl": 180, "tr": 270, "br": 0, "bl": 90}[q]
        return ring_sector(ox + cx * s, oy + cy * s, r * s, max(0.001, (r - T)) * s, a0, a0 + 90)
    if kind == "diag":
        _, x0, y0, x1, y1 = p
        if y1 < y0:                       # every piece winds clockwise, so one path unions them (no seams)
            x0, y0, x1, y1 = x1, y1, x0, y0
        dx, dy = x1 - x0, y1 - y0
        tw = T * math.hypot(dx, dy) / max(abs(dy), 1e-6) / 2
        pts = [(x0 - tw, y0), (x0 + tw, y0), (x1 + tw, y1), (x1 - tw, y1)]
        return "M" + " L".join(f"{f(ox + x * s)} {f(oy + y * s)}" for x, y in pts) + "Z"
    return ""


def _fix_9(g):
    """9 = 6 turned half a turn: rectangles need their own flip."""
    w, prims = g["6"]
    out = []
    for p in prims:
        if p[0] == "rect":
            out.append(("rect",) + _flip_rect(*p[1:], w))
        else:
            out.append(("arc",) + tuple(_flip(p[1:], w)))
    g["9"] = (w, out)


def glyphs():
    global GLYPHS
    if GLYPHS is None:
        GLYPHS = _glyphs()
        _fix_9(GLYPHS)
    return GLYPHS


def width_v1(text: str, h: float, track: float = 0.16) -> float:
    G = glyphs()
    ws = [G.get(ch, G[" "])[0] for ch in text.upper()]
    return (sum(ws) + track * max(0, len(ws) - 1)) * h


def paths_v1(text: str, cx: float, cy: float, h: float, fill: str, maxw: float | None = None, track: float = 0.16) -> str:
    """The 2026-11-24 notched capitals (kept for drawings the user approved with them)."""
    G = glyphs()
    text = text.upper()
    w = width_v1(text, h, track)
    if maxw and w > maxw:
        h *= maxw / w
        w = maxw
    x, y0 = cx - w / 2, cy - h / 2
    out = []
    for ch in text:
        gw, prims = G.get(ch, G[" "])
        for p in prims:
            d = _prim_path(p, x, y0, h)
            if d:
                out.append(d)
        x += (gw + track) * h
    # one path, every piece clockwise, nonzero fill: overlaps union with no anti-aliasing seams between pieces
    return f'<path d="{" ".join(out)}" fill="{fill}" fill-rule="nonzero"/>' if out else ""


# ------------------------------------------------------------------------------------------------------------------
# v2 (round AC IC2, 2026-11-25): the user found the labels "hard to read … detail overall is bad" (guide Q9). The v1
# capitals are unions of square-cut bars and quarter rings: thin (stem 19 % of the cap), notched where a diagonal meets a
# bar, pixelated at 32 px. v2 draws every glyph as a centre line (lines + true elliptical arcs) and turns it into ONE filled
# outline with Qt's path stroker: stem 21 % of the cap, flat ends, round joins, so apexes and corners are smooth and
# there are no seams or notches. Glyph box: cap height 100, centre lines inset by half a stem.
SW = 21.0                     # stem width (per 100 of cap height)
_S = SW / 2
_TOP, _BOT, _MID = _S, 100 - _S, 50.0
_V2 = {}


def _qt():
    from PySide6.QtCore import QPointF, QRectF, Qt
    from PySide6.QtGui import QPainterPath, QPainterPathStroker, QTransform
    return QPointF, QRectF, Qt, QPainterPath, QPainterPathStroker, QTransform


def _v2_glyph(ch):
    """(advance width, QPainterPath outline in the 100-box) for one character."""
    if ch in _V2:
        return _V2[ch]
    QPointF, QRectF, Qt, QPainterPath, QPainterPathStroker, QTransform = _qt()
    strokes = []                 # open/closed centre-line paths
    dots = []                    # filled discs (cx, cy, r)

    class Pen:
        def __init__(self, x, y):
            self.p = QPainterPath()
            self.p.moveTo(x, y)
            strokes.append(self.p)

        def L(self, x, y):
            self.p.lineTo(x, y)
            return self

        def A(self, cx, cy, rx, ry, a0, a1):
            """Elliptical arc, degrees clockwise from 3 o'clock on screen, a0 → a1 (a1 > a0 = clockwise)."""
            self.p.arcTo(QRectF(cx - rx, cy - ry, 2 * rx, 2 * ry), -a0, -(a1 - a0))
            return self

        def Z(self):
            self.p.closeSubpath()
            return self

    def M(x, y):
        return Pen(x, y)

    def at(cx, cy, rx, ry, a):
        r = math.radians(a)
        return cx + rx * math.cos(r), cy + ry * math.sin(r)

    def arc_from(cx, cy, rx, ry, a0, a1):
        pen = M(*at(cx, cy, rx, ry, a0))
        pen.p = QPainterPath()                 # start exactly on the arc (no zero-length lead-in: it turns the flat end)
        strokes[-1] = pen.p
        pen.p.arcMoveTo(QRectF(cx - rx, cy - ry, 2 * rx, 2 * ry), -a0)
        return pen.A(cx, cy, rx, ry, a0, a1)

    W = 64.0
    if ch in "MW":
        W = 84.0
    elif ch in "I.":
        W = SW
    elif ch == "1":
        W = 44.0
    elif ch == "-":
        W = 44.0
    elif ch == " ":
        W = 30.0
    elif ch in "EFLT":
        W = 58.0
    elif ch == "C":
        W = 56.0                    # its open side reads as extra space: narrower than O
    elif ch in "AVXY":
        W = 68.0
    l, r = _S, W - _S
    c = W / 2
    t, b, m = _TOP, _BOT, _MID
    ro = (r - l) / 2                           # radius of round letters
    ryu, ryl = (m - t) / 2, (b - m) / 2        # upper / lower bowl half-heights
    if ch == "A":
        M(l, b).L(c, t).L(r, b)
        M(l + 9, 68).L(r - 9, 68)
    elif ch in "O0":
        M(l, t + ro).L(l, b - ro).A(c, b - ro, ro, ro, 180, 0).L(r, t + ro).A(c, t + ro, ro, ro, 0, -180).Z()
    elif ch == "C":
        arc_from(c, t + ro, ro, ro, -38, -180).L(l, b - ro).A(c, b - ro, ro, ro, 180, 38)
    elif ch == "G":
        arc_from(c, t + ro, ro, ro, -38, -180).L(l, b - ro).A(c, b - ro, ro, ro, 180, 0).L(r, 56).L(c + 2, 56)
    elif ch == "D":
        M(l, t).L(r - ro, t).A(r - ro, t + ro, ro, ro, -90, 0).L(r, b - ro).A(r - ro, b - ro, ro, ro, 0, 90).L(l, b).Z()
    elif ch == "B":
        ru = (m - t) / 2
        M(l, m).L(l, t).L(r - 3 - ru, t).A(r - 3 - ru, t + ru, ru, ru, -90, 90).L(l, m)
        rl = (b - m) / 2
        M(l, m).L(r - rl, m).A(r - rl, m + rl, rl, rl, -90, 90).L(l, b).L(l, m)
    elif ch == "E":
        M(r, t).L(l, t).L(l, b).L(r, b)
        M(l, m).L(r - 6, m)
    elif ch == "F":
        M(r, t).L(l, t).L(l, b)
        M(l, m).L(r - 8, m)
    elif ch == "H":
        M(l, t).L(l, b); M(r, t).L(r, b); M(l, m).L(r, m)
    elif ch == "I":
        M(c, t).L(c, b)
    elif ch == "J":
        M(r, t).L(r, b - ro).A(c, b - ro, ro, ro, 0, 165)
    elif ch == "K":
        M(l, t).L(l, b); M(r, t).L(l + 4, m + 6); M(l + 18, m - 4).L(r, b)
    elif ch == "L":
        M(l, t).L(l, b).L(r, b)
    elif ch == "M":
        M(l, b).L(l, t).L(c, 66).L(r, t).L(r, b)
    elif ch == "N":
        M(l, b).L(l, t).L(r, b).L(r, t)
    elif ch == "P":
        rp = (58 - t) / 2
        M(l, b).L(l, t).L(r - rp, t).A(r - rp, t + rp, rp, rp, -90, 90).L(l, t + 2 * rp)
    elif ch == "Q":
        M(l, t + ro).L(l, b - ro).A(c, b - ro, ro, ro, 180, 0).L(r, t + ro).A(c, t + ro, ro, ro, 0, -180).Z()
        M(c + 8, b - 22).L(r + 3, b + 3)
    elif ch == "R":
        rp = (56 - t) / 2
        M(l, b).L(l, t).L(r - rp, t).A(r - rp, t + rp, rp, rp, -90, 90).L(l, t + 2 * rp)
        M(c - 2, t + 2 * rp).L(r, b)
    elif ch == "S":
        arc_from(c, t + ryu, ro, ryu, -28, -270)
        M(c, m).A(c, m + ryl, ro, ryl, -90, 152)
    elif ch == "T":
        M(l - 2, t).L(r + 2, t); M(c, t).L(c, b)
    elif ch == "U":
        M(l, t).L(l, b - ro).A(c, b - ro, ro, ro, 180, 0).L(r, t)
    elif ch == "V":
        M(l, t).L(c, b).L(r, t)
    elif ch == "W":
        q = (r - l) / 4
        M(l, t).L(l + q, b).L(c, 32).L(r - q, b).L(r, t)
    elif ch == "X":
        M(l, t).L(r, b); M(r, t).L(l, b)
    elif ch == "Y":
        M(l, t).L(c, 54).L(r, t); M(c, 54).L(c, b)
    elif ch == "Z":
        M(l, t).L(r, t).L(l, b).L(r, b)
    elif ch == "1":
        M(l, t + 16).L(r, t).L(r, b)
    elif ch == "2":
        arc_from(c, t + ryu, ro, ryu + 2, -170, 28).L(l, b).L(r, b)
    elif ch == "3":
        arc_from(c, t + ryu, ro - 1, ryu, -160, 90)
        M(c, m).A(c, m + ryl, ro, ryl, -90, 160)
    elif ch == "4":
        M(r - 10, b).L(r - 10, t).L(l, 68).L(r + 2, 68)
    elif ch == "5":
        cy5 = 64.0
        ry5 = b - cy5
        x0, y0 = at(c, cy5, ro, ry5, -148)
        M(r, t).L(l + 2, t).L(x0 - 1, y0 - 3).L(x0, y0).A(c, cy5, ro, ry5, -148, 150)
    elif ch in "69":
        cy6 = 63.0
        ry6 = b - cy6
        M(l, cy6).A(c, cy6, ro, ry6, 180, 540).Z()
        arc_from(c, t + ro, ro, ro, -42, -180).L(l, cy6)
    elif ch == "7":
        M(l, t).L(r, t).L(c - 4, b)
    elif ch == "8":
        M(l + 3, t + ryu).A(c, t + ryu, ro - 3, ryu, 180, 540).Z()
        M(l, m + ryl).A(c, m + ryl, ro, ryl, 180, 540).Z()
    elif ch == "+":
        M(l, m).L(r, m); M(c, m - 24).L(c, m + 24)
    elif ch == "-":
        M(l, m).L(r, m)
    elif ch == ".":
        dots.append((c, b - 1, _S + 0.5))
    elif ch == "?":
        arc_from(c, t + ro, ro, ro, -165, 60).L(c, 66)
        dots.append((c, b - 1, _S + 0.5))
    st = QPainterPathStroker()
    st.setWidth(SW)
    st.setCapStyle(Qt.FlatCap)
    st.setJoinStyle(Qt.RoundJoin)
    out = QPainterPath()
    out.setFillRule(Qt.WindingFill)
    for p in strokes:
        out = out.united(st.createStroke(p))
    for cx, cy, rr in dots:
        d = QPainterPath()
        d.addEllipse(QPointF(cx, cy), rr, rr)
        out = out.united(d)
    out = out.simplified()
    if ch == "9":                               # 6 turned half a turn
        tr = QTransform()
        tr.translate(W, 100)
        tr.rotate(180)
        out = tr.map(out)
    _V2[ch] = (W, out)
    return _V2[ch]


def width_v2(text: str, h: float, track: float = 0.14) -> float:
    ws = [_v2_glyph(ch)[0] for ch in text.upper()]
    return (sum(ws) / 100 + track * max(0, len(ws) - 1)) * h


def _d(p, ox, oy, k) -> str:
    _, _, _, QPainterPath, _, _ = _qt()
    out, i, n = [], 0, p.elementCount()
    while i < n:
        e = p.elementAt(i)
        X, Y = ox + e.x * k, oy + e.y * k
        if e.type == QPainterPath.ElementType.MoveToElement:
            if out:
                out.append("Z")
            out.append(f"M{f(X)} {f(Y)}")
            i += 1
        elif e.type == QPainterPath.ElementType.LineToElement:
            out.append(f"L{f(X)} {f(Y)}")
            i += 1
        else:
            c2, c3 = p.elementAt(i + 1), p.elementAt(i + 2)
            out.append(f"C{f(X)} {f(Y)} {f(ox + c2.x * k)} {f(oy + c2.y * k)} {f(ox + c3.x * k)} {f(oy + c3.y * k)}")
            i += 3
    if out:
        out.append("Z")
    return "".join(out)


def paths_v2(text: str, cx: float, cy: float, h: float, fill: str, maxw: float | None = None, track: float = 0.14) -> str:
    """The 2026-11-25 (IC2) centre-line capitals, kept for history: the text centred on (cx, cy), cap height h."""
    text = text.upper()
    w = width_v2(text, h, track)
    if maxw and w > maxw:
        h *= maxw / w
        w = maxw
    k = h / 100
    x, y0 = cx - w / 2, cy - h / 2
    out = []
    for ch in text:
        gw, p = _v2_glyph(ch)
        if not p.isEmpty():
            out.append(_d(p, x, y0, k))
        x += (gw / 100 + track) * h
    return f'<path d="{"".join(out)}" fill="{fill}" fill-rule="nonzero"/>' if out else ""


# ------------------------------------------------------------------------------------------------------------------
# v3 (round Answers XI2, 2026-11-25): the user on the v2 labels (pack IC2): "the problem is in the font … the 25 in the
# calendar is too weird. ICS looks weird. Zip is borderline weird". v2's stroked centre lines end in flat caps cut
# square to the stroke, so C/S/2/5 terminals are chopped at odd radial angles and A/M/V/Z feet slant. v3 uses the
# outlines of a professionally drawn typeface, Inter Bold (SIL OFL 1.1, fonts/OFL-Inter.txt), stored as path data in
# letters_inter.json (fonts/extract.py; no font needed at run time). Cap height 100, stem 20.5. Labels are capitals, set
# slightly condensed (XS) with a little extra tracking so 3–4 letters stay big on narrow tags.
XS = 0.9                      # horizontal scale of the Inter outlines (labels sit on narrow bands)
TRACK = 0.05                  # extra letter spacing, per cap height
_INTER = None


def _inter():
    global _INTER
    if _INTER is None:
        import json
        import os
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "letters_inter.json")) as fh:
            _INTER = json.load(fh)["glyphs"]
    return _INTER


def _g3(ch):
    G = _inter()
    return G.get(ch) or G["?"]


def width(text: str, h: float, track: float = TRACK) -> float:
    """Ink width of the text (first glyph's left edge to the last glyph's right edge) at cap height h."""
    text = text.upper()
    if not text.strip():
        return 0.0
    gs = [_g3(ch) for ch in text]
    total = sum(g["adv"] for g in gs[:-1]) - gs[0]["x0"] + gs[-1]["x1"]
    return (total * XS / 100 + track * (len(gs) - 1)) * h


_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def _place(d: str, ox: float, oy: float, kx: float, ky: float) -> str:
    """Scale/translate a glyph's path data (absolute M/L/C/Z with x,y pairs)."""
    out, xy = [], [0]

    def num(m):
        v = float(m.group(0))
        r = ox + v * kx if xy[0] % 2 == 0 else oy + v * ky
        xy[0] += 1
        return f(r)
    for seg in re.findall(r"[MLCZ][^MLCZ]*", d):
        xy[0] = 0
        out.append(seg[0] + _NUM.sub(num, seg[1:]))
    return "".join(out)


def paths(text: str, cx: float, cy: float, h: float, fill: str, maxw: float | None = None, track: float = TRACK) -> str:
    """The text centred on (cx, cy), cap height h (shrunk to fit maxw), as ONE filled path (v3: Inter Bold capitals)."""
    text = text.upper()
    w = width(text, h, track)
    if maxw and w > maxw:
        h *= maxw / w
        w = maxw
    k = h / 100
    gs = [_g3(ch) for ch in text]
    if not gs:
        return ""
    x = cx - w / 2 - gs[0]["x0"] * XS * k
    y0 = cy - h / 2
    out = []
    for g in gs:
        if g["d"]:
            out.append(_place(g["d"], x, y0, XS * k, k))
        x += (g["adv"] * XS / 100 + track) * h
    return f'<path d="{"".join(out)}" fill="{fill}" fill-rule="nonzero"/>' if out else ""


def label(text: str, cx: float, cy: float, h: float, fill: str, maxw: float, under: str = "") -> str:
    """The stampable label group (see module docstring). `under` = a 1-unit lower copy (pressed-in / printed look)."""
    inner = (paths(text, cx, cy + h * 0.07, h, under, maxw) if under else "") + paths(text, cx, cy, h, fill, maxw)
    return (f'<g data-pear-label="{text}" data-geom="{f(cx)},{f(cy)},{f(h)},{f(maxw)}" data-fill="{fill}" data-under="{under}">'
            f"{inner}</g>")


_RX = re.compile(r'<g data-pear-label="[^"]*" data-geom="([^"]*)" data-fill="([^"]*)" data-under="([^"]*)">.*?</g>', re.S)


def restamp(svg: str, text: str) -> str:
    def rep(m):
        cx, cy, h, maxw = (float(v) for v in m.group(1).split(","))
        return label(text, cx, cy, h, m.group(2), maxw, m.group(3))
    return _RX.sub(rep, svg)


def has_label(svg: str) -> bool:
    return bool(_RX.search(svg))
