"""Round 2 of the Skeuopear icons (2026-11-13): drawn as objects (skeuomorphic), after the user's review of round 1
("rough contours", "nothing skeuomorphic", "folders need movement, but elegant", "look at the Mountain Lion counterpart").

Rules kept here:
  * new drawings only (never traced); Mountain Lion's language: light from above, soft contact shadows, glossy rims,
    debossed emblems, materials (aluminium, glass, paper);
  * no SVG filters at all: QtSvg rasterises a filtered element at the document's own size, so a blurred shadow or glow
    came out soft and jagged when the icon was drawn bigger. Depth comes from gradients and stacked translucent shapes;
  * emblems are the same 24-grid glyphs as the symbolic icons (the user: "they do not look rough"), pressed into the
    material with one clean highlight edge instead of a doubled outline.
Every function returns a 128x128 SVG string.
"""
from __future__ import annotations
import math
from . import glyphs as GL

S = 128
_uid = [0]


def _id(p):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def svg(body: str, defs: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{S}" height="{S}" '
            f'viewBox="0 0 {S} {S}"><defs>{defs}</defs>{body}</svg>')


def lin(id_, stops, x1=0, y1=0, x2=0, y2=1, user=None):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>"
                 for o, c, *r in stops for a in [r[0] if r else None])
    u = ""
    if user:
        x1, y1, x2, y2 = user
        u = ' gradientUnits="userSpaceOnUse"'
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{st}</linearGradient>'


def rad(id_, stops, cx, cy, r, fx=None, fy=None, sy=1.0):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>"
                 for o, c, *rr in stops for a in [rr[0] if rr else None])
    tf = f' gradientTransform="translate(0 {cy}) scale(1 {sy}) translate(0 {-cy})"' if sy != 1 else ""
    f = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}"{f} gradientUnits="userSpaceOnUse"{tf}>{st}</radialGradient>'


def contact(cx=64, cy=114, rx=50, ry=7, op=0.55):
    """A soft shadow on the 'floor' under an object: an elliptical radial gradient, no filter."""
    i = _id("cs")
    return rad(i, [(0, "#000", op), (0.55, "#000", op * 0.45), (1, "#000", 0)], cx, cy, rx, sy=ry / rx), \
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{i})"/>'


def glyph(name, x, y, size, colour, width=2.0, extra="", fill_opacity=None):
    return GL.render(name, stroke=colour, width=width * size / 24, x=x, y=y, scale=size / 24, extra=extra,
                     fill_opacity=fill_opacity)


def deboss(name, x, y, size, dark, light, width=2.1, dark_op=0.85, light_op=0.55):
    """An emblem pressed into a surface: a light edge 1 px below (the lit lower lip of the groove), the groove on top."""
    return (glyph(name, x, y + 1.0, size, light, width, extra=f' opacity="{light_op}"')
            + glyph(name, x, y, size, dark, width, extra=f' opacity="{dark_op}"'))


def emboss(name, x, y, size, face, shade, width=2.1):
    """An emblem standing out of a surface (printed/raised): a dark edge below, the face on top."""
    return (glyph(name, x, y + 1.2, size, shade, width, extra=' opacity="0.45"')
            + glyph(name, x, y, size, face, width))


def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


# ====================================================================== folders
FOLDER_STYLES = {
    # back, back-dark, front top, front mid, front bottom, rim light, emblem groove, emblem lip
    "a": dict(back=("#79b5e6", "#4f8fcb"), front=("#b4dcfa", "#86c1ef", "#62a5e2"), lip="#e6f4ff", rim="#3f7fbd",
              groove="#3577b8", groove_lip="#d9efff", curve=0.0),
    "b": dict(back=("#83bdea", "#5897d0"), front=("#c0e2fb", "#90c7f1", "#6aaae3"), lip="#f0f8ff", rim="#4583c0",
              groove="#3a7dbd", groove_lip="#e2f2ff", curve=1.0),
    "c": dict(back=("#8b929b", "#5e656e"), front=("#b7bec6", "#959ca5", "#757c86"), lip="#e9edf1", rim="#4c535b",
              groove="#3e444b", groove_lip="#d8dde2", curve=0.0),
}


def _front_path(st, open_=False):
    """The front flap. A straight-topped flap, very slightly narrower at the bottom (the folder leans back a touch);
    style b gives its top edge one long gentle swell. Open: the flap tips forward a little (not a cartoon)."""
    if open_:
        return ("M9 61.5 Q9.4 57 14 57 L117 55 Q121.6 55 121 59.5 L114.6 107 Q114 112 109 112 H19 Q14 112 13.4 107 Z")
    if st["curve"]:
        top = "M11 49.5 Q11 45.5 15.5 45.3 C40 43.2 60 47.8 80 46.6 C95 45.8 104 43.6 112.5 43.8 Q117 43.9 117 48.4"
    else:
        top = "M11 49.5 Q11 45 15.5 45 H112.5 Q117 45 117 49.5"
    return top + " L114.5 106.5 Q114 112 108.5 112 H19.5 Q14 112 13.5 106.5 Z"


