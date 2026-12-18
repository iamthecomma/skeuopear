#!/usr/bin/env python3
"""ART2 pack pictures (pack 2026-12-01-skeuopear/ART2): Dark only, each glyph at its real size drawn at 2x (the Retina
bar / menu) and a 4x pixel zoom of its 1x render (nearest neighbour: shows where strokes land on the pixel grid).
Drawn with QSvgRenderer (what KIconLoader / KSvg use); the bar strip is laid out from the bar's own parts
(parts/plasma.topbar background, menu font, tokens), NOT a capture of a running Plasma.
    python3 tests/art2_pack.py OUTDIR OLD_DIR   (OLD_DIR: run2's menu_glyphs.py / _battery.py before ART2, for "before")"""
import importlib.util, json, sys
from pathlib import Path
from PIL import Image
from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
from theme import menu_glyphs as M, sidebar as SB  # noqa: E402
from theme.parts import plasma, _battery as BAT, tray_placeholders as TP  # noqa: E402

TOK = json.loads((ROOT / "design/tokens.json").read_text())


def T(p):
    v = TOK
    for k in p.split("."):
        v = v[k]
    return v


LABEL, DIM, MENU_BG, MENU_TXT = T("color.text.label"), T("color.text.dim"), T("color.menu.bg"), T("color.menu.text")
S = 2
OLD_PEAR = Path("/usr/share/plasma/look-and-feel/Skeuopear/contents/splash/images/pear.svg").read_text()


def svg22(inner, n=22):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="0 0 {n} {n}">{inner}</svg>'


def raster(svg, px):
    img = QImage(px, px, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img); p.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, px, px)); p.end()
    return img


def draw(p, svg, x, y, w, h=None):
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(x, y, w, h or w))


def zoom(p, svg, x, y, px, z=4):
    """the 1x raster, each pixel a z x z block, on a faint pixel grid"""
    img = raster(svg, px).scaled(px * z, px * z, Qt.IgnoreAspectRatio, Qt.FastTransformation)
    p.drawImage(int(x), int(y), img)
    p.setPen(QColor(255, 255, 255, 18))
    for i in range(px + 1):
        p.drawLine(int(x + i * z), int(y), int(x + i * z), int(y + px * z))
        p.drawLine(int(x), int(y + i * z), int(x + px * z), int(y + i * z))


def canvas(w, h, bg=MENU_BG):
    img = QImage(w * S, h * S, QImage.Format_ARGB32_Premultiplied); img.fill(QColor(bg))
    p = QPainter(img); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing); p.scale(S, S)
    f = QFont("Ubuntu"); f.setPixelSize(13); p.setFont(f); p.setPen(QColor(MENU_TXT))
    return img, p


def text(p, x, y, s, colour=MENU_TXT, px=13, bold=False):
    f = QFont("Ubuntu"); f.setPixelSize(px); f.setBold(bold); p.setFont(f); p.setPen(QColor(colour))
    p.drawText(QRectF(x, y, 400, 22), Qt.AlignVCenter | Qt.AlignLeft, s)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def menus(out, old):
    OM = load(old / "menu_glyphs_art1.py", "menu_glyphs_art1")
    basket = Path("/usr/share/icons/Skeuopear/places/32/user-trash.png")
    rows = [("Home", "go-home", SB.svg("house")), ("Up", "go-up", None), ("Delete", "edit-delete", SB.svg("trash"))]
    img, p = canvas(560, 40 + 76 * len(rows))
    text(p, 16, 6, "16 px menu icon      before      now        zoom 4x: before / now          set", DIM, 12)
    for i, (label, n, ref) in enumerate(rows):
        y = 34 + i * 76
        text(p, 16, y + 4, label)
        draw(p, OM.svg(n, "line", MENU_TXT), 130, y + 7, 16)
        draw(p, M.svg(n, "line", MENU_TXT), 186, y + 7, 16)
        p.save(); p.scale(.5, .5)
        zoom(p, OM.svg(n, "line", MENU_TXT), 480, (y + 4) * 2, 16); zoom(p, M.svg(n, "line", MENU_TXT), 560, (y + 4) * 2, 16)
        p.restore()
        if ref:
            draw(p, ref.replace("#dedede", MENU_TXT), 470, y + 4, 22)
        if n == "edit-delete" and basket.is_file():
            p.drawImage(QRectF(500, y + 0, 30, 30), QImage(str(basket)))
    text(p, 452, 34 + 76 * 2 + 40, "sidebar set · wicker basket", DIM, 10)
    p.end(); img.save(str(out / "menus.png"))


def bar(tray, pear=None, w=620, h=26):
    bg = plasma.topbar(T, h, 40).resize((w * S, h * S), Image.LANCZOS)
    img = QImage(bg.tobytes("raw", "RGBA"), w * S, h * S, w * S * 4, QImage.Format_RGBA8888).copy()
    p = QPainter(img); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing); p.scale(S, S)
    if pear:
        draw(p, pear, 10, (h - 1 - 22) / 2, 22)
    x = 42
    for i, word in enumerate(["Dolphin", "File", "Edit", "View", "Go"]):
        f = QFont("Ubuntu"); f.setPixelSize(13); f.setBold(i == 0); p.setFont(f); p.setPen(QColor(LABEL))
        r = p.boundingRect(QRectF(x, 0, 200, h - 1), Qt.AlignVCenter | Qt.AlignLeft, word)
        p.drawText(QRectF(x, 0, 200, h - 1), Qt.AlignVCenter | Qt.AlignLeft, word); x = r.right() + 16
    f = QFont("Ubuntu"); f.setPixelSize(13); p.setFont(f)
    clock = "Fri 18 Dec  09:41"
    r = p.boundingRect(QRectF(0, 0, w, h - 1), Qt.AlignVCenter | Qt.AlignRight, clock)
    p.drawText(QRectF(0, 0, w - 12, h - 1), Qt.AlignVCenter | Qt.AlignRight, clock)
    ix = w - 12 - r.width() - 10 - 26 * len(tray)
    for s in tray:
        draw(p, s, ix, (h - 1 - 22) / 2, 22); ix += 26
    p.end()
    return img


