#!/usr/bin/env python3
"""Code-drawn art for the Launchpad 'table and cloth' preview (R1LP, 2026-12-15).

Writes into OUT/: icons/<n>.png (Breeze/hicolor app icons, rasterised), chips/<n>-body.png (lit stone, never
rotates), chips/<n>-top.png (speckle + icon, rotates with the stone), shadow.png, felt-green.png, felt-blue.png,
light.png (fixed screen-space light), wood.png (NEUTRAL PLACEHOLDER: the user picks the real wood in a lab, R1L2),
wallpaper.png, chips.json (name, label, chip colour). No Apple art: Breeze/hicolor icons + code-drawn materials.

Chip colour rule (user, D2 2026-11-25): from the icon's own palette, never hiding the icon: dominant hue of the
icon's saturated pixels, muted (stone), lightness pushed away from the icon's mean lightness.
In macdock this is a C++ pass over each icon at app scan time, cached per icon (preloaded, automatic).

usage: art.py OUT [--scale S]
"""
import colorsys, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 800
CHIP = 88          # stone diameter (px at 1x)
ICON = 48          # icon side: half-diagonal 34 < inner radius 36 -> never cropped (D2 c1)
INNER = 36         # flat recessed face radius
LIGHT = (-0.55, -0.83)   # light comes FROM upper-left (unit vector pointing to the light)

APPS = [  # (icon name, label)  -- 35 = 7 x 5, one page
    ("system-file-manager", "Files"), ("internet-web-browser", "Web"), ("kmail", "Mail"), ("korganizer", "Calendar"),
    ("kaddressbook", "Contacts"), ("kate", "Kate"), ("okular", "Okular"),
    ("gwenview", "Gwenview"), ("digikam", "digiKam"), ("kdenlive", "Kdenlive"), ("elisa", "Elisa"),
    ("dragonplayer", "Dragon"), ("kolourpaint", "KolourPaint"), ("spectacle", "Spectacle"),
    ("utilities-terminal", "Terminal"), ("systemsettings", "Settings"), ("plasmadiscover", "Discover"),
    ("ark", "Ark"), ("filelight", "Filelight"), ("kcalc", "Calculator"), ("kwalletmanager", "Wallet"),
    ("kstars", "KStars"), ("kalzium", "Kalzium"), ("kgeography", "Geography"), ("ktorrent", "KTorrent"),
    ("konversation", "Konversation"), ("kdevelop", "KDevelop"), ("kmymoney", "KMyMoney"),
    ("kpat", "Patience"), ("kmahjongg", "Mahjongg"), ("knights", "Knights"), ("kteatime", "Tea Time"),
    ("kronometer", "Kronometer"), ("kcolorchooser", "Colours"), ("kleopatra", "Kleopatra"),
]
DOCK = ["system-file-manager", "homerun", "internet-web-browser", "kmail", "korganizer", "kate",
        "utilities-terminal", "systemsettings", "plasmadiscover"]   # homerun = Launchpad's Dock icon (index 1)


def find_icon(name):
    for p in (f"/usr/share/icons/breeze/apps/48/{name}.svg", f"/usr/share/icons/hicolor/scalable/apps/{name}.svg",
              f"/usr/share/icons/hicolor/256x256/apps/{name}.png", f"/usr/share/icons/hicolor/128x128/apps/{name}.png"):
        if os.path.exists(p):
            return p
    raise SystemExit(f"icon not found: {name}")


