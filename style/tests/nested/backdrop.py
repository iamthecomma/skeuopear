#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Copied from R1D's nested kit (frame/ tests, ~/.cache/R1D/test) for the style app shots.
"""R1D: frameless full-screen code-drawn backdrop (stands in for a wallpaper, so translucency shows)."""
import sys
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QFont, QPen
from PySide6.QtCore import Qt

class B(QWidget):
    def paintEvent(s, e):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing)
        g = QLinearGradient(0, 0, s.width(), s.height())
        g.setColorAt(0, QColor("#1d3557")); g.setColorAt(.5, QColor("#457b9d")); g.setColorAt(1, QColor("#2a9d8f"))
        p.fillRect(s.rect(), g)
        p.setPen(QPen(QColor(255, 255, 255, 40), 18))
        for x in range(-900, s.width() + 900, 90): p.drawLine(x, 0, x + 900, s.height())
        for i, c in enumerate(("#e76f51", "#f4a261", "#e9c46a", "#ffffff")):
            p.setPen(Qt.NoPen); p.setBrush(QColor(c)); p.drawEllipse(140 + i * 330, 60 + (i % 2) * 520, 180, 180)
        p.setPen(QColor(255, 255, 255, 200)); p.setFont(QFont("Sans", 40, QFont.Bold))
        p.drawText(s.rect().adjusted(0, 0, -30, -20), Qt.AlignRight | Qt.AlignBottom, "BACKDROP")

app = QApplication(sys.argv[:1]); w = B(); w.setWindowTitle("backdrop"); w.setWindowFlags(Qt.FramelessWindowHint)
w.resize(1440, 900); w.show(); app.exec()