def folder(v, emblem=None, open_=False, badge=None):
    st = FOLDER_STYLES[v]
    d = []
    g_back, g_front, g_paper, g_lip = _id("fb"), _id("ff"), _id("fp"), _id("fl")
    d.append(lin(g_back, [(0, st["back"][0]), (1, st["back"][1])], user=(0, 22, 0, 112)))
    d.append(lin(g_front, [(0, st["front"][0]), (0.45, st["front"][1]), (1, st["front"][2])], user=(0, 45, 0, 112)))
    d.append(lin(g_paper, [(0, "#ffffff"), (1, "#e4e4e4")], user=(0, 30, 0, 60)))
    d.append(lin(g_lip, [(0, "#ffffff", 0.0), (0.5, "#ffffff", 0.9), (1, "#ffffff", 0.0)], 0, 0, 1, 0))
    cdef, cbody = contact(64, 112.5, 54, 5.5, 0.5)
    d.append(cdef)
    back = "M12 30.5 Q12 24 18.5 24 H44 Q48.5 24 51 27.5 L54.5 32 H109.5 Q116 32 116 38.5 V106 Q116 112 110 112 H18 Q12 112 12 106 Z"
    b = [cbody,
         f'<path d="{back}" fill="url(#{g_back})"/>',
         # the tab's lit top edge and the back's inner rim
         f'<path d="M18.5 25 H44 Q48 25 50.3 28.2 L53.8 33 H109.5" fill="none" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1"/>',
         f'<path d="{back}" fill="none" stroke="{st["rim"]}" stroke-opacity="0.55" stroke-width="1"/>']
    # sheets of paper standing inside (one slightly turned): what makes it read as a folder with things in it
    b.append(f'<g transform="rotate(-2.5 64 40)"><rect x="20" y="35" width="86" height="40" rx="1.5" fill="url(#{g_paper})" '
             f'stroke="#000" stroke-opacity="0.12"/></g>')
    b.append(f'<rect x="23" y="38.5" width="84" height="40" rx="1.5" fill="url(#{g_paper})" stroke="#000" stroke-opacity="0.12"/>')
    front = _front_path(st, open_)
    # the front's shadow on the paper (stacked translucent copies, no blur filter)
    for i, op in enumerate((0.10, 0.07, 0.04)):
        b.append(f'<path d="{front}" transform="translate(0 {-1.2 * (i + 1)})" fill="#0b2a4a" fill-opacity="{op}"/>')
    b.append(f'<path d="{front}" fill="url(#{g_front})"/>')
    # lit top lip of the flap and the darker fold at its bottom
    lip = front.split(" L")[0]
    b.append(f'<path d="{lip}" fill="none" stroke="{st["lip"]}" stroke-width="1.6" stroke-linecap="round" transform="translate(0 0.9)"/>')
    b.append(f'<path d="{front}" fill="none" stroke="{st["rim"]}" stroke-opacity="0.7" stroke-width="1"/>')
    b.append(f'<path d="M20 110.6 H108" stroke="{st["rim"]}" stroke-opacity="0.35" stroke-width="1"/>')
    # a faint broad sheen across the flap
    b.append(f'<path d="M16 50 H112 L111.4 60 Q64 66 16.6 60 Z" fill="#ffffff" fill-opacity="0.13"/>')
    if emblem:
        size = 42
        x, y = 64 - size / 2, (82 if not open_ else 84) - size / 2
        b.append(deboss(emblem, x, y, size, st["groove"], st["groove_lip"]))
    if badge:
        b.append(badge)
    return svg("".join(b), "".join(d))


# ====================================================================== trash
def _smooth(pts):
    """Closed Catmull-Rom curve through points, as cubic Beziers."""
    n = len(pts)
    out = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out += f" C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return out + "Z"


def _crumple(cx, cy, r, rot, tone="#f4f4ef"):
    """A crumpled ball of paper: a lumpy smooth outline, light from the top left, and a few soft facets (no lines)."""
    pts = []
    for i in range(9):
        a = 2 * math.pi * i / 9 + rot
        rr = r * (0.86 + 0.14 * math.sin(i * 2.3 + rot * 5))
        pts.append((cx + rr * math.cos(a), cy + rr * 0.9 * math.sin(a)))
    gi = _id("cr")
    defs = rad(gi, [(0, "#ffffff"), (0.55, tone), (1, "#a9a9a1")], cx - r * 0.35, cy - r * 0.45, r * 1.6)
    body = f'<path d="{_smooth(pts)}" fill="url(#{gi})" stroke="#8f8f88" stroke-opacity="0.8" stroke-width="0.6"/>'
    facets = ""
    for k, (da, op, col) in enumerate(((0.2, 0.16, "#7d7d76"), (2.4, 0.12, "#7d7d76"), (4.3, 0.5, "#ffffff"))):
        a = rot + da
        f = [(cx + r * 0.75 * math.cos(a), cy + r * 0.65 * math.sin(a)),
             (cx + r * 0.15 * math.cos(a + 1.2), cy + r * 0.15 * math.sin(a + 1.2)),
             (cx + r * 0.7 * math.cos(a + 1.0), cy + r * 0.6 * math.sin(a + 1.0))]
        facets += f'<path d="{_smooth(f)}" fill="{col}" fill-opacity="{op}"/>'
    return defs, body + facets