def raster_icon(path, size):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer
    if path.endswith(".svg"):
        img = QImage(size * 4, size * 4, QImage.Format_RGBA8888)
        img.fill(Qt.transparent)
        p = QPainter(img); QSvgRenderer(path).render(p); p.end()
        arr = np.frombuffer(img.constBits(), np.uint8).reshape(size * 4, img.bytesPerLine() // 4, 4)[:, :size * 4]
        im = Image.fromarray(arr.copy(), "RGBA")
    else:
        im = Image.open(path).convert("RGBA")
    return im.resize((size, size), Image.LANCZOS)


def palette_colour(icon):
    a = np.asarray(icon).astype(float) / 255
    alpha = a[..., 3]; rgb = a[..., :3]
    m = alpha > 0.5
    px = rgb[m]
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in px[:: max(1, len(px) // 1500)]])
    lum = (0.299 * px[:, 0] + 0.587 * px[:, 1] + 0.114 * px[:, 2]).mean()
    sat = hsv[:, 1] * hsv[:, 2]
    if (sat > 0.25).sum() < 20:                     # greyish icon -> warm grey stone
        h, s = 0.08, 0.10
    else:
        hs = hsv[sat > 0.25]
        hist, edges = np.histogram(hs[:, 0], bins=24, range=(0, 1), weights=hs[:, 1] * hs[:, 2])
        k = hist.argmax(); h = (edges[k] + edges[k + 1]) / 2
        s = min(0.50, 0.25 + hs[:, 1].mean() * 0.30)
    l = 0.30 if lum > 0.52 else 0.64                 # away from the icon's own lightness
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return (r, g, b), lum


def noise(w, h, seed, scales=((4, .5), (16, .3), (64, .2))):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w))
    for sc, wt in scales:
        small = rng.random((max(2, h // sc), max(2, w // sc)))
        out += wt * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255
    return out


def chip_layers(colour, seed, ss=4):
    n = CHIP * ss; R = n / 2
    y, x = np.mgrid[0:n, 0:n] + 0.5
    dx, dy = (x - R) / R, (y - R) / R
    r = np.hypot(dx, dy)
    inside = np.clip((1 - r) * R, 0, 1)
    nz = np.sqrt(np.clip(1 - np.minimum(r, 1) ** 2, 0, 1))
    # domed pebble: height grows fast near the rim, flat face in the middle (inner radius)
    rin = INNER / (CHIP / 2)
    dome = np.where(r < rin, 0.0, (r - rin) / (1 - rin))
    nx, ny = dx * dome, dy * dome
    nzz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0.05, 1))
    lx, ly, lz = LIGHT[0], LIGHT[1], 0.75
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    diff = np.clip((nx * lx + ny * ly + nzz * lz) / ln, 0, 1)
    shade = 0.35 + 0.75 * diff
    # recessed face: a thin inner shadow on the light side, a thin highlight on the far side
    face_edge = np.clip(1 - np.abs(r - rin) * R / (1.6 * ss), 0, 1)
    side = (dx * LIGHT[0] + dy * LIGHT[1]) / np.maximum(r, 1e-6)
    shade = shade - 0.22 * face_edge * np.clip(side, 0, 1) + 0.18 * face_edge * np.clip(-side, 0, 1)
    shade = np.where(r < rin, shade * 0.93, shade)
    base = np.array(colour)
    rgb = np.clip(base[None, None, :] * shade[..., None], 0, 1)
    # specular: polished stone, tight highlight toward the light on the dome
    hx, hy = R + LIGHT[0] * R * 0.72, R + LIGHT[1] * R * 0.72
    spec = np.exp(-(((x - hx) / (R * 0.20)) ** 2 + ((y - hy) / (R * 0.13)) ** 2)) * (r > rin)
    rgb = np.clip(rgb + 0.55 * spec[..., None], 0, 1)
    rim = np.clip(1 - np.abs(r - 0.985) * R / (1.2 * ss), 0, 1)
    rgb = rgb * (1 - 0.35 * rim[..., None])
    body = np.dstack([rgb, inside])
    # rotating layer: mineral speckle (dark + light grains) and a faint vein
    nzt = noise(n, n, seed, ((2 * ss, .6), (8 * ss, .4)))
    dark = np.clip((nzt - 0.64) * 4, 0, 1) * 0.22
    light = np.clip((0.30 - nzt) * 4, 0, 1) * 0.16
    vein = np.clip(1 - np.abs(np.sin((dx * 1.7 + dy * 0.6 + noise(n, n, seed + 7, ((24 * ss, 1),)) * 1.5) * 3.1)) * 9, 0,
                   1) * 0.12
    a = np.clip(dark + light + vein, 0, 1) * inside
    col = np.where((dark + vein > light)[..., None], np.array([0.05, 0.04, 0.03]), np.array([1, 1, 1]))
    top = np.dstack([col * np.ones_like(rgb), a])
    to_img = lambda arr: Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA").resize(
        (CHIP, CHIP), Image.LANCZOS)
    return to_img(body), to_img(top)


def shadow_img():
    n = CHIP + 48
    im = Image.new("L", (n, n), 0)
    ImageDraw.Draw(im).ellipse((24, 24, 24 + CHIP, 24 + CHIP), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(7))
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0)); out.putalpha(im)
    return out


def felt(colour, seed):
    nz = noise(W, H, seed, ((1, .35), (3, .35), (12, .2), (80, .1)))
    rng = np.random.default_rng(seed + 1)
    fib = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(
        ImageFilter.BoxBlur(1))) / 255
    v = 0.86 + 0.20 * (nz - 0.5) + 0.10 * (fib - 0.5)
    rgb = np.clip(np.array(colour)[None, None, :] * v[..., None], 0, 1)
    img = Image.fromarray((rgb * 255).astype(np.uint8), "RGB")
    # hem (the cloth's leading edge, bottom of this image): darker folded band + stitch line
    d = ImageDraw.Draw(img)
    hem = tuple(int(c * 255 * 0.62) for c in colour)
    d.rectangle((0, H - 10, W, H), fill=hem)
    for x0 in range(4, W, 12):
        d.line((x0, H - 6, x0 + 6, H - 6), fill=tuple(int(c * 255 * 1.15) for c in colour), width=1)
    return img