def stack(out, name, imgs, gap=8):
    W = max(i.width() for i in imgs); H = sum(i.height() for i in imgs) + gap * S * (len(imgs) - 1)
    o = QImage(W, H, QImage.Format_ARGB32_Premultiplied); o.fill(QColor("#1b1b1b"))
    p = QPainter(o); y = 0
    for i in imgs:
        p.drawImage(0, y, i); y += i.height() + gap * S
    p.end(); o.save(str(out / name))


def cols(c):
    d = BAT.colours(T); d.update(c or {}); return d


def main(out, old):
    out.mkdir(parents=True, exist_ok=True)
    menus(out, old)
    OB = load(old / "battery_art1.py", "battery_art1")
    oc = OB.colours(T)
    nc = BAT.colours(T)
    wifi_old = svg22(TP.wifi("network-wireless-signal-excellent", DIM))
    bat_old = svg22(OB.status_glyph("battery-070", .7, oc))
    old_bar = bar([wifi_old, bat_old], OLD_PEAR.replace("<svg ", '<svg preserveAspectRatio="none" '))
    pear = lambda lk, c=LABEL: svg22(TP.pear(c, lk))
    wifi = svg22(TP.glyph("network-wireless-signal-excellent", LABEL))
    bat = lambda name, lv, lk="A": svg22(BAT.status_glyph(name, lv, nc, look=lk))
    # 1 tray colour before / after
    stack(out, "tray.png", [old_bar, bar([wifi, bat("battery-070", .7)], pear("A"))])
    # 2 pear options (bar + zoom)
    for lk in "ABC":
        img = bar([wifi, bat("battery-070", .7)], pear(lk))
        z = QImage(200 * S, 26 * 4 * S // 2 + 20, QImage.Format_ARGB32_Premultiplied); z.fill(QColor("#242424"))
        p = QPainter(z); zoom(p, pear(lk), 8, 8, 22, 4); zoom(p, pear(lk), 110, 8, 44, 2); p.end()
        stack(out, f"pear-{lk}.png", [img, z])
    # 3 battery options: 70, 20 (amber), 8 (red), charging 50, full on mains
    for lk in "AB":
        row = [bat(n, lv, lk) for n, lv in (("battery-070", .7), ("battery-020", .2), ("battery-010", .08),
                                            ("battery-050-charging", .5), ("battery-100-charged", 1))]
        img = bar([wifi] + row, pear("A"), w=720)
        z = QImage(720 * S, 100, QImage.Format_ARGB32_Premultiplied); z.fill(QColor("#242424"))
        p = QPainter(z)
        for i, s in enumerate(row):
            zoom(p, s, 8 + i * 100, 6, 22, 4)
        p.end()
        stack(out, f"battery-{lk}.png", [img, z])
    # 4 states before / after: Wi-Fi off, Do Not Disturb
    TPo_bell_off = svg22(TP._vocab("bell-off", DIM)); wifi_off_old = svg22(TP.wifi("network-wireless-signal-excellent", DIM)
                                                                          .replace('opacity="1"', 'opacity=".35"'))
    before = bar([svg22(TP.wifi("network-wireless-offline", DIM).split('<path d="M4.5')[0]), TPo_bell_off, bat_old],
                 OLD_PEAR.replace("<svg ", '<svg preserveAspectRatio="none" '))
    after = bar([svg22(TP.glyph("network-wireless-offline", LABEL)), svg22(TP.glyph("notifications-disabled", LABEL)),
                 bat("battery-070", .7)], pear("A"))
    stack(out, "states.png", [before, after])
    # 5 sidebar: USB disk, USB stick, Recent locations, Recent files: before (colour 16 px) / after (symbolic 16 px)
    small = Path.home() / ".cache/ART2/smalltest"
    rows = [("USB disk", "devices", "drive-harddisk-usb"), ("USB stick", "devices", "drive-removable-media-usb-pendrive"),
            ("Recent Locations", "places", "folder-open-recent"), ("Recent Files", "places", "document-open-recent")]
    img, p = canvas(420, 30 + 26 * len(rows), T("color.window.sidebar"))
    text(p, 12, 4, "sidebar, 16 px          before           now", DIM, 12)
    for i, (lab, c, n) in enumerate(rows):
        y = 28 + i * 26
        b = Path(f"/usr/share/icons/Skeuopear/{c}/16@2x/{n}.png"); a = small / c / "16@2x" / f"{n}.png"
        p.drawImage(QRectF(150, y + 3, 16, 16), QImage(str(b))); text(p, 172, y, lab)
        p.drawImage(QRectF(290, y + 3, 16, 16), QImage(str(a))); text(p, 312, y, lab)
    p.end(); img.save(str(out / "sidebar.png"))
    # 6 the bar's Disks & Devices icon (was Breeze's)
    brz = Path("/usr/share/icons/breeze-dark/preferences/22/device-notifier.svg").read_text()
    stack(out, "devices.png", [bar([brz, wifi_old, bat_old], OLD_PEAR.replace("<svg ", '<svg preserveAspectRatio="none" ')),
                               bar([svg22(TP.glyph("device-notifier", LABEL)), wifi, bat("battery-070", .7)], pear("A"))])


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
