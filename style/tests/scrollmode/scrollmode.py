#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R2F: the scroll front-end forces ScrollPerPixel on item views while our style is on them, and gives each view its
own scroll modes back when the style is replaced (unpolish). Offscreen, no desktop.
    QT_PLUGIN_PATH=<style prefix>/lib64/qt6/plugins python3 scrollmode.py      exit = failed checks"""
import os, sys, tempfile
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="skeuo-scrollmode-")   # fresh config, nothing of the user's
from PySide6.QtWidgets import QApplication, QAbstractItemView as V, QListView, QTableView, QStyleFactory
app = QApplication(sys.argv[:1])
if "Skeuopear" not in QStyleFactory.keys():
    print("Skeuopear style plugin not found (QT_PLUGIN_PATH)"); sys.exit(99)
app.setStyle("Fusion")
plain = QListView(); plain.resize(200, 200)                      # default modes (style hint → per item)
mixed = QTableView(); mixed.resize(200, 200)
mixed.setVerticalScrollMode(V.ScrollPerItem); mixed.setHorizontalScrollMode(V.ScrollPerPixel)  # the app's own choice
for w in (plain, mixed): w.show()
app.processEvents()
before = {n: (w.horizontalScrollMode(), w.verticalScrollMode()) for n, w in (("plain", plain), ("mixed", mixed))}
app.setStyle("Skeuopear"); app.processEvents()
bad = 0
def check(name, ok, info):
    global bad
    bad += not ok; print(f"{'ok  ' if ok else 'FAIL'} {name}  {info}")
for n, w in (("plain", plain), ("mixed", mixed)):
    m = (w.horizontalScrollMode(), w.verticalScrollMode())
    check(f"{n}: per pixel under Skeuopear", m == (V.ScrollPerPixel, V.ScrollPerPixel), f"{m}")
app.setStyle("Fusion"); app.processEvents()
for n, w in (("plain", plain), ("mixed", mixed)):
    m = (w.horizontalScrollMode(), w.verticalScrollMode())
    check(f"{n}: own modes back after the style is replaced", m == before[n], f"{m} (before {before[n]})")
print(f"failed: {bad}"); sys.exit(bad)
