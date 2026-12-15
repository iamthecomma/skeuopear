"""Text editor: three different objects.
a  Fountain pen — a burgundy lacquer pen with gold trim and nib, leaving a line of blue ink as it writes.
b  Typewriter — a teal enamel portable: a typed sheet in the platen, the fan of typebars, rows of round keys.
c  Spiral notepad — a reporter's pad bound at the top with a wire spiral, ruled page half filled in handwriting
   (improved in round AC IC3: drawn straight, the left edge plumb).
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, poly, f, shade, mix
from . import kit2

TITLES = {"a": "Fountain pen", "b": "Typewriter", "c": "Spiral notepad"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 96, 8, 0.5)
    # the ink line already written: a flourish of blue running out from under the nib
    ink = "M16 204C30 194 40 212 54 204C66 197 62 186 74 188C84 190 78 202 90 202C100 202 104 196 112 198"
    ic.path(ink, stroke="#123a7a", sw=7.0, op=0.25, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(ink, stroke=ic.lin([(0, "#1e4fa0"), (1, "#2f6fd0")], 16, 0, 112, 0), sw=4.0, extra=' stroke-linecap="round" stroke-linejoin="round"')
    # the pen, built lying along x and turned so the nib touches the end of the line
    with ic.group(transform="translate(118 200) rotate(-58) scale(0.84) translate(6 0)"):
        gold = ic.lin([(0, "#fff3c4"), (0.45, "#dcae52"), (1, "#7a5313")], 0, -16, 0, 16)
        # nib: a tapered gold point with a slit and a breather hole
        nib = "M-6 0L30 -15H44V15H30Z"
        ic.solid(nib, ic.lin([(0, "#fff6d0"), (0.4, "#e1b65c"), (1, "#86601a")], 0, -15, 0, 15), "#3b2606", 1.1)
        ic.path("M0 0H26", stroke="#3b2606", sw=1.1)
        ic.path(circle(27, 0, 2.6), fill="#3b2606")
        ic.path("M12 -6.4L32 -12.4", stroke="#fff", sw=1.2, op=0.8, extra=' stroke-linecap="round"')
        # grip section, black
        ic.solid("M42 -14H70V14H42Z", ic.lin([(0, "#5a5d63"), (0.3, "#1c1d20"), (1, "#050506")], 0, -14, 0, 14), "#000", 1)
        ic.path("M44 -10H68", stroke="#fff", sw=1.4, op=0.35)
        # barrel: burgundy lacquer with a long reflection; gold rings; the cap end with its clip
        body = rrect(68, -19, 168, 38, 15)
        ic.solid(body, ic.lin([(0, "#c4475a"), (0.3, "#8e1e31"), (0.75, "#5a0f1d"), (1, "#2c050c")], 0, -19, 0, 19), "#1c0306", 1.3)
        ic.path("M82 -11.5H222", stroke="#fff", sw=3.2, op=0.42, extra=' stroke-linecap="round"')
        ic.path("M84 -11.5Q112 -14.7 140 -11.5Q112 -8.3 84 -11.5Z", fill="#fff", op=0.55)   # tapered filled glint (was a 1.4 hairline)
        for x in (72, 156, 162):
            ic.solid(rrect(x, -19.4, 4.4, 38.8, 1.4), gold, "#3b2606", 0.8)
        ic.solid("M170 -19V-25C170 -28 172 -29 175 -29H224C228 -29 230 -26 228 -23L222 -19Z", gold, "#3b2606", 1)
        ic.solid(rrect(176, -27, 38, 6, 3), gold, "#3b2606", 0.8)
        ic.path("M178 -26H210", stroke="#fff", sw=1, op=0.8, extra=' stroke-linecap="round"')
        ic.solid(circle(232, 0, 7.4), ic.rad([(0, "#fff6d0"), (0.6, "#d6a54a"), (1, "#6e4a10")], 230, -3, 9), "#3b2606", 1)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 9, 0.55)
    teal = "#3a8f8a"
    # the sheet standing up from the platen, typed lines on it
    ic.solid("M72 18H184V92H72Z", ic.lin([(0, "#fffefa"), (1, "#ece8dc")], 0, 18, 0, 92), "#6d6858", 1)
    for i, w_ in enumerate((84, 70, 92, 58, 80)):
        ic.path(rrect(82, 28 + i * 9.5, w_, 3.4, 1), fill=mix("#2f3640", "#f8f6ee", 0.7))
    # platen: black rubber roller with chrome knobs sticking out at both ends
    for kx in (14, 222):
        ic.solid(rrect(kx, 84, 20, 26, 7), ic.lin([(0, "#fbfcfd"), (0.5, "#bfc5cb"), (1, "#5f666e")], 0, 84, 0, 110), "#1d1f22", 1.1)
        for k in range(4):
            ic.path(f"M{kx + 4 + k * 4} 87V107", stroke=mix("#4a5058", "#bfc5cb", 0.6), sw=0.9)
    ic.solid(rrect(30, 86, 196, 22, 11), ic.lin([(0, "#55595f"), (0.4, "#1d1f22"), (1, "#050506")], 0, 86, 0, 108), "#000", 1.2)
    ic.path("M40 90.4H216", stroke="#fff", sw=1.6, op=0.35, extra=' stroke-linecap="round"')
    # carriage bar in front of the platen
    ic.solid(rrect(52, 106, 152, 7, 3), ic.lin([(0, "#fbfcfd"), (1, "#7d848c")], 0, 106, 0, 113), "#1d1f22", 0.9)
    # body: the enamel shell, wider at the base
    body = "M44 112H212Q222 112 224 122L232 196Q234 212 218 212H38Q22 212 24 196L32 122Q34 112 44 112Z"
    ic.solid(body, ic.lin([(0, "#6cc0b8"), (0.4, teal), (1, "#1e5552")], 0, 112, 0, 212), "#0b2524", 1.5)
    ic.path(body, fill=ic.lin([(0, "#000", 0.18), (0.25, "#fff", 0.1), (0.7, "#fff", 0), (1, "#000", 0.22)], 24, 0, 232, 0))
    ic.path("M44 114.6H212Q219.5 114.6 221.4 122", stroke="#fff", sw=1.4, op=0.6, extra=' stroke-linecap="round"')
    # the basket: a dark opening with the fan of typebars
    bask = "M70 120H186C182 136 160 146 128 146C96 146 74 136 70 120Z"
    ic.path(bask, fill=ic.lin([(0, "#05100f"), (1, "#173a38")], 0, 120, 0, 146))
    for k in range(17):
        t = k / 16
        x = 76 + t * 104
        ic.path(f"M{f(x)} 121L{f(128 + (x - 128) * 0.25)} 140", stroke="#b3b9bf", sw=1.4)
    # keys: three staggered rows of round chrome-ringed keys, then the space bar
    for r, (y, n, x0) in enumerate(((160, 10, 48), (176, 9, 56), (192, 8, 64))):
        for i in range(n):
            x = x0 + i * 17.6
            ic.path(circle(x, y + 1.6, 7.2), fill="#163b38")
            ic.path(circle(x, y, 7), fill=ic.lin([(0, "#fbfcfd"), (1, "#6c737b")], 0, y - 7, 0, y + 7))
            ic.path(circle(x, y, 5.4), fill=ic.rad([(0, "#fffdf6"), (0.7, "#efe8d6"), (1, "#b9ae94")], x - 1.6, y - 2, 7))
    ic.solid(rrect(84, 201, 88, 6, 3), ic.lin([(0, "#fbfcfd"), (1, "#7d848c")], 0, 201, 0, 207), "#1d1f22", 0.8)
    return ic.svg()


def c() -> str:
    """Improved in round AC (IC3): drawn straight (the -5° tilt made the left edge 'grow to the side towards the
    bottom', Q5); the card back shows only at the foot, parallel; the spiral loops are rods with ≥ 1.5 rims (Q3)."""
    ic = Icon()
    ic.contact(128, 228, 90, 8, 0.5)
    X, Y, W, H = 48, 34, 160, 186
    # cardboard back showing at the foot only, then the page
    ic.solid(rrect(X, Y + 6, W, H, 4), ic.lin([(0, "#9b7e57"), (1, "#6c5537")], 0, Y, 0, Y + H), "#2e2414", 1.2)
    ic.solid(rrect(X, Y, W, H - 2, 4), ic.lin([(0, "#fffefa"), (1, "#efebe0")], 0, Y, 0, Y + H), "#6d6858", 1.1)
    # ruled lines and the red margin (level / plumb, snapped)
    for i in range(11):
        kit2.level_line(ic, X + 6, Y + 40 + i * 13, X + W - 6, Y + 40 + i * 13, "#8fb3dc", 1)
    kit2.level_line(ic, X + 30, Y + 22, X + 30, Y + H - 6, "#e07a7a", 1)
    # handwriting on the first six lines: ink loops drawn as one smooth stroke per line (data-qa hairline: short
    # wiggles, the texture of writing, which the user liked on this design; not a long contour)
    ink = "#1e3f86"
    lens = (100, 112, 84, 106, 92, 54)
    for i, L in enumerate(lens):
        y = kit2.snap(Y + 40 + i * 13) - 2.6
        x0 = X + 36
        d = f"M{x0} {f(y)}"
        x, k = x0, 0
        while x < x0 + L:
            h = 6.4 if k % 3 == 0 else 4
            d += f"C{f(x + 1.5)} {f(y - h)} {f(x + 4.5)} {f(y - h)} {f(x + 4.5)} {f(y - 1)}C{f(x + 4.5)} {f(y + 0.6)} {f(x + 6)} {f(y + 0.6)} {f(x + 7)} {f(y)}"
            x += 7
            k += 1
            if k % 5 == 0:
                x += 5
                d += f"M{f(x)} {f(y)}"
        ic.path(d, stroke=ink, sw=1.6, extra=' stroke-linecap="round" stroke-linejoin="round" data-qa="hairline"')
    # the wire spiral: loops through punched holes along the top
    n = 12
    for i in range(n):
        x = X + 14 + i * (W - 28) / (n - 1)
        ic.path(circle(x, Y + 12, 3.4), fill="#3a3528")
        kit2.rod(ic, f"M{f(x - 1)} {Y + 12}C{f(x - 1)} {Y - 7} {f(x + 8)} {Y - 7} {f(x + 8)} {Y + 2}", core=4, rim=1.5,
                 dark="#16181b", body="#b8bfc6", light="#ffffff")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
