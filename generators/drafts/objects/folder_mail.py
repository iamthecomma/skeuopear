"""Mail folder (folder-mail): three different objects.
a  Folder of letters — the approved manila folder with envelopes standing in it instead of papers, one airmail.
b  Rural mailbox — a steel country mailbox on a wooden post, its red flag up, a letter sticking out of the door.
c  Pigeonholes — a walnut sorting case of nine cubbies, letters and parcels filed in most of them.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from . import folder

TITLES = {"a": "Folder of letters", "b": "Rural mailbox", "c": "Pigeonholes"}


def envelope(ic, x, y, w, h, rot=0.0, tone="#fbf8ee", back=False, airmail=False, rim="#6f6650"):
    with ic.group(transform=f"rotate({f(rot)} {f(x + w / 2)} {f(y + h / 2)})"):
        ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, shade(tone, 0.4)), (1, shade(tone, -0.1))], 0, y, 0, y + h), rim, 1)
        if airmail:
            n = int((2 * (w + h)) // 12)
            for k in range(int(w // 12)):
                for yy in (y + 1, y + h - 5):
                    ic.path(poly([(x + 2 + k * 12, yy), (x + 8 + k * 12, yy), (x + 12 + k * 12, yy + 4), (x + 6 + k * 12, yy + 4)]),
                            fill="#c8282a" if k % 2 else "#1e4aa8")
        if back:
            ic.path(f"M{f(x + 1)} {f(y + 1)}L{f(x + w / 2)} {f(y + h * 0.58)}L{f(x + w - 1)} {f(y + 1)}Z", fill=shade(tone, -0.08))
            ic.path(f"M{f(x + 1)} {f(y + 1)}L{f(x + w / 2)} {f(y + h * 0.58)}L{f(x + w - 1)} {f(y + 1)}", stroke=rim, sw=0.9)
            ic.path(f"M{f(x + 1)} {f(y + h - 1)}L{f(x + w * 0.42)} {f(y + h * 0.5)}M{f(x + w - 1)} {f(y + h - 1)}L{f(x + w * 0.58)} {f(y + h * 0.5)}",
                    stroke=shade(tone, -0.2), sw=0.8)
        else:
            sw_, sh = w * 0.16, h * 0.26
            # the stamp: red, with an inset lighter print as a filled bevel (was a 0.7 white hairline frame, Q4)
            ic.solid(rrect(x + w - sw_ - 5, y + 5, sw_, sh, 0.5), ic.lin([(0, "#e8584a"), (1, "#8a1a14")], 0, y + 5, 0, y + 5 + sh), "#4a0a04", 0.6)
            ic.path(rrect(x + w - sw_ - 3.4, y + 6.6, sw_ - 3.2, sh - 3.2, 0.5), fill=ic.lin([(0, "#ff9686"), (1, "#c23a2c")], 0, y + 6, 0, y + 5 + sh),
                    op=0.85)
            for k, lw in enumerate((0.4, 0.32, 0.36)):
                ic.path(rrect(x + w * 0.34, y + h * (0.48 + k * 0.14), w * lw, h * 0.06, h * 0.03), fill="#4a4a5a")


def a() -> str:
    ic = Icon()
    def sheets(ic):
        envelope(ic, 36, 70, 112, 70, -3, "#fbf8ee", back=True)
        envelope(ic, 104, 62, 116, 72, 4, "#f6f2e6", airmail=True)
        envelope(ic, 64, 80, 104, 66, 1, "#e2edf7")
    folder.manila_into(ic, False, sheets=sheets, front_extra=lambda ic, pts: (
        ic.path(rrect(108, 136, 112, 68, 2), fill="#3a2408", op=0.25, extra=' transform="rotate(-17 164 170)"'),
        envelope(ic, 104, 130, 112, 68, -17, "#fbf8ee", airmail=True)))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(118, 230, 70, 6, 0.55)
    # wooden post
    ic.solid(rrect(104, 132, 24, 98, 2), ic.lin([(0, "#c88a50"), (0.5, "#8a5424"), (1, "#4a2a0e")], 104, 0, 128, 0), "#1f0e04", 1.3)
    ic.solid(rrect(80, 128, 72, 10, 2), ic.lin([(0, "#d8a068"), (1, "#7a4a1e")], 0, 128, 0, 138), "#1f0e04", 1.2)
    # mailbox body: side view, door on the left, rounded top (half cylinder)
    body = "M28 130V82C28 50 52 40 80 40H184C212 40 236 50 236 82V130Z"
    ic.solid(body, ic.lin([(0, "#f4f6f8"), (0.4, "#c4cad0"), (0.8, "#7a8088"), (1, "#5a6067")], 0, 40, 0, 130), "#141517", 1.6)
    for k in range(6):
        x = 70 + k * 26
        ic.path(f"M{x} 42V129", stroke="#9aa0a8", sw=1.2)
        ic.path(f"M{x + 1.6} 42V129", stroke="#ffffff", sw=0.8, op=0.6)
    ic.path("M56 44H220", stroke="#fff", sw=1.6, op=0.85, extra=' stroke-linecap="round"')
    # door (front end) seen slightly open: a lighter end plate with a latch
    ic.solid("M18 136V80C18 50 30 40 44 40V130Z", ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 18, 0, 44, 0), "#141517", 1.4)
    ic.solid(rrect(14, 88, 8, 16, 2), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 14, 0, 22, 0), "#000", 1)
    # a letter peeking from the door gap
    ic.solid("M30 62L58 54L66 90L38 98Z", ic.lin([(0, "#ffffff"), (1, "#e2ddd0")], 30, 54, 66, 98), "#6f6650", 1)
    ic.path("M40 74L56 70M42 80L54 77", stroke="#4a4a5a", sw=1.6, extra=' stroke-linecap="round"')
    # red flag raised on the right side
    ic.solid(rrect(204, 60, 8, 66, 2), ic.lin([(0, "#ff7a6a"), (1, "#a8100a")], 204, 0, 212, 0), "#3a0000", 1)
    ic.solid("M204 22H246V48H212V60H204Z", ic.lin([(0, "#ff7a6a"), (0.5, "#d81e14"), (1, "#8a0806")], 0, 22, 0, 60), "#3a0000", 1.2)
    ic.path("M207 24.4H243", stroke="#ffc8c0", sw=1.1, op=0.8)
    ic.solid(circle(208, 120, 5), ic.rad([(0, "#fff"), (1, "#5a6067")], 207, 119, 6), "#141517", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 112, 8, 0.6)
    wood = ic.lin([(0, "#c88a50"), (0.5, "#8a5424"), (1, "#4a2a0e")], 16, 16, 240, 224)
    ic.solid(rrect(16, 16, 224, 208, 5), wood, "#1f0e04", 1.6)
    ic.path("M22 18.4H234", stroke="#ffd8a8", sw=1.3, op=0.75)
    n = 3
    cw, ch = (224 - 16) / n, (208 - 16) / n
    contents = {(0, 0): "letters", (1, 0): "airmail", (2, 0): None, (0, 1): "parcel", (1, 1): "letters", (2, 1): "letters",
                (0, 2): "letters", (1, 2): None, (2, 2): "airmail"}
    for r in range(n):
        for c_ in range(n):
            x, y = 24 + c_ * cw, 24 + r * ch
            w, h = cw - 8, ch - 8
            # the cubby: dark back, a shadow from its top and left, then the contents standing on its floor
            ic.path(rrect(x, y, w, h, 2), fill=ic.lin([(0, "#2a1406"), (1, "#4a2a10")], 0, y, 0, y + h))
            ic.path(f"M{f(x)} {f(y)}H{f(x + w)}V{f(y + 6)}H{f(x + 6)}V{f(y + h)}H{f(x)}Z", fill="#120802", op=0.55)
            kind = contents[(c_, r)]
            if kind in ("letters", "airmail"):
                for k in range(3 if kind == "letters" else 1):
                    envelope(ic, x + 8 + k * 3, y + h - 34 - k * 4, w - 18, 30, 0, ("#fbf8ee", "#e2edf7", "#f6e8c8")[k], back=(k == 1),
                             airmail=(kind == "airmail"))
            elif kind == "parcel":
                ic.solid(rrect(x + 10, y + h - 36, w - 22, 36, 2), ic.lin([(0, "#e8b878"), (1, "#a87838")], 0, y + h - 36, 0, y + h), "#3a2008", 1)
                ic.path(f"M{f(x + 10 + (w - 22) / 2)} {f(y + h - 36)}V{f(y + h)}M{f(x + 10)} {f(y + h - 18)}H{f(x + w - 12)}", stroke="#c8a060", sw=2)
                ic.path(f"M{f(x + 10 + (w - 22) / 2)} {f(y + h - 36)}V{f(y + h)}", stroke="#7a4a1e", sw=0.8)
    # small brass label holders under each row
    for r in range(n):
        for c_ in range(n):
            x, y = 24 + c_ * cw + (cw - 8) / 2 - 12, 24 + r * ch + ch - 7
            ic.path(rrect(x, y, 24, 5, 1), fill="#e8c45a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
