"""Executables (programs, binaries) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a program listing (numbered, indented lines in syntax colours) with a gear printed beside it; the type
   on a slate band.
b  Knife switch — a copper double knife switch on a slate base, its two blades thrown open on their hinge, the black
   handle on their crossbar: the thing you throw to make it run. The type on a brass plate on the base.
c  Piano roll — a player-piano roll unwinding from its spool, the program punched into the paper as rows of slots, the
   type printed on the leader.
d  Winding key — a brass clockwork winding key (butterfly bow, knurled collar, square socket), the type on a paper tag tied through its wing (the concept planned first, XI2).
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2
from . import placekit as PK

TITLES = {"a": "Printed page", "b": "Knife switch", "c": "Piano roll", "d": "Winding key"}
SLATE = "#6b7a8f"
LABEL = "BIN"


def gear():
    """A gear wheel as one filled outline (100-box): ten square-cut teeth on a disc, a hub hole."""
    teeth = [PK.rotated(PK.rect(43, 4, 14, 20, 2), k * 36) for k in range(10)]
    return PK.D(PK.U(PK.disc(50, 50, 34), *teeth), PK.disc(50, 50, 12))


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    cols = ("#3b6fd8", "#9a4ab0", "#2a2a33", "#2e9a5a", "#2a2a33")
    for i in range(14):
        y = 30 + i * 11
        right = 160 if y < 60 else (146 if y > 128 else 198)
        ic.path(rrect(58, y, 8, 4, 1.5), fill="#b0b0b8")                  # line numbers
        ind = (0, 8, 16, 16, 8, 16, 24, 24, 16, 8, 0, 8, 8, 0)[i]
        x = 72 + ind
        w1 = (18, 26, 14, 20, 30, 16, 12, 22, 18, 26, 14, 20, 24, 10)[i]
        ic.path(rrect(x, y, w1, 4, 1.5), fill=cols[i % 5])
        rest = (right - x - w1 - 6) * (0.9 if i % 3 else 0.55)
        if rest > 6:
            ic.path(rrect(x + w1 + 5, y, rest, 4, 1.5), fill="#55555f")
    ic.path(PK.to_d(gear(), 178, 160, 52), fill=ic.lin([(0, shade(SLATE, 0.25)), (1, shade(SLATE, -0.3))], 152, 134, 204, 186),
            extra=' fill-rule="nonzero"')
    D.foot_label(ic, LABEL, SLATE, box)
    return ic.svg()


def b() -> str:
    """Seen from the front and a little above: the base's depth runs up-right (DX, DY), the two poles sit a quarter and
    three quarters of the way back, and the blades are thrown up to the left, across that depth, so both show."""
    ic = Icon()
    ic.contact(124, 224, 108, 8, 0.55)
    slate = ("#5a6470", "#3a424c", "#232a32")
    DX, DY = 28, -36
    fx0, fx1, fy0, fy1 = 16, 206, 176, 218
    ic.solid(f"M{fx0} {fy0}L{fx0 + DX} {fy0 + DY}H{fx1 + DX}L{fx1} {fy0}Z",
             ic.lin([(0, "#8a94a0"), (1, slate[0])], 0, fy0 + DY, 0, fy0), "#10141a", 1.2)
    ic.solid(f"M{fx1} {fy0}L{fx1 + DX} {fy0 + DY}V{fy1 + DY}L{fx1} {fy1}Z",
             ic.lin([(0, slate[1]), (1, slate[2])], fx1, 0, fx1 + DX, 0), "#10141a", 1.2)
    ic.solid(rrect(fx0, fy0, fx1 - fx0, fy1 - fy0, 2), ic.lin([(0, slate[0]), (0.5, slate[1]), (1, slate[2])], 0, fy0, 0, fy1),
             "#10141a", 1.2)
    ic.path(f"M{fx0 + 2} {fy0 + 2}H{fx1 - 2}", stroke="#9aa4b0", sw=1.6, op=0.6)
    D.plate(ic, 111, 197, 96, 32, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    brass = lambda x0, x1: ic.lin([(0, "#fff0b8"), (0.45, "#d8a83c"), (1, "#7a5418")], x0, 0, x1, 0)
    ends = []
    for t, cop in ((0.88, ("#c88a5a", "#8a4a22", "#5a2a10")), (0.12, ("#ffc8a0", "#d0783e", "#7a3a14"))):
        ox, oy = DX * t, fy0 + DY * t                                  # this pole's line on the top face
        # the empty jaws on the left, a terminal screw beside them
        for x in (44, 58):
            ic.solid(rrect(x + ox, oy - 34, 8, 36, 2), brass(x + ox, x + ox + 8), "#4a3208", 1.0)
        ic.solid(circle(30 + ox, oy - 2, 4.4), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 26 + ox, oy - 6, 34 + ox, oy + 2),
                 "#1d1f22", 0.9)
        # the hinge block on the right, the blade pivoting on it
        ic.solid(rrect(168 + ox, oy - 30, 24, 32, 3), brass(168 + ox, 192 + ox), "#4a3208", 1.0)
        px, py = 180 + ox, oy - 18
        with ic.group(transform=f"rotate(-118 {f(px)} {f(py)})"):
            ic.solid(rrect(px - 6, py - 5, 112, 10, 3), ic.lin([(0, cop[0]), (0.5, cop[1]), (1, cop[2])], 0, py - 5, 0, py + 5),
                     "#2a1208", 1.0)
        ic.solid(circle(px, py, 6), ic.lin([(0, "#fff0b8"), (1, "#7a5418")], px - 6, py - 6, px + 6, py + 6), "#4a3208", 1.0)
        ic.path(circle(px, py, 2.4), fill="#4a3208")
        ends.append((px - 100 * 0.4695, py - 100 * 0.8829))           # 100 units out along the blade (cos/sin 118°)
    # the insulating crossbar joining the two blade tips, and the handle standing out of it along the blades
    (bx, by), (ax, ay) = ends
    ux, uy = (bx - ax), (by - ay)
    n = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / n, uy / n
    kit2.rod(ic, f"M{f(ax - ux * 9)} {f(ay - uy * 9)}L{f(bx + ux * 9)} {f(by + uy * 9)}", core=11, rim=1.6, dark="#000000",
             body="#2a2c30", light="#7a7e86", cap="butt")
    mx, my = (ax + bx) / 2, (ay + by) / 2
    hx, hy = mx - 40 * 0.4695, my - 40 * 0.8829
    kit2.rod(ic, f"M{f(mx)} {f(my)}L{f(hx)} {f(hy)}", core=9, rim=1.6, dark="#000000", body="#24262a", light="#8a8e96")
    ic.solid(circle(hx, hy, 9), ic.rad([(0, "#8a8e96"), (0.5, "#2a2c30"), (1, "#0c0d10")], hx - 3, hy - 3, 12), "#000000", 1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 84, 6, 0.5)
    # the sheet hanging from the roll (gravity), its slots, then the leader with the type
    paper = ic.lin([(0, "#fbf4e0"), (1, "#e6dcc0")], 0, 64, 0, 200)
    ic.solid("M54 64H202V196H54Z", paper, "#6a5a3a", 1.2)
    seed = 7
    for col, x in enumerate(range(64, 194, 8)):
        y = 74
        while y < 160:
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            gap = 4 + seed % 13
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            ln = 4 + seed % 16
            y += gap
            if y + ln > 164:
                break
            ic.path(rrect(x, y, 4, ln, 1.6), fill="#3a2e22")
            y += ln
    ic.path("M60 72V164", stroke="#c84a3a", sw=2, op=0.8)
    ic.path("M196 72V164", stroke="#c84a3a", sw=2, op=0.8)
    ic.solid("M54 196H202V206L144 230H112L54 206Z", ic.lin([(0, "#f4ecd8"), (1, "#d4c8a8")], 0, 196, 0, 230), "#6a5a3a", 1.1)
    ic.path(rrect(78, 170, 100, 34, 2), fill="#ffffff")
    ic.path("M78 170H178", stroke=SLATE, sw=3)
    ic.add(L.label(LABEL, 128, 188, 24, "#2a2f3a", 80))
    ic.solid(circle(128, 222, 6), "#f4ecd8", "#6a5a3a", 1.0)
    ic.path(circle(128, 222, 2.6), fill="#3a2e22")
    # the spool: wound paper between two turned end flanges
    ic.solid(rrect(46, 34, 164, 40, 6), ic.lin([(0, "#fffaf0"), (0.35, "#f4ead0"), (1, "#b8a880")], 0, 34, 0, 74), "#6a5a3a", 1.2)
    ic.path("M50 38H206", stroke="#ffffff", sw=1.6, op=0.8)
    for x in (40, 216):
        ic.solid(rrect(x - 8, 24, 16, 60, 7), ic.lin([(0, "#c89a64"), (0.5, "#8a5a2a"), (1, "#4a2a10")], x - 8, 0, x + 8, 0),
                 "#2a1608", 1.2)
        ic.path(rrect(x - 3, 30, 4, 48, 2), fill="#e8c090", op=0.6)
    return ic.svg()



def _key_outline():
    """The winding key's silhouette (butterfly bow, collar, shaft, square socket) as one Qt path in 256 units."""
    from . import placekit as PK
    bow = PK.U(PK.disc(86, 80, 42, 34), PK.disc(170, 80, 42, 34), PK.rect(104, 58, 48, 46, 10))
    stem = PK.U(PK.rect(110, 102, 36, 18, 4), PK.rect(117, 116, 22, 84, 2), PK.rect(110, 192, 36, 30, 3))
    return PK, PK.U(bow, stem)


