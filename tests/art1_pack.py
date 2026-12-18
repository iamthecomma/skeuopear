#!/usr/bin/env python3
"""Pictures for Atelier pack ART1 (2026-12-18): bar height, pear padding, battery, font, top-bar icons, plus the option
crops of art1_sheet.py. The bar is drawn here from the bar's own parts (parts/plasma.py topbar background, the shipped
pear, tokens colours, the real fonts, the tray glyphs) at 2x, not captured from a running Plasma.
    QT_QPA_PLATFORM=offscreen python3 tests/art1_pack.py SHEETDIR OUTDIR"""
import json, sys
from pathlib import Path
from PIL import Image
from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
from theme.parts import plasma, _battery as BAT, tray_placeholders as TP  # noqa: E402

TOK = json.loads((ROOT / "design/tokens.json").read_text())


def T(p):
    d = TOK
    for k in p.split("."):
        d = d[k]
    return T(d) if isinstance(d, str) and d.startswith("color.") else d


PEAR = Path("/usr/share/plasma/look-and-feel/Skeuopear/contents/splash/images/pear.svg").read_text()
S, W = 2, 560
GREY = T("color.text.dim")


def svg22(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">{inner}</svg>'


def battery(look, lv=.7):
    c = BAT.colours(T)
    if look == "now":
        return svg22(BAT.status_glyph("battery-070", lv, c))
    if look == "slim":     # thinner line, no separate nub: the right end rounded a little more
        return svg22(f'<rect x="3" y="7.5" width="16" height="7" rx="3.5" fill="none" stroke="{c["dim"]}" stroke-width="1.2"/>'
                     f'<rect x="5" y="9.5" width="{12 * lv:.2f}" height="3" rx="1.5" fill="{c["dim"]}"/>')
    # "pill": no outline, a dim body and the level in the text colour
    return svg22(f'<rect x="3" y="7.5" width="16" height="7" rx="3.5" fill="{c["dim"]}" opacity=".45"/>'
                 f'<rect x="3" y="7.5" width="{16 * lv:.2f}" height="7" rx="3.5" fill="{c["dim"]}"/>')


def draw(p, text, x, y, px):
    QSvgRenderer(QByteArray(text.encode())).render(p, QRectF(x, y, px, px))


def bar(H=26, pad=None, font="Noto Sans", bat="now", tray=None):
    """pad None = the pear fills the bar height (now)"""
    bg = plasma.topbar(T, H, W).resize((W * S, H * S), Image.LANCZOS)
    img = QImage(bg.tobytes("raw", "RGBA"), W * S, H * S, W * S * 4, QImage.Format_RGBA8888).copy()
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.scale(S, S)
    side = H if pad is None else H - 2 * pad
    draw(p, PEAR, 10 + (H - side) / 2, (H - side) / 2, side)
    x = 14 + H
    f = QFont(font)
    f.setPixelSize(T("font.menubar_app.px"))
    for i, word in enumerate(["Dolphin", "File", "Edit", "View", "Go", "Help"]):
        f.setBold(i == 0)
        p.setFont(f)
        p.setPen(QColor(T("color.topbar.text")))
        r = p.boundingRect(QRectF(x, 0, 200, H - 1), Qt.AlignVCenter | Qt.AlignLeft, word)
        p.drawText(QRectF(x, 0, 200, H - 1), Qt.AlignVCenter | Qt.AlignLeft, word)
        x = r.right() + 16
    f.setBold(False)
    p.setFont(f)
    clock = "Fri 18 Dec  09:41"
    r = p.boundingRect(QRectF(0, 0, W, H - 1), Qt.AlignVCenter | Qt.AlignRight, clock)
    p.drawText(QRectF(0, 0, W - 12, H - 1), Qt.AlignVCenter | Qt.AlignRight, clock)
    icons = tray or [svg22(TP.glyph("network-wireless-signal-excellent", GREY)), battery(bat)]
    ix = W - 12 - r.width() - 10 - 24 * len(icons)
    for s in icons:
        draw(p, s, ix, (H - 1 - 22) / 2, 22)
        ix += 24
    p.end()
    return img


def save(img, f):
    img.save(str(f))
    return str(f)


def crop_cols(sheet, keep, out):
    """art1_sheet layout at 2x: label 190 px, then 64 px per column"""
    im = Image.open(sheet)
    parts = [im.crop((0, 0, 190 * 2, im.height))] + [im.crop(((190 + 64 * c) * 2, 0, (190 + 64 * (c + 1)) * 2, im.height))
                                                     for c in keep]
    o = Image.new("RGBA", (sum(x.width for x in parts), im.height))
    x = 0
    for q in parts:
        o.paste(q, (x, 0))
        x += q.width
    o.save(out)
    return str(out)


def main(sheets, out):
    sheets, out = Path(sheets), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    got = {}
    for k, cols in (("launcher", {"A": [0, 1], "B": [0, 2]}), ("menus", {"line": [0, 1], "solid": [0, 2]})):
        for o, c in cols.items():
            got[f"{k}-{o}"] = crop_cols(sheets / f"{k}.png", c, out / f"{k}-{o}.png")
    for h in (26, 30, 34):
        got[f"bar-{h}"] = save(bar(h), out / f"bar-{h}.png")
    for pad in (None, 3, 5):
        got[f"pad-{pad}"] = save(bar(26, pad), out / f"pad-{pad or 'fill'}.png")
    for b in ("now", "slim", "pill"):
        got[f"bat-{b}"] = save(bar(26, bat=b), out / f"bat-{b}.png")
    for fn in ("Noto Sans", "Ubuntu"):
        got[f"font-{fn}"] = save(bar(26, font=fn), out / f"font-{fn.split()[0].lower()}.png")
    tray_now = [Path(f).read_text() for f in (
        "/usr/share/icons/breeze-dark/status/32/klipper-symbolic.svg",
        "/usr/share/icons/breeze-dark/actions/24/brightness-high-symbolic.svg",
        "/usr/share/icons/breeze-dark/actions/24/notifications-symbolic.svg",
        "/usr/share/icons/breeze-dark/devices/22/network-vpn.svg")]
    tray_now = [t.replace("#fcfcfc", "#dedede") for t in tray_now]
    tray_new = [svg22(TP.glyph(n, GREY)) for n in ("klipper-symbolic", "brightness-high-symbolic", "notifications",
                                                   "network-vpn")]
    got["tray-now"] = save(bar(26, tray=tray_now + [battery("now")]), out / "tray-now.png")
    got["tray-new"] = save(bar(26, tray=tray_new + [battery("now")]), out / "tray-new.png")
    (out / "pictures.json").write_text(json.dumps(got, indent=1))


if __name__ == "__main__":
    app = QGuiApplication(sys.argv[:1])
    main(sys.argv[1], sys.argv[2])