def trash(v, full=False):
    """a = see-through wire-mesh bin (the classic desk bin, drawn from scratch); b = brushed-steel bin with a rolled
    rim; c = frosted-glass bin."""
    d, b = [], []
    cdef, cbody = contact(64, 116, 36, 5, 0.55)
    d.append(cdef); b.append(cbody)
    top_y, bot_y, rt, rb = 26, 113, 36, 27          # rim centre y, base y, top radius, bottom radius
    ery = 9                                          # ellipse half-height of the rim (perspective)
    body = (f"M{64-rt} {top_y} L{64-rb} {bot_y-3} Q{64-rb} {bot_y+3} {64-rb+8} {bot_y+4.5} Q64 {bot_y+7} {64+rb-8} {bot_y+4.5} "
            f"Q{64+rb} {bot_y+3} {64+rb} {bot_y-3} L{64+rt} {top_y} Z")
    clip = _id("tc")
    d.append(f'<clipPath id="{clip}"><path d="{body}"/></clipPath>')
    inside = _id("ti")
    paper = []
    if full:
        for (x, y, r, rot) in ((45, 21, 15, 0.4), (80, 19, 14.5, 1.9), (63, 11, 15, 3.1), (64, 27, 12, 5.0)):
            pd, pb = _crumple(x, y, r, rot)
            d.append(pd); paper.append(pb)
    if v == "a":
        g_wire, g_in = _id("tw"), inside
        d.append(lin(g_in, [(0, "#2a2d31"), (1, "#5a5f66")], user=(0, top_y - ery, 0, top_y + ery)))
        d.append(lin(g_wire, [(0, "#f3f4f6"), (0.35, "#b9bdc3"), (0.65, "#8d929a"), (1, "#d7dade")], 0, 0, 1, 0))
        # the far wall seen through the mesh: darker
        b.append(f'<path d="{body}" fill="#1c1f23" fill-opacity="0.18"/>')
        mesh = []
        # vertical wires converge towards the base (a cone), drawn in perspective spacing
        for i in range(-12, 13):
            t = i / 12.5
            xs, xe = 64 + rt * math.sin(t * 1.35) / math.sin(1.35), 64 + rb * math.sin(t * 1.35) / math.sin(1.35)
            ys = top_y + ery * math.cos(t * 1.35) * 0.95
            mesh.append(f'<path d="M{xs:.2f} {ys:.2f} L{xe:.2f} {bot_y + 3 * math.cos(t*1.35):.2f}" stroke="url(#{g_wire})" '
                        f'stroke-width="1.1"/>')
        for k in range(1, 9):
            y = top_y + (bot_y - top_y) * k / 9
            r = rt + (rb - rt) * k / 9
            mesh.append(f'<path d="M{64-r:.1f} {y:.1f} A{r:.1f} {ery*0.8:.1f} 0 0 0 {64+r:.1f} {y:.1f}" fill="none" '
                        f'stroke="#c9ccd1" stroke-width="0.9" stroke-opacity="0.85"/>')
        b.append("".join(mesh))
        # base band and rim
        b.append(f'<path d="M{64-rb} {bot_y-4} Q64 {bot_y+5} {64+rb} {bot_y-4} L{64+rb} {bot_y-1} Q{64+rb} {bot_y+3} {64+rb-8} '
                 f'{bot_y+4.5} Q64 {bot_y+7} {64-rb+8} {bot_y+4.5} Q{64-rb} {bot_y+3} {64-rb} {bot_y-1}Z" fill="url(#{g_wire})"/>')
        rim_fill = g_wire
    elif v == "b":
        g_steel, g_in = _id("ts"), inside
        d.append(lin(g_in, [(0, "#1d1f22"), (1, "#4b5057")], user=(0, top_y - ery, 0, top_y + ery)))
        d.append(lin(g_steel, [(0, "#6f747b"), (0.18, "#d9dce0"), (0.32, "#f4f5f6"), (0.5, "#b4b8be"), (0.78, "#878c93"),
                               (0.92, "#c4c7cc"), (1, "#7a7f86")], 0, 0, 1, 0))
        b.append(f'<path d="{body}" fill="url(#{g_steel})"/>')
        # brushed grain: fine horizontal hairlines
        grain = ""
        for y in range(top_y + 4, bot_y - 3, 2):
            half = rt + (rb - rt) * (y - top_y) / (bot_y - 3 - top_y) - 1.2
            grain += f'<path d="M{64 - half:.1f} {y} H{64 + half:.1f}" stroke="#ffffff" stroke-opacity="{0.05 + 0.04 * (y % 3)}" stroke-width="0.5"/>'
        b.append(grain)
        # a pressed band near the base
        b.append(f'<path d="M{64-rb-1.5} {bot_y-12} Q64 {bot_y-4} {64+rb+1.5} {bot_y-12}" fill="none" stroke="#5c6168" stroke-width="1.4"/>')
        b.append(f'<path d="M{64-rb-1.5} {bot_y-10.8} Q64 {bot_y-2.8} {64+rb+1.5} {bot_y-10.8}" fill="none" stroke="#ffffff" stroke-opacity="0.5"/>')
        rim_fill = g_steel
    else:
        g_glass, g_in, g_edge = _id("tg"), inside, _id("te")
        d.append(lin(g_in, [(0, "#9fb2c2"), (1, "#dfe8ef")], user=(0, top_y - ery, 0, top_y + ery)))
        d.append(lin(g_glass, [(0, "#dbe7f0", 0.75), (0.2, "#ffffff", 0.55), (0.45, "#c9d7e2", 0.45), (0.8, "#aebfcd", 0.6),
                               (1, "#d9e4ec", 0.8)], 0, 0, 1, 0))
        d.append(lin(g_edge, [(0, "#ffffff", 0.9), (1, "#9fb3c4", 0.9)], user=(0, top_y, 0, bot_y)))
        b.append(f'<path d="{body}" fill="url(#{g_glass})" stroke="url(#{g_edge})" stroke-width="1.2"/>')
        # a long vertical reflection
        b.append(f'<path d="M{64-rt+9} {top_y+8} L{64-rb+7} {bot_y-6}" stroke="#ffffff" stroke-opacity="0.75" stroke-width="3" stroke-linecap="round"/>')
        b.append(f'<path d="M{64+rt-12} {top_y+10} L{64+rb-9} {bot_y-8}" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1.5" stroke-linecap="round"/>')
        rim_fill = g_edge
    # the opening: dark interior ellipse, paper sits in it, then the front half of the rim over the paper
    b.insert(1, f'<ellipse cx="64" cy="{top_y}" rx="{rt}" ry="{ery}" fill="url(#{inside})"/>')
    b.extend(paper)
    b.append(f'<ellipse cx="64" cy="{top_y}" rx="{rt}" ry="{ery}" fill="none" stroke="url(#{rim_fill})" stroke-width="3.2"/>')
    b.append(f'<path d="M{64-rt+1} {top_y+0.8} A{rt-1} {ery-0.8} 0 0 0 {64+rt-1} {top_y+0.8}" fill="none" stroke="#ffffff" '
             f'stroke-opacity="0.8" stroke-width="0.9"/>')
    b.append(f'<path d="M{64-rt-1.5} {top_y} A{rt+1.5} {ery+1.5} 0 0 0 {64+rt+1.5} {top_y}" fill="none" stroke="#000" '
             f'stroke-opacity="0.25" stroke-width="0.8"/>')
    return svg("".join(b), "".join(d))


# ====================================================================== solid objects (boxes, people, globes)
def box3d(x, y, w, h, dx, dy, face, top, side, rim="#4a4d52", r=3):
    """A box seen from slightly above-right: front face, top face and right side; gradients given as url ids."""
    return (f'<path d="M{x + r} {y} L{x + dx + r} {y - dy} H{x + w + dx} L{x + w} {y}Z" fill="url(#{top})"/>'
            f'<path d="M{x + w} {y} L{x + w + dx} {y - dy} V{y + h - dy - r} L{x + w} {y + h - r}Z" fill="url(#{side})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{face})" stroke="{rim}" stroke-opacity="0.6"/>'
            f'<path d="M{x + r} {y + 0.7} H{x + w - r}" stroke="#ffffff" stroke-opacity="0.7"/>')


def _metal_defs(tone=("#f2f3f5", "#c3c7cc", "#8f949b")):
    f, t, s = _id("mf"), _id("mt"), _id("ms")
    return (f, t, s), (lin(f, [(0, tone[0]), (0.5, tone[1]), (1, tone[2])]) + lin(t, [(0, "#ffffff"), (1, tone[1])])
                       + lin(s, [(0, tone[2]), (1, shade(tone[2], -0.35))], 0, 0, 1, 0))


