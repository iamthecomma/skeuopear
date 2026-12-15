#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R2F: the scroll front-end forces ScrollPerPixel on item views while our style is on them, and gives each view its
own scroll modes back when the style is replaced (unpolish). RVH: a mode the app changes while we are on stays the app's;
a mode the app never set follows the next style's hint (not pinned to the old one). Offscreen, no desktop.
    QT_PLUGIN_PATH=<style prefix>/lib64/qt6/plugins python3 scrollmode.py      exit = failed checks"""
import os, sys, tempfile
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="skeuo-scrollmode-")   # fresh config, nothing of the user's
from PySide6.QtWidgets import QApplication, QAbstractItemView as V, QListView, QTableView, QTreeView, QStyleFactory, QProxyStyle, QStyle
app = QApplication(sys.argv[:1])
if "Skeuopear" not in QStyleFactory.keys():
    print("Skeuopear style plugin not found (QT_PLUGIN_PATH)"); sys.exit(99)

class PixelHint(QProxyStyle):
    """Fusion, except that item views scroll per pixel by default (as some styles do)"""
    def styleHint(self, hint, opt=None, widget=None, ret=None):
        if hint == QStyle.StyleHint.SH_ItemView_ScrollMode:
            return V.ScrollMode.ScrollPerPixel.value
        return super().styleHint(hint, opt, widget, ret)

app.setStyle("Fusion")
plain = QListView(); plain.resize(200, 200)                      # default modes (style hint → per item)
mixed = QTableView(); mixed.resize(200, 200)
mixed.setVerticalScrollMode(V.ScrollPerItem); mixed.setHorizontalScrollMode(V.ScrollPerPixel)  # the app's own choice
late = QTreeView(); late.resize(200, 200)                         # the app sets its mode while Skeuopear is on
late.setVerticalScrollMode(V.ScrollPerPixel)                      # its first choice; changed to per item below
for w in (plain, mixed, late): w.show()
app.processEvents()
before = {n: (w.horizontalScrollMode(), w.verticalScrollMode()) for n, w in (("plain", plain), ("mixed", mixed))}
app.setStyle("Skeuopear"); app.processEvents()
bad = 0
def check(name, ok, info):
    global bad
    bad += not ok; print(f"{'ok  ' if ok else 'FAIL'} {name}  {info}")
for n, w in (("plain", plain), ("mixed", mixed), ("late", late)):
    m = (w.horizontalScrollMode(), w.verticalScrollMode())
    check(f"{n}: per pixel under Skeuopear", m == (V.ScrollPerPixel, V.ScrollPerPixel), f"{m}")
late.setVerticalScrollMode(V.ScrollPerItem)                       # app's choice after our polish
app.setStyle("Fusion"); app.processEvents()
for n, w in (("plain", plain), ("mixed", mixed)):
    m = (w.horizontalScrollMode(), w.verticalScrollMode())
    check(f"{n}: own modes back after the style is replaced", m == before[n], f"{m} (before {before[n]})")
m = late.verticalScrollMode()
check("late: the app's own later vertical mode kept", m == V.ScrollPerItem, f"{m}")
app.setStyle(PixelHint(QStyleFactory.create("Fusion"))); app.processEvents()
m = (plain.horizontalScrollMode(), plain.verticalScrollMode())
check("plain: never set by the app → follows the next style's hint (per pixel)", m == (V.ScrollPerPixel, V.ScrollPerPixel), f"{m}")
m = mixed.verticalScrollMode()
# known limit (RVH), not counted: an app that sets the style's own hint (per item) explicitly cannot be told from one that
# never set it (Qt keeps that flag private), so it follows the next style's hint like an unset view.
print(f"info mixed: app's explicit per-item vertical after a per-pixel-hint style = {m} (known limit: follows the style)")
print(f"failed: {bad}"); sys.exit(bad)
