#!/usr/bin/env python3
"""BUGW3 test helper: a small window that drags an app the way Kickoff/KRunner do (text/uri-list = the app's
.desktop file URL). Nested test KWin only.   dragsource.py /usr/share/applications/org.kde.dolphin.desktop"""
import sys
from PySide6.QtCore import Qt, QMimeData, QUrl
from PySide6.QtGui import QDrag
from PySide6.QtWidgets import QApplication, QLabel

class Src(QLabel):
    def mouseMoveEvent(self, e):
        if not (e.buttons() & Qt.LeftButton): return
        m = QMimeData(); m.setUrls([QUrl.fromLocalFile(sys.argv[1])])
        d = QDrag(self); d.setMimeData(m)
        print("dragsource: drag result", d.exec(Qt.CopyAction | Qt.LinkAction), flush=True)

app = QApplication(sys.argv)
w = Src("drag me: " + sys.argv[1].rsplit("/", 1)[-1]); w.setWindowTitle("dragsource")
w.setStyleSheet("background:#335; color:white; font-size:18px; padding:20px"); w.resize(420, 160); w.show()
app.exec()
