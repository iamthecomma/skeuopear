"""Proof sheet for round-3 objects, drawn with QtSvg (what KDE uses): each design at 512, 128, 48, 32 and 16 px on the
Atelier card colour, plus a 4x crop of a corner to check that edges stay crisp when enlarged.

    cd tools && QT_QPA_PLATFORM=offscreen python3 -m drafts.objects.proof OUT.png terminal [help archiver ...]
"""
from __future__ import annotations
import importlib
import sys

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

SIZES = (512, 128, 48, 32, 16)


def render(svg: str, px: int) -> QImage:
    im = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
    im.fill(Qt.GlobalColor.transparent)
    p = QPainter(im)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, px, px))
    p.end()
    return im


def sheet(parts: list[str], out: str):
    rows = []
    for part in parts:
        mod = importlib.import_module(f"drafts.objects.{part.replace('-', '_')}")
        for v, fn in mod.DESIGNS.items():
            rows.append((f"{part} {v} — {mod.TITLES[v]}", fn()))
    pad, lab = 16, 22
    W = pad + sum(s + pad for s in SIZES) + 256 + pad
    H = pad + len(rows) * (512 + lab + pad)
    big = QImage(W, H, QImage.Format.Format_ARGB32_Premultiplied)
    big.fill(QColor("#232427"))
    p = QPainter(big)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
    fnt = QFont(); fnt.setPixelSize(15); p.setFont(fnt)
    y = pad
    for title, svg in rows:
        p.setPen(QColor("#d8d8d8"))
        p.drawText(pad, y + 15, title)
        x = pad
        for s in SIZES:
            p.drawImage(x, y + lab + 512 - s, render(svg, s))
            x += s + pad
        # enlarged corner: the 2048 px rendering, top-left quarter of the object, shown 256 px
        hi = render(svg, 2048)
        p.drawImage(QRectF(x, y + lab, 256, 256), hi, QRectF(150, 300, 512, 512))
        p.drawImage(QRectF(x, y + lab + 256, 256, 256), render(svg, 64).scaled(256, 256), QRectF(0, 0, 256, 256))
        y += 512 + lab + pad
    p.end()
    big.save(out)


if __name__ == "__main__":
    app = QGuiApplication(sys.argv[:1])
    sheet(sys.argv[2:], sys.argv[1])
