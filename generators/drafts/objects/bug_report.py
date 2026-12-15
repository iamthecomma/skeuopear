"""Bug report (DrKonqi / crash handler): three different objects.
a  Specimen jar — a glass collecting jar with a cork, a paper label, a chestnut beetle climbing a twig inside.
b  Flight recorder — the orange crash recorder: a ribbed memory drum on a base box, reflective bands, a beacon.
c  Display case — a walnut entomology box under glass, an emerald beetle pinned on cream board with a written label.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Specimen jar", "b": "Flight recorder", "c": "Display case"}


def beetle(ic, x, y, s, rot, shell, sheen):
    """A beetle seen from above, centred at (x, y), body length about 2*s: legs and antennae first, then head, thorax, wing cases."""
    with ic.group(transform=f"translate({f(x)} {f(y)}) rotate({f(rot)})"):
        leg = shade(shell, -0.7)
        for sx in (-1, 1):
            for (ax, ay), (bx, by), (cx, cy) in (((0.3, -0.25), (0.75, -0.5), (0.85, -0.85)), ((0.35, 0.05), (0.9, 0.05), (1.05, 0.35)),
                                                 ((0.3, 0.35), (0.75, 0.65), (0.8, 1.05))):
                ic.path(f"M{f(sx * ax * s)} {f(ay * s)}L{f(sx * bx * s)} {f(by * s)}L{f(sx * cx * s)} {f(cy * s)}", stroke=leg,
                        sw=s * 0.07, extra=' stroke-linecap="round" stroke-linejoin="round"')
            ic.path(f"M{f(sx * 0.12 * s)} {f(-0.95 * s)}Q{f(sx * 0.35 * s)} {f(-1.35 * s)} {f(sx * 0.5 * s)} {f(-1.4 * s)}", stroke=leg,
                    sw=s * 0.05, extra=' stroke-linecap="round"')
        rim = shade(shell, -0.8)
        ic.solid(ellipse(0, -0.9 * s, 0.2 * s, 0.16 * s), shade(shell, -0.55), rim, 0.9)
        ic.solid(f"M{f(-0.36 * s)} {f(-0.42 * s)}Q{f(-0.36 * s)} {f(-0.82 * s)} 0 {f(-0.82 * s)}Q{f(0.36 * s)} {f(-0.82 * s)} "
                 f"{f(0.36 * s)} {f(-0.42 * s)}Z", ic.lin([(0, shade(shell, 0.2)), (1, shade(shell, -0.5))], 0, -0.82 * s, 0, -0.42 * s), rim, 1)
        el = (f"M0 {f(-0.42 * s)}H{f(-0.4 * s)}C{f(-0.56 * s)} {f(-0.1 * s)} {f(-0.5 * s)} {f(0.7 * s)} 0 {f(1.02 * s)}"
              f"C{f(0.5 * s)} {f(0.7 * s)} {f(0.56 * s)} {f(-0.1 * s)} {f(0.4 * s)} {f(-0.42 * s)}Z")
        ic.solid(el, ic.rad([(0, sheen), (0.45, shell), (1, shade(shell, -0.6))], -0.18 * s, -0.15 * s, 1.1 * s), rim, 1.1)
        ic.path(f"M0 {f(-0.42 * s)}V{f(1.0 * s)}", stroke=rim, sw=s * 0.035)
        ic.path(f"M{f(-0.3 * s)} {f(-0.3 * s)}C{f(-0.38 * s)} {f(0)} {f(-0.36 * s)} {f(0.3 * s)} {f(-0.26 * s)} {f(0.5 * s)}", stroke="#fff",
                sw=s * 0.05, op=0.55, extra=' stroke-linecap="round"')


def a() -> str:
    ic = Icon()
    ic.contact(128, 228, 82, 8, 0.6)
    x0, x1, top, bot = 58, 198, 64, 222
    # inside: a twig, the beetle on it
    ic.path("M76 206C100 180 120 168 150 120C160 104 170 92 182 84", stroke="#3a2008", sw=7, extra=' stroke-linecap="round"')
    ic.path("M76 206C100 180 120 168 150 120C160 104 170 92 182 84", stroke="#8a5a2a", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M150 120C160 130 172 134 182 132", stroke="#3a2008", sw=4, extra=' stroke-linecap="round"')
    beetle(ic, 132, 122, 28, 32, "#8a3a12", "#f0a060")
    # glass jar body (translucent tint + edge shading), shoulder and rim
    body = f"M{x0} {top + 22}Q{x0} {top + 8} {x0 + 14} {top + 4}H{x1 - 14}Q{x1} {top + 8} {x1} {top + 22}V{bot - 10}Q{x1} {bot} {x1 - 10} {bot}H{x0 + 10}Q{x0} {bot} {x0} {bot - 10}Z"
    ic.path(body, fill=ic.lin([(0, "#9ad0e0", 0.55), (0.25, "#e8f8ff", 0.1), (0.75, "#bfe4f0", 0.12), (1, "#4a8aa0", 0.6)], x0, 0, x1, 0))
    ic.path(body, stroke="#1c3a44", sw=2.2)
    ic.path(f"M{x0 + 3} {top + 22}V{bot - 12}", stroke="#ffffff", sw=1.4, op=0.6)
    ic.path(rrect(x0 + 12, top + 26, 12, bot - top - 54, 6), fill="#fff", op=0.35)
    ic.path(rrect(x1 - 22, top + 40, 6, bot - top - 80, 3), fill="#fff", op=0.25)
    # paper label tied round the jar
    ic.solid(rrect(84, 176, 88, 30, 3), ic.lin([(0, "#fbf4e0"), (1, "#d8ccb0")], 0, 176, 0, 206), "#5a4a2a", 1.1)
    for k, w in enumerate((60, 42)):
        ic.path(rrect(94, 184 + k * 10, w, 4, 2), fill="#4a5a8a")
    # cork stopper
    ic.solid(f"M{x0 + 12} {top + 6}L{x0 + 8} {top - 30}H{x1 - 8}L{x1 - 12} {top + 6}Z",
             ic.lin([(0, "#e8c08a"), (0.5, "#c8945a"), (1, "#8a5a2a")], x0, 0, x1, 0), "#3a2008", 1.4)
    ic.solid(ellipse(128, top - 30, 60, 8), ic.lin([(0, "#f6dcae"), (1, "#c8945a")], 0, top - 38, 0, top - 22), "#3a2008", 1.2)
    for dx, dy in ((-34, -1), (-14, 2), (8, -2), (30, 1), (46, -1), (-46, 1), (-4, 4), (20, 4)):
        ic.path(circle(128 + dx, top - 30 + dy, 1.5), fill="#8a5a2a")
    for dx, dy in ((-40, -14), (-18, -8), (6, -18), (30, -10), (44, -20), (-30, -2), (16, 0)):
        ic.path(circle(128 + dx, top + dy, 1.5), fill="#7a4a1e")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 9, 0.6)
    org = lambda x0, x1: ic.lin([(0, "#ffb060"), (0.35, "#f47a14"), (1, "#a8420a")], x0, 0, x1, 0)
    # base box (chassis) with its top face
    ic.solid(poly([(16, 132), (190, 132), (240, 108), (240, 184), (190, 214), (16, 214)]), "#5a2a06", "#2a1002", 1.5)
    ic.solid(rrect(16, 132, 174, 82, 4), org(16, 190), "#2a1002", 1.5)
    ic.solid(poly([(190, 132), (240, 108), (240, 184), (190, 214)]), ic.lin([(0, "#c85a10"), (1, "#7a3006")], 190, 0, 240, 0), "#2a1002", 1.3)
    ic.solid(poly([(16, 132), (66, 108), (240, 108), (190, 132)]), ic.lin([(0, "#ffc890"), (1, "#f48a2a")], 0, 108, 0, 132), "#2a1002", 1.3)
    # reflective bands round the box
    for y in (150, 186):
        ic.path(rrect(16, y, 174, 10, 0), fill=ic.lin([(0, "#c8ccd0"), (0.3, "#ffffff"), (1, "#a8acb0")], 16, 0, 190, 0))
        ic.path(poly([(190, y), (240, y - 24), (240, y - 14), (190, y + 10)]), fill="#b8bcc0")
    # bolts in the corners
    for x, y in ((26, 142), (180, 142), (26, 204), (180, 204)):
        ic.solid(circle(x, y, 3.6), ic.rad([(0, "#fff"), (1, "#5a6067")], x - 1, y - 1, 4.4), "#1d1f22", 0.8)
    # the memory drum lying on top: a cylinder along x with ribs, end cap facing left
    dx0, dx1, dy, dr = 58, 186, 98, 24
    drum = ic.lin([(0, "#ffd0a0"), (0.3, "#f68a28"), (0.75, "#b8500c"), (1, "#7a3006")], 0, dy - dr, 0, dy + dr)
    ic.solid(f"M{dx0} {dy - dr}H{dx1}A10 {dr} 0 0 1 {dx1} {dy + dr}H{dx0}Z", drum, "#2a1002", 1.4)
    for k in range(5):
        x = dx0 + 24 + k * 22
        ic.path(f"M{x} {dy - dr}A10 {dr} 0 0 1 {x} {dy + dr}", stroke="#8a3a08", sw=2.2)
        ic.path(f"M{x + 2} {dy - dr + 1}A10 {dr - 1} 0 0 1 {x + 2} {dy + dr - 1}", stroke="#ffc890", sw=1, op=0.7)
    ic.path(f"M{dx0 + 4} {dy - dr + 3}H{dx1 - 2}", stroke="#fff", sw=1.4, op=0.7)
    ic.solid(ellipse(dx0, dy, 10, dr), ic.lin([(0, "#ffb060"), (1, "#a8420a")], 0, dy - dr, 0, dy + dr), "#2a1002", 1.3)
    ic.path(ellipse(dx0, dy, 5, 12), fill="#7a3006")
    # underwater beacon: a short steel cylinder on the front
    ic.solid(rrect(196, 154, 30, 18, 4), ic.lin([(0, "#f2f4f6"), (0.5, "#a8aeb5"), (1, "#4a5056")], 0, 154, 0, 172), "#1d1f22", 1.1,
             extra=' transform="rotate(-26 211 163)"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 110, 8, 0.6)
    # walnut frame box (with visible depth at the bottom and right)
    ic.solid(rrect(22, 30, 218, 200, 6), ic.lin([(0, "#6a3812"), (1, "#3a1c06")], 0, 30, 0, 230), "#140802", 1.5)
    ic.solid(rrect(16, 22, 214, 196, 6), ic.lin([(0, "#d0905a"), (0.5, "#9a5a2a"), (1, "#5a2e0e")], 16, 22, 230, 218), "#140802", 1.5)
    ic.path("M22 24.2H224", stroke="#ffd8a8", sw=1.3, op=0.75)
    # inner bevel then the cream board
    ic.path(rrect(32, 38, 182, 164, 2), fill="#3a1c06")
    ic.path(rrect(35, 41, 176, 158, 1), fill=ic.lin([(0, "#fbf6e8"), (1, "#e4dcc6")], 0, 41, 0, 199))
    # the frame casts a shadow on the board along the top and left
    ic.path("M35 41H211V49H43V199H35Z", fill="#8a7a5a", op=0.35)
    # pinned beetle and its shadow
    with ic.group(transform="translate(5 6)", op=0.22):
        beetle(ic, 123, 112, 38, 0, "#000000", "#000000")
    beetle(ic, 123, 112, 38, 0, "#1a8a5a", "#9ef0c0")
    ic.solid(circle(123, 100, 3.6), ic.rad([(0, "#fff"), (0.5, "#e0382a"), (1, "#6a0a04")], 122, 99, 4), "#3a0402", 0.8)
    # handwritten label (squiggles as filled pen strokes) on a paper slip
    ic.solid(rrect(84, 168, 78, 22, 1), "#fffdf6", "#8a7a5a", 0.8)
    ic.path("M90 178C94 174 98 182 102 176S110 180 114 176S122 180 126 177", stroke="#2a2a4a", sw=1.8, extra=' stroke-linecap="round"')
    ic.path("M90 185H140", stroke="#2a2a4a", sw=1.2, op=0.7)
    # glass sheen: one broad diagonal band over the case
    ic.path("M40 199L120 41H156L76 199Z", fill="#fff", op=0.12)
    ic.path("M140 199L180 121V150L166 199Z", fill="#fff", op=0.08)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