def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the clockwork winding key planned first."""
    ic = Icon()
    ic.contact(128, 226, 60, 6, 0.5)
    PK, key = _key_outline()
    holes = circle(80, 80, 15) + " " + circle(176, 80, 15)
    d_key = PK.to_d(key, 50, 50, 100) + " " + holes
    brass = ic.lin([(0, "#fff2b8"), (0.35, "#e2b040"), (0.75, "#a87410"), (1, "#6a4404")], 44, 46, 212, 226)
    ic.solid(d_key, brass, "#3a2402", 1.2, extra=' fill-rule="evenodd"')
    # the bow's wings: a lit crescent on each top-left, a shade crescent on each bottom-right (filled, ≥ 3)
    for cxw in (86, 170):
        kit2.crescent(ic, cxw, 80, 31, 7, 190, 265, "#fffbe0", 0.8)
        kit2.crescent(ic, cxw, 80, 31, 6, 15, 95, "#5a3a04", 0.35)
    # the boss between the wings: a raised round centre with a lit top
    ic.solid(circle(128, 80, 13), ic.lin([(0, "#fff2b8"), (1, "#a87410")], 118, 70, 138, 92), "#3a2402", 1.0)
    # the shaft is a cylinder: light from the left, the knurled collar = repeated plumb grooves
    ic.path(rrect(117, 120, 22, 72, 0), fill=ic.lin([(0, "#fff0b0"), (0.3, "#e0b040"), (1, "#7a5208")], 117, 0, 139, 0))
    ic.path(rrect(110, 102, 36, 18, 4), fill=ic.lin([(0, "#fff0b0"), (0.35, "#d8a838"), (1, "#7a5208")], 110, 0, 146, 0))
    for x in range(114, 144, 4):
        kit2.level_line(ic, x, 104, x, 118, "#6a4404", 1.2, op=0.6)
    # the square socket end, its lower face in shade
    ic.path(rrect(110, 192, 36, 30, 3), fill=ic.lin([(0, "#fff0b0"), (0.3, "#d8a838"), (1, "#7a5208")], 110, 0, 146, 0))
    ic.path(rrect(110, 214, 36, 8, 3), fill="#5a3a04", op=0.55)
    kit2.level_line(ic, 111, 192, 145, 192, "#3a2402", 1.4)
    # a paper tag tied through the right wing's hole, swinging (gravity: right end down)
    D.tag(ic, 196, 150, 70, 28, LABEL, angle=20, string="M181 82Q188 112 172 141")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
