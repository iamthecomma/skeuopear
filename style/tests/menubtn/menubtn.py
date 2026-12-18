#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""STYLE2 check (pack BW2 'menubtn'): menu-button arrows keep air from the face edge and from the label.
Run: SCRIPT=style/tests/menubtn/menubtn.py style/tests/run_gallery.sh Skeuopear OUTDIR
Writes OUTDIR/menubtn.png and prints, per button: width, label text right edge, arrow ink left/right (from the button's
own grab: arrow ink = rightmost ink column cluster), gap arrow→button edge and label→arrow (px, logical)."""
import os, sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QColor
from PySide6.QtWidgets import QApplication, QMainWindow, QToolBar, QToolButton, QMenu, QWidget, QHBoxLayout, QVBoxLayout

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
app = QApplication(sys.argv)
win = QMainWindow(); win.resize(760, 160)
tb = QToolBar(); tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon); win.addToolBar(tb)
menu = QMenu(); menu.addAction('Close Left View'); menu.addAction('Close Right View')
btns = {}


def mk(name, mode, text='Close', icon='view-split-left-right', style=Qt.ToolButtonTextBesideIcon, parent_tb=True):
    b = QToolButton(); b.setText(text); b.setIcon(QIcon.fromTheme(icon)); b.setMenu(menu); b.setPopupMode(mode)
    b.setAutoRaise(parent_tb)
    if style is not None:
        b.setToolButtonStyle(style)
    btns[name] = b
    return b


tb.addWidget(mk('delayed', QToolButton.DelayedPopup))
tb.addWidget(mk('instant', QToolButton.InstantPopup))
tb.addWidget(mk('split', QToolButton.MenuButtonPopup, icon='view-list-icons', style=Qt.ToolButtonIconOnly))
tb.addWidget(mk('back-iconOnly-delayed', QToolButton.DelayedPopup, icon='go-previous', style=Qt.ToolButtonIconOnly))
central = QWidget(); lay = QHBoxLayout(central)
lay.addWidget(mk('dialog-instant', QToolButton.InstantPopup, text='Options', icon='configure', parent_tb=False))
lay.addWidget(mk('dialog-delayed', QToolButton.DelayedPopup, text='New Tab', icon='tab-new', parent_tb=False))
lay.addStretch(1); win.setCentralWidget(central)
win.show()


def ink_cols(img):
    """columns whose pixels differ strongly from the button's own face colour at mid-height"""
    w, h = img.width(), img.height()
    cols = []
    for x in range(w):
        dark = 0
        for y in range(h // 4, h * 3 // 4 + 4):
            c = QColor(img.pixel(x, min(y, h - 1)))
            if c.lightness() > 170:
                dark += 1
        cols.append(dark)
    return cols


def run():
    win.grab().save(os.path.join(out, 'menubtn.png'))
    dpr = 1.0
    for name, b in btns.items():
        img = b.grab().toImage(); dpr = img.devicePixelRatio()
        img.save(os.path.join(out, f'btn-{name}.png'))
        cols = ink_cols(img)
        lit = [x for x, n in enumerate(cols) if n > 0]
        # clusters of lit columns
        cl = []
        for x in lit:
            if cl and x - cl[-1][1] <= 1:
                cl[-1][1] = x
            else:
                cl.append([x, x])
        W = img.width()
        if not cl:
            print(name, 'no ink'); continue
        arrow = cl[-1]; label_right = cl[-2][1] if len(cl) > 1 else None
        s = lambda v: round(v / dpr, 1)
        print(f'{name:24s} w={s(W)} arrow=[{s(arrow[0])},{s(arrow[1])}] edge_gap={s(W - 1 - arrow[1])} '
              f'label_gap={s(arrow[0] - label_right - 1) if label_right is not None else "-"} clusters={len(cl)}')
    app.quit()


QTimer.singleShot(400, run)
app.exec()
