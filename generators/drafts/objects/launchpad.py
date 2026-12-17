"""Launchpad (all your apps) — round AC (IC3, 2026-11-25): the user asked for "starship second stage as inspiration for the
spaceship of the icon". Three objects, each the stainless-steel ship (ogive nose, two small forward flaps, two big aft flaps,
black heat-shield tiles on its windward side, Raptor bells under it):
a  Lift-off — the ship climbing out across a round night-sky badge at 45°, a white-hot flame trailing behind it
   (the Mountain Lion composition: a rocket over a round plate).
b  On the tower — the ship standing upright on its ring mount beside the launch tower, the two catch arms reaching out
   to it, a floodlight on the tower.
c  Belly-flop — the ship falling flat, nose to the right, its tiled belly glowing with re-entry plasma, high over the
   curve of the Earth.
d  App tray (R3L, 2026-12-17; user R3-1 "a grid of apps in aluminium with a small rocket in the middle") — a thick
   brushed-aluminium tray seen from the front, nine rounded enamel app tiles set into it 3 x 3; the centre tile is a
   graphite launch mount and a small upright ship lifts off it on a short flame, nose clearing the tray.
e  Machined grid — the same tray, but the nine tiles are raised polished-aluminium caps (no colour); the centre one is an
   open hatch, lit orange from below, the small ship rising out of it.
Neither is a round plate or a night sky; the ship is upright (a's is at 45°), drawn by the same _parts.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, poly, circle, f, shade, mix
from . import kit2

TITLES = {"a": "Lift-off", "b": "On the tower", "c": "Belly-flop", "d": "App tray", "e": "Machined grid"}
RIM = "#16191c"
STEEL = [(0, "#6c747c"), (0.16, "#d9dee2"), (0.3, "#f7f9fa"), (0.46, "#c3c9ce")]
TILE_TOP, TILE_BOT = "#363a3f", "#17191b"


def _parts(x, y, W, L):
    """Upright ship, nose tip at (x, y). Returns the silhouette pieces (name, path)."""
    hn = 1.35 * W
    yn, yb = y + hn, y + L
    xl, xr = x - W / 2, x + W / 2
    nose = (f"M{f(xl)} {f(yn)}C{f(xl)} {f(yn - 0.62 * hn)} {f(x - 0.2 * W)} {f(y)} {f(x)} {f(y)}"
            f"C{f(x + 0.2 * W)} {f(y)} {f(xr)} {f(yn - 0.62 * hn)} {f(xr)} {f(yn)}Z")
    body = f"M{f(xl)} {f(yn - 0.5)}H{f(xr)}V{f(yb)}H{f(xl)}Z"
    fw = 0.34 * W
    ffl = poly([(xl + 0.1 * W, yn - 0.52 * W), (xl - fw, yn - 0.02 * W), (xl - fw, yn + 0.42 * W), (xl, yn + 0.58 * W)])
    ffr = poly([(xr - 0.1 * W, yn - 0.52 * W), (xr + fw, yn - 0.02 * W), (xr + fw, yn + 0.42 * W), (xr, yn + 0.58 * W)])
    aw = 0.5 * W
    afl = poly([(xl, yb - 1.25 * W), (xl - aw, yb - 0.62 * W), (xl - aw, yb - 0.02 * W), (xl, yb)])
    afr = poly([(xr, yb - 1.25 * W), (xr + aw, yb - 0.62 * W), (xr + aw, yb - 0.02 * W), (xr, yb)])
    bells = []
    for dx, s in ((-0.27, 0.8), (0.27, 0.8), (0, 1.0)):
        cx, tw, bw, h = x + dx * W, 0.2 * W * s, 0.3 * W * s, 0.26 * W * s
        bells.append(poly([(cx - tw, yb - 1), (cx + tw, yb - 1), (cx + bw, yb + h), (cx - bw, yb + h)]))
    return dict(nose=nose, body=body, ffl=ffl, ffr=ffr, afl=afl, afr=afr, bells=bells, yn=yn, yb=yb, xl=xl, xr=xr, hn=hn)


def ship(ic: Icon, x, y, W, L, glow: bool = False):
    """The ship upright, nose tip at (x, y), width W, length L (nose tip to engine plane). Tiles on the right half."""
    p = _parts(x, y, W, L)
    xl, xr, yn, yb = p["xl"], p["xr"], p["yn"], p["yb"]
    # one dark rim round the whole silhouette: every piece's rim first, then the fills
    for d in [p["afl"], p["afr"], p["ffl"], p["ffr"], p["nose"], p["body"]] + p["bells"]:
        ic.path(d, fill=RIM, stroke=RIM, sw=2.6, extra=' stroke-linejoin="round"')
    # engine bells: dark heat-tinted metal, lit inside rim
    for d in p["bells"]:
        ic.path(d, fill=ic.lin([(0, "#3a3f45"), (0.4, "#8b8f94"), (1, "#2a2c30")], xl, 0, xr, 0))
    # flaps: tiled (black) on their windward faces, a steel hinge edge where they meet the hull
    flap = ic.lin([(0, "#6a7178"), (0.35, "#3e4348"), (1, "#202326")], xl - W / 2, yn - W, xr + W / 2, yb)
    for d in (p["afl"], p["afr"], p["ffl"], p["ffr"]):
        ic.path(d, fill=flap)
    steel = ic.lin(STEEL + [(0.5, TILE_TOP), (1, TILE_BOT)], xl, 0, xr, 0)
    ic.path(p["body"], fill=steel)
    ic.path(p["nose"], fill=steel)
    # weld rings on the steel half (level, low contrast), the tile rows on the black half
    step = W * 0.42
    yy = yn + step
    while yy < yb - 4:
        kit2.level_line(ic, xl + 1.5, yy, x - 1, yy, "#8f979f", 1.0)
        kit2.level_line(ic, x + 1, yy - step / 2, xr - 1.5, yy - step / 2, "#35393e", 1.0)
        yy += step
    # the tile edge on a round hull is a soft step, not a line
    ic.path(f"M{f(x - 2)} {f(y + p['hn'] * 0.25)}V{f(yb)}H{f(x)}V{f(y + p['hn'] * 0.25)}Z", fill="#9aa1a8")
    # a lit band down the left of the hull (light from the top-left), as a filled strip
    ic.path(rrect(xl + 0.16 * W, yn + 2, 0.1 * W, yb - yn - 6, 0.05 * W), fill="#ffffff", op=0.55)
    if glow:
        ic.path(rrect(x + 1, yn, W / 2 - 1, yb - yn, 1), fill=ic.lin([(0, "#ff5a1a", 0.15), (0.6, "#ff7a2a", 0.7), (1, "#ffd27a", 0.95)], x, 0, xr, 0))
    return p


def flame(ic: Icon, x, y, W, length):
    """Exhaust below the bells at (x, y): white core, yellow, orange fading to nothing (light, so translucent is right)."""
    w = W * 0.62
    d = (f"M{f(x - w)} {f(y)}C{f(x - w * 1.1)} {f(y + length * 0.35)} {f(x - w * 0.35)} {f(y + length * 0.8)} {f(x)} {f(y + length)}"
         f"C{f(x + w * 0.35)} {f(y + length * 0.8)} {f(x + w * 1.1)} {f(y + length * 0.35)} {f(x + w)} {f(y)}Z")
    ic.path(d, fill=ic.lin([(0, "#ffd36a", 0.95), (0.55, "#ff8a2a", 0.7), (1, "#ff5a1a", 0)], 0, y, 0, y + length))
    w2 = w * 0.55
    core = (f"M{f(x - w2)} {f(y)}C{f(x - w2)} {f(y + length * 0.25)} {f(x - w2 * 0.3)} {f(y + length * 0.5)} {f(x)} {f(y + length * 0.55)}"
            f"C{f(x + w2 * 0.3)} {f(y + length * 0.5)} {f(x + w2)} {f(y + length * 0.25)} {f(x + w2)} {f(y)}Z")
    ic.path(core, fill=ic.lin([(0, "#ffffff"), (1, "#fff1b0", 0.3)], 0, y, 0, y + length * 0.55))


def a() -> str:
    ic = Icon()
    cx, cy, r = 128, 132, 96
    ic.contact(cx, 234, 90, 8, 0.45)
    face = kit2.round_rim(ic, cx, cy, r, band=10, mid="#9ea6ae", shade_="#4e555c")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#2f5d9a"), (0.7, "#173462"), (1, "#0c1b38")], cx - 20, cy - 30, face * 1.2))
    # stars: small, opaque, scattered where the ship is not
    for sx, sy, sr in ((84, 82, 2.2), (110, 64, 1.6), (64, 120, 1.6), (170, 176, 2.0), (190, 120, 1.6), (150, 200, 1.6),
                       (98, 186, 1.8), (196, 150, 2.2), (72, 154, 1.6)):
        ic.path(circle(sx, sy, sr), fill="#fdf6d8")
    # the ship along the diagonal (nose up-right); drawn upright and rotated 45° about the badge centre
    W, L = 34, 178
    with ic.group(transform=f"rotate(45 {cx} {cy})"):
        flame(ic, cx, cy - L / 2 + L + W * 0.3, W, 66)
        ship(ic, cx, cy - L / 2 - 4, W, L)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.5)
    # the tower: a steel lattice column, its openings as darker panes in a level/plumb grid
    tx, tw, ttop, tbot = 34, 40, 22, 222
    ic.solid(rrect(tx, ttop, tw, tbot - ttop, 2), ic.lin([(0, "#5a6168"), (0.35, "#8c939a"), (1, "#3a3f45")], tx, 0, tx + tw, 0),
             RIM, 1.2)
    y = ttop + 10
    while y < tbot - 14:
        for i in range(2):
            px = tx + 6 + i * 16
            # one bay of the lattice: four triangular openings leave an X brace of steel between them
            m, cxp, cyp = 1.6, px + 6, y + 7
            for tri in (((px + m * 1.6, y), (px + 12 - m * 1.6, y), (cxp, cyp - m)),
                        ((px + m * 1.6, y + 14), (px + 12 - m * 1.6, y + 14), (cxp, cyp + m)),
                        ((px, y + m * 1.6), (px, y + 14 - m * 1.6), (cxp - m, cyp)),
                        ((px + 12, y + m * 1.6), (px + 12, y + 14 - m * 1.6), (cxp + m, cyp))):
                ic.path(poly(tri), fill="#1c2024")
        y += 19
    # floodlight on top of the tower
    ic.solid(rrect(tx + 8, ttop - 10, 24, 12, 3), "#c9ced3", RIM, 1.0)
    ic.path(rrect(tx + 12, ttop - 7, 16, 6, 2), fill="#fff4c0")
    # the ring mount the ship stands on: a steel table on four legs
    mx0, mx1, my = 112, 212, 190
    for lx in (118, 146, 178, 204):
        ic.solid(rrect(lx - 4, my, 8, 30, 1), ic.lin([(0, "#7b8289"), (1, "#3e444a")], lx - 4, 0, lx + 4, 0), RIM, 1.0)
    ic.solid(rrect(mx0, my - 8, mx1 - mx0, 12, 2), ic.lin([(0, "#b9c0c6"), (1, "#5b6269")], 0, my - 8, 0, my + 4), RIM, 1.2)
    # the ship, upright on the mount
    sx, W, L = 162, 40, 178
    p = ship(ic, sx, 14, W, L)
    # the catch arms: two level beams from the tower to the ship, below the forward flaps
    for ay in (p["yn"] + 30, p["yn"] + 50):
        ic.solid(rrect(tx + tw - 2, ay, sx - W / 2 - (tx + tw) - 4, 8, 1.5), ic.lin([(0, "#a7aeb4"), (1, "#4d545a")], 0, ay, 0, ay + 8), RIM, 1.0)
        ic.solid(rrect(sx - W / 2 - 8, ay - 3, 8, 14, 2), "#d84a2a", RIM, 1.0)
    return ic.svg()


def c() -> str:
    ic = Icon()
    # the Earth's limb at the bottom: ocean, a thin bright atmosphere band (≥ 8 units, lit by a gradient)
    ic.path("M-8 256V214C40 184 216 184 264 214V256Z", fill=ic.lin([(0, "#7cc4ff"), (0.25, "#2f7bd0"), (1, "#0e2f66")], 0, 188, 0, 256))
    ic.path("M-8 214C40 184 216 184 264 214V224C216 196 40 196 -8 224Z", fill=ic.lin([(0, "#e8f6ff"), (1, "#8fd0ff")], 0, 196, 0, 214), op=0.9)
    ic.path("M40 232C70 220 96 218 120 224C110 236 74 240 40 232Z", fill="#e9f3fa", op=0.85)
    ic.path("M150 226C176 214 204 214 226 222C212 232 176 236 150 226Z", fill="#e9f3fa", op=0.85)
    # the ship flat, nose to the right, belly (tiles) down: drawn upright and turned 90° about its middle
    W, L = 40, 190
    cx, cy = 124, 104
    with ic.group(transform=f"rotate(90 {cx} {cy})"):
        # plasma off the belly (now the right side of the upright drawing)
        ic.path(f"M{f(cx + W / 2)} {f(cy - L / 2 + 50)}C{f(cx + W / 2 + 34)} {f(cy - L / 2 + 64)} {f(cx + W / 2 + 40)} {f(cy + L / 2 - 30)}"
                f" {f(cx + W / 2 + 22)} {f(cy + L / 2 + 6)}L{f(cx + W / 2)} {f(cy + L / 2)}Z",
                fill=ic.lin([(0, "#fff2c8", 0.95), (0.3, "#ff9a4a", 0.8), (0.7, "#ff4a5a", 0.45), (1, "#c02a8a", 0)], cx + W / 2, 0, cx + W / 2 + 42, 0))
        ship(ic, cx, cy - L / 2, W, L, glow=True)
    return ic.svg()


# -- d / e: the app tray ------------------------------------------------------------------------------------------------
TX, TY, TW, TH, TR, EDGE = 18, 56, 220, 172, 26, 12      # tray top face, corner radius, front-edge thickness
TILE, GAP = 48, 12
GX = 128 - (3 * TILE + 2 * GAP) / 2
GY = TY + (TH - (3 * TILE + 2 * GAP)) / 2
ENAMEL = ["#3d8ee0", "#f39a2b", "#3fae5a", "#e04a3f", None, "#8a5ad8", "#2aa19a", "#e0b53a", "#5b6cd8"]


def _tray(ic: Icon, top=("#f6f7f9", "#d9dce0", "#c3c7cc", "#e1e4e7"), grain=True):
    """A thick aluminium tray: contact shadow, dark rim, the front edge (its thickness), the brushed top face."""
    ic.contact(128, TY + TH + EDGE + 4, 116, 9, 0.55)
    ic.path(rrect(TX - 1.6, TY - 1.6, TW + 3.2, TH + EDGE + 3.2, TR + 1.6), fill="#15171a")
    ic.path(rrect(TX, TY, TW, TH + EDGE, TR), fill=ic.lin([(0, "#8e949b"), (0.5, "#6b7178"), (1, "#3f444a")], 0, TY + TH - TR, 0, TY + TH + EDGE))
    ic.path(rrect(TX, TY + TH + EDGE - 3, TW, 3, 1.5), fill="#000", op=0.25)
    ic.path(rrect(TX, TY, TW, TH, TR), fill=ic.lin([(0, top[0]), (0.45, top[1]), (0.55, top[2]), (1, top[3])], TX, TY, TX + TW, TY + TH))
    if grain:  # brushed grain: long level hairlines, a little lighter and darker than the metal, between the tile rows
        for k in range(14):
            y = TY + 6 + k * (TH - 12) / 13
            ic.path(f"M{f(TX + TR * 0.6)} {f(y)}H{f(TX + TW - TR * 0.6)}", stroke="#c2c6cb" if k % 2 else "#eef0f2", sw=0.8)
    ic.path(inset(TX, TY, TW, TH, TR, 1.2), stroke=ic.lin([(0, "#fff", 0.95), (0.5, "#fff", 0.3), (1, "#fff", 0.6)], 0, TY, 0, TY + TH), sw=1.6)


def _cells():
    for i in range(9):
        r, c = divmod(i, 3)
        yield i, GX + c * (TILE + GAP), GY + r * (TILE + GAP)


def _well(ic: Icon, x, y, s, r, glow=False):
    """A pocket cut into the tray (shade on the upper lip, light on the lower one); glow = lit orange from below."""
    ic.path(rrect(x - 3, y - 3, s + 6, s + 6, r + 3), fill=ic.lin([(0, "#5c6067"), (0.5, "#8d9198"), (1, "#fbfcfd")], 0, y - 3, 0, y + s + 3))
    ic.path(rrect(x, y, s, s, r), fill=ic.lin([(0, "#2a2e33"), (0.5, "#16181b"), (1, "#0b0c0e")], 0, y, 0, y + s))
    if glow:
        ic.path(rrect(x, y, s, s, r), fill=ic.rad([(0, "#ffe9a8", 0.95), (0.35, "#ff9a3a", 0.75), (1, "#ff5a1a", 0)], x + s / 2, y + s * 0.62, s * 0.62))
    ic.path(rrect_top(x, y, s, 9, r), fill=ic.lin([(0, "#000", 0.55), (1, "#000", 0)], 0, y, 0, y + 9))


def _rocket(ic: Icon, cx, base):
    """The small ship lifting off: engine plane at `base`, a short flame below it."""
    W, L = 26, 114
    flame(ic, cx, base + W * 0.3, W, 40)
    ship(ic, cx, base - L, W, L)


def d() -> str:
    ic = Icon()
    _tray(ic)
    for i, x, y in _cells():
        if ENAMEL[i] is None:  # centre: a graphite launch mount, scorched by the flame
            _well(ic, x, y, TILE, 9, glow=True)
            continue
        col = ENAMEL[i]
        ic.path(rrect(x - 1.4, y - 1.4, TILE + 2.8, TILE + 4.4, 10.4), fill="#1c1e21")     # rim + drop under the tile
        ic.path(rrect(x, y + 2.5, TILE, TILE, 9), fill=shade(col, -0.45))                         # its side
        ic.path(rrect(x, y, TILE, TILE, 9), fill=ic.lin([(0, shade(col, 0.38)), (0.55, col), (1, shade(col, -0.18))], 0, y, 0, y + TILE))
        ic.path(rrect_top(x + 2, y + 2, TILE - 4, TILE * 0.42, 7.5), fill=ic.lin([(0, "#fff", 0.42), (1, "#fff", 0.06)], 0, y, 0, y + TILE * 0.45))
    cx = 128
    _rocket(ic, cx, GY + TILE + GAP + TILE * 0.3)
    return ic.svg()


def e() -> str:
    ic = Icon()
    # bead-blasted (darker, matt) tray so the polished caps stand out
    _tray(ic, top=("#b4b9bf", "#9aa0a7", "#8d939a", "#a3a9b0"), grain=False)
    for i, x, y in _cells():
        if i == 4:  # centre: the open hatch the ship rises out of
            _well(ic, x, y, TILE, 9, glow=True)
            continue
        ic.path(rrect(x - 1.4, y - 1.4, TILE + 2.8, TILE + 4.4, 10.4), fill="#1c1e21")
        ic.path(rrect(x, y + 2.5, TILE, TILE, 9), fill="#5a6067")
        ic.path(rrect(x, y, TILE, TILE, 9), fill=ic.lin([(0, "#fbfcfd"), (0.42, "#e0e3e7"), (0.5, "#c9cdd2"), (1, "#d8dbdf")], x, y, x + TILE, y + TILE))
        # a shallow machined dish in each cap: a ring of shade above, light below
        ic.path(circle(x + TILE / 2, y + TILE / 2, 13), fill=ic.lin([(0, "#8a9097"), (1, "#ffffff")], 0, y + TILE / 2 - 13, 0, y + TILE / 2 + 13))
        ic.path(circle(x + TILE / 2, y + TILE / 2, 11.2), fill=ic.lin([(0, "#cfd3d8"), (1, "#eef0f2")], 0, y + TILE / 2 - 11, 0, y + TILE / 2 + 11))
        ic.path(inset(x, y, TILE, TILE, 9, 1), stroke="#fbfcfd", sw=1.1)
    _rocket(ic, 128, GY + TILE + GAP + TILE * 0.3)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d, "e": e}
