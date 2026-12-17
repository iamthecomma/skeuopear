"""Shared pieces for the KDE file-type families (session P2, 2026-11-25).

Each family module draws three different objects. Design a of every family is the *printed page*: one sheet of paper with
a turned-down corner, printed with what the file holds and the type's label at its foot — so a user who picks every a gets
one coherent set. Designs b and c are objects of their own; most carry the label on a tag, plate or sticker.
The label is a `letters.label` group: the build stamps each type's own extension into it.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, f, shade, mix
from . import letters as L
from .kit2 import snap

PAPER = ("#ffffff", "#f3f1ec", "#e4e1d8")
RIM = "#6f6a5c"
# Which page base sheet() draws (R1C13, 2026-12-17): "current" = the IC2 page; other names = the redraw candidates in
# PAGE_STYLES (pagebase_check.py switches it; "probe" only marks which drawings use the sheet).
STYLE = "current"
PAGE_STYLES = {}


def sheet(ic: Icon, x=46, y=16, w=164, h=220, fold=44, paper=PAPER, rim=RIM, shadow=True):
    """A sheet with its top-right corner turned down; returns its box (x, y, w, h) for the content.
    IC2 (2026-11-25, "improve detail and edges"): silhouette rim 1.2 (was 0.9), paper corners rounded 3.5, a lit left/top
    inner edge (level/plumb only, low contrast), the turned corner curls (curved crease) and throws a
    soft curved shadow instead of a slanted triangle (guide Q1/Q5)."""
    if STYLE in PAGE_STYLES:
        return PAGE_STYLES[STYLE](ic, x, y, w, h, fold, paper, rim, shadow)
    if STYLE == "probe":
        paper = ("#ff0000",) * 3
    r = 3.5
    if shadow:
        ic.contact(x + w / 2, y + h + 3, w * 0.56, 6, 0.55)
    X, Y = x + w, y + h
    body = (f"M{f(x + r)} {f(y)}H{f(X - fold)}L{f(X)} {f(y + fold)}V{f(Y - r)}Q{f(X)} {f(Y)} {f(X - r)} {f(Y)}"
            f"H{f(x + r)}Q{f(x)} {f(Y)} {f(x)} {f(Y - r)}V{f(y + r)}Q{f(x)} {f(y)} {f(x + r)} {f(y)}Z")
    ic.solid(body, ic.lin([(0, paper[0]), (0.55, paper[1]), (1, paper[2])], x, y, x + w * 0.45, Y), rim, 1.2)
    # lit inner edge left + top: level/plumb, low contrast (white on near-white)
    ic.path(f"M{f(x + 2.2)} {f(Y - 5)}V{f(y + r + 1)}Q{f(x + 2.2)} {f(y + 2.2)} {f(x + r + 1)} {f(y + 2.2)}H{f(X - fold - 1.5)}",
            stroke="#ffffff", sw=1.6, op=0.9)
    # the turned corner: a soft curved shadow on the page, then the flap with a curled crease
    fx, fy = X - fold, y + fold
    ic.path(f"M{f(fx)} {f(y + 2)}V{f(fy - 4)}Q{f(fx)} {f(fy + 9)} {f(fx + 14)} {f(fy + 6)}Q{f(X - 10)} {f(fy + 2)} {f(X)} {f(fy)}Z",
            fill=ic.lin([(0, "#000", 0.2), (1, "#000", 0)], fx + 6, fy - 6, fx + fold * 0.7, fy + 10))
    flap = (f"M{f(fx)} {f(y)}L{f(X)} {f(fy)}H{f(fx + 12)}Q{f(fx + 1)} {f(fy)} {f(fx)} {f(fy - 11)}Z")
    ic.solid(flap, ic.lin([(0, "#ffffff"), (0.5, "#ece9e1"), (1, "#c4c0b4")], fx, fy, fx + fold * 0.55, fy - fold * 0.55), rim, 1.0)
    return x, y, w, h


def foot_label(ic: Icon, text: str, ink: str, box, h=26, band=True, bh=42):
    """The type's label at the foot of a sheet: a coloured band flush with the page foot, the letters knocked out in white
    (band=True), or the letters printed in `ink` on the paper. IC2 (guide Q9): cap 26 (was 22), v2 letters, band 42 tall
    with rounded lower corners inside the page rim; at 16–32 px the band colour alone tells the type."""
    x, y, w, hh = box
    y0 = y + hh - bh
    cy = y0 + bh / 2
    if band:
        r = 2.4
        x0, x1, yb = x + 1.2, x + w - 1.2, y + hh - 1.2
        ic.path(f"M{f(x0)} {f(y0)}H{f(x1)}V{f(yb - r)}Q{f(x1)} {f(yb)} {f(x1 - r)} {f(yb)}H{f(x0 + r)}Q{f(x0)} {f(yb)} {f(x0)} {f(yb - r)}Z",
                fill=ic.lin([(0, shade(ink, 0.16)), (0.5, ink), (1, shade(ink, -0.22))], 0, y0, 0, yb))
        ic.path(f"M{f(x0)} {f(y0 + 1)}H{f(x1)}", stroke="#ffffff", sw=1.6, op=0.4)
        ic.add(L.label(text, x + w / 2, cy, h, "#ffffff", w - 40, under=shade(ink, -0.35)))
    else:
        ic.add(L.label(text, x + w / 2, cy, h, ink, w - 40))


def lines(ic: Icon, x, y, w, n, step=8, ink="#55555f", h=3.0, short=5):
    """Lines of text; every `short`-th line ends a paragraph. IC2: tops snapped to whole pixels at 128 px and 3 units tall
    (1.5 px), so the lines stay crisp instead of a grey blur."""
    for i in range(n):
        ww = w * (0.55 if short and i % short == short - 1 else 0.93 if i % 2 else 1)
        ic.path(rrect(x, snap(y + i * step), ww, max(h, 3.0), 1.2), fill=ink)


def tag(ic: Icon, cx, cy, w, h, text, ink="#3a3a44", card="#f4ecd8", rim="#6b5a3a", angle=0, hole=True, string=None):
    """A manila paper tag (clipped corners, a reinforced hole on the left), the label printed on it.

    angle: 0 (straight) or a clear swing of more than 15° (guide Q5: a few degrees gives long stair steps). Round Answers XI2:
    the user likes tags at an angle ("i like the angle style … id prefer to have some angle at times"), so callers may pass
    ±18–24; 1–15 still snaps to 0. `string` is drawn in page space and its LAST point is moved onto the rotated tag's hole,
    so the string stays attached however the tag swings. An angled tag drops the 1-unit top highlight (Q4: thin light line
    on a diagonal) — the card's gradient lights it."""
    import math as _m
    import re as _re
    if 0 < abs(angle) <= 15:
        angle = 0
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    c = h * 0.28
    hx = x0 + h * 0.36 if hole else x0
    if string:
        a = _m.radians(angle)
        ex = cx + (hx - cx) * _m.cos(a) - 0 * _m.sin(a)
        ey = cy + (hx - cx) * _m.sin(a) + 0 * _m.cos(a)
        nums = list(_re.finditer(r"-?\d+(?:\.\d+)?", string))
        if len(nums) >= 2:
            string = string[:nums[-2].start()] + f"{f(ex)} {f(ey)}" + string[nums[-1].end():]
        ic.path(string, stroke="#5a4a32", sw=2.4, extra=' stroke-linecap="round"')
    shape = poly([(x0 + c, y0), (x1, y0), (x1, y1), (x0 + c, y1), (x0, cy + c), (x0, cy - c)])
    with ic.group(transform=f"rotate({f(angle)} {f(cx)} {f(cy)})" if angle else None):
        ic.solid(shape, ic.lin([(0, card), (1, shade(card, -0.12))], 0, y0, 0, y1), rim, 1.1)
        if not angle:
            ic.path(f"M{f(x0 + c)} {f(y0 + 1.2)}H{f(x1 - 1)}", stroke="#fff", sw=1, op=0.7)
        if hole:
            ic.path(f"M{f(hx)} {f(cy)}m-6 0a6 6 0 1 0 12 0a6 6 0 1 0 -12 0Z", fill=shade(card, -0.2))
            ic.path(f"M{f(hx)} {f(cy)}m-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0Z", fill="#2a2418")
        ic.add(L.label(text, cx + h * 0.2, cy, min(h * 0.56, 26), ink, w - h * 0.75))