def server(v):
    d, b = [], []
    cdef, cbody = contact(64, 116, 50, 5, 0.5)
    d.append(cdef); b.append(cbody)
    if v == "a":       # three rack units stacked
        (f, t, s), md = _metal_defs(); d.append(md)
        for i, y in enumerate((80, 56, 32)):
            b.append(box3d(14, y, 88, 22, 12, 8, f, t, s))
            b.append(f'<rect x="20" y="{y + 6}" width="38" height="10" rx="2" fill="#2b2e33"/>')
            for k in range(4):
                b.append(f'<rect x="{22 + k * 9}" y="{y + 8}" width="7" height="6" rx="1" fill="#55595f"/>')
            b.append(f'<circle cx="92" cy="{y + 11}" r="2.6" fill="{("#57d16b", "#57d16b", "#f0b429")[i]}"/>')
            b.append(f'<circle cx="91.3" cy="{y + 10.2}" r="0.9" fill="#ffffff" fill-opacity="0.8"/>')
            b.append(f'<path d="M66 {y + 8} H84 M66 {y + 12} H84" stroke="#6b7076" stroke-width="1.2"/>')
    elif v == "b":     # a tower with a perforated front
        (f, t, s), md = _metal_defs(("#e9eaec", "#b3b8be", "#7d838a")); d.append(md)
        b.append(box3d(34, 22, 48, 92, 14, 10, f, t, s))
        for row in range(14):
            for col in range(6):
                b.append(f'<circle cx="{42 + col * 6.4:.1f}" cy="{46 + row * 4.6:.1f}" r="1.3" fill="#3a3d42" fill-opacity="0.75"/>')
        b.append('<rect x="40" y="28" width="36" height="9" rx="2" fill="#2b2e33"/><circle cx="72" cy="32.5" r="2" fill="#57d16b"/>')
    else:              # a dark graphite server with a globe badge
        (f, t, s), md = _metal_defs(("#6d7279", "#4a4e54", "#2f3236")); d.append(md)
        b.append(box3d(12, 46, 92, 46, 14, 10, f, t, s, rim="#1d1f22"))
        for k in range(6):
            b.append(f'<rect x="{18 + k * 13}" y="54" width="10" height="30" rx="2" fill="#24272b" stroke="#ffffff" stroke-opacity="0.12"/>')
        b.append(globe(96, 92, 20))
    return svg("".join(b), "".join(d))


def globe(cx, cy, r):
    g, gl = _id("gb"), _id("gs")
    return (f'<defs>{rad(g, [(0, "#9fd6ff"), (0.6, "#3a8fe0"), (1, "#1b4f99")], cx - r * 0.35, cy - r * 0.4, r * 1.5)}'
            f'{lin(gl, [(0, "#ffffff", 0.85), (1, "#ffffff", 0)])}</defs>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{g})" stroke="#173f7a" stroke-width="1"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.45}" ry="{r}" fill="none" stroke="#ffffff" stroke-opacity="0.45"/>'
            f'<path d="M{cx - r} {cy} H{cx + r} M{cx - r * 0.87} {cy - r * 0.5} H{cx + r * 0.87} M{cx - r * 0.87} {cy + r * 0.5} H{cx + r * 0.87}" '
            f'stroke="#ffffff" stroke-opacity="0.4"/>'
            f'<ellipse cx="{cx}" cy="{cy - r * 0.48}" rx="{r * 0.68}" ry="{r * 0.42}" fill="url(#{gl})"/>')


def person(cx, cy, s, tone):
    """A glossy bust (head + shoulders) as one solid figure, lit from above."""
    g, h = _id("pb"), _id("ph")
    defs = (lin(g, [(0, shade(tone, 0.45)), (1, shade(tone, -0.3))], user=(0, cy, 0, cy + 30 * s))
            + rad(h, [(0, shade(tone, 0.6)), (1, shade(tone, -0.2))], cx - 4 * s, cy - 6 * s, 16 * s))
    return (f'<defs>{defs}</defs>'
            f'<path d="M{cx - 22 * s} {cy + 34 * s} Q{cx - 22 * s} {cy + 8 * s} {cx} {cy + 8 * s} Q{cx + 22 * s} {cy + 8 * s} '
            f'{cx + 22 * s} {cy + 34 * s} Z" fill="url(#{g})" stroke="{shade(tone, -0.5)}" stroke-opacity="0.5"/>'
            f'<circle cx="{cx}" cy="{cy - 6 * s}" r="{12 * s}" fill="url(#{h})" stroke="{shade(tone, -0.5)}" stroke-opacity="0.5"/>'
            f'<ellipse cx="{cx - 3 * s}" cy="{cy - 12 * s}" rx="{6 * s}" ry="{3.5 * s}" fill="#ffffff" fill-opacity="0.45"/>')


def workgroup(v):
    d, b = [], []
    cdef, cbody = contact(64, 114, 52, 6, 0.5)
    d.append(cdef); b.append(cbody)
    if v == "a":     # three people side by side, the middle one in front
        b += [person(38, 52, 1.05, "#8a9099"), person(90, 52, 1.05, "#8a9099"), person(64, 60, 1.25, "#4f93d8")]
    elif v == "b":   # two people in front of a globe
        b += [globe(64, 34, 24), person(38, 76, 0.95, "#c9cdd2"), person(90, 76, 0.95, "#4f93d8")]
    else:            # three screens joined to a hub
        (f, t, s), md = _metal_defs(); d.append(md)
        scr = _id("sc"); d.append(lin(scr, [(0, "#5fb0f0"), (1, "#1d5fae")]))
        for (x, y) in ((10, 20), (74, 20), (42, 66)):
            b.append(f'<path d="M64 62 L{x + 22} {y + 18}" stroke="#9aa0a7" stroke-width="3" stroke-linecap="round"/>')
        for (x, y) in ((10, 20), (74, 20), (42, 66)):
            b.append(f'<rect x="{x}" y="{y}" width="44" height="32" rx="3" fill="url(#{f})" stroke="#4a4d52" stroke-opacity="0.7"/>'
                     f'<rect x="{x + 3}" y="{y + 3}" width="38" height="24" rx="1" fill="url(#{scr})"/>'
                     f'<path d="M{x + 3} {y + 3} H{x + 41} V{y + 12} Q{x + 22} {y + 16} {x + 3} {y + 11}Z" fill="#ffffff" fill-opacity="0.2"/>')
        b.append(f'<circle cx="64" cy="58" r="7" fill="url(#{f})" stroke="#4a4d52"/>')
    return svg("".join(b), "".join(d))


# ====================================================================== documents
PAGE = "M28 8 H80 L104 32 V116 Q104 120 100 120 H28 Q24 120 24 116 V12 Q24 8 28 8Z"


