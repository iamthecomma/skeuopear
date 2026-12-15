#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""RVH: which tab bars take the segmented-control look (blue selected segment, bold labels)? Four tab widgets, offscreen:
main window plain / main window document mode / dialog plain / dialog document mode (KPageDialog's tabbed face, Dolphin
Properties). Prints each one's selected-tab centre colour and tab widths; saves <out>-<case>.png (tab strip, 1x).
    SCRIPT=style/tests/dialogtabs/dialogtabs.py style/tests/run_gallery.sh Skeuopear <out>"""
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMainWindow, QDialog, QVBoxLayout, QTabWidget, QLabel
app = QApplication(sys.argv[:1])
out = sys.argv[1]

def tabs(doc):
    t = QTabWidget(); t.setDocumentMode(doc)
    for n in ("General", "Permissions", "Details"):
        t.addTab(QLabel(n), n)
    return t

cases = []
for name, dialog, doc in (("main-plain", False, False), ("main-doc", False, True), ("dialog-plain", True, False), ("dialog-doc", True, True)):
    t = tabs(doc)
    if dialog:
        w = QDialog(); QVBoxLayout(w).addWidget(t)
    else:
        w = QMainWindow(); w.setCentralWidget(t)
    w.resize(420, 200); w.show(); cases.append((name, w, t))
app.processEvents()
for name, w, t in cases:
    bar = t.tabBar()
    img = w.grab().toImage()
    r = bar.tabRect(0); c = bar.mapTo(w, r.center())
    col = img.pixelColor(c.x() - r.width() // 3, c.y())   # beside the label, inside the selected tab
    unsel = img.pixelColor(bar.mapTo(w, bar.tabRect(1).center()).x() - bar.tabRect(1).width() // 3, c.y())
    widths = [bar.tabRect(i).width() for i in range(bar.count())]
    top = bar.mapTo(w, bar.rect().topLeft()).y()
    strip = w.grab(w.rect().adjusted(0, top, 0, -(w.height() - top - bar.height())))
    strip.save(f"{out}-{name}.png")
    print(f"{name:13} selected {col.name()} unselected {unsel.name()} widths {widths}")
