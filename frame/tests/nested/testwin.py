#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Test window for the motion lab: a labelled grid + four circles, so any stretching is visible at a glance
(a circle that turns into an ellipse = stretched contents).
    testwin.py TITLE W H [COLOR]
SIGUSR1 = the app draws slowly (300 ms per paint) to mimic an app late with its new size."""
import os, signal, sys, time
from PySide6.QtWidgets import QApplication, QWidget, QDialog, QLabel, QVBoxLayout
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtCore import Qt, QTimer

SLOW = [False]


class W(QWidget):
    def __init__(s, title, w, h, col):
        super().__init__(); s.setWindowTitle(title); s.resize(w, h); s.col = QColor(col); s.title = title

    def paintEvent(s, e):
        if SLOW[0]:
            time.sleep(0.3)
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(s.rect(), QColor(os.environ.get("TESTWIN_FILL", "#2b2d31")))  # TESTWIN_FILL: R2F2 probe
        p.setPen(QPen(QColor("#4a4e55"), 1))
        for x in range(0, s.width(), 40): p.drawLine(x, 0, x, s.height())
        for y in range(0, s.height(), 40): p.drawLine(0, y, s.width(), y)
        p.setPen(QPen(s.col, 4))
        for cx, cy in ((80, 80), (s.width() - 80, 80), (80, s.height() - 80), (s.width() - 80, s.height() - 80)):
            p.drawEllipse(cx - 50, cy - 50, 100, 100)
        p.setFont(QFont("Sans", 26, QFont.Bold)); p.setPen(QColor("#e8e8e8"))
        p.drawText(s.rect(), Qt.AlignCenter, f"{s.title}\n{s.width()}×{s.height()}")


def slow(*_): SLOW[0] = not SLOW[0]


DLG = []


def sheet(*_):  # SIGUSR2: open / close a window-modal dialog (a "sheet" candidate)
    if DLG:
        DLG.pop().close(); return
    d = QDialog(w); d.setWindowTitle("sheet"); d.setWindowModality(Qt.WindowModal); d.resize(420, 220)
    lay = QVBoxLayout(d); lab = QLabel("Save changes to “test”?\n\n(modal dialog = sheet)"); lab.setAlignment(Qt.AlignCenter)
    lab.setStyleSheet("font-size: 18px; color: #e8e8e8; background: #3a3d44"); lay.addWidget(lab)
    d.show(); DLG.append(d)


app = QApplication(sys.argv[:1])
signal.signal(signal.SIGUSR1, slow)
signal.signal(signal.SIGUSR2, sheet)
t = QTimer(); t.start(200); t.timeout.connect(lambda: None)  # let Python see signals
a = sys.argv[1:] + [None] * 4
w = W(a[0] or "test", int(a[1] or 640), int(a[2] or 420), a[3] or "#4aa3ff"); w.show(); app.exec()