def _page(defs, body, tint=None):
    g, f = _id("pg"), _id("pf")
    defs.append(lin(g, [(0, "#ffffff"), (0.7, "#f6f6f6"), (1, "#e6e6e6")], user=(0, 8, 0, 120)))
    defs.append(lin(f, [(0, "#ffffff"), (0.5, "#f0f0f0"), (1, "#c9c9c9")], 0, 0, 1, 1))
    cdef, cbody = contact(64, 120, 42, 3.5, 0.6)
    defs.append(cdef)
    body.append(cbody)
    body.append(f'<path d="{PAGE}" fill="url(#{g})" stroke="#000" stroke-opacity="0.28" stroke-width="1"/>')
    if tint:
        body.append(f'<path d="{PAGE}" fill="{tint}" fill-opacity="0.06"/>')
    # the dog-ear: its shadow on the page (stacked), then the folded corner
    for k, op in enumerate((0.10, 0.07, 0.04)):
        body.append(f'<path d="M80 {8 + k} V{29 + k} Q80 {33 + k} {84 + k * 0.5} {33 + k} H{104 - k}Z" fill="#000" fill-opacity="{op}"/>')
    body.append('<path d="M80 8 V28 Q80 32 84 32 H104Z" fill="url(#%s)" stroke="#000" stroke-opacity="0.22" stroke-linejoin="round"/>' % f)
    body.append('<path d="M29 9.2 H79.3" stroke="#ffffff"/>')


def _label(body, text, colour, y=110, size=12.5):
    if text:
        body.append(f'<text x="64" y="{y}" font-family="Lucida Grande, DejaVu Sans, sans-serif" font-size="{size}" font-weight="bold" '
                    f'letter-spacing="0.6" text-anchor="middle" fill="{colour}">{text}</text>')


def _jewel(defs, name, accent, cx, cy, size):
    """A glossy coloured emblem standing on the page: gradient-filled glyph strokes with a soft dark edge below."""
    g = _id("je")
    defs.append(lin(g, [(0, shade(accent, 0.15)), (1, shade(accent, -0.4))], user=(0, cy - size / 2, 0, cy + size / 2)))
    x, y = cx - size / 2, cy - size / 2
    return (glyph(name, x, y + 1.3, size, shade(accent, -0.55), 2.4, extra=' opacity="0.35"')
            + glyph(name, x, y, size, f"url(#{g})", 2.8, fill_opacity=1))


def _content(defs, body, kind, accent):
    """b: what the file holds, drawn on the page."""
    if kind == "photo":
        sky, hill = _id("sk"), _id("hl")
        defs.append(lin(sky, [(0, "#5aa7ea"), (1, "#cfe8fb")]) + lin(hill, [(0, "#7fc26b"), (1, "#3f8a3a")]))
        body.append(f'<rect x="33" y="38" width="62" height="48" fill="url(#{sky})" stroke="#000" stroke-opacity="0.25"/>'
                    f'<circle cx="80" cy="50" r="6" fill="#fff4c2"/>'
                    f'<path d="M33 86 V72 Q46 60 58 70 Q70 58 95 74 V86Z" fill="url(#{hill})"/>')
    elif kind == "wave":
        pts = " ".join(f"L{34 + i * 1.5:.1f} {62 - 18 * math.sin(i * 0.55) * math.sin(i * 0.11 + 0.3):.1f}" for i in range(42))
        body.append(f'<path d="M34 62 {pts}" fill="none" stroke="{accent}" stroke-width="2" stroke-linejoin="round"/>'
                    f'<path d="M34 62 H96" stroke="{accent}" stroke-opacity="0.3"/>')
    elif kind == "film":
        body.append('<rect x="33" y="38" width="62" height="48" rx="2" fill="#1e2024"/>')
        for k in range(7):
            body.append(f'<rect x="{36 + k * 8.6:.1f}" y="40.5" width="4.5" height="3.5" rx="0.8" fill="#e8e8e8"/>'
                        f'<rect x="{36 + k * 8.6:.1f}" y="80" width="4.5" height="3.5" rx="0.8" fill="#e8e8e8"/>')
        sky = _id("fs"); defs.append(lin(sky, [(0, shade(accent, 0.4)), (1, shade(accent, -0.3))]))
        body.append(f'<rect x="36" y="47" width="56" height="30" fill="url(#{sky})"/><path d="M58 54 L72 62 L58 70Z" fill="#fff" fill-opacity="0.9"/>')
    elif kind == "zip":
        body.append(f'<rect x="56" y="8.5" width="16" height="78" fill="{accent}" fill-opacity="0.25"/>')
        for k in range(10):
            y = 12 + k * 6
            body.append(f'<rect x="{57 if k % 2 else 64}" y="{y}" width="7" height="3.6" rx="1" fill="#9a9ea4" stroke="#5d6166" stroke-width="0.6"/>')
        body.append('<rect x="57" y="72" width="14" height="16" rx="3" fill="#b8bcc2" stroke="#5d6166"/><rect x="61" y="76" width="6" height="7" rx="1.5" fill="#5d6166"/>')
    elif kind == "code":
        cols = ("#c0392b", "#2d7dd2", "#3a9d5d", "#8a5ad8")
        for k in range(8):
            ind = (0, 6, 6, 12, 12, 6, 0, 0)[k]
            w = (34, 40, 28, 30, 22, 36, 18, 44)[k]
            body.append(f'<rect x="{34 + ind}" y="{38 + k * 7}" width="{w}" height="3.4" rx="1.7" fill="{cols[k % 4]}" fill-opacity="0.8"/>')
    else:  # lines of text
        for k in range(9):
            w = 60 if k % 4 != 3 else 38
            body.append(f'<rect x="34" y="{36 + k * 7}" width="{w}" height="2.6" rx="1.3" fill="#8c8c8c" fill-opacity="0.75"/>')


DOC_KIND = {"image": "photo", "layered-image": "photo", "vector-image": "photo", "audio": "wave", "video": "film", "archive": "zip",
            "html": "code", "shell-script": "code", "text": "lines", "rich-text": "lines", "log": "lines", "pdf": "lines"}


def document(v, part, label, emblem, accent):
    d, b = [], []
    _page(d, b, tint=accent if v == "c" else None)
    if v == "a":                       # a coloured jewel of the type on plain paper, the type under it
        b.append(_jewel(d, emblem, accent, 64, 62, 46))
        _label(b, label, "#6b6b6b", 108)
    elif v == "b":                     # what the file holds, drawn on the page
        kind = DOC_KIND.get(part)
        if kind:
            _content(d, b, kind, accent)
        else:
            b.append(_jewel(d, emblem, accent, 64, 60, 44))
        _label(b, label, shade(accent, -0.2), 106)
    else:                              # a coloured band across the foot with the type, the emblem pressed into paper
        b.append(deboss(emblem, 42, 36, 44, shade(accent, -0.1), "#ffffff", 2.3, 0.85, 0.9))
        band = _id("bd")
        d.append(lin(band, [(0, shade(accent, 0.25)), (1, shade(accent, -0.2))], user=(0, 92, 0, 114)))
        b.append(f'<path d="M24 92 H104 V114 H24Z" fill="url(#{band})"/><path d="M24 92.6 H104" stroke="#fff" stroke-opacity="0.45"/>')
        _label(b, label or "FILE", "#ffffff", 108, 12)
    return svg("".join(b), "".join(d))


