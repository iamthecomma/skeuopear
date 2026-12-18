#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""STYLE2 check of the Dock/Launchpad menu fix (black square corners): a QMenu whose native window is made before polish
(old order) gets no alpha channel; ensurePolished() first gives it 8-bit alpha. Run: SCRIPT=style/tests/menu_alpha.py
style/tests/run_gallery.sh Skeuopear /tmp/x  → prints old/fixed lines (expect old alpha -1, fixed alpha 8)."""
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMenu, QWidget
app = QApplication(sys.argv)
for mode in ('old', 'fixed'):
    win = QWidget()
    m = QMenu(win); m.addAction('Display as')
    if mode == 'fixed':
        m.ensurePolished()
    m.winId()
    h = m.windowHandle()
    print(mode, 'translucentAttr', m.testAttribute(Qt.WA_TranslucentBackground), 'requested alpha', h.requestedFormat().alphaBufferSize(), 'format alpha', h.format().alphaBufferSize())
