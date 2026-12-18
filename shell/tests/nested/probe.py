#!/usr/bin/env python3
"""BUGW9 test helper: a maximised window under the Dock that logs every press/drag it receives ("PROBE press X Y",
global logical px), to prove the Dock's surface lets clicks through. Nested test KWin only."""
import sys
from PySide6.QtWidgets import QApplication, QWidget

class Probe(QWidget):
    def mousePressEvent(self, e):
        p = e.globalPosition(); print(f"PROBE press {p.x():.0f} {p.y():.0f}", flush=True)
    def mouseReleaseEvent(self, e):
        p = e.globalPosition(); print(f"PROBE release {p.x():.0f} {p.y():.0f}", flush=True)

app = QApplication(sys.argv)
w = Probe(); w.setWindowTitle("probe"); w.setStyleSheet("background:#203040"); w.showMaximized()
app.exec()
