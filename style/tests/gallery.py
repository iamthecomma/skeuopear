#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Controls gallery: every common Qt Widgets control in one window, grabbed to PNG.

Run: QT_STYLE_OVERRIDE=Skeuopear python3 style/tests/gallery.py out.png [scale]
(tests/run_gallery.sh sets the plugin path, a fresh kdeglobals with the Skeuopear colours and fonts, offscreen QPA).
"""
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QActionGroup, QAction, QKeySequence, QStandardItemModel, QStandardItem, QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QCheckBox,
    QRadioButton, QComboBox, QLineEdit, QSpinBox, QSlider, QProgressBar, QTabWidget, QGroupBox, QTreeView, QLabel,
    QToolButton, QMenu, QScrollBar, QButtonGroup, QDialogButtonBox, QToolBar, QMainWindow, QStatusBar)


def build():
    win = QMainWindow()
    win.setWindowTitle('Skeuopear controls')
    tb = QToolBar()
    tb.setMovable(False)
    st = win.style()
    for name, icon in (('Back', 'go-previous'), ('Forward', 'go-next')):
        a = QAction(QIcon.fromTheme(icon), name, win)
        a.setObjectName('go_back' if name == 'Back' else 'go_forward')  # KStandardAction names: joined as a pair
        tb.addAction(a)
    tb.addSeparator()
    views = QActionGroup(win)
    for name, icon in (('Icons', 'view-list-icons'), ('Details', 'view-list-details')):
        a = QAction(QIcon.fromTheme(icon), name, win)
        a.setCheckable(True)
        a.setChecked(name == 'Icons')
        views.addAction(a)
        tb.addAction(a)
    tb.addAction(QAction(QIcon.fromTheme('edit-find'), 'Search', win))
    win.addToolBar(tb)
    root = QWidget()
    g = QGridLayout(root)
    # buttons
    box = QGroupBox('Buttons')
    v = QVBoxLayout(box)
    row = QHBoxLayout()
    ok = QPushButton('OK'); ok.setDefault(True)
    row.addWidget(ok); row.addWidget(QPushButton('Cancel')); dis = QPushButton('Apply'); dis.setEnabled(False); row.addWidget(dis)
    v.addLayout(row)
    row = QHBoxLayout()
    for t in ('General', 'Help'):
        row.addWidget(QPushButton(t))
    tbn = QToolButton(); tbn.setText('Tool'); row.addWidget(tbn)
    v.addLayout(row)
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Help)
    v.addWidget(bb)
    g.addWidget(box, 0, 0)
    # checks
    box = QGroupBox('Choices')
    v = QVBoxLayout(box)
    c1 = QCheckBox('Show hidden files'); c1.setChecked(True); v.addWidget(c1)
    v.addWidget(QCheckBox('Remember window size'))
    c3 = QCheckBox('Partly'); c3.setTristate(True); c3.setCheckState(Qt.PartiallyChecked); v.addWidget(c3)
    grp = QButtonGroup(box)
    for i, t in enumerate(('Icons', 'List', 'Columns')):
        r = QRadioButton(t); r.setChecked(i == 0); grp.addButton(r); v.addWidget(r)
    g.addWidget(box, 0, 1)
    # fields
    box = QGroupBox('Fields')
    v = QVBoxLayout(box)
    cb = QComboBox(); cb.addItems(['Name', 'Size', 'Date modified']); v.addWidget(cb)
    ce = QComboBox(); ce.setEditable(True); ce.addItems(['~/Documents']); v.addWidget(ce)
    le = QLineEdit('Bike repair notes'); v.addWidget(le)
    se = QLineEdit(); se.setPlaceholderText('Search'); se.setClearButtonEnabled(True); v.addWidget(se)
    sp = QSpinBox(); sp.setValue(42); v.addWidget(sp)
    g.addWidget(box, 1, 0)
    # ranges
    box = QGroupBox('Ranges')
    v = QVBoxLayout(box)
    s = QSlider(Qt.Horizontal); s.setValue(60); v.addWidget(s)
    s2 = QSlider(Qt.Horizontal); s2.setValue(30); s2.setTickPosition(QSlider.TicksBelow); v.addWidget(s2)
    p = QProgressBar(); p.setValue(64); v.addWidget(p)
    p2 = QProgressBar(); p2.setValue(64); p2.setTextVisible(False); v.addWidget(p2)
    sb = QScrollBar(Qt.Horizontal); sb.setRange(0, 100); sb.setPageStep(30); sb.setValue(20); v.addWidget(sb)
    g.addWidget(box, 1, 1)
    # tabs + tree
    tabs = QTabWidget()
    tv = QTreeView()
    m = QStandardItemModel(0, 3)
    m.setHorizontalHeaderLabels(['Name', 'Size', 'Modified'])
    for i, (n, sz, d) in enumerate((('Letters', '4 items', 'Today'), ('Old drafts', '12 items', 'Yesterday'),
                                     ('Budget 2026.ods', '18 KB', '3 Dec'), ('Garden plan.odt', '9 KB', '1 Dec'))):
        it = QStandardItem(QIcon.fromTheme('folder' if 'items' in sz else 'text-x-generic'), n)
        m.appendRow([it, QStandardItem(sz), QStandardItem(d)])
    tv.setModel(m); tv.setRootIsDecorated(False); tv.setAlternatingRowColors(True)
    tv.setCurrentIndex(m.index(1, 0)); tv.selectionModel().select(m.index(1, 0), tv.selectionModel().SelectionFlag.Rows | tv.selectionModel().SelectionFlag.Select)
    tv.header().setSortIndicatorShown(True); tv.header().setSortIndicator(0, Qt.AscendingOrder); tv.setFocus()
    tabs.addTab(tv, 'Files'); tabs.addTab(QLabel('General'), 'General'); tabs.addTab(QLabel('Sharing'), 'Sharing')
    g.addWidget(tabs, 2, 0, 1, 2)
    win.setCentralWidget(root)
    sbar = QStatusBar(); sbar.showMessage('8 items, 49.2 GB available'); win.setStatusBar(sbar)
    win.resize(640, 640)
    return win


def menu(parent):
    m = QMenu(parent)
    for t, k in (('New Window', 'Ctrl+N'), ('New Tab', 'Ctrl+T'), (None, None), ('Copy', 'Ctrl+C'), ('Paste', 'Ctrl+V'),
                 ('Redo', 'Ctrl+Shift+Z'), (None, None), ('Close Window', 'Alt+F4')):
        if t is None:
            m.addSeparator()
        else:
            a = m.addAction(t); a.setShortcut(QKeySequence(k))
    m.actions()[1].setEnabled(False)
    return m


def main():
    out = sys.argv[1]
    QApplication.setAttribute(Qt.AA_DontUseNativeMenuBar)
    app = QApplication(sys.argv[:1])
    win = build()
    win.show()
    m = menu(win)

    def grab():
        win.grab().save(out)
        m.popup(win.mapToGlobal(win.rect().topLeft()))
        QTimer.singleShot(150, lambda: (m.grab().save(out.replace('.png', '-menu.png')), app.quit()))
    QTimer.singleShot(400, grab)
    app.exec()


if __name__ == '__main__':
    main()
