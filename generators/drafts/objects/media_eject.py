"""Media eject: three different objects caught in the act of letting go of their media.
a  Eject key — a white keycap with the eject mark, seen in perspective on a slice of aluminium keyboard deck with its speaker holes.
b  Pop-up toaster — a chrome toaster whose two slices of toast have just sprung up, the lever back at the top.
   (Not a disc drive: drive-optical already has a tray drive, a slot-loader and a top-loader.)
c  Cassette deck — a cassette popping up out of the slot of a silver deck with walnut cheeks, the eject piano key pressed down.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, ring, poly, f
from .shapes import round_poly, ellipse, bolt, mix

TITLES = {"a": "Eject key", "b": "Pop-up toaster", "c": "Cassette deck"}


def _persp(Y0, D, W0, W1):
    """(x -1..1 across, z 0 front..1 back, h height) -> screen point, for an object seen from the front and a little above."""
    def P(x, z, h=0.0):
        return 128 + x * (W0 + (W1 - W0) * z), Y0 - z * D - h
    return P


def _quad(P, x0, x1, z0, z1, h=0.0):
    return [P(x0, z0, h), P(x1, z0, h), P(x1, z1, h), P(x0, z1, h)]


def a() -> str:
    ic = Icon()
    P = _persp(178, 92, 114, 98)
    ic.contact(128, 196, 112, 9, 0.5)
    # aluminium deck: thickness at the front, top surface going back
    top = _quad(P, -1, 1, 0, 1)
    front = [P(-1, 0), P(1, 0), P(1, 0, -12), P(-1, 0, -12)]
    ic.path(round_poly([P(-1.01, 1.01), P(1.01, 1.01), P(1.01, 0, -13.4), P(-1.01, 0, -13.4)], 6), fill="#2b2e33")
    ic.path(round_poly(front, 4), fill=ic.lin([(0, "#b7bcc2"), (1, "#7d838a")], 0, 178, 0, 190))
    ic.path(round_poly(top, 5), fill=ic.lin([(0, "#eceef0"), (1, "#c3c8ce")], 0, 86, 0, 178))
    ic.path(f"M{f(P(-0.96, 0)[0])} {f(178.8)}H{f(P(0.96, 0)[0])}", stroke="#fff", sw=1.2, op=0.8)
    # speaker holes along the back: a grid of small dark dots
    for row, z in enumerate((0.9, 0.95)):
        n = 26
        for i in range(n):
            x = -0.86 + 1.72 * i / (n - 1) + (0.033 if row else 0)
            if x > 0.88:
                continue
            px, py = P(x, z)
            ic.path(ellipse(px, py, 1.5, 1.1), fill="#3d4147")
    # the key well, then the key: front skirt and the slightly dished top face
    ic.path(round_poly(_quad(P, -0.66, 0.66, 0.1, 0.84), 12), fill="#141518")
    H = 15
    skirt = [P(-0.62, 0.13, 0), P(0.62, 0.13, 0), P(0.6, 0.15, H), P(-0.6, 0.15, H)]
    ic.path(round_poly([P(-0.63, 0.13, -1), P(0.63, 0.13, -1), P(0.63, 0.82, H), P(-0.63, 0.82, H)], 12), fill="#1d1f23")
    ic.path(round_poly(skirt, 6), fill=ic.lin([(0, "#e9ebee"), (1, "#a9aeb5")], 0, skirt[3][1], 0, skirt[0][1]))
    keytop = _quad(P, -0.6, 0.6, 0.15, 0.82, H)
    ic.path(round_poly(keytop, 12), fill=ic.lin([(0, "#ffffff"), (0.5, "#f4f5f7"), (1, "#dfe2e6")], 0, keytop[2][1], 0, keytop[0][1]))
    ic.path(round_poly(_quad(P, -0.52, 0.52, 0.22, 0.75, H), 10), fill=ic.lin([(0, "#000", 0.06), (1, "#fff", 0.0)], 0, keytop[2][1], 0, keytop[0][1]))
    tl, tr = keytop[3], keytop[2]
    ic.path(f"M{f(tl[0] + 12)} {f(tl[1] + 1.2)}H{f(tr[0] - 12)}", stroke="#fff", sw=1.3)
    # the eject mark, printed on the key: triangle and bar, in the key's own perspective
    tri = [P(-0.3, 0.44, H), P(0.3, 0.44, H), P(0, 0.72, H)]
    bar = _quad(P, -0.3, 0.3, 0.28, 0.37, H)
    ink = "#2a2d33"
    ic.path(round_poly(tri, 2.4), fill=ink)
    ic.path(round_poly(bar, 1.6), fill=ink)
    return ic.svg()


def _slice(x0, yt, yb, w, k=0.0):
    """A slice of bread: square sides and bottom, a domed crown with shoulders bulging past the sides (k insets it)."""
    x1 = x0 + w
    return (f"M{f(x0 + 6 + k)} {f(yb)}V{f(yt + 30)}C{f(x0 - 4 + k)} {f(yt + 26)} {f(x0 - 6 + k)} {f(yt + 8 + k * 0.6)} {f(x0 + 14)} {f(yt + 4 + k)}"
            f"C{f(x0 + 32)} {f(yt - 2 + k)} {f(x1 - 32)} {f(yt - 2 + k)} {f(x1 - 14)} {f(yt + 4 + k)}"
            f"C{f(x1 + 6 - k)} {f(yt + 8 + k * 0.6)} {f(x1 + 4 - k)} {f(yt + 26)} {f(x1 - 6 - k)} {f(yt + 30)}V{f(yb)}Z")


def _toast(ic, x0, yt, yb, w, seed):
    ic.path(_slice(x0, yt, yb, w, -1.3), fill="#2e1606")
    ic.path(_slice(x0, yt, yb, w), fill=ic.lin([(0, "#9a5522"), (1, "#6e3611")], 0, yt, 0, yb))
    ic.path(_slice(x0, yt, yb, w, 5), fill=ic.rad([(0, "#f3cf86"), (0.55, "#e0a552"), (1, "#b8702c")], x0 + w * 0.42, yt + 26, w * 0.62))
    # crumb: small pores in a loose grid, the same few shapes repeated
    rnd = seed
    for row in range(5):
        for col in range(7):
            rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
            px = x0 + 14 + col * (w - 28) / 6 + (rnd % 7 - 3) * 0.8
            py = yt + 16 + row * 11 + (rnd // 7 % 5 - 2) * 0.9
            if py > yb - 6:
                continue
            ic.path(ellipse(px, py, 1.6 + (rnd % 3) * 0.4, 1.0 + (rnd // 3 % 2) * 0.4), fill="#b9772f")
    ic.path(f"M{f(x0 + 10)} {f(yt + 12)}C{f(x0 + 22)} {f(yt + 3)} {f(x0 + 40)} {f(yt + 2)} {f(x0 + 54)} {f(yt + 3)}",
            stroke="#fff3cf", sw=1.6, op=0.55, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 206, 98, 8, 0.55)
    BX0, BX1, BY0, BY1 = 38, 218, 106, 198
    # bakelite feet
    for fx in (66, 190):
        ic.path(f"M{fx - 16} {BY1 - 4}H{fx + 16}V{BY1 + 3}A6 6 0 0 1 {fx + 10} {BY1 + 9}H{fx - 10}A6 6 0 0 1 {fx - 16} {BY1 + 3}Z",
                fill=ic.lin([(0, "#3a3b3e"), (1, "#0e0e10")], 0, BY1 - 4, 0, BY1 + 9), stroke="#050506", sw=1.2)
    # top face with the two slots, one behind the other
    ic.path(rrect(BX0 + 5.6, 92.6, BX1 - BX0 - 11.2, 26, 10.5), fill="#1b1d21")
    ic.path(rrect(BX0 + 7, 94, BX1 - BX0 - 14, 24, 9), fill=ic.lin([(0, "#b9bfc6"), (0.5, "#f4f6f8"), (1, "#a3aab2")], 0, 94, 0, 118))
    for sy in (98.5, 108):
        ic.path(rrect(64, sy, 128, 6, 3), fill="#0c0d0f")
    # back slice rising out of the back slot, then the lip in front of that slot
    _toast(ic, 76, 40, 101.5, 112, 7)
    ic.path(rrect(64, 101.2, 128, 3.4, 1.7), fill="#0c0d0f")
    ic.path("M66 104.9H190", stroke="#e9edf1", sw=1.4)
    # front slice, a little lower and to the left
    _toast(ic, 66, 54, 111, 112, 23)
    ic.path(rrect(64, 110.6, 128, 3.4, 1.7), fill="#0c0d0f")
    # chrome body: hard reflections, the room's horizon across the middle, warm toast reflected near the top
    body = rrect(BX0, 112, BX1 - BX0, BY1 - 112, 24)
    ic.path(rrect(BX0 - 1.5, 110.5, BX1 - BX0 + 3, BY1 - 112 + 3, 25.5), fill="#15171a")
    ic.path(body, fill=ic.lin([(0, "#f6f8fa"), (0.12, "#c3c9d0"), (0.3, "#eef1f4"), (0.48, "#6b727b"), (0.56, "#3d434a"),
                               (0.75, "#b6bcc3"), (1, "#7a818a")], 0, 112, 0, BY1))
    ic.path(body, fill=ic.lin([(0, "#000", 0.35), (0.14, "#000", 0), (0.86, "#000", 0), (1, "#000", 0.45)], BX0, 0, BX1, 0))
    ic.path(rrect(70, 118, 116, 9, 4.5), fill="#d89a4e", op=0.16)
    ic.path(f"M{BX0 + 22} 113.3H{BX1 - 22}", stroke="#fff", sw=1.3)
    # lever: a slot up the front, the bakelite knob sprung to the top
    ic.path(rrect(54, 128, 7, 52, 3.5), fill="#141518")
    ic.path(rrect(46, 124, 24, 12, 4), fill="#060607")
    ic.path(rrect(47.2, 125.2, 21.6, 9.6, 3.4), fill=ic.lin([(0, "#55575c"), (1, "#121214")], 0, 125, 0, 135))
    ic.path("M50 126.6H66", stroke="#9a9ca2", sw=1, op=0.8)
    # browning dial with its ring of marks
    dx, dy = 190, 160
    for k in range(9):
        a_ = math.radians(150 + k * 30)
        x0_, y0_ = dx + 14 * math.cos(a_), dy + 14 * math.sin(a_)
        ic.path(circle(x0_, y0_, 1.3), fill="#1d1f23")
    ic.path(circle(dx, dy, 10.4), fill="#060607")
    ic.path(circle(dx, dy, 9.2), fill=ic.rad([(0, "#6a6c71"), (1, "#141416")], dx - 3, dy - 3, 11))
    ic.path(f"M{dx} {dy}L{dx - 5} {dy - 6}", stroke="#e8e2d0", sw=1.8, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 108, 8, 0.55)
    X0, X1 = 24, 232
    # deck: top face going back to the slot, front face, walnut cheeks
    top = [(X0 + 10, 132), (X1 - 10, 132), (X1 - 26, 108), (X0 + 26, 108)]
    ic.path(poly([(X0 + 24.6, 106.6), (X1 - 24.6, 106.6), (X1 + 1.4, 134), (X1 + 1.4, 204), (X1 - 4, 209.4), (X0 + 4, 209.4),
                  (X0 - 1.4, 204), (X0 - 1.4, 134)]), fill="#1c1d20", stroke="#1c1d20", sw=1.4, extra=' stroke-linejoin="round"')
    ic.path(poly(top), fill=ic.lin([(0, "#8e949b"), (1, "#d5d9dd")], 0, 108, 0, 132))
    # the slot (behind the cassette)
    ic.path(round_poly([(70, 116), (186, 116), (189, 124), (67, 124)], 2), fill="#0b0b0c")
    # the cassette, tilted a little as it pops up
    with ic.group(transform="rotate(-4 128 122)"):
        CX0, CX1, CY0, CY1 = 60, 196, 26, 122
        shell = rrect(CX0, CY0, CX1 - CX0, CY1 - CY0, 6)
        ic.path(rrect(CX0 - 1.4, CY0 - 1.4, CX1 - CX0 + 2.8, CY1 - CY0 + 2.8, 7.4), fill="#0a0b0c")
        ic.path(shell, fill=ic.lin([(0, "#45484e"), (1, "#24262a")], 0, CY0, 0, CY1))
        ic.path(f"M{CX0 + 6} {CY0 + 1.2}H{CX1 - 6}", stroke="#8a9098", sw=1.2)
        # paper label with colour bands, and the reel window cut through it
        L = (CX0 + 9, CY0 + 8, CX1 - CX0 - 18, 60)
        ic.path(rrect(*L, 3), fill=ic.lin([(0, "#fbf7ec"), (1, "#e6dfcc")], 0, L[1], 0, L[1] + L[3]))
        for i, col in enumerate(("#e2532d", "#f0a030", "#f4d04a")):
            ic.path(f"M{L[0]} {L[1] + 41 + i * 6}H{L[0] + L[2]}V{L[1] + 46 + i * 6}H{L[0]}Z", fill=col)
        ic.path(rrect(L[0] + 8, L[1] + 7, 62, 3.2, 1.6), fill="#3a3f63")
        ic.path(rrect(L[0] + 74, L[1] + 7, 26, 3.2, 1.6), fill="#3a3f63")
        W = (94, CY0 + 19, 68, 24)
        ic.path(rrect(W[0] - 1, W[1] - 1, W[2] + 2, W[3] + 2, 5), fill="#5d5649")
        ic.path(rrect(*W, 4), fill="#2a2420")
        # tape wound on the reels, the hubs with their teeth
        for hx, wound in ((110, 11), (146, 8.4)):
            hy = W[1] + W[3] / 2
            ic.path(circle(hx, hy, wound), fill=ic.rad([(0, "#7a4a28"), (1, "#3d2310")], hx, hy, wound))
        for hx in (110, 146):
            hy = W[1] + W[3] / 2
            ic.path(circle(hx, hy, 6.6), fill="#f4f1ea", stroke="#5d5649", sw=0.8)
            for k in range(6):
                ax, ay = hx + 4.3 * math.cos(math.radians(k * 60)), hy + 4.3 * math.sin(math.radians(k * 60))
                ic.path(circle(ax, ay, 1.1), fill="#5d5649")
            ic.path(circle(hx, hy, 2.6), fill="#2a2420")
        ic.path(f"M{W[0] + 3} {W[1] + 1.4}H{W[0] + W[2] - 3}", stroke="#fff", sw=1, op=0.45)
        # the trapezoid at the bottom with its screws
        ic.path(round_poly([(84, CY1), (172, CY1), (164, CY1 - 20), (92, CY1 - 20)], 2.4), fill=ic.lin([(0, "#3a3d42"), (1, "#1c1d20")], 0, CY1 - 20, 0, CY1))
        ic.path("M93 103.6H163", stroke="#7a8088", sw=1)
        for sx, sy in ((CX0 + 7, CY0 + 6), (CX1 - 7, CY0 + 6), (CX0 + 7, CY1 - 8), (CX1 - 7, CY1 - 8), (128, CY1 - 10)):
            bolt(ic, sx, sy, 2.4)
    # the lip of the top face in front of the slot covers the bottom of the cassette
    ic.path(poly([(X0 + 10, 132), (X1 - 10, 132), (X1 - 18, 120), (X0 + 18, 120)]), fill=ic.lin([(0, "#b4b9bf"), (1, "#dfe2e5")], 0, 120, 0, 132))
    ic.path("M60 120.6H196", stroke="#000", sw=1.6, op=0.45)
    ic.path(f"M{X0 + 11} 132.6H{X1 - 11}", stroke="#fff", sw=1.1, op=0.9)
    # walnut cheeks
    for (a0, a1) in ((X0, X0 + 14), (X1 - 14, X1)):
        ic.path(rrect(a0, 132, a1 - a0, 76, 4), fill=ic.lin([(0, "#8a4e26"), (0.5, "#5e3216"), (1, "#3e1f0c")], a0, 0, a1, 0))
        for g in range(3):
            gx = a0 + 3.5 + g * 3.5
            ic.path(f"M{gx} 136C{gx + 1.4} 160 {gx - 1.4} 182 {gx} 204", stroke=mix("#2a1406", "#6a3a1a", 0.5), sw=0.8)
    # silver front with the row of piano keys, the eject key pressed down
    FX0, FX1 = X0 + 14, X1 - 14
    ic.path(f"M{FX0} 132H{FX1}V208H{FX0}Z", fill=ic.lin([(0, "#e7eaed"), (0.55, "#b9bec4"), (1, "#8e949b")], 0, 132, 0, 208))
    ic.path(f"M{FX0} 133H{FX1}", stroke="#fff", sw=1.2)
    for i in range(6):     # speaker grille slits
        ic.path(rrect(FX0 + 12, 142 + i * 3.4, 46, 1.6, 0.8), fill="#5a5f66")
    ic.path(rrect(FX1 - 58, 141, 46, 18, 3), fill="#1b1c1e")
    ic.path(rrect(FX1 - 56.5, 142.5, 43, 15, 2), fill=ic.lin([(0, "#f6e6b0"), (1, "#d9c27a")], 0, 142, 0, 158))
    ic.path(f"M{FX1 - 52} 155L{FX1 - 35} 146", stroke="#c02a1a", sw=1.4, extra=' stroke-linecap="round"')
    ic.path(circle(FX1 - 35, 157, 2.2), fill="#3a3a3a")
    ic.path(rrect(FX0 + 6, 170, FX1 - FX0 - 12, 34, 3), fill="#141517")
    keys = 6
    kw = (FX1 - FX0 - 16) / keys
    cols = ["#d8dbdf"] * keys
    cols[1] = "#d23a2a"
    for i in range(keys):
        kx = FX0 + 8 + i * kw
        down = 6 if i == keys - 1 else 0
        ic.path(rrect(kx + 1, 172 + down, kw - 2, 30 - down, 2.5), fill=ic.lin([(0, shade_up(cols[i])), (1, cols[i])], 0, 172 + down, 0, 202))
        ic.path(f"M{f(kx + 3)} {173.2 + down}H{f(kx + kw - 3)}", stroke="#fff", sw=1, op=0.8)
    # the eject mark on the pressed key
    kx = FX0 + 8 + (keys - 1) * kw + kw / 2
    ic.path(round_poly([(kx - 7, 191), (kx + 7, 191), (kx, 183)], 0.9), fill="#2a2d33")
    ic.path(rrect(kx - 7, 193.4, 14, 2.6, 0.6), fill="#2a2d33")
    return ic.svg()


def shade_up(hexc: str) -> str:
    return mix("#ffffff", hexc, 0.45)


DESIGNS = {"a": a, "b": b, "c": c}
