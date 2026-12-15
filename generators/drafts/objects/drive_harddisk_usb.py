"""USB hard disk: three different objects, each with its cable and plug.
a  Pocket drive — a glossy sky-blue plastic slab with a grip of dimples and a blue lamp, its cable curling down to a plug.
b  Desk tower — a tall graphite enclosure on a foot, ribbed sides and a blue light strip; the cable runs out behind it.
c  Drive dock — a black dock with a bare drive slotted into its top, a lit lamp in front and the plug lying beside it.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, f
from .devkit import screw, label_lines, barcode, lamp, usb_plug

TITLES = {"a": "Pocket drive", "b": "Desk tower", "c": "Drive dock"}
BLUE = "#3d9be0"


def cable(ic: Icon, d, w=7.0, color="#d9dce0"):
    """A round cable along path d: dark rim, body, a thin light line along its top."""
    ic.path(d, stroke="#25282c", sw=w + 2.4, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(d, stroke=color, sw=w, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(d, stroke="#fff", sw=w * 0.25, op=0.7, extra=f' stroke-linecap="round" transform="translate({f(-w * 0.18)} {f(-w * 0.18)})"')


def a() -> str:
    ic = Icon()
    ic.contact(124, 206, 104, 9, 0.55)
    X, Y, W, H, R = 24, 70, 176, 126, 26
    # rubber bumper: the outer shell, charcoal, with the cable groove running round it
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#4a5560"), (1, "#1c2228")], 0, Y, 0, Y + H), "#07090b", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke="#7d8a96", sw=1.2)
    g = 7.5                                # the groove's centre line, 7.5 units inside the edge
    ic.path(inset(X, Y, W, H, R, g), stroke="#0b0e11", sw=6.4)
    # the cable lying in the groove: from the bottom-left corner, along the bottom, up the right side to the plug
    run = (f"M{X + g + 18} {Y + H - g}H{X + W - R}A{R - g} {R - g} 0 0 0 {X + W - g} {Y + H - R}V{Y + 30}")
    ic.path(run, stroke="#f2f3f5", sw=4.8, extra=' stroke-linecap="round"')
    ic.path(run, stroke="#9aa0a7", sw=1.2, op=0.8, extra=' transform="translate(0.8 1.2)"')
    # the plug clipped into the top-right corner, sticking up out of the shell
    ic.solid(rrect(X + W - g - 8, Y + 14, 16, 18, 2.5), ic.lin([(0, "#3a3d42"), (1, "#16171a")], X + W - 16, 0, X + W, 0), "#08090a", 1)
    usb_plug(ic, X + W - g - 6.5, Y - 8, 13, 24, down=False)
    # the blue face inside the bumper: glossy plastic
    FX, FY, FW, FH, FR = X + 15, Y + 15, W - 30, H - 30, R - 14
    ic.solid(rrect(FX, FY, FW, FH, FR), ic.lin([(0, shade(BLUE, 0.35)), (0.5, BLUE), (1, shade(BLUE, -0.35))], 0, FY, 0, FY + FH), "#0c2a44", 1)
    ic.path(inset(FX, FY, FW, FH, FR, 1.1), stroke=shade(BLUE, 0.7), sw=1.2)
    # the shallow dish in the middle of the face, and the lamp under it
    dcx, dcy, dr = FX + FW / 2, FY + FH / 2 - 4, 30
    ic.path(circle(dcx, dcy, dr + 1.6), fill=ic.lin([(0, shade(BLUE, -0.5)), (1, shade(BLUE, 0.65))], 0, dcy - dr, 0, dcy + dr))
    ic.path(circle(dcx, dcy, dr), fill=ic.lin([(0, shade(BLUE, -0.2)), (1, shade(BLUE, 0.2))], 0, dcy - dr, 0, dcy + dr))
    lamp(ic, dcx, FY + FH - 10, 3.4, "#9fe0ff")
    # gloss along the top of the face
    ic.path(f"M{FX + 6} {FY + 22}C{FX + 6} {FY + 9} {FX + 12} {FY + 5} {FX + 24} {FY + 5}H{FX + FW - 24}C{FX + FW - 12} {FY + 5} {FX + FW - 6} {FY + 9} {FX + FW - 6} {FY + 22}"
            f"C{FX + FW - 50} {FY + 15} {FX + 50} {FY + 15} {FX + 6} {FY + 22}Z", fill=ic.lin([(0, "#fff", 0.6), (1, "#fff", 0.05)], 0, FY + 5, 0, FY + 22))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 92, 8, 0.6)
    # cable from behind the tower to the plug on the floor at the left
    cable(ic, "M118 196C96 198 72 204 60 212", 6, "#2c2f33")
    ic.solid(rrect(34, 205, 26, 12, 2), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 205, 0, 217), "#08090a", 1)
    with ic.group(transform="rotate(-90 34 211)"):
        usb_plug(ic, 29, 211, 12, 22, down=False)
    # foot
    ic.solid(rrect(84, 204, 104, 14, 5), ic.lin([(0, "#6a6f76"), (1, "#25282c")], 0, 204, 0, 218), "#0b0c0d", 1.2)
    # tower body
    X, Y, W, H, R = 92, 22, 88, 186, 12
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#5c6168"), (0.25, "#3b3f45"), (0.8, "#24272b"), (1, "#15171a")], X, 0, X + W, 0), "#050506", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#b9bec5"), (1, "#3b3f45")], 0, Y, 0, Y + H), sw=1.2)
    # ribs on the side face (left), each a dark groove with a light lip
    for i in range(13):
        ry = Y + 18 + i * 12
        ic.path(rrect(X + 8, ry, 22, 4, 2), fill="#141518")
        ic.path(f"M{X + 9} {ry + 5}H{X + 29}", stroke="#80868e", sw=1)
    # front panel: a raised plate with the light strip and a lamp
    ic.solid(rrect(X + 40, Y + 12, 38, H - 24, 6), ic.lin([(0, "#43474d"), (1, "#1e2023")], X + 40, 0, X + 78, 0), "#0a0b0c", 1)
    ic.path(rrect(X + 55, Y + 26, 8, H - 72, 4), fill="#0b1824")
    ic.path(rrect(X + 56.5, Y + 28, 5, H - 76, 2.5), fill=ic.lin([(0, "#e9f6ff"), (0.4, "#7cc8ff"), (1, "#2a7fd0")], 0, Y + 28, 0, Y + H - 48))
    lamp(ic, X + 59, Y + H - 30, 4.4, "#7cc8ff")
    ic.path(f"M{X + 10} {Y + 3}H{X + W - 10}", stroke="#d0d4d9", sw=1.2, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 8, 0.6)
    # plug and cable lying at the right
    cable(ic, "M196 200C206 204 212 212 220 214", 5.5, "#2c2f33")
    ic.solid(rrect(216, 208, 14, 12, 2), "#1d1f22", "#08090a", 1)
    with ic.group(transform="rotate(-90 230 214)"):
        usb_plug(ic, 225, 214, 10, 18, down=False)
    # the drive standing in the slot (drawn first; the dock's lip covers its foot)
    DX, DY, DW, DH = 70, 18, 116, 140
    ic.solid(rrect(DX, DY, DW, DH, 7), ic.lin([(0, "#f5f6f8"), (0.6, "#d3d7db"), (1, "#a9aeb5")], DX, 0, DX + DW, 0), "#2a2d31", 1.3)
    ic.path(inset(DX, DY, DW, DH, 7, 1.1), stroke="#fff", sw=1.1)
    pcx, pcy = DX + DW / 2, DY + 44
    ic.path(circle(pcx, pcy, 34), stroke="#9aa0a7", sw=1.4)
    ic.path(circle(pcx, pcy, 34), stroke="#fff", sw=1, extra=' transform="translate(0.9 1)"')
    ic.path(circle(pcx, pcy, 9), fill=ic.rad([(0, "#fdfdfe"), (1, "#8d939a")], pcx - 3, pcy - 3, 11), stroke="#4a4e54", sw=0.8)
    for sx, sy in ((DX + 8, DY + 8), (DX + DW - 8, DY + 8)):
        screw(ic, sx, sy, 3)
    ic.path(rrect(DX + 14, DY + 90, DW - 28, 40, 2), fill="#fbfbf8")
    ic.path(rrect(DX + 14, DY + 90, DW - 28, 9, 2), fill=BLUE)
    label_lines(ic, DX + 20, DY + 104, [DW - 50, DW - 66], 6, 2.4, "#55575c")
    barcode(ic, DX + 20, DY + 117, 40, 8)
    # dock: black, wider at the foot, a lip around the slot, a lamp in front
    dock = poly([(52, 150), (204, 150), (216, 214), (40, 214)])
    ic.solid(dock, ic.lin([(0, "#4a4e54"), (0.15, "#2c2f33"), (1, "#121315")], 0, 150, 0, 214), "#050506", 1.4)
    ic.path("M53.5 152H202.5", stroke="#9aa0a7", sw=1.4)
    ic.path(rrect(DX - 6, 148, DW + 12, 9, 3), fill=ic.lin([(0, "#0b0c0d"), (1, "#2a2d31")], 0, 148, 0, 157))
    ic.path(f"M{DX - 2} 156.5H{DX + DW + 2}", stroke="#6a6f76", sw=1)
    lamp(ic, 128, 190, 5, "#7cc8ff")
    for k in range(6):
        ic.path(rrect(66 + k * 7, 186, 3, 9, 1.5), fill="#0b0c0d")
        ic.path(rrect(166 + k * 7, 186, 3, 9, 1.5), fill="#0b0c0d")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
