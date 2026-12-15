"""Round 2 app and preference icons for Skeuopear: each one a free-standing object, as Mountain Lion draws its apps
and System Preferences panes (a calculator, a lifebuoy, a magnifying glass ...), new drawings only.
Variants: a = aluminium and colour, b = graphite, c = white. No SVG filters (see skeuo.py)."""
from __future__ import annotations
import math
from .skeuo import (svg, lin, rad, contact, shade, glyph, deboss, _id, _mat, _monitor, box3d, globe, person, MAT, _smooth)


def _rr(x, y, w, h, r, fill, stroke="#000", sop=0.35, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-opacity="{sop}"{extra}/>'


def _gloss(x, y, w, h, r, op=0.35):
    g = _id("gs")
    return (f'<defs>{lin(g, [(0, "#ffffff", op), (1, "#ffffff", 0)])}</defs>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{g})"/>')


def _grad(d, a, b_, vertical=True):
    g = _id("g")
    d.append(lin(g, [(0, a), (1, b_)], 0, 0, 0 if vertical else 1, 1 if vertical else 0))
    return f"url(#{g})"


def calculator(d, b, v, acc):
    f, tp, sd, rim = _mat(d, v)
    body = {"a": ("#4a4e55", "#2b2e33"), "b": ("#3a3d42", "#1d1f22"), "c": ("#fbfbfb", "#d9dce0")}[v]
    b.append(_rr(24, 8, 80, 108, 10, _grad(d, *body), rim, 0.8))
    b.append(_rr(31, 15, 66, 24, 4, _grad(d, "#c9d6c1", "#a9b8a0"), "#000", 0.5))
    b.append('<text x="92" y="34" font-family="DejaVu Sans Mono, monospace" font-size="17" text-anchor="end" fill="#2c3a28">3.14</text>')
    for r in range(4):
        for c in range(4):
            col = acc if c == 3 else ("#d9dce0" if v != "b" else "#6c7178")
            if v == "c" and c != 3:
                col = "#eef0f2"
            x, y = 31 + c * 17, 46 + r * 17
            b.append(_rr(x, y, 14, 13, 3, _grad(d, shade(col, 0.25), shade(col, -0.2)), "#000", 0.45))
            b.append(f'<path d="M{x + 2} {y + 1.2} H{x + 12}" stroke="#fff" stroke-opacity="0.6"/>')
    b.append(_gloss(24, 8, 80, 40, 10, 0.18))


def box(d, b, v, acc):
    card = {"a": ("#d9b07a", "#b5834a", "#8a5f2e"), "b": ("#9a8c7a", "#6f6455", "#4b4339"), "c": ("#ece3d4", "#cbbca4", "#a3937a")}[v]
    t, s = _id("bt"), _id("bs")
    d.append(lin(t, [(0, shade(card[0], 0.2)), (1, card[0])]) + lin(s, [(0, card[2]), (1, shade(card[2], -0.2))], 0, 0, 1, 0))
    ff = _grad(d, card[1], shade(card[1], -0.15))
    d.append(lin(ff[5:-1] + "x", [(0, card[1]), (1, card[1])]))
    b.append(box3d(16, 46, 76, 62, 20, 22, ff[5:-1], t, s, rim="#4a3520"))
    b.append('<path d="M16 46 L36 24 H112 L92 46Z" fill="none"/>')
    b.append(f'<path d="M44 24.5 L24 46 V60 H40 V46 L60 24.5Z" fill="#c9a96b" fill-opacity="0.85"/>')  # tape on the lid
    for k in range(7):     # a zipper run across the front (the archive's own sign)
        b.append(f'<rect x="{50 + (k % 2) * 3}" y="{52 + k * 7}" width="5" height="3.4" rx="0.8" fill="#9aa0a7" stroke="#4d5157" stroke-width="0.6"/>')
    b.append('<rect x="48" y="100" width="12" height="6" rx="2" fill="#c3c7cc" stroke="#4d5157"/>')


def pear_tile(d, b, v, acc):
    colours = {"a": ("#5aa9f0", "#1f63b8"), "b": ("#7b828b", "#3a3e44"), "c": ("#ffffff", "#d5dae0")}[v]
    b.append(_rr(10, 10, 108, 108, 24, _grad(d, *colours), "#000", 0.4))
    b.append(f'<path d="M64 10 V118 H34 Q10 118 10 94 V34 Q10 10 34 10Z" fill="#ffffff" fill-opacity="{0.22 if v != "c" else 0}"/>')
    ink = "#ffffff" if v != "c" else "#3d8ee0"
    b.append(f'<g transform="translate(0 2)" opacity="0.25">{glyph("pear", 20, 22, 88, "#000", 2.0)}</g>')
    b.append(glyph("pear", 20, 22, 88, ink, 2.0))
    b.append(_gloss(10, 10, 108, 50, 24, 0.3))


def lifebuoy(d, b, v, acc):
    red = {"a": "#e04a3f", "b": "#e04a3f", "c": "#f08a24"}[v]
    white = "#f7f7f7" if v != "b" else "#c9ccd1"
    for k in range(4):
        a0 = k * math.pi / 2 - math.pi / 4
        col = red if k % 2 == 0 else white
        x1, y1 = 64 + 52 * math.cos(a0), 62 + 52 * math.sin(a0)
        x2, y2 = 64 + 52 * math.cos(a0 + math.pi / 2), 62 + 52 * math.sin(a0 + math.pi / 2)
        x3, y3 = 64 + 26 * math.cos(a0 + math.pi / 2), 62 + 26 * math.sin(a0 + math.pi / 2)
        x4, y4 = 64 + 26 * math.cos(a0), 62 + 26 * math.sin(a0)
        b.append(f'<path d="M{x1:.2f} {y1:.2f} A52 52 0 0 1 {x2:.2f} {y2:.2f} L{x3:.2f} {y3:.2f} A26 26 0 0 0 {x4:.2f} {y4:.2f}Z" fill="{col}"/>')
    sh = _id("lb")
    d.append(rad(sh, [(0, "#000", 0.0), (0.55, "#000", 0.0), (0.75, "#000", 0.0), (1, "#000", 0.35)], 64, 62, 52))
    b.append(f'<circle cx="64" cy="62" r="52" fill="url(#{sh})"/>')
    b.append('<circle cx="64" cy="62" r="52" fill="none" stroke="#000" stroke-opacity="0.35"/><circle cx="64" cy="62" r="26" fill="none" stroke="#000" stroke-opacity="0.35"/>')
    b.append('<path d="M24 40 A46 46 0 0 1 64 14" fill="none" stroke="#fff" stroke-opacity="0.6" stroke-width="4" stroke-linecap="round"/>')
    b.append('<circle cx="64" cy="62" r="39" fill="none" stroke="#e8dcc0" stroke-width="2.4" stroke-dasharray="10 31"/>')


def chip(d, b, v, acc):
    board = {"a": ("#2f8f5b", "#1d5e3a"), "b": ("#3a3d42", "#202225"), "c": ("#e9ecef", "#c3c8ce")}[v]
    b.append(_rr(10, 14, 108, 100, 8, _grad(d, *board), "#000", 0.45))
    for k in range(9):
        b.append(f'<path d="M{20 + k * 11} 24 V36 M{20 + k * 11} 92 V104" stroke="#d6b44f" stroke-width="2"/>')
    b.append(_rr(30, 34, 68, 60, 4, _grad(d, "#5c6168", "#2b2e33"), "#000", 0.6))
    b.append(_rr(38, 42, 52, 44, 3, _grad(d, "#e8eaed", "#9fa5ad"), "#000", 0.3))
    b.append('<text x="64" y="70" font-family="DejaVu Sans, sans-serif" font-size="13" font-weight="bold" text-anchor="middle" fill="#4a4e55">INFO</text>')
    b.append(_gloss(10, 14, 108, 40, 8, 0.15))


def terminal(d, b, v, acc):
    f, tp, sd, rim = _mat(d, v)
    b.append(_rr(10, 16, 108, 92, 9, f"url(#{f})", rim, 0.7))
    b.append(_rr(17, 23, 94, 76, 4, _grad(d, "#2b2f35", "#0e1013"), "#000", 0.7))
    ink = {"a": "#ffffff", "b": "#7cf09a", "c": "#ffffff"}[v]
    b.append(f'<text x="24" y="56" font-family="DejaVu Sans Mono, monospace" font-size="24" font-weight="bold" fill="{ink}">&gt;_</text>')
    b.append('<path d="M17 23 H111 V48 Q64 58 17 46Z" fill="#fff" fill-opacity="0.10"/>')


def keys(d, b, v, acc):
    metal = {"a": ("#f2d27a", "#b8902f"), "b": ("#c9ccd1", "#7d838a"), "c": ("#e9ecef", "#a9aeb5")}[v]
    g = _grad(d, *metal)
    b.append('<circle cx="40" cy="36" r="20" fill="none" stroke="#9aa0a7" stroke-width="4"/>')
    for rot, col in ((-20, g), (25, _grad(d, "#e9ecef", "#9aa0a7"))):
        b.append(f'<g transform="rotate({rot} 52 50)"><circle cx="52" cy="50" r="14" fill="{col}" stroke="#000" stroke-opacity="0.4"/>'
                 f'<circle cx="52" cy="50" r="4.5" fill="#2b2b2b" fill-opacity="0.7"/>'
                 f'<path d="M64 46 H112 V50 H108 V58 H102 V50 H96 V56 H90 V54 H64Z" fill="{col}" stroke="#000" stroke-opacity="0.4"/></g>')


def pen_page(d, b, v, acc):
    b.append(f'<path d="M22 12 H90 L104 26 V116 H22Z" fill="{_grad(d, "#ffffff", "#e9e9e9")}" stroke="#000" stroke-opacity="0.3"/>')
    for k in range(9):
        b.append(f'<path d="M30 {34 + k * 8} H{90 if k % 3 != 2 else 70}" stroke="#a6b8d6" stroke-width="1.2"/>')
    barrel = {"a": ("#2f5fa8", "#132c55"), "b": ("#3a3d42", "#141517"), "c": ("#c0392b", "#6b1a12")}[v]
    b.append(f'<g transform="rotate(40 74 70)"><rect x="64" y="10" width="18" height="70" rx="8" fill="{_grad(d, *barrel, vertical=False)}"/>'
             f'<rect x="64" y="56" width="18" height="6" fill="#d6b44f"/>'
             f'<path d="M66 80 H80 L73 104Z" fill="{_grad(d, "#f2d27a", "#a8822b", vertical=False)}"/><path d="M73 90 V103" stroke="#5a4510"/>'
             f'<rect x="67" y="14" width="4" height="60" rx="2" fill="#fff" fill-opacity="0.35"/></g>')


def clipboard(d, b, v, acc):
    board = {"a": ("#c69a62", "#8f6534"), "b": ("#5c6168", "#2f3236"), "c": ("#f4f5f7", "#c9ced4")}[v]
    b.append(_rr(20, 14, 88, 104, 7, _grad(d, *board), "#000", 0.45))
    b.append(_rr(28, 26, 72, 86, 2, _grad(d, "#ffffff", "#ececec"), "#000", 0.2))
    for k in range(8):
        col = "#e0a32a" if k == 3 else ("#d0473f" if k == 6 else "#8c8c8c")
        b.append(f'<rect x="34" y="{36 + k * 9}" width="{56 if k % 2 else 44}" height="3" rx="1.5" fill="{col}"/>')
    b.append(_rr(46, 8, 36, 14, 4, _grad(d, "#f4f5f7", "#9aa0a7"), "#000", 0.5))


def remote(d, b, v, acc):
    cdef, cbody = contact(64, 118, 34, 4, 0.5); d.append(cdef); b.append(cbody)
    _monitor(d, b, v, y=12, h=74, stand=True, chin=6, bezel=5)
    b.append('<path d="M58 34 V72 L67 63 L73 77 L79 74 L73 61 H85Z" fill="#fff" stroke="#000" stroke-opacity="0.7" stroke-linejoin="round"/>')


def pie(d, b, v, acc):
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<circle cx="64" cy="62" r="52" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.7"/>')
    cols = ("#3fae5a", "#3b8fe0", "#f0b429", "#e5534b")
    a0 = -math.pi / 2
    for frac, col in zip((0.42, 0.28, 0.18, 0.12), cols):
        a1 = a0 + frac * 2 * math.pi
        large = 1 if frac > 0.5 else 0
        x0, y0 = 64 + 42 * math.cos(a0), 62 + 42 * math.sin(a0)
        x1, y1 = 64 + 42 * math.cos(a1), 62 + 42 * math.sin(a1)
        b.append(f'<path d="M64 62 L{x0:.2f} {y0:.2f} A42 42 0 {large} 1 {x1:.2f} {y1:.2f}Z" fill="{_grad(d, shade(col, 0.25), shade(col, -0.25))}" '
                 f'stroke="#fff" stroke-opacity="0.8" stroke-width="1.2"/>')
        a0 = a1
    b.append('<circle cx="64" cy="62" r="8" fill="#d9dce0" stroke="#000" stroke-opacity="0.4"/>')
    b.append('<ellipse cx="64" cy="36" rx="38" ry="18" fill="#fff" fill-opacity="0.22"/>')


def graph_monitor(d, b, v, acc):
    cdef, cbody = contact(64, 118, 34, 4, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<path d="M54 86 L50 108 H78 L74 86Z" fill="url(#{sd})"/><ellipse cx="64" cy="109" rx="24" ry="4" fill="url(#{f})"/>')
    b.append(_rr(10, 14, 108, 74, 5, f"url(#{f})", rim, 0.7))
    b.append(_rr(15, 19, 98, 62, 2, "#0d1a12", "#000", 0.6))
    for k in range(1, 6):
        b.append(f'<path d="M15 {19 + k * 10.3:.1f} H113" stroke="#2f9c63" stroke-opacity="0.25"/>')
    pts = "M16 66 L28 60 L36 64 L46 40 L54 56 L62 50 L70 30 L80 58 L90 48 L100 52 L112 36"
    b.append(f'<path d="{pts}" fill="none" stroke="#5cf28c" stroke-width="2.4" stroke-linejoin="round"/>')


def scanner(d, b, v, acc):
    cdef, cbody = contact(62, 106, 54, 6, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<path d="M10 70 L34 40 H118 L96 70Z" fill="url(#{tp})" stroke="{rim}" stroke-opacity="0.6"/>')
    b.append(f'<path d="M96 70 L118 40 V58 L96 92Z" fill="url(#{sd})"/>')
    b.append(_rr(10, 70, 86, 22, 3, f"url(#{f})", rim, 0.6))
    b.append('<path d="M24 66 L42 44 H108 L90 66Z" fill="#1d2a36" fill-opacity="0.85"/>')
    b.append('<path d="M60 66 L78 44 H82 L64 66Z" fill="#7cf0b0" fill-opacity="0.9"/>')
    b.append('<path d="M24 66 L42 44 H70 L36 66Z" fill="#fff" fill-opacity="0.12"/>')
    b.append('<circle cx="86" cy="81" r="2.4" fill="#57d16b"/>')


def camera(d, b, v, acc):
    cdef, cbody = contact(64, 108, 50, 5, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append(_rr(12, 34, 104, 68, 10, f"url(#{f})", rim, 0.7))
    b.append(_rr(22, 26, 26, 12, 3, f"url(#{f})", rim, 0.6))
    b.append(_rr(12, 46, 104, 12, 0, "#2b2e33", "#000", 0) if v != "b" else "")
    lens = _id("le")
    d.append(rad(lens, [(0, "#6fa8dc"), (0.35, "#1b2f4a"), (0.8, "#0b0f14"), (1, "#3a3d42")], 58, 62, 26))
    b.append('<circle cx="64" cy="68" r="28" fill="#c9ccd1" stroke="#000" stroke-opacity="0.5"/>')
    b.append(f'<circle cx="64" cy="68" r="22" fill="url(#{lens})"/><ellipse cx="57" cy="59" rx="7" ry="4" fill="#fff" fill-opacity="0.55"/>')
    b.append('<circle cx="102" cy="44" r="4" fill="#e5534b"/>')


def access(d, b, v, acc):
    col = {"a": acc, "b": "#4a4e55", "c": "#ffffff"}[v]
    b.append(f'<circle cx="64" cy="62" r="52" fill="{_grad(d, shade(col, 0.25), shade(col, -0.25))}" stroke="#000" stroke-opacity="0.4"/>')
    ink = "#ffffff" if v != "c" else acc
    b.append(f'<g fill="{ink}"><circle cx="64" cy="30" r="8"/><path d="M30 42 Q64 50 98 42 L99 49 Q82 54 74 55 V74 L84 102 L76 105 L64 78 L52 105 L44 102 L54 74 V55 Q46 54 29 49Z"/></g>')
    b.append('<ellipse cx="64" cy="34" rx="38" ry="20" fill="#fff" fill-opacity="0.2"/>')


def display(d, b, v, acc):
    cdef, cbody = contact(64, 118, 34, 4, 0.5); d.append(cdef); b.append(cbody)
    _monitor(d, b, v, y=14, h=70, stand=True, chin=4, bezel=4)


def keyboard(d, b, v, acc):
    cdef, cbody = contact(64, 104, 58, 5, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<path d="M6 92 L22 44 H106 L122 92 Q122 98 116 98 H12 Q6 98 6 92Z" fill="url(#{tp})" stroke="{rim}" stroke-opacity="0.7"/>')
    key = "#2b2e33" if v != "c" else "#ffffff"
    for r in range(4):
        y = 50 + r * 10.5
        x0, x1 = 24 - r * 3.4, 104 + r * 3.4
        n = 11
        w = (x1 - x0) / n
        for c in range(n):
            b.append(f'<rect x="{x0 + c * w + 0.8:.1f}" y="{y}" width="{w - 1.6:.1f}" height="8" rx="1.5" fill="{key}" stroke="#000" stroke-opacity="0.3"/>')
    b.append(f'<rect x="38" y="{50 + 4 * 10.5}" width="52" height="7" rx="1.5" fill="{key}" stroke="#000" stroke-opacity="0.3"/>')


def flag(d, b, v, acc):
    cols = {"a": ("#3b8fe0", "#ffffff"), "b": ("#5c6168", "#d9dce0"), "c": ("#e5534b", "#ffffff")}[v]
    b.append(f'<rect x="20" y="10" width="5" height="108" rx="2.5" fill="{_grad(d, "#e9ecef", "#7d838a", vertical=False)}"/><circle cx="22.5" cy="10" r="5" fill="#d6b44f"/>')
    wave = "M25 18 C45 10 60 26 80 18 C92 13 102 14 112 18 V70 C102 66 92 65 80 70 C60 78 45 62 25 70Z"
    b.append(f'<path d="{wave}" fill="{_grad(d, shade(cols[0], 0.2), shade(cols[0], -0.25))}" stroke="#000" stroke-opacity="0.3"/>')
    b.append(f'<path d="M25 36 C45 28 60 44 80 36 C92 31 102 32 112 36 V48 C102 44 92 43 80 48 C60 56 45 40 25 48Z" fill="{cols[1]}" fill-opacity="0.9"/>')
    b.append('<path d="M25 18 C45 10 60 26 80 18 V30 C60 38 45 22 25 30Z" fill="#fff" fill-opacity="0.18"/>')


def mouse(d, b, v, acc):
    cdef, cbody = contact(64, 114, 34, 5, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    shape = "M64 10 C88 10 96 30 96 58 C96 94 84 114 64 114 C44 114 32 94 32 58 C32 30 40 10 64 10Z"
    b.append(f'<path d="{shape}" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.7"/>')
    b.append('<path d="M64 12 V46" stroke="#000" stroke-opacity="0.3"/><path d="M40 30 C44 16 56 13 64 13" stroke="#fff" stroke-opacity="0.8" stroke-width="2" fill="none"/>')
    b.append('<rect x="61" y="22" width="6" height="14" rx="3" fill="#5c6168"/>')


def notes(d, b, v, acc):
    panel = {"a": ("#f4f5f7", "#d0d4da"), "b": ("#5c6168", "#3a3d42"), "c": ("#ffffff", "#e9ecef")}[v]
    for k, y in enumerate((70, 46, 22)):
        b.append(_rr(14 + k * 3, y, 100 - k * 6, 34, 7, _grad(d, *panel), "#000", 0.4))
        b.append(_rr(22 + k * 3, y + 8, 18, 18, 4, _grad(d, "#5aa9f0", "#1f63b8"), "#000", 0.3))
        b.append(f'<rect x="{46 + k * 3}" y="{y + 10}" width="44" height="4" rx="2" fill="#8c8c8c"/><rect x="{46 + k * 3}" y="{y + 19}" width="30" height="3" rx="1.5" fill="#b0b0b0"/>')
    b.append('<circle cx="104" cy="22" r="11" fill="#e5534b" stroke="#fff" stroke-width="2"/><text x="104" y="27" font-family="DejaVu Sans, sans-serif" font-size="13" font-weight="bold" text-anchor="middle" fill="#fff">3</text>')


def magnifier(d, b, v, acc):
    handle = {"a": ("#3a3d42", "#141517"), "b": ("#3a3d42", "#141517"), "c": ("#8a5a2e", "#4b2e14")}[v]
    b.append(f'<g transform="rotate(45 86 86)"><rect x="78" y="70" width="16" height="50" rx="7" fill="{_grad(d, *handle, vertical=False)}"/>'
             f'<rect x="80" y="62" width="12" height="12" fill="#9aa0a7"/></g>')
    ring = _grad(d, "#f4f5f7", "#8d939a")
    lens = _id("ln")
    d.append(rad(lens, [(0, "#ffffff", 0.55), (0.7, "#cfe6f7", 0.35), (1, "#7fa8c9", 0.55)], 46, 46, 36))
    b.append(f'<circle cx="52" cy="52" r="38" fill="url(#{lens})" stroke="{ring}" stroke-width="9"/>')
    b.append('<circle cx="52" cy="52" r="42.5" fill="none" stroke="#000" stroke-opacity="0.35"/><path d="M28 40 A26 26 0 0 1 46 26" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none" stroke-opacity="0.85"/>')


def speaker(d, b, v, acc):
    f, tp, sd, rim = _mat(d, v)
    b.append(_rr(24, 8, 80, 112, 10, f"url(#{f})", rim, 0.7))
    for cy, r in ((40, 14), (84, 24)):
        cone = _id("cn")
        d.append(rad(cone, [(0, "#9aa0a7"), (0.3, "#2b2e33"), (0.85, "#4a4e55"), (1, "#1b1d20")], 64, cy - 3, r))
        b.append(f'<circle cx="64" cy="{cy}" r="{r + 3}" fill="#c9ccd1" stroke="#000" stroke-opacity="0.4"/><circle cx="64" cy="{cy}" r="{r}" fill="url(#{cone})"/>')
    b.append(_gloss(24, 8, 80, 30, 10, 0.25))


def palette(d, b, v, acc):
    wood = {"a": ("#e2b77d", "#b07a3a"), "b": ("#6f6455", "#4b4339"), "c": ("#f6efe3", "#d8c9b0")}[v]
    shape = "M64 14 C100 14 118 36 118 60 C118 84 100 92 88 86 C78 81 72 88 76 98 C80 110 70 116 58 114 C30 110 10 90 10 62 C10 34 32 14 64 14Z"
    b.append(f'<path d="{shape}" fill="{_grad(d, *wood)}" stroke="#000" stroke-opacity="0.45"/>')
    b.append('<ellipse cx="44" cy="88" rx="9" ry="7" fill="#2b2b2b" fill-opacity="0.75"/>')
    for (x, y, col) in ((36, 52, "#e5534b"), (52, 34, "#f0b429"), (76, 32, "#3fae5a"), (96, 48, "#3b8fe0"), (100, 68, "#8a5ad8")):
        b.append(f'<path d="{_smooth([(x - 9, y), (x - 3, y - 8), (x + 7, y - 6), (x + 9, y + 3), (x + 1, y + 9), (x - 7, y + 6)])}" '
                 f'fill="{_grad(d, shade(col, 0.3), shade(col, -0.2))}"/><ellipse cx="{x - 2}" cy="{y - 3}" rx="3" ry="1.6" fill="#fff" fill-opacity="0.6"/>')


def trackpad(d, b, v, acc):
    cdef, cbody = contact(64, 112, 56, 5, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<path d="M14 100 L30 28 H98 L114 100 Q114 106 108 106 H20 Q14 106 14 100Z" fill="url(#{tp})" stroke="{rim}" stroke-opacity="0.7"/>')
    b.append('<path d="M16 100 Q15 104 20 104 H108 Q113 104 112 100" fill="none" stroke="#000" stroke-opacity="0.25" stroke-width="3"/>')
    b.append('<path d="M32 30 H96 L100 48 Q64 54 28 48Z" fill="#fff" fill-opacity="0.25"/>')


def users(d, b, v, acc):
    cdef, cbody = contact(64, 114, 50, 6, 0.5); d.append(cdef); b.append(cbody)
    tone = {"a": acc, "b": "#5c6168", "c": "#d9dce0"}[v]
    b.append(person(42, 50, 1.1, "#9aa0a7" if v != "b" else "#3a3d42"))
    b.append(person(78, 58, 1.3, tone))


def frame(d, b, v, acc):
    fr = {"a": ("#d9dce0", "#7d838a"), "b": ("#3a3d42", "#141517"), "c": ("#c69a62", "#7a5229")}[v]
    b.append(_rr(8, 18, 112, 92, 4, _grad(d, *fr), "#000", 0.5))
    b.append(_rr(17, 27, 94, 74, 1, "#ffffff", "#000", 0.3))
    sky, hill = _id("sk"), _id("hl")
    d.append(lin(sky, [(0, "#3d7fd0"), (1, "#f1c38a")]) + lin(hill, [(0, "#5f7f9e"), (1, "#26384f")]))
    b.append(f'<rect x="21" y="31" width="86" height="66" fill="url(#{sky})"/><path d="M21 97 V76 L44 56 L60 70 L80 50 L107 76 V97Z" fill="url(#{hill})"/>'
             '<circle cx="86" cy="44" r="6" fill="#fff4c2"/>')


def printer(d, b, v, acc):
    cdef, cbody = contact(64, 112, 54, 5, 0.5); d.append(cdef); b.append(cbody)
    f, tp, sd, rim = _mat(d, v)
    b.append('<path d="M38 8 H90 V44 H38Z" fill="#ffffff" stroke="#000" stroke-opacity="0.3"/>')
    b.append(box3d(12, 44, 92, 50, 12, 10, f, tp, sd, rim=rim))
    b.append(_rr(28, 80, 60, 6, 2, "#1d1f22", "#000", 0.6))
    b.append('<path d="M34 84 H82 L86 112 H30Z" fill="#ffffff" stroke="#000" stroke-opacity="0.3"/><path d="M38 94 H74 M38 100 H66" stroke="#9aa0a7"/>')
    b.append('<circle cx="94" cy="56" r="2.6" fill="#57d16b"/>')


def bluetooth(d, b, v, acc):
    col = {"a": acc, "b": "#4a4e55", "c": "#ffffff"}[v]
    shape = "M64 8 C100 8 108 30 108 64 C108 98 100 120 64 120 C28 120 20 98 20 64 C20 30 28 8 64 8Z"
    b.append(f'<path d="{shape}" fill="{_grad(d, shade(col, 0.25), shade(col, -0.25))}" stroke="#000" stroke-opacity="0.4"/>')
    ink = "#ffffff" if v != "c" else acc
    b.append(f'<path d="M50 44 L78 82 L64 96 V32 L78 46 L50 84" fill="none" stroke="{ink}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
    b.append('<ellipse cx="64" cy="34" rx="34" ry="20" fill="#fff" fill-opacity="0.2"/>')


def net_globe(d, b, v, acc):
    if v == "b":
        b.append('<circle cx="64" cy="62" r="52" fill="#3a3d42" stroke="#000" stroke-opacity="0.5"/>')
        b.append(globe(64, 62, 44))
    elif v == "c":
        b.append(globe(64, 62, 50))
        b.append('<ellipse cx="64" cy="62" rx="60" ry="16" fill="none" stroke="#d9dce0" stroke-width="3" transform="rotate(-20 64 62)"/>')
    else:
        b.append(globe(64, 62, 52))


def bulb(d, b, v, acc):
    glass = _id("bl")
    tone = {"a": "#fff3b0", "b": "#d9dce0", "c": "#ffffff"}[v]
    d.append(rad(glass, [(0, "#ffffff"), (0.5, tone), (1, shade(tone, -0.3))], 56, 36, 44))
    b.append(f'<path d="M64 8 C90 8 104 28 104 46 C104 64 88 72 84 90 H44 C40 72 24 64 24 46 C24 28 38 8 64 8Z" fill="url(#{glass})" stroke="#000" stroke-opacity="0.35"/>')
    b.append('<path d="M54 90 V70 L60 62 L64 70 L68 62 L74 70 V90" fill="none" stroke="#c9a54b" stroke-width="2"/>')
    base = _grad(d, "#e9ecef", "#7d838a", vertical=False)
    for k in range(4):
        b.append(f'<rect x="44" y="{90 + k * 6}" width="40" height="6" rx="3" fill="{base}" stroke="#000" stroke-opacity="0.3"/>')
    b.append('<path d="M54 114 H74 L68 120 H60Z" fill="#3a3d42"/><path d="M36 30 C42 18 52 14 60 14" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none"/>')


def clock(d, b, v, acc):
    f, tp, sd, rim = _mat(d, v)
    b.append(f'<circle cx="64" cy="64" r="54" fill="url(#{f})" stroke="{rim}" stroke-opacity="0.7"/>')
    face = {"a": "#ffffff", "b": "#1d1f22", "c": "#ffffff"}[v]
    ink = "#2b2b2b" if v != "b" else "#e9ecef"
    b.append(f'<circle cx="64" cy="64" r="45" fill="{face}" stroke="#000" stroke-opacity="0.35"/>')
    for k in range(12):
        a = k * math.pi / 6
        r0 = 36 if k % 3 else 33
        b.append(f'<path d="M{64 + r0 * math.sin(a):.1f} {64 - r0 * math.cos(a):.1f} L{64 + 41 * math.sin(a):.1f} {64 - 41 * math.cos(a):.1f}" '
                 f'stroke="{ink}" stroke-width="{3 if k % 3 == 0 else 1.5}" stroke-linecap="round"/>')
    b.append(f'<path d="M64 64 L46 52" stroke="{ink}" stroke-width="4.5" stroke-linecap="round"/><path d="M64 64 L82 34" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>')
    b.append(f'<path d="M64 64 L64 104" stroke="{acc}" stroke-width="1.5"/><circle cx="64" cy="64" r="3.5" fill="{acc}"/>')
    b.append('<ellipse cx="64" cy="40" rx="36" ry="20" fill="#fff" fill-opacity="0.18"/>')


DRAW = {"calculator": calculator, "archiver": box, "file-manager": pear_tile, "help": lifebuoy, "system-info": chip,
        "terminal": terminal, "wallet": keys, "text-editor": pen_page, "log-viewer": clipboard, "remote-desktop": remote,
        "partitions": pie, "system-monitor": graph_monitor, "scanner": scanner, "screenshot": camera,
        "pref-accessibility": access, "pref-display": display, "pref-keyboard": keyboard, "pref-locale": flag,
        "pref-mouse": mouse, "pref-notification": notes, "pref-search": magnifier, "pref-sound": speaker,
        "pref-theme": palette, "pref-touchpad": trackpad, "pref-user": users, "pref-wallpaper": frame, "pref-printer": printer,
        "pref-bluetooth": bluetooth, "pref-network": net_globe, "pref-power": bulb, "pref-time": clock}


def app(v, part, accent):
    fn = DRAW.get(part)
    if fn is None:
        return None
    d, b = [], []
    fn(d, b, v, accent)
    return svg("".join(b), "".join(d))