def plate(ic: Icon, cx, cy, w, h, text, metal=("#f2f2ee", "#b9b8b0", "#7d7c74"), ink="#2a2a30", rim="#3a3934", r=3, screws=True):
    """A small engraved metal nameplate (two screws), the label in it."""
    x0, y0 = cx - w / 2, cy - h / 2
    ic.solid(rrect(x0, y0, w, h, r), ic.lin([(0, metal[0]), (0.5, metal[1]), (1, metal[2])], 0, y0, 0, y0 + h), rim, 1.1)
    ic.path(f"M{f(x0 + r)} {f(y0 + 1.1)}H{f(x0 + w - r)}", stroke="#fff", sw=1, op=0.8)
    if screws:
        for sx in (x0 + 6, x0 + w - 6):
            ic.path(f"M{f(sx)} {f(cy)}m-2.6 0a2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0Z", fill=shade(metal[2], -0.35))
            ic.path(f"M{f(sx - 1.6)} {f(cy)}H{f(sx + 1.6)}", stroke=metal[0], sw=0.8)
        pad = 16
    else:
        pad = 8
    ic.add(L.label(text, cx, cy, min(h * 0.62, 26), ink, w - 2 * pad, under=mix("#ffffff", metal[1], 0.6)))


# ---------------------------------------------------------------------- page-base candidates (R1C13, 2026-12-17)
# Why: the IC2 page (portrait, ~0.75, top-right turned corner) lines up with Apple's document page in skeuo-library's
# look-alike check (KinoTime KV2: 56 pairs). Each candidate keeps the content box callers draw into (46..210 x 16..236)
# and changes the silhouette around it. Chosen by the user in an Atelier pack; STYLE stays "current" until then.