# ====================================================================== devices
MAT = {  # face top/mid/bottom, rim
    "a": (("#f4f5f7", "#c8ccd1", "#9a9fa6"), "#5b5f65"),     # aluminium
    "b": (("#6c7178", "#464a50", "#2c2f33"), "#141517"),     # graphite
    "c": (("#ffffff", "#eef0f2", "#cfd3d8"), "#8d939a"),     # white polycarbonate
}


def _mat(d, v, vertical=True):
    (t, m, b_), rim = MAT[v]
    f, tp, sd = _id("df"), _id("dt"), _id("ds")
    d.append(lin(f, [(0, t), (0.5, m), (1, b_)]) + lin(tp, [(0, "#ffffff"), (1, m)]) + lin(sd, [(0, b_), (1, shade(b_, -0.35))], 0, 0, 1, 0))
    return f, tp, sd, rim


def _hdd(d, b, v, emblem=None, led=None, ext=False):
    f, tp, sd, rim = _mat(d, v)
    cdef, cbody = contact(62, 104, 50, 6, 0.5); d.append(cdef); b.append(cbody)
    # a slab seen from above-front: the big top face carries the platter / label
    b.append(f'<path d="M14 64 L36 34 H112 L96 64Z" fill="url(#{tp})" stroke="{rim}" stroke-opacity="0.6" stroke-linejoin="round"/>')
    b.append(f'<path d="M96 64 L112 34 V52 L96 84Z" fill="url(#{sd})"/>')
    b.append(f'<rect x="14" y="64" width="82" height="20" rx="2.5" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.6"/>')
    b.append('<path d="M16 64.8 H94" stroke="#fff" stroke-opacity="0.7"/>')
    if v == "a" and not ext and not emblem:     # a window onto the platter
        pl = _id("pl"); d.append(rad(pl, [(0, "#ffffff"), (0.5, "#c9ced6"), (0.8, "#9aa3ae"), (1, "#e6e9ee")], 62, 46, 22, sy=0.42))
        b.append(f'<ellipse cx="62" cy="49" rx="24" ry="10" fill="url(#{pl})" stroke="#6b717a" stroke-opacity="0.6"/>'
                 f'<ellipse cx="62" cy="49" rx="4" ry="1.8" fill="#80868f"/>'
                 '<path d="M86 41 L66 49" stroke="#5d636b" stroke-width="2.4" stroke-linecap="round"/><circle cx="86" cy="41" r="2.6" fill="#5d636b"/>')
    elif emblem:
        e, li = ("#5c6168", "#ffffff") if v != "b" else ("#1b1d20", "#8a9097")
        # pressed into the lid, laid flat on it: squashed to the lid's depth and leaned like its sides
        b.append(f'<g transform="translate(64 49) skewX(-36) scale(1.15 0.6) translate(-64 -49)">{deboss(emblem, 50, 35, 28, e, li, 2.4)}</g>')
    else:                         # a printed label on the lid
        b.append('<path d="M40 56 L50 42 H88 L78 56Z" fill="#ffffff" fill-opacity="0.75" stroke="#000" stroke-opacity="0.15"/>'
                 '<path d="M50 49.5 H76 M47 53 H70" stroke="#7a8088" stroke-width="1.2" transform="translate(0 0)"/>')
    for k in range(5):
        b.append(f'<rect x="{20 + k * 5}" y="72" width="3" height="5" rx="0.6" fill="#000" fill-opacity="0.25"/>')
    if led:
        b.append(f'<circle cx="88" cy="74" r="2.4" fill="{led}"/><circle cx="87.4" cy="73.3" r="0.8" fill="#fff" fill-opacity="0.8"/>')
    if ext:
        b.append(f'<path d="M96 80 Q108 92 116 98" fill="none" stroke="#3a3d42" stroke-width="3" stroke-linecap="round"/>')


def _monitor(d, b, v, x=10, y=12, w=108, h=72, stand=True, chin=14, bezel=5):
    f, tp, sd, rim = _mat(d, v)
    scr = _id("sc")
    d.append(lin(scr, [(0, "#7cc4f5"), (0.55, "#2f7fd0"), (1, "#173f7a")], user=(0, y, 0, y + h)))
    if stand:
        b.append(f'<path d="M54 {y + h} L50 {y + h + 22} H78 L74 {y + h}Z" fill="url(#{sd})"/>'
                 f'<ellipse cx="64" cy="{y + h + 23}" rx="24" ry="4" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.5"/>')
    b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.7"/>')
    b.append(f'<rect x="{x + bezel}" y="{y + bezel}" width="{w - 2 * bezel}" height="{h - bezel - chin}" rx="1" fill="url(#{scr})"/>')
    # a soft hill on the wallpaper and the glass's sheen
    b.append(f'<path d="M{x + 5} {y + h - 9} V{y + h - 22} Q{x + w * 0.35} {y + h - 40} {x + w - 5} {y + h - 18} V{y + h - 9}Z" '
             f'fill="#ffffff" fill-opacity="0.18"/>')
    b.append(f'<path d="M{x + 5} {y + 5} H{x + w - 5} L{x + 5} {y + h - 20}Z" fill="#ffffff" fill-opacity="0.12"/>')


