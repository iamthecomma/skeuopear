#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""STYLE1 check: pop-up button list over the button (SH_ComboBox_Popup) and transient scroll bars (SH_ScrollBar_Transient).
Run through run_gallery.sh: SCRIPT=style/tests/transient/combo_scroll.py style/tests/run_gallery.sh Skeuopear OUTDIR
Writes OUTDIR/combo.png (window + its open list, composed), scroll-{idle,scrolling,faded,hover}.png and prints numbers:
  combo: current item centre vs button centre (px, global); scroll: bar pixels that differ from the idle frame."""
import os, sys
from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtGui import QPainter, QImage
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QComboBox, QListWidget, QLabel, QHBoxLayout

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
app = QApplication(sys.argv)
win = QWidget(); win.setWindowTitle('combo + scroll'); win.resize(520, 360)
lay = QVBoxLayout(win)
row = QHBoxLayout(); row.addWidget(QLabel('Sort by:'))
combo = QComboBox(); combo.addItems(['Name', 'Size', 'Kind', 'Date Modified', 'Date Created', 'Label']); combo.setCurrentIndex(3)
row.addWidget(combo); edit = QComboBox(); edit.setEditable(True); edit.addItems(['one', 'two']); row.addWidget(edit); row.addStretch(1)
lay.addLayout(row)
lst = QListWidget(); lst.addItems([f'Document {i:03d}.odt' for i in range(200)]); lay.addWidget(lst)
win.move(200, 200); win.show()
res = {}


def img(w):
    return w.grab().toImage()


def diff(a, b, x0):
    n = 0
    for y in range(0, a.height(), 2):
        for x in range(x0, a.width()):
            if a.pixel(x, y) != b.pixel(x, y):
                n += 1
    return n


def step_combo():
    combo.showPopup()
    QTimer.singleShot(400, grab_combo)


def grab_combo():
    popup = combo.view().window()
    v = combo.view(); r = v.visualRect(v.model().index(combo.currentIndex(), 0))
    item_c = v.viewport().mapToGlobal(r.center()); btn_c = combo.mapToGlobal(combo.rect().center())
    print(f"combo: popup {popup.geometry().getRect()} current-item centre {item_c.x()},{item_c.y()} button centre "
          f"{btn_c.x()},{btn_c.y()} dy={item_c.y() - btn_c.y()} delegate={type(v.itemDelegate()).__name__}")
    base = img(win); pi = img(popup)
    top = min(win.geometry().top(), popup.geometry().top()) - 10
    canvas = QImage(win.width() + 40, max(win.geometry().bottom(), popup.geometry().bottom()) - top + 20, QImage.Format_ARGB32)
    canvas.fill(Qt.black); p = QPainter(canvas)
    p.drawImage(QPoint(20, win.geometry().top() - top), base)
    p.drawImage(QPoint(popup.geometry().left() - win.geometry().left() + 20, popup.geometry().top() - top), pi); p.end()
    canvas.save(f'{out}/combo.png')
    combo.hidePopup()
    QTimer.singleShot(1500, step_idle)


def step_idle():
    res['idle'] = img(lst); res['idle'].save(f'{out}/scroll-idle.png')
    lst.verticalScrollBar().setValue(40)
    QTimer.singleShot(150, step_scrolling)


def step_scrolling():
    res['scrolling'] = img(lst); res['scrolling'].save(f'{out}/scroll-scrolling.png')
    QTimer.singleShot(1400, step_faded)


def step_faded():
    a = img(lst); a.save(f'{out}/scroll-faded.png')
    bar = lst.verticalScrollBar()
    print(f"scroll: bar width {bar.width()} x {bar.x()}..; viewport width {lst.viewport().width()} of {lst.width()} "
          f"(overlay: {lst.viewport().width() >= lst.width() - 2 * lst.frameWidth()})")
    x0 = lst.width() - bar.width() - 4
    s = res['scrolling'].copy(); s2 = a
    print(f"scroll: right strip px differing scrolling-vs-faded {diff(s, s2, x0)}")
    QTest.mouseMove(bar, QPoint(bar.width() - 5, bar.height() // 5))
    QTimer.singleShot(400, step_hover)


def step_hover():
    h = img(lst); h.save(f'{out}/scroll-hover.png')
    QTest.mouseMove(lst.viewport(), QPoint(20, 20))
    QTimer.singleShot(1500, step_after)


def step_after():
    img(lst).save(f'{out}/scroll-after-hover.png')
    app.quit()


QTimer.singleShot(800, step_combo)
app.exec()
