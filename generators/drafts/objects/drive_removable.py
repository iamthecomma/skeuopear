"""Removable drive (pen drive): three different objects.
a  Swivel stick — a cherry-red gloss stick with a steel swivel cover swung open on its rivet to show the plug.
b  Walnut stick — a stick turned from walnut, the grain running along it, its walnut cap pulled off and lying beside it.
c  Brass key — a pen drive made as a key: a round brass bow with an engraved ring, a steel key ring through it, the plug as blade.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, poly, shade, f
from .devkit import lamp, usb_plug

TITLES = {"a": "Swivel stick", "b": "Walnut stick", "c": "Brass key"}
RED = "#c8322a"
WALNUT = "#7a4a2a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 216, 92, 9, 0.5)
    with ic.group(transform="rotate(-32 128 128) translate(0 6)"):
        # plug
        usb_plug(ic, 110, 160, 36, 46)
        # body: glossy cherry plastic
        X, Y, W, H = 102, 30, 52, 136
        ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, shade(RED, 0.3)), (0.45, RED), (1, shade(RED, -0.45))], X, 0, X + W, 0), "#3a0c08", 1.3)
        ic.path(rrect(X + 7, Y + 6, 10, H - 16, 5), fill=ic.lin([(0, "#fff", 0.6), (1, "#fff", 0.04)], 0, Y, 0, Y + H))
        ic.path(rrect(X + 6, Y + H - 6, W - 12, 6, 2), fill=shade(RED, -0.55))
        lamp(ic, X + W / 2, Y + H - 26, 3.4, "#7cc8ff")
        # swivel cover: a steel plate swung out on its rivet near the top of the body
        px, py = X + W / 2, Y + 22
        with ic.group(transform=f"rotate(-34 {px} {py})"):
            cover = rrect(px - 30, py - 20, 60, 178, 30)
            ic.solid(cover, ic.lin([(0, "#8d939a"), (0.3, "#f4f5f7"), (0.55, "#c7cbd0"), (1, "#7b8087")], px - 30, 0, px + 30, 0), "#24272b", 1.3)
            ic.path(inset(px - 30, py - 20, 60, 178, 30, 1.2), stroke="#fff", sw=1.2, op=0.8)
            ic.path(rrect(px - 20, py + 60, 40, 80, 20), fill=ic.lin([(0, "#b3b8be"), (1, "#e3e6e9")], 0, py + 60, 0, py + 140))
            ic.path(circle(px, py + 146, 7), fill="#24272b")
            ic.path(circle(px, py + 146, 5.6), fill=ic.lin([(0, "#3a3d42"), (1, "#6a6f76")], 0, py + 140, 0, py + 152))
        ic.path(circle(px, py, 9), fill="#24272b")
        ic.path(circle(px, py, 7.8), fill=ic.rad([(0, "#fdfdfe"), (0.7, "#bfc4ca"), (1, "#80868e")], px - 2.5, py - 2.5, 10))
    return ic.svg()


def walnut(ic: Icon, X, Y, W, H, r, grain=7):
    """A piece of walnut: warm brown, lit from the left, grain lines running its length (opaque, a shade lighter/darker)."""
    ic.solid(rrect(X, Y, W, H, r), ic.lin([(0, shade(WALNUT, 0.3)), (0.4, WALNUT), (1, shade(WALNUT, -0.45))], X, 0, X + W, 0), "#24130a", 1.3)
    for i in range(grain):
        gx = X + 6 + i * (W - 12) / (grain - 1)
        wob = 3 if i % 2 else -3
        ic.path(f"M{f(gx)} {Y + r * 0.6}C{f(gx + wob)} {f(Y + H * 0.3)} {f(gx - wob)} {f(Y + H * 0.6)} {f(gx + wob * 0.5)} {Y + H - r * 0.6}",
                stroke=shade(WALNUT, -0.3 if i % 2 else 0.18), sw=1.2)


def b() -> str:
    ic = Icon()
    ic.contact(122, 218, 100, 9, 0.5)
    with ic.group(transform="rotate(-28 108 128)"):
        usb_plug(ic, 90, 160, 36, 46)
        ic.path(rrect(96, 152, 24, 12, 2), fill="#2a1408")
        # a steel loop for a lanyard at the far end
        ic.path(ring(108, 30, 10, 6), fill=ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 20, 0, 40), extra=' fill-rule="evenodd"')
        ic.path(ring(108, 30, 10.8, 5.2), fill="none", stroke="#24272b", sw=0.8, extra=' fill-rule="evenodd"')
        walnut(ic, 78, 34, 60, 126, 16)
        ic.path(rrect(84, 40, 10, 112, 5), fill=ic.lin([(0, "#fff", 0.35), (1, "#fff", 0.03)], 0, 40, 0, 152))
    # the cap, pulled off, lying at the right: its open end shows the dark inside
    with ic.group(transform="rotate(-28 196 164)"):
        walnut(ic, 170, 132, 52, 64, 14, 5)
        ic.path(rrect(178, 182, 36, 10, 3), fill="#140a05")
        ic.path(rrect(176, 138, 8, 44, 4), fill=ic.lin([(0, "#fff", 0.3), (1, "#fff", 0.03)], 0, 138, 0, 182))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 218, 88, 9, 0.5)
    brass = [(0, "#fbe7a6"), (0.45, "#d9a845"), (1, "#8a5f18")]
    with ic.group(transform="rotate(-38 128 128) translate(0 -6)"):
        bx, by, br = 128, 82, 50
        # key ring through the hole: steel, drawn behind the bow (it shows through the hole and above it)
        ic.path(ring(bx, 44, 26, 21), fill="#24272b", extra=' fill-rule="evenodd"')
        ic.path(ring(bx, 44, 25, 22), fill=ic.lin([(0, "#fdfdfe"), (0.5, "#a9aeb5"), (1, "#e3e6e9")], bx - 25, 20, bx + 25, 70), extra=' fill-rule="evenodd"')
        # plug (the blade) and the collar
        usb_plug(ic, bx - 17, 150, 34, 50)
        ic.solid(rrect(bx - 20, 124, 40, 30, 4), ic.lin(brass, bx - 20, 0, bx + 20, 0), "#3a2606", 1.2)
        for k in range(3):
            ic.path(f"M{bx - 19} {130 + k * 8}H{bx + 19}", stroke="#7a5212", sw=1.4)
            ic.path(f"M{bx - 19} {131.6 + k * 8}H{bx + 19}", stroke="#fff1c2", sw=0.9)
        # the bow: a round brass plate with the hole for the ring
        hole = circle(bx, by - 30, 9)
        ic.path(circle(bx, by, br + 1.4) + " " + circle(bx, by - 30, 9 - 1.2), fill="#3a2606", extra=' fill-rule="evenodd"')
        ic.path(circle(bx, by, br) + " " + hole, fill=ic.rad(brass, bx - 18, by - 18, br * 1.5), extra=' fill-rule="evenodd"')
        # engraved ring and a raised boss in the middle
        ic.path(circle(bx, by + 6, 30), stroke="#7a5212", sw=2.2)
        ic.path(circle(bx + 0.8, by + 7, 30), stroke="#fff1c2", sw=1, op=0.9)
        ic.path(circle(bx, by + 6, 17), fill=ic.rad([(0, "#fff4cc"), (0.6, "#e0b45a"), (1, "#9a6c1e")], bx - 6, by, 22), stroke="#5a3c0c", sw=1)
        # the front part of the ring, over the bow's top edge
        ic.path(f"M{bx - 7} {by - 38}A25 25 0 0 0 {bx + 7} {by - 38}", stroke="#24272b", sw=4.4)
        ic.path(f"M{bx - 7} {by - 38}A25 25 0 0 0 {bx + 7} {by - 38}", stroke="#e3e6e9", sw=2.6)
        ic.path(circle(bx, by, br - 1.2), stroke="#fff1c2", sw=1.2, op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
