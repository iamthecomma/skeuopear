"""Calendar files (ICS, VCS, journal …) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a printed month: the month bar, seven columns of days, today ringed in red; the type on a red band.
b  Tear-off block — a day-per-page block on a card back: red binding with the type, the big day number, torn stubs above.
c  Perpetual calendar — a walnut desk stand with two number cubes and a month block, the type on a brass plate.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Tear-off block", "c": "Perpetual calendar"}
RED = "#d8433a"
LABEL = "ICS"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 28, 64, 9, 2), fill="#2a2a33")
    ic.path(rrect(58, 42, 40, 3, 1.5), fill="#8a8a94")
    # weekday initials as small bars, then 5 rows × 7 days; weekends in red, today ringed
    x0, y0, cw, rh = 60, 74, 20, 21
    for c in range(7):
        ic.path(rrect(x0 + c * cw + 4, y0 - 8, 10, 3.4, 1.7), fill=RED if c >= 5 else "#5a5a66")
    ic.path(f"M58 {y0 - 2.5}H198", stroke="#c8c4b8", sw=1.2)
    for r in range(5):
        for c in range(7):
            n = r * 7 + c + 1
            if n > 30:
                continue
            cx, cy = x0 + c * cw + 9, y0 + r * rh + 9
            ic.add(L.paths(str(n), cx, cy, 9, RED if c >= 5 else "#3a3a44"))
            if n == 25:
                ic.path(circle(cx, cy, 9.5), fill="none", stroke=RED, sw=2.6)
    D.foot_label(ic, LABEL, RED, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 238, 92, 7, 0.55)
    # the grey card back, the stack of pages (their edges repeated at the foot), the top page
    ic.solid(rrect(40, 30, 176, 204, 4), ic.lin([(0, "#8a8e94"), (1, "#5a5e64")], 0, 30, 0, 234), "#2a2c30", 1.2)
    ic.solid(rrect(46, 52, 164, 176, 2), "#ece8de", "#6a665c", 1.0)
    for k in range(5):
        ic.path(f"M47 {226 - k * 3}H209", stroke="#c8c2b2" if k % 2 else "#f4f1e8", sw=1.4)
    ic.solid(rrect(46, 52, 164, 160, 2), ic.lin([(0, "#ffffff"), (1, "#f0ece2")], 0, 52, 0, 212), "#6a665c", 1.0)
    # the red binding with the type, two rivets, torn stubs of yesterday's page under it
    for k in range(10):
        x = 52 + k * 16
        ic.path(poly([(x, 56), (x + 8, 56), (x + 6, 62), (x + 2, 60)]), fill="#e8e4da")
    ic.solid(rrect(36, 24, 184, 34, 4), ic.lin([(0, shade(RED, 0.15)), (1, shade(RED, -0.25))], 0, 24, 0, 58), "#5a0e08", 1.2)
    ic.path("M40 26.6H216", stroke="#ffffff", sw=1.4, op=0.4)
    ic.add(L.label(LABEL, 128, 41, 20, "#ffffff", 80, under=shade(RED, -0.45)))
    for x in (52, 204):
        ic.path(circle(x, 41, 5), fill=ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], x - 5, 36, x + 5, 46))
    # the day: month bar, the big number, the weekday bar
    ic.path(rrect(94, 74, 68, 6, 3), fill=RED)
    ic.add(L.paths("25", 128, 134, 74, "#25262c"))
    ic.path(rrect(100, 184, 56, 6, 3), fill="#5a5a66")
    return ic.svg()


def cube(ic: Icon, x, y, s, digit, wood=("#f6ead2", "#d8c4a0", "#a8906a")):
    """A painted number cube: front face with the digit, a top face and a right face in perspective."""
    d = s * 0.22
    ic.solid(poly([(x, y), (x + d, y - d), (x + s + d, y - d), (x + s, y)]),
             ic.lin([(0, "#ffffff"), (1, wood[0])], 0, y - d, 0, y), "#3a2a14", 1.0)
    ic.solid(poly([(x + s, y), (x + s + d, y - d), (x + s + d, y + s - d), (x + s, y + s)]),
             ic.lin([(0, wood[1]), (1, wood[2])], x + s, 0, x + s + d, 0), "#3a2a14", 1.0)
    ic.solid(rrect(x, y, s, s, 2), ic.lin([(0, "#ffffff"), (1, wood[0])], 0, y, 0, y + s), "#3a2a14", 1.1)
    ic.add(L.paths(digit, x + s / 2, y + s / 2, s * 0.62, "#25262c"))


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.55)
    walnut = lambda y0, y1: ic.lin([(0, "#a8744a"), (0.5, "#7a4a28"), (1, "#4a2a14")], 0, y0, 0, y1)
    # the walnut stand: a base with a lip, a back rest
    ic.solid("M30 120H226V200H30Z", walnut(120, 200), "#2a1608", 1.2)
    for k in range(6):
        ic.path(f"M34 {130 + k * 12}H222", stroke="#5a3418", sw=1.2, op=0.5)
    ic.solid("M16 196H240V222H16Z", walnut(196, 222), "#2a1608", 1.2)
    ic.path("M20 198.4H236", stroke="#d8a878", sw=1.4, op=0.6)
    # two number cubes and the month block standing in front
    cube(ic, 40, 60, 66, "2")
    cube(ic, 118, 60, 66, "5")
    ic.solid(rrect(36, 138, 156, 36, 3), ic.lin([(0, "#e8584a"), (1, "#a82a20")], 0, 138, 0, 174), "#4a0a06", 1.1)
    ic.add(L.paths("NOV", 114, 156, 22, "#ffffff"))
    # brass plate with the type on the base
    D.plate(ic, 128, 209, 84, 22, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