def _round_rect(x, y, w, h, r):
    X, Y = x + w, y + h
    return (f"M{f(x + r)} {f(y)}H{f(X - r)}Q{f(X)} {f(y)} {f(X)} {f(y + r)}V{f(Y - r)}Q{f(X)} {f(Y)} {f(X - r)} {f(Y)}"
            f"H{f(x + r)}Q{f(x)} {f(Y)} {f(x)} {f(Y - r)}V{f(y + r)}Q{f(x)} {f(y)} {f(x + r)} {f(y)}Z")


def _folded(ic, x, y, w, h, fold, paper, rim, lit=True):
    """The IC2 page drawn at any box (body, lit edge, curled corner): the front sheet of every candidate that keeps it."""
    r = 3.5
    X, Y = x + w, y + h
    body = (f"M{f(x + r)} {f(y)}H{f(X - fold)}L{f(X)} {f(y + fold)}V{f(Y - r)}Q{f(X)} {f(Y)} {f(X - r)} {f(Y)}"
            f"H{f(x + r)}Q{f(x)} {f(Y)} {f(x)} {f(Y - r)}V{f(y + r)}Q{f(x)} {f(y)} {f(x + r)} {f(y)}Z")
    ic.solid(body, ic.lin([(0, paper[0]), (0.55, paper[1]), (1, paper[2])], x, y, x + w * 0.45, Y), rim, 1.2)
    if lit:
        ic.path(f"M{f(x + 2.2)} {f(Y - 5)}V{f(y + r + 1)}Q{f(x + 2.2)} {f(y + 2.2)} {f(x + r + 1)} {f(y + 2.2)}H{f(X - fold - 1.5)}",
                stroke="#ffffff", sw=1.6, op=0.9)
    if fold:
        fx, fy = X - fold, y + fold
        ic.path(f"M{f(fx)} {f(y + 2)}V{f(fy - 4)}Q{f(fx)} {f(fy + 9)} {f(fx + 14)} {f(fy + 6)}Q{f(X - 10)} {f(fy + 2)} {f(X)} {f(fy)}Z",
                fill=ic.lin([(0, "#000", 0.2), (1, "#000", 0)], fx + 6, fy - 6, fx + fold * 0.7, fy + 10))
        flap = f"M{f(fx)} {f(y)}L{f(X)} {f(fy)}H{f(fx + 12)}Q{f(fx + 1)} {f(fy)} {f(fx)} {f(fy - 11)}Z"
        ic.solid(flap, ic.lin([(0, "#ffffff"), (0.5, "#ece9e1"), (1, "#c4c0b4")], fx, fy, fx + fold * 0.55, fy - fold * 0.55), rim, 1.0)