def light_img():
    # fixed, screen-space: one strong light from upper-left. Dark overlay alpha grows away from it.
    y, x = np.mgrid[0:H, 0:W]
    px, py = W * 0.18, -H * 0.25
    d = np.hypot((x - px) / W, (y - py) / H)
    a = np.clip((d - 0.35) * 0.75, 0, 0.62)
    glow = np.clip(0.55 - d, 0, 1) * 0.30
    rgb = np.dstack([np.full_like(a, 1.0), np.full_like(a, 0.96), np.full_like(a, 0.85)])
    dark = np.dstack([np.zeros_like(a)] * 3)
    col = np.where((glow > a)[..., None], rgb, dark)
    alpha = np.maximum(a, glow)
    return Image.fromarray((np.dstack([col, alpha]) * 255).astype(np.uint8), "RGBA")


def wood():
    # NEUTRAL PLACEHOLDER (plain mid-brown grain). The real wood is the user's pick in R1L2's lab.
    y, x = np.mgrid[0:H, 0:W].astype(float)
    warp = noise(W, H, 11, ((60, .7), (200, .3))) * 18
    g = np.sin((y + warp) / 3.2 + np.sin(x / 140) * 2.0)
    fine = noise(W, H, 12, ((1, .5), (2, .5)))
    v = 0.78 + 0.10 * g + 0.10 * (fine - 0.5)
    base = np.array([0.42, 0.29, 0.19])
    rgb = np.clip(base[None, None, :] * v[..., None], 0, 1)
    return Image.fromarray((rgb * 255).astype(np.uint8), "RGB")


def wallpaper():
    y, x = np.mgrid[0:H, 0:W].astype(float)
    top, bot = np.array([0.10, 0.12, 0.25]), np.array([0.30, 0.16, 0.30])
    t = (y / H)[..., None]
    rgb = top * (1 - t) + bot * t
    for cx, cy, rr, c in ((900, 260, 260, (0.95, 0.55, 0.30)), (300, 600, 330, (0.25, 0.55, 0.85)),
                          (640, 380, 180, (0.85, 0.35, 0.60))):
        f = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (rr * rr)))[..., None]
        rgb = rgb * (1 - 0.5 * f) + np.array(c) * 0.5 * f
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, W, 22), fill=(28, 28, 32, 230))           # top bar (drawn, not Apple's)
    for i, wd in enumerate((38, 30, 44, 36)):
        d.rounded_rectangle((16 + i * 62, 7, 16 + i * 62 + wd, 15), 3, fill=(200, 200, 205, 200))
    d.rounded_rectangle((150, 120, 690, 470), 8, fill=(36, 38, 44, 245))   # a window on the desktop
    d.rectangle((150, 120, 690, 146), fill=(52, 54, 60, 255))
    d.rounded_rectangle((760, 420, 1150, 690), 8, fill=(36, 38, 44, 235))
    d.rectangle((760, 420, 1150, 446), fill=(52, 54, 60, 255))
    return img


def main():
    out = sys.argv[1]
    os.makedirs(f"{out}/icons", exist_ok=True); os.makedirs(f"{out}/chips", exist_ok=True)
    meta = []
    for i, (name, label) in enumerate(APPS):
        ic = raster_icon(find_icon(name), ICON)
        ic.save(f"{out}/icons/{name}.png")
        col, lum = palette_colour(ic)
        body, top = chip_layers(col, 100 + i)
        body.save(f"{out}/chips/{name}-body.png"); top.save(f"{out}/chips/{name}-top.png")
        meta.append({"name": name, "label": label, "chip": "#%02x%02x%02x" % tuple(int(c * 255) for c in col),
                     "iconLum": round(float(lum), 3)})
    for name in DOCK:
        if not os.path.exists(f"{out}/icons/{name}.png"):
            raster_icon(find_icon(name), ICON).save(f"{out}/icons/{name}.png")
    shadow_img().save(f"{out}/shadow.png")
    felt((0.16, 0.42, 0.26), 21).save(f"{out}/felt-green.png")
    felt((0.15, 0.30, 0.52), 22).save(f"{out}/felt-blue.png")
    light_img().save(f"{out}/light.png")
    wood().save(f"{out}/wood.png")
    wallpaper().save(f"{out}/wallpaper.png")
    json.dump({"apps": meta, "dock": DOCK, "chip": CHIP, "icon": ICON, "inner": INNER, "light": LIGHT},
              open(f"{out}/chips.json", "w"), indent=1)
    print(f"art: {len(meta)} chips -> {out}")


if __name__ == "__main__":
    main()
