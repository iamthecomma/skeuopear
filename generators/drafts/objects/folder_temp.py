"""Temporary folder (folder-temp, /tmp): three different objects.
a  Folder and hourglass — the approved manila folder, a walnut hourglass standing in front with its sand half run through.
b  Sticky notes — a pad of yellow sticky notes, the top one written on and curling up at the corner, a pink one stuck behind.
c  Melting ice cube — a clear ice cube with rounded edges sitting in its own puddle, a drop running down its side.
d  Chalk slate — (extra option, 2026-11-25) a school slate in a pine frame, a note chalked on it and a half-wiped smudge,
   a stick of chalk and a felt eraser on the frame: written to be wiped.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse
from . import folder

TITLES = {"a": "Folder and hourglass", "b": "Sticky notes", "c": "Melting ice cube", "d": "Chalk slate"}


def hourglass(ic, cx, top, bot, w):
    """A walnut hourglass (improved round AC IC1, the user: "improve the hourglass look"): two turned caps with a bead, three
    plumb turned posts, one glass of two bulbs drawn as a single filled shape with its own rim (no thin outline on the
    curves), sand left in the top bulb, a falling thread and a cone-shaped pile, a filled highlight down the glass."""
    from . import kit2, placekit as K
    walnut = lambda x0, x1: ic.lin([(0, "#f0c890"), (0.35, "#b47a40"), (1, "#4a2408")], x0, 0, x1, 0)
    cap_h = 13
    gt, gb = top + cap_h, bot - cap_h
    mid = (gt + gb) / 2
    gw = w - 9
    # the glass: two bulbs joined at a narrow neck, as one outline in the 100-box (x 0..100 = cx-gw..cx+gw)
    H = gb - gt
    def gy(v):
        return v * 100 / H
    bulbs = K.P()
    bulbs.moveTo(4, 0); bulbs.lineTo(96, 0)
    bulbs.cubicTo(100, gy(H * 0.32), 60, gy(H * 0.42), 54, 50)
    bulbs.cubicTo(60, 100 - gy(H * 0.42), 100, 100 - gy(H * 0.32), 96, 100)
    bulbs.lineTo(4, 100)
    bulbs.cubicTo(0, 100 - gy(H * 0.32), 40, 100 - gy(H * 0.42), 46, 50)
    bulbs.cubicTo(40, gy(H * 0.42), 0, gy(H * 0.32), 4, 0)
    bulbs.closeSubpath()
    def place(p, inset=0.0):
        from PySide6.QtGui import QTransform
        t = QTransform(); t.translate(cx - gw, gt); t.scale(2 * gw / 100, H / 100)
        return t.map(p)
    def d_of(p):
        return K.to_d(p, 50, 50, 100)
    glass = place(bulbs)
    ic.solid(d_of(glass), ic.lin([(0, "#e6f2f6"), (0.5, "#a8c4ce"), (1, "#6a8a96")], cx - gw, 0, cx + gw, 0), "#24343c", 1.1)
    # sand: what is left on top (inside the upper bulb), the pile below (inside the lower bulb), both cut to the glass
    sand = ic.lin([(0, "#f8dc9c"), (1, "#c08a32")], 0, gt, 0, gb)
    top_sand = glass.intersected(K.rect(0, gt + H * 0.2, 256, H * 0.3 - 4))
    pile = glass.intersected(K.polygon([(cx - gw - 4, gb + 2), (cx - gw * 0.55, gb - H * 0.2), (cx, gb - H * 0.3),
                                         (cx + gw * 0.55, gb - H * 0.2), (cx + gw + 4, gb + 2)], 8))
    ic.path(d_of(top_sand), fill=sand)
    ic.path(d_of(pile), fill=sand)
    ic.path(rrect(cx - 1.2, mid - 3, 2.4, H * 0.2 + 3, 1.2), fill="#d8a84a")
    # highlight: a filled tapering band down the left of each bulb
    for y0, y1 in ((gt + 5, mid - 10), (mid + 8, gb - H * 0.24)):
        ic.path(f"M{f(cx - gw + 7)} {f(y0)}C{f(cx - gw + 3)} {f((y0 + y1) / 2)} {f(cx - gw + 9)} {f(y1 - 4)} {f(cx - gw * 0.35)} {f(y1)}"
                f"C{f(cx - gw + 12)} {f(y1 - 6)} {f(cx - gw + 9)} {f((y0 + y1) / 2)} {f(cx - gw + 11)} {f(y0)}Z", fill="#ffffff", op=0.7)
    # three turned posts (plumb), the back one darker
    for x, tone in ((cx + w - 6, 0.0), (cx - w + 6, 0.0)):
        ic.solid(rrect(x - 3.5, gt - 2, 7, H + 4, 3.5), walnut(x - 3.5, x + 3.5), "#1f0e04", 1)
        for yy in (gt + 8, gb - 8):
            ic.solid(rrect(x - 5, yy - 3, 10, 6, 3), walnut(x - 5, x + 5), "#1f0e04", 0.8)
    # caps: a thick turned disc with a bead under it, seen a little from above
    for y, flip in ((top, False), (bot - cap_h, True)):
        ic.solid(rrect(cx - w, y, 2 * w, cap_h, 4), ic.lin([(0, "#f4d4a0"), (0.4, "#b47a40"), (1, "#4a2408")], 0, y, 0, y + cap_h),
                 "#1f0e04", 1.2)
        ic.path(rrect(cx - w + 3, y + (cap_h - 4 if not flip else 1), 2 * w - 6, 3, 1.5), fill="#6a3a12", op=0.6)
        kit2.level_line(ic, cx - w + 5, y + 1.6, cx + w - 5, y + 1.6, "#fff0d8", 1.0, op=0.8)


def a() -> str:
    ic = Icon()
    folder.manila_into(ic, False, level=True,
                       front_extra=lambda ic, pts: (ic.contact(178, 222, 34, 4, 0.5), hourglass(ic, 178, 116, 222, 30)))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(124, 222, 100, 8, 0.6)
    # a pink note stuck behind, tilted
    with ic.group(transform="rotate(17 176 90)"):
        ic.solid(rrect(118, 28, 112, 112, 2), ic.lin([(0, "#ffc0d0"), (1, "#e87a98")], 0, 28, 0, 140), "#6a1a2a", 1.1)
        for k in range(3):
            ic.path(f"M{132} {64 + k * 18}C{150} {60 + k * 18} {170} {68 + k * 18} {200 - k * 10} {62 + k * 18}", stroke="#7a2a3a", sw=2.4,
                    extra=' stroke-linecap="round"')
    # pad: the stack edges (layers) under the top note
    for k in range(6, 0, -1):
        y = 60 + k * 2.6
        ic.path(rrect(30 + k * 0.6, y, 160, 150, 2), fill=("#e8c22a" if k % 2 else "#f6d84a"), stroke="#6a5202", sw=0.8)
    # top note with a curl at the bottom-right corner
    top = "M30 60H190V176L158 210H30Z"
    ic.solid(top, ic.lin([(0, "#fff6a0"), (0.6, "#ffe45a"), (1, "#f2c81a")], 0, 60, 0, 210), "#6a5202", 1.2)
    ic.path("M30 60H190V72H30Z", fill="#f2cc2a")                        # the gum strip
    ic.path("M34 61.6H186", stroke="#fffbe0", sw=1.2, op=0.9)
    # what was written: a few lines and a tick-box
    for k, w in enumerate((110, 86, 100, 60)):
        y = 98 + k * 22
        ic.path(f"M48 {y}C{60} {y - 4} {72} {y + 3} {84} {y - 1}S{48 + w - 12} {y + 2} {48 + w} {y - 1}", stroke="#2a3a8a", sw=2.6,
                extra=' stroke-linecap="round"')
    # the curl: the underside of the lifted corner, with its shadow on the pad
    ic.path("M190 176L158 210L170 186Z", fill="#8a6a0a", op=0.35)
    ic.solid("M190 176C176 180 164 190 158 210C170 200 182 190 190 176Z", ic.lin([(0, "#f6d84a"), (1, "#c8a00a")], 158, 176, 190, 210), "#6a5202", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    # puddle on the floor (no contact shadow: the water is the floor)
    ic.solid("M18 206C18 186 70 178 128 180C196 182 240 188 240 206C240 222 190 230 128 228C60 228 18 222 18 206Z",
             ic.lin([(0, "#bfe4f6"), (0.5, "#7ab8e0"), (1, "#3a7aa8")], 0, 180, 0, 228), "#1a4a6a", 1.3)
    ic.path("M40 200C70 190 120 188 170 190", stroke="#fff", sw=2, op=0.7, extra=' stroke-linecap="round"')
    ic.path(ellipse(200, 214, 12, 3), fill="#fff", op=0.45)
    # the cube: three faces with soft (melted) corners, top face lightest
    top = "M58 76Q60 66 72 62L160 46Q172 44 182 50L208 66Q214 72 204 76L116 96Q104 98 94 92L64 82Q56 80 58 76Z"
    front = "M62 84L94 96Q104 100 116 98L118 192Q116 202 106 200L72 188Q62 184 62 174Z"
    right = "M118 98L204 80Q212 78 212 86L208 172Q206 182 196 184L126 198Q118 200 118 190Z"
    ice = lambda c0, c1, x0, y0, x1, y1: ic.lin([(0, c0), (1, c1)], x0, y0, x1, y1)
    ic.solid(front, ice("#e6f6ff", "#8ac4e6", 62, 84, 116, 200), "#2a5a7a", 1.3)
    ic.solid(right, ice("#b8e0f6", "#5a9ac8", 118, 80, 212, 200), "#2a5a7a", 1.3)
    ic.solid(top, ice("#ffffff", "#cfeaf8", 58, 46, 212, 98), "#2a5a7a", 1.3)
    # inner frost and bubbles (clear ice look), highlight edges
    ic.path("M76 110Q90 116 100 112L104 172Q92 176 78 168Z", fill="#ffffff", op=0.35)
    for x, y, r in ((150, 120, 3), (164, 140, 2.2), (140, 150, 1.8), (176, 118, 1.6), (92, 140, 2)):
        ic.path(circle(x, y, r), fill="#ffffff", op=0.8)
    ic.path("M72 64L160 48", stroke="#ffffff", sw=2, extra=' stroke-linecap="round"')
    ic.path("M64 86L94 97", stroke="#ffffff", sw=1.6, op=0.9, extra=' stroke-linecap="round"')
    # a drop running down the right face and one falling off its foot
    ic.solid("M170 110C168 128 166 150 168 164Q172 172 176 164C178 150 176 128 172 110Z", ice("#ffffff", "#9ad0ee", 166, 110, 178, 170),
             "#2a5a7a", 0.8)
    ic.solid("M216 150Q212 160 216 164Q222 166 222 160Q222 156 216 150Z", ice("#ffffff", "#7ab8e0", 212, 150, 222, 166), "#2a5a7a", 0.8)
    return ic.svg()


def d() -> str:
    from . import letters as L
    ic = Icon()
    ic.contact(128, 230, 106, 8, 0.55)
    pine = lambda x0, y0, x1, y1: ic.lin([(0, "#f0c88a"), (0.5, "#d6a460"), (1, "#a8763a")], x0, y0, x1, y1)
    # frame (four rails, mitred), slate inside
    ic.solid(rrect(14, 26, 228, 190, 6), pine(0, 26, 0, 216), "#4a2a08", 1.4)
    ic.path("M20 27.4H236", stroke="#fff0d0", sw=1.2, op=0.8)
    for (x0, y0, x1, y1) in ((14, 26, 32, 44), (242, 26, 224, 44), (14, 216, 32, 198), (242, 216, 224, 198)):
        ic.path(f"M{x0} {y0}L{x1} {y1}", stroke="#8a5a22", sw=1)
    for k in range(5):
        y = 32 + k * 3
        ic.path(f"M40 {y}Q128 {y - 2} 216 {y + 1}", stroke="#b88446", sw=0.7, op=0.6)
    ic.solid(rrect(32, 44, 192, 154, 2), ic.rad([(0, "#4a5054"), (0.7, "#2e3336"), (1, "#22262a")], 110, 100, 150), "#141618", 1.2)
    chalk = "#eef0ee"
    # a chalked note: a title, a tally of strokes, a ringed word
    ic.add(L.paths("TMP", 92, 76, 24, chalk))
    ic.path("M60 92Q92 96 124 90", stroke=chalk, sw=2.2, op=0.85, extra=' stroke-linecap="round"')
    for k in range(4):
        ic.path(f"M{f(150 + k * 9)} 62L{f(148 + k * 9)} 92", stroke=chalk, sw=2.6, op=0.9, extra=' stroke-linecap="round"')
    ic.path("M144 88L190 66", stroke=chalk, sw=2.6, op=0.9, extra=' stroke-linecap="round"')
    for i, w in enumerate((70, 52)):
        ic.path(f"M60 {114 + i * 16}Q{60 + w / 2} {111 + i * 16} {60 + w} {115 + i * 16}", stroke=chalk, sw=2.4, op=0.8,
                extra=' stroke-linecap="round"')
    # the half-wiped smudge: soft arcs of chalk dust
    for k in range(6):
        ic.path(f"M{120 + k * 6} 176C{140 + k * 6} 120 {190 - k * 4} 124 {206 - k * 3} 168", stroke="#c8ccc8", sw=6, op=0.07 + k * 0.012,
                extra=' stroke-linecap="round"')
    # chalk stick and felt eraser lying on the bottom rail
    ic.solid(rrect(52, 200, 44, 10, 5), ic.lin([(0, "#ffffff"), (1, "#c8ccc8")], 0, 200, 0, 210), "#6a6e6a", 0.8)
    ic.solid(rrect(140, 192, 70, 22, 4), ic.lin([(0, "#c89a5a"), (1, "#8a5a22")], 0, 192, 0, 214), "#3a2008", 1)
    ic.path(rrect(142, 208, 66, 8, 2), fill="#4a4e52")
    ic.path("M144 194.4H206", stroke="#ffe0b0", sw=1, op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