def device(v, part):
    d, b = [], []
    if part in ("drive-harddisk", "drive-harddisk-system", "drive-harddisk-usb", "drive-external"):
        _hdd(d, b, v, emblem={"drive-harddisk-system": "pear", "drive-harddisk-usb": "usb"}.get(part),
             led="#57d16b" if part != "drive-harddisk" else None, ext=part == "drive-external")
        if part == "drive-external":
            b.append(f'<rect x="14" y="80" width="82" height="4" fill="{("#f39a2b", "#f39a2b", "#3b8fe0")[ "abc".index(v)]}" fill-opacity="0.85"/>')
    elif part in ("computer", "video-display"):
        cdef, cbody = contact(64, 118, 34, 4, 0.5); d.append(cdef); b.append(cbody)
        if part == "computer":  # an all-in-one: a deep chin with the power light
            _monitor(d, b, v, y=8, h=76, stand=True, chin=18)
            b.append('<circle cx="64" cy="75" r="2" fill="#ffffff" fill-opacity="0.85"/>')
        else:                   # a display: thin even bezel, nothing else
            _monitor(d, b, v, y=14, h=68, stand=True, chin=3, bezel=3)
    elif part == "laptop":
        cdef, cbody = contact(64, 112, 58, 5, 0.5); d.append(cdef); b.append(cbody)
        f, tp, sd, rim = _mat(d, v)
        _monitor(d, b, v, x=20, y=18, w=88, h=62, stand=False)
        b.append(f'<path d="M8 96 L20 80 H108 L120 96 Q120 102 114 102 H14 Q8 102 8 96Z" fill="url(#{tp})" stroke="{rim}" stroke-opacity="0.7"/>'
                 '<path d="M26 84 H102 L106 90 H22Z" fill="#000" fill-opacity="0.22"/><path d="M52 93 H76 L77 98 H51Z" fill="#000" fill-opacity="0.12"/>')
    elif part in ("drive-optical",):
        _hdd(d, b, v, emblem="disc", led="#57d16b")
        b.append('<rect x="22" y="68" width="66" height="3" rx="1.5" fill="#000" fill-opacity="0.45"/>')
    elif part == "media-optical":
        cdef, cbody = contact(64, 114, 46, 5, 0.45); d.append(cdef); b.append(cbody)
        base = {"a": ("#f1f3f6", "#b7bec8"), "b": ("#f6e7b0", "#c9a54b"), "c": ("#4d5d86", "#1f2b49")}[v]
        g = _id("cd"); d.append(rad(g, [(0, base[0]), (0.25, base[1]), (0.5, base[0]), (0.8, base[1]), (1, base[0])], 64, 62, 52))
        b.append(f'<circle cx="64" cy="62" r="52" fill="url(#{g})" stroke="#000" stroke-opacity="0.3"/>')
        for col, a0 in (("#ff7ab6", -0.6), ("#7ad7ff", 2.0), ("#ffe27a", 0.9)):   # iridescent sheens
            x1, y1 = 64 + 50 * math.cos(a0), 62 + 50 * math.sin(a0)
            x2, y2 = 64 + 50 * math.cos(a0 + 0.5), 62 + 50 * math.sin(a0 + 0.5)
            b.append(f'<path d="M64 62 L{x1:.1f} {y1:.1f} A50 50 0 0 1 {x2:.1f} {y2:.1f}Z" fill="{col}" fill-opacity="0.28"/>')
        b.append('<circle cx="64" cy="62" r="16" fill="#e9ecef" fill-opacity="0.9" stroke="#000" stroke-opacity="0.2"/>'
                 '<circle cx="64" cy="62" r="7" fill="#2b2b2b" stroke="#000" stroke-opacity="0.4"/>'
                 '<path d="M30 30 A48 48 0 0 1 64 14" stroke="#fff" stroke-opacity="0.7" stroke-width="2" fill="none"/>')
    elif part == "drive-removable":
        cdef, cbody = contact(64, 112, 40, 5, 0.5); d.append(cdef); b.append(cbody)
        f, tp, sd, rim = _mat(d, v)
        b.append('<g transform="rotate(-30 64 64)">'
                 '<rect x="52" y="8" width="24" height="26" rx="1.5" fill="#d9dcdf" stroke="#6b7076"/>'
                 '<rect x="57" y="13" width="5" height="5" fill="#4a4d52"/><rect x="66" y="13" width="5" height="5" fill="#4a4d52"/>'
                 f'<rect x="44" y="32" width="40" height="78" rx="9" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.7"/>'
                 '<rect x="47" y="35" width="10" height="72" rx="5" fill="#fff" fill-opacity="0.35"/>'
                 '<circle cx="64" cy="98" r="5" fill="none" stroke="#000" stroke-opacity="0.35" stroke-width="2"/></g>')
    elif part == "media-flash":
        cdef, cbody = contact(64, 116, 40, 4, 0.5); d.append(cdef); b.append(cbody)
        body, label = {"a": ("#2b2e33", "#3b8fe0"), "b": ("#1d1f22", "#e5534b"), "c": ("#f4f5f7", "#3fae5a")}[v]
        g = _id("sd"); d.append(lin(g, [(0, shade(body, 0.2)), (1, shade(body, -0.2))]))
        card = "M30 12 H82 L98 28 V110 Q98 114 94 114 H34 Q30 114 30 110Z"
        b.append(f'<path d="{card}" fill="url(#{g})" stroke="#000" stroke-opacity="0.45"/>')
        for k in range(6):
            b.append(f'<rect x="{38 + k * 8}" y="16" width="5" height="14" rx="1" fill="#d7b24a" stroke="#8a6d1f" stroke-width="0.6"/>')
        b.append(f'<rect x="36" y="48" width="56" height="54" rx="3" fill="{label}"/><path d="M36 51 Q64 46 92 51 V60 Q64 56 36 60Z" fill="#fff" fill-opacity="0.25"/>'
                 '<text x="64" y="84" font-family="DejaVu Sans, sans-serif" font-size="16" font-weight="bold" text-anchor="middle" fill="#fff">SD</text>'
                 '<path d="M30 40 H27 V56 H30" fill="none" stroke="#000" stroke-opacity="0.4"/>')
    else:
        return None
    return svg("".join(b), "".join(d))


DEVICES = ("computer", "laptop", "drive-external", "drive-harddisk", "drive-harddisk-system", "drive-harddisk-usb", "drive-optical",
           "drive-removable", "media-flash", "media-optical", "video-display")


# ====================================================================== alerts and buttons
def _symbol(kind, cx, cy, k=1.0):
    """Filled symbols (no strokes): error cross, exclamation, info, eject."""
    if kind == "error":
        bar = f'<rect x="{cx - 5 * k}" y="{cy - 24 * k}" width="{10 * k}" height="{48 * k}" rx="{5 * k}"/>'
        return f'<g transform="rotate(45 {cx} {cy})">{bar}</g><g transform="rotate(-45 {cx} {cy})">{bar}</g>'
    if kind == "warning":
        return (f'<path d="M{cx - 5.5 * k} {cy - 22 * k} Q{cx} {cy - 26 * k} {cx + 5.5 * k} {cy - 22 * k} L{cx + 3.5 * k} {cy + 6 * k} '
                f'Q{cx} {cy + 9 * k} {cx - 3.5 * k} {cy + 6 * k}Z"/><circle cx="{cx}" cy="{cy + 17 * k}" r="{5.5 * k}"/>')
    if kind == "info":
        return (f'<circle cx="{cx}" cy="{cy - 19 * k}" r="{6 * k}"/>'
                f'<path d="M{cx - 10 * k} {cy - 7 * k} H{cx + 5 * k} V{cy + 18 * k} H{cx + 9 * k} V{cy + 24 * k} H{cx - 10 * k} '
                f'V{cy + 18 * k} H{cx - 5 * k} V{cy - 1 * k} H{cx - 10 * k}Z"/>')
    if kind == "eject":
        return (f'<path d="M{cx} {cy - 22 * k} L{cx + 24 * k} {cy + 4 * k} Q{cx + 26 * k} {cy + 8 * k} {cx + 21 * k} {cy + 8 * k} '
                f'H{cx - 21 * k} Q{cx - 26 * k} {cy + 8 * k} {cx - 24 * k} {cy + 4 * k}Z"/>'
                f'<rect x="{cx - 23 * k}" y="{cy + 14 * k}" width="{46 * k}" height="{9 * k}" rx="{2.5 * k}"/>')
    return ""


