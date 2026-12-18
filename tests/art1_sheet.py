#!/usr/bin/env python3
"""ART1 preview sheets (pack ART1): the new glyphs as Qt draws them (QSvgRenderer = what KIconLoader uses), on the
Skeuopear menu colours (design/tokens.json color.menu), at 1x and 2x, beside the Breeze glyph they replace.
    python3 tests/art1_sheet.py OUTDIR
Writes menus.png (Dolphin's 20 action glyphs, looks line / solid), launcher.png (Kickoff set A / B), topbar.png.
Not a screenshot of a running app: rows are laid out here with the menu's row height, padding and colours."""
import json, subprocess, sys
from pathlib import Path
from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
from theme import launcher_glyphs as L, menu_glyphs as M  # noqa: E402

T = json.loads((ROOT / "design/tokens.json").read_text())
BG, TXT, DIM = T["color"]["menu"]["bg"], T["color"]["menu"]["text"], T["color"]["menu"]["shortcut"]
FONT = "Ubuntu"


def breeze(name, size):
    p = subprocess.run(["kiconfinder6", name], capture_output=True, text=True).stdout.strip()
    if "breeze" not in p:
        return None
    for s in (size, 16, 22, 24, 32):
        q = Path(p).parent.parent / str(s) / Path(p).name
        if q.is_file():
            return q.read_text().replace("#fcfcfc", TXT).replace("#232629", TXT)
    return Path(p).read_text()


def draw_svg(p, text, x, y, px):
    r = QSvgRenderer(QByteArray(text.encode()))
    r.render(p, QRectF(x, y, px, px))


def sheet(out, title, rows, cols, icon_px, scale=2):
    """rows: [(label, [svg or None per col])]; cols: column titles"""
    rh, lw, cw = 24, 190, 64
    W, H = lw + cw * len(cols) + 20, 40 + rh * len(rows) + 10
    img = QImage(W * scale, H * scale, QImage.Format_ARGB32)
    img.fill(QColor(BG))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(scale, scale)
    f = QFont(FONT)
    f.setPixelSize(13)
    p.setFont(f)
    p.setPen(QColor(DIM))
    p.drawText(QRectF(12, 6, W, 16), Qt.AlignLeft, title)
    for i, c in enumerate(cols):
        p.drawText(QRectF(lw + cw * i, 22, cw, 16), Qt.AlignHCenter, c)
    for r, (label, svgs) in enumerate(rows):
        y = 40 + rh * r
        p.setPen(QColor(TXT))
        p.drawText(QRectF(12, y + 3, lw, 18), Qt.AlignLeft, label)
        for i, s in enumerate(svgs):
            if s:
                draw_svg(p, s, lw + cw * i + (cw - icon_px) / 2, y + (rh - icon_px) / 2, icon_px)
    p.end()
    img.save(str(out))


def main(outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    labels = {"configure": "Configure Dolphin", "document-new": "Create New", "edit-copy": "Copy", "edit-cut": "Cut",
              "edit-delete": "Delete", "edit-paste": "Paste", "edit-rename": "Rename", "edit-undo": "Undo",
              "go-home": "Home", "go-up": "Up", "list-add": "Add", "tab-close": "Close Tab", "tag": "Tags",
              "view-hidden": "Show Hidden Files", "view-preview": "Show Previews", "view-refresh": "Reload",
              "view-split-left-right": "Split", "window-close": "Close Window", "zoom-in": "Zoom In", "zoom-out": "Zoom Out"}
    rows = [(labels[n], [breeze(n, 16), M.svg(n, "line", TXT), M.svg(n, "solid", TXT)]) for n in M.NAMES]
    sheet(out / "menus.png", "Dolphin menus, 16 px", rows, ["now", "A line", "B solid"], 16)
    ll = {"system-suspend": "Sleep", "system-reboot": "Restart", "system-shutdown": "Shut Down",
          "system-lock-screen": "Lock", "system-switch-user": "Switch User", "system-log-out": "Log Out",
          "bookmarks": "Favorites", "applications-all": "All Applications", "configure": "Configure",
          "window-pin": "Keep Open"}
    rows = []
    for n, lab in ll.items():
        g = L.LAUNCHER[n]
        rows.append((lab, [breeze(n, 22) if n != "system-log-out" else None,
                           L.svg(g[0], TXT), L.svg(g[1], TXT)]))
    sheet(out / "launcher.png", "Launcher, 22 px", rows, ["now", "A", "B"], 22)
    tl = {"notifications": "Notifications", "notifications-disabled": "Do not disturb", "network-vpn": "VPN",
          "network-wireless-offline": "Wi-Fi off"}
    from theme.parts import tray_placeholders as TP
    grey = T["color"]["text"]["dim"]
    rows = [(lab, [breeze(n, 22), '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">'
                   + TP.glyph(n, grey) + "</svg>"]) for n, lab in tl.items()]
    sheet(out / "topbar.png", "Top bar, 22 px", rows, ["now", "new"], 22)


if __name__ == "__main__":
    app = QGuiApplication(sys.argv[:1])
    main(sys.argv[1])