def _stack(ic, x, y, w, h, fold, paper, rim, shadow):
    """Pilha: the page in front of two more sheets, each set back up and to the left (a small stack of paper)."""
    if shadow:
        ic.contact(x + w / 2 - 8, y + h + 3, w * 0.62, 6, 0.55)
    for k, (dx, dy) in enumerate(((-24, -12), (-12, -6))):
        tone = shade(paper[2], -0.06 * (2 - k))
        ic.solid(_round_rect(x + dx, y + dy, w, h, 3.5), ic.lin([(0, paper[1]), (1, tone)], x + dx, y + dy, x + dx, y + dy + h), rim, 1.0)
    _folded(ic, x, y, w, h, fold, paper, rim)
    return x, y, w, h


def _wide(ic, x, y, w, h, fold, paper, rim, shadow):
    """Larga: a broader sheet (letter-wide, ~0.93) with a smaller turned corner; the content box widens with it."""
    x2, w2, f2 = x - 22, w + 44, fold * 0.72
    if shadow:
        ic.contact(x2 + w2 / 2, y + h + 3, w2 * 0.56, 6, 0.55)
    _folded(ic, x2, y, w2, h, f2, paper, rim)
    return x2, y, w2, h


NOTEBOOK_RINGS = 10


def _notebook(ic, x, y, w, h, fold, paper, rim, shadow):
    """Caderno: a notebook leaf, a little wider, no turned corner; a wire spiral binds its top edge (punched holes just
    under the edge, the wire loops standing above it), clear of the content box."""
    x2, w2 = x - 14, w + 28
    if shadow:
        ic.contact(x2 + w2 / 2, y + h + 3, w2 * 0.56, 6, 0.55)
    _folded(ic, x2, y, w2, h, 0, paper, rim)
    n = NOTEBOOK_RINGS
    step = (w2 - 24) / (n - 1)
    wire = ic.lin([(0, "#f4f4f6"), (0.5, "#a4a6ac"), (1, "#4a4c52")], 0, y - 12, 0, y + 8)
    for i in range(n):
        cx = x2 + 12 + i * step
        ic.path(f"M{f(cx)} {f(y + 6)}m-3.6 0a3.6 3.6 0 1 0 7.2 0a3.6 3.6 0 1 0 -7.2 0Z", fill="#3a3a40", op=0.85)
        ic.path(f"M{f(cx - 1)} {f(y + 6)}C{f(cx - 3)} {f(y - 10)} {f(cx + 7)} {f(y - 13)} {f(cx + 5)} {f(y + 1)}",
                stroke=wire, sw=3.0, extra=' stroke-linecap="round"')
    return x2, y, w2, h


def _notebook6(ic, *a):
    """Caderno, six loops (the ten-loop row matched UI separator strips in the look-alike check)."""
    global NOTEBOOK_RINGS
    old, NOTEBOOK_RINGS = NOTEBOOK_RINGS, 6
    try:
        return _notebook(ic, *a)
    finally:
        NOTEBOOK_RINGS = old


def _fanned(ic, x, y, w, h, fold, paper, rim, shadow):
    """Leque: the page over a second sheet that is turned a little (fanned out to the left)."""
    if shadow:
        ic.contact(x + w / 2 - 6, y + h + 3, w * 0.62, 6, 0.55)
    with ic.group(transform=f"rotate(-9 {f(x + w / 2)} {f(y + h)})"):
        ic.solid(_round_rect(x, y, w, h, 3.5), ic.lin([(0, paper[1]), (1, shade(paper[2], -0.08))], x, y, x, y + h), rim, 1.0)
    _folded(ic, x, y, w, h, fold, paper, rim)
    return x, y, w, h


PAGE_STYLES.update({"stack": _stack, "wide": _wide, "notebook": _notebook, "notebook6": _notebook6, "fanned": _fanned})
