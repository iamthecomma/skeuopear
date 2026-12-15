#!/usr/bin/env python3
"""R2I: sheet of every Finder sidebar icon (generators/theme/sidebar.py) at 16 px, 32 px (@2x) and 96 px, on the sidebar
colour (tokens color.window.sidebar). NEW drawings pending approval are marked. Usage: sheet.py OUT.png"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "generators"))
from theme import sidebar
from PySide6.QtGui import QGuiApplication, QImage, QPainter, QColor, QFont
from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtSvg import QSvgRenderer
app = QGuiApplication(sys.argv[:1] + ["-platform", "offscreen"])
rows = [(p, n, g, s) for p, _o, n, g, s in sidebar.PLACES] + [("Trash (full)", "user-trash-symbolic-full", "trash-full", "approved")]
W, RH = 760, 110
img = QImage(W, RH * len(rows) + 10, QImage.Format_ARGB32); img.fill(QColor("#2b2e33"))
qp = QPainter(img); qp.setRenderHint(QPainter.Antialiasing)
for i, (place, name, glyph, status) in enumerate(rows):
    y = 5 + i * RH
    r = QSvgRenderer(QByteArray(sidebar.svg(glyph).encode()))
    r.render(qp, QRectF(16, y + 40, 16, 16)); r.render(qp, QRectF(48, y + 32, 32, 32)); r.render(qp, QRectF(100, y + 4, 96, 96))
    qp.setPen(QColor("#ff9f43" if status == "new" else "#dedede")); qp.setFont(QFont("Ubuntu", 11))
    tag = {"approved": "approved symbolic", "glyph": "approved glyph, new name", "new": "NEW DRAWING — needs your approval"}[status]
    qp.drawText(220, y + 44, f"{place}"); qp.setFont(QFont("Ubuntu", 9)); qp.drawText(220, y + 64, f"{name}  ·  glyph {glyph}  ·  {tag}")
qp.end(); img.save(sys.argv[1]); print(sys.argv[1], img.width(), img.height())