def _shape(kind):
    if kind == "triangle":
        return "M57 14 Q64 3 71 14 L118 98 Q124 110 110 110 H18 Q4 110 10 98Z", 70
    if kind == "octagon":
        pts = [(64 + 54 * math.cos(math.pi / 8 + k * math.pi / 4), 62 + 54 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z", 62
    if kind == "rounded":
        return "M30 10 H98 Q118 10 118 30 V94 Q118 114 98 114 H30 Q10 114 10 94 V30 Q10 10 30 10Z", 62
    return "M64 8 A54 54 0 1 1 63.99 8Z", 62


def alert(v, part):
    kind, colour = {"dialog-error": ("error", "#e0453c"), "dialog-warning": ("warning", "#f2b01e"),
                    "dialog-information": ("info", "#2f86de"), "media-eject": ("eject", "#9aa0a7")}[part]
    shape = {("error", "b"): "octagon", ("warning", "a"): "triangle", ("warning", "b"): "rounded", ("info", "b"): "rounded",
             ("eject", "b"): "rounded"}.get((kind, v), "circle")
    path, cy = _shape(shape)
    d, b = [], []
    cdef, cbody = contact(64, 116, 46, 5, 0.5); d.append(cdef); b.append(cbody)
    g, gl = _id("al"), _id("ag")
    d.append(lin(g, [(0, shade(colour, 0.3)), (0.55, colour), (1, shade(colour, -0.35))], user=(0, 8, 0, 116)))
    d.append(lin(gl, [(0, "#ffffff", 0.75), (1, "#ffffff", 0.05)], user=(0, 10, 0, 60)))
    if v == "c":       # a brushed metal ring around the coloured face
        ring = _id("ar"); d.append(lin(ring, [(0, "#f4f5f7"), (0.5, "#a9aeb5"), (1, "#e6e8eb")]))
        b.append(f'<path d="{path}" fill="url(#{ring})" stroke="#5b5f65" stroke-opacity="0.7"/>')
        b.append(f'<path d="{path}" fill="url(#{g})" transform="translate(64 {cy}) scale(0.84) translate(-64 {-cy})"/>')
    else:
        b.append(f'<path d="{path}" fill="url(#{g})" stroke="{shade(colour, -0.5)}" stroke-opacity="0.8"/>')
        b.append(f'<path d="{path}" fill="none" stroke="#ffffff" stroke-opacity="0.35" transform="translate(64 {cy}) scale(0.97) translate(-64 {-cy})"/>')
    ink = "#ffffff" if kind != "warning" else "#3a2a00"
    k = 0.8 if shape == "triangle" else (1.15 if kind == "error" else 0.95)
    sy = cy + (8 if shape == "triangle" else 0)
    b.append(f'<g fill="#000" fill-opacity="0.3" transform="translate(0 1.6)">{_symbol(kind, 64, sy, k)}</g>')
    b.append(f'<g fill="{ink}">{_symbol(kind, 64, sy, k)}</g>')
    # glossy upper half (a, b) / soft sheen (c)
    if shape == "triangle":
        b.append(f'<path d="M58.5 16 Q64 8 69.5 16 L92 56 Q64 64 36 56Z" fill="url(#{gl})"/>')
    else:
        b.append(f'<ellipse cx="64" cy="{cy - 26}" rx="{38 if v != "c" else 32}" ry="22" fill="url(#{gl})"/>')
    return svg("".join(b), "".join(d))


# ====================================================================== round-2 parts (Skeuopear)
FOLDER_EMBLEMS = {"folder": None, "folder-open": "open", "folder-applications": "grid", "folder-burn": "flame",
                  "folder-desktop": "monitor", "folder-development": "code", "folder-documents": "page-lines",
                  "folder-download": "download", "folder-locked": "lock", "folder-music": "note", "folder-network": "globe",
                  "folder-pictures": "camera", "folder-publicshare": "share", "folder-remote": "cloud",
                  "folder-saved-search": "magnifier", "folder-smart": "gear", "folder-templates": "ruler", "folder-videos": "film",
                  "user-home": "house"}
VARIANTS = {"places": {"a": "Blue 10.8", "b": "Blue, swelled lip", "c": "Graphite"},
            "apps": {"a": "Aluminium & colour", "b": "Graphite", "c": "White"},
            "actions": {"a": "Glossy", "b": "Glossy sign plates", "c": "Metal ring"},
            "devices": {"a": "Aluminium", "b": "Graphite", "c": "White"},
            "mimetypes": {"a": "Jewel on paper", "b": "Shows its contents", "c": "Colour band"}}
APPS = {}   # filled from make.APPS (part -> accent) by make.round2
DOCS = {}   # filled from make.DOCS (part -> label, glyph, accent) by make.round2


def round2(part: str, v: str) -> str | None:
    """The round-2 drawing of a part in variant v, or None when this part has no round-2 drawing yet."""
    if part in FOLDER_EMBLEMS:
        e = FOLDER_EMBLEMS[part]
        return folder(v, None if e in (None, "open") else e, open_=e == "open")
    if part in ("trash", "trash-full"):
        return trash(v, full=part == "trash-full")
    if part == "network-server":
        return server(v)
    if part == "network-workgroup":
        return workgroup(v)
    if part in APPS:
        from . import skeuo_apps
        return skeuo_apps.app(v, part, APPS[part])
    if part in ("dialog-error", "dialog-warning", "dialog-information", "media-eject"):
        return alert(v, part)
    if part in DEVICES:
        return device(v, part)
    if part in DOCS:
        label, emblem, accent = DOCS[part]
        return document(v, part, label, emblem, accent)
    return None
