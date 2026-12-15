"""Physical parts shared by the Devices icons (round 3 approach, docs/ICON-DESIGN-GUIDE.md): a picture on a screen, the
surface of a disc, a USB plug, screws, lamps, a printed label. These are parts of objects, not glyphs: each is drawn to the
size the caller asks, opaque, with its own rim.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, top_sheet, inset, circle, ring, ring_sector, polar, poly, shade, mix, f


def screen_picture(ic: Icon, x, y, w, h, r=3.0, scene="dusk"):
    """A lit screen showing a landscape: sky, sun, two hills and a lake line, then one glass reflection.
    scene: 'dusk' (warm orange sky), 'day' (blue sky, green hills), 'sea' (teal sea, sand)."""
    sky = {"dusk": [(0, "#2d4a8c"), (0.55, "#e9895a"), (1, "#ffd28a")],
           "day": [(0, "#2f78d6"), (0.7, "#8cc4f2"), (1, "#d7ecfb")],
           "sea": [(0, "#1f5fa8"), (0.6, "#7ab8e6"), (1, "#f2e2b8")]}[scene]
    hills = {"dusk": ("#6a3f6e", "#3a2448"), "day": ("#6cbf4a", "#3d8c34"), "sea": ("#2aa19a", "#16706f")}[scene]
    ic.path(rrect(x, y, w, h, r), fill=ic.lin(sky, 0, y, 0, y + h))
    sx, sy, sr = x + w * 0.68, y + h * 0.42, h * 0.13
    sun = "#fff4c8" if scene != "day" else "#fffbe6"
    ic.path(circle(sx, sy, sr), fill=sun)
    # far hill and near hill: curves that stay inside the screen's bottom corners
    far = (f"M{f(x)} {f(y + h * 0.62)}C{f(x + w * 0.25)} {f(y + h * 0.44)} {f(x + w * 0.45)} {f(y + h * 0.5)} {f(x + w * 0.6)} {f(y + h * 0.64)}"
           f"C{f(x + w * 0.75)} {f(y + h * 0.56)} {f(x + w * 0.9)} {f(y + h * 0.58)} {f(x + w)} {f(y + h * 0.66)}"
           f"V{f(y + h - r)}A{f(r)} {f(r)} 0 0 1 {f(x + w - r)} {f(y + h)}H{f(x + r)}A{f(r)} {f(r)} 0 0 1 {f(x)} {f(y + h - r)}Z")
    ic.path(far, fill=hills[0])
    near = (f"M{f(x)} {f(y + h * 0.8)}C{f(x + w * 0.3)} {f(y + h * 0.66)} {f(x + w * 0.6)} {f(y + h * 0.72)} {f(x + w)} {f(y + h * 0.86)}"
            f"V{f(y + h - r)}A{f(r)} {f(r)} 0 0 1 {f(x + w - r)} {f(y + h)}H{f(x + r)}A{f(r)} {f(r)} 0 0 1 {f(x)} {f(y + h - r)}Z")
    ic.path(near, fill=hills[1])
    # glass: one diagonal sheet
    ic.path(top_sheet(x, y, w, r, h * 0.28, h * 0.72), fill=ic.lin([(0, "#fff", 0.2), (1, "#fff", 0.02)], 0, y, 0, y + h * 0.7))


def screw(ic: Icon, cx, cy, r, metal="#c9ccd1", slot=True):
    ic.path(circle(cx, cy, r + 0.9), fill="#2a2c30")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, shade(metal, 0.7)), (0.6, metal), (1, shade(metal, -0.45))], cx - r * 0.35, cy - r * 0.35, r * 1.3))
    if slot:
        ic.path(f"M{f(cx - r * 0.62)} {f(cy + r * 0.3)}L{f(cx + r * 0.62)} {f(cy - r * 0.3)}", stroke="#3a3d42", sw=max(0.6, r * 0.32),
                extra=' stroke-linecap="round"')


def lamp(ic: Icon, cx, cy, r, color="#5fe07a"):
    """A small lit lamp: dark socket, glowing lens, a pin of light."""
    ic.path(circle(cx, cy, r + 1.6), fill="#1b1c1f")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, shade(color, 0.75)), (0.55, color), (1, shade(color, -0.45))], cx - r * 0.3, cy - r * 0.3, r * 1.2))
    ic.path(circle(cx - r * 0.35, cy - r * 0.38, r * 0.3), fill="#fff", op=0.85)


def usb_plug(ic: Icon, x, y, w, h, down=True):
    """A USB-A plug seen from above: a steel shell with its two square holes, pointing down (or up)."""
    ic.solid(rrect(x, y, w, h, 1.6), ic.lin([(0, "#8f949b"), (0.3, "#f4f5f7"), (0.65, "#c3c7cc"), (1, "#7b8087")], x, 0, x + w, 0), "#2a2c30", 1.1)
    hy = y + h * (0.55 if down else 0.25)
    for hx in (x + w * 0.24, x + w * 0.62):
        ic.path(rrect(hx, hy, w * 0.14, h * 0.2, 0.6), fill="#33363b")
    ic.path(f"M{f(x + w * 0.12)} {f(y + 1.2)}V{f(y + h - 1.2)}", stroke="#fff", sw=1, op=0.6)


def label_lines(ic: Icon, x, y, widths, gap, th, color):
    """Printed lines on a label: solid bars of the given widths."""
    for i, w in enumerate(widths):
        ic.path(rrect(x, y + i * gap, w, th, th / 2), fill=color)


def barcode(ic: Icon, x, y, w, h, color="#2b2d31"):
    """A printed barcode: bars of a fixed, irregular rhythm (repetition gives the detail)."""
    pat = [1, 2, 1, 1, 3, 1, 2, 1, 1, 2, 3, 1, 1, 2, 1, 3, 1, 1, 2, 1, 2, 1, 1, 3, 1, 2]
    unit = w / (sum(pat) * 1.6)
    cx = x
    for i, k in enumerate(pat):
        if i % 2 == 0:
            ic.path(f"M{f(cx)} {f(y)}h{f(k * unit)}v{f(h)}h{f(-k * unit)}Z", fill=color)
        cx += k * unit * 1.6
        if cx > x + w:
            break


def disc_surface(ic: Icon, cx, cy, r, hole=7.5, data=True):
    """The recorded side of a disc: silver, with iridescent bands (light, so translucent), the clear hub and the hole.
    Draws a ring (even-odd) so whatever is behind shows through the hole."""
    ev = ' fill-rule="evenodd"'
    ic.path(ring(cx, cy, r + 1.2, hole - 1.2), fill="#3b3e44", extra=ev)
    ic.path(ring(cx, cy, r, hole), fill=ic.rad([(0, "#f2f3f5"), (0.45, "#d7dade"), (0.8, "#b9bec5"), (1, "#e6e8eb")], cx, cy, r), extra=ev)
    if data:
        hub = r * 0.36
        # iridescence: 90 narrow opaque sectors; each one's colour follows a rainbow that turns twice per revolution and is
        # strongest along the light's axis (top-left / bottom-right), fading back to silver between
        import colorsys, math
        n = 90
        for k in range(n):
            a = k * 360 / n
            hue = ((a * 2) % 360) / 360
            wgt = 0.88 * (0.5 + 0.5 * math.cos(math.radians(2 * (a - 225)))) ** 1.3
            rr, gg, bb = colorsys.hsv_to_rgb(hue, 0.55, 1.0)
            rain = f"#{round(rr * 255):02x}{round(gg * 255):02x}{round(bb * 255):02x}"
            mid, outer = mix(rain, "#c9cdd3", wgt), mix(rain, "#dfe2e6", wgt * 0.6)
            ic.path(ring_sector(cx, cy, r - 0.4, hub + 3, a - 0.6, a + 360 / n + 0.6),
                    fill=ic.rad([(0, "#d7dade"), ((hub + 3) / r, "#d7dade"), (0.62, mid), (0.9, outer), (1, "#e6e8eb")], cx, cy, r))
        # data edge: the slightly darker written area ends a little before the rim
        ic.path(ring(cx, cy, r - 2.5, r - 3.6), fill="#9aa0a8", extra=ev)
        # clear plastic hub with its stacking ring
        ic.path(ring(cx, cy, hub, hole), fill=ic.rad([(0, "#eef3f7"), (1, "#c3ccd4")], cx, cy, hub), extra=ev)
        ic.path(ring(cx, cy, hub * 0.62, hub * 0.55), fill="#a9b2bb", extra=ev)
        ic.path(ring(cx, cy, hub + 0.6, hub - 0.6), fill="#8a9098", extra=ev)
    if not data:                # sheen: one bright band across (the data side gets its light from the iridescence)
        ic.path(ring_sector(cx, cy, r - 1, r * 0.4, 215, 245), fill="#fff", op=0.35)
        ic.path(ring_sector(cx, cy, r - 1, r * 0.4, 35, 60), fill="#fff", op=0.25)
    ic.path(ring(cx, cy, hole + 0.9, hole), fill="#55595f", extra=ev)


def disc_label(ic: Icon, cx, cy, r, color="#8a5ad8", hole=7.5):
    """The printed side of a disc: silver rim, a printed field in `color` with concentric bands and a few printed lines,
    the clear hub and the hole (a ring, so what is behind shows through the hole)."""
    ev = ' fill-rule="evenodd"'
    ic.path(ring(cx, cy, r + 1.2, hole - 1.2), fill="#3b3e44", extra=ev)
    ic.path(ring(cx, cy, r, hole), fill=ic.rad([(0, "#f2f3f5"), (0.8, "#c9cdd2"), (1, "#eceef0")], cx, cy, r), extra=ev)
    hub = r * 0.34
    ic.path(ring(cx, cy, r - 3, hub + 3), fill=ic.lin([(0, shade(color, 0.35)), (0.55, color), (1, shade(color, -0.4))], cx - r, cy - r, cx + r, cy + r), extra=ev)
    # printed concentric bands (repetition), alternately lighter and darker
    for k in range(4):
        rr = hub + 8 + k * (r - hub - 14) / 4
        ic.path(ring(cx, cy, rr + 2.2, rr), fill=shade(color, 0.3 if k % 2 else -0.25), extra=ev)
    # printed title lines on the lower half
    for i, w in enumerate((r * 0.62, r * 0.42)):
        ic.path(rrect(cx - w / 2, cy + hub + r * 0.12 + i * r * 0.11, w, r * 0.05, r * 0.025), fill="#fff")
    ic.path(ring(cx, cy, hub, hole), fill=ic.rad([(0, "#eef3f7"), (1, "#c3ccd4")], cx, cy, hub), extra=ev)
    ic.path(ring(cx, cy, hub * 0.62, hub * 0.55), fill="#a9b2bb", extra=ev)
    ic.path(ring_sector(cx, cy, r - 1, r * 0.4, 215, 245), fill="#fff", op=0.3)
    ic.path(ring(cx, cy, hole + 0.9, hole), fill="#55595f", extra=ev)
