#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R1C-M bench client: a controls window that (resize) resizes itself every 16 ms and times its own repaints, or
(windows N) opens N such windows and reports its memory. Prints one JSON line on stdout. Never installed."""
import json, os, sys, time
from PySide6 import QtCore, QtGui, QtWidgets as W

mode = sys.argv[1]
T = {"paint": [], "t": []}


class App(W.QApplication):
    def notify(self, obj, ev):
        et = ev.type()
        if (et == QtCore.QEvent.UpdateRequest or et == QtCore.QEvent.Expose) and isinstance(obj, QtGui.QWindow):
            t0 = time.perf_counter(); r = super().notify(obj, ev)
            T["paint"].append((time.perf_counter() - t0) * 1000); T["t"].append(time.perf_counter())
            return r
        return super().notify(obj, ev)


app = App(sys.argv[:1])


def gallery(i):
    win = W.QMainWindow(); win.setWindowTitle(f"R1C-M bench {i}")
    for n in ("File", "Edit", "View", "Help"):
        m = win.menuBar().addMenu(n); m.addAction("New"); m.addAction("Open…")
    tb = win.addToolBar("Main")
    for t in ("Back", "Forward", "Share"):
        tb.addAction(t)
    tb.addWidget(W.QLineEdit(placeholderText="Search"))
    tabs = W.QTabWidget(); win.setCentralWidget(tabs)
    page = W.QWidget(); g = W.QGridLayout(page); tabs.addTab(page, "Controls"); tabs.addTab(W.QWidget(), "Other")
    b = W.QPushButton("Default"); b.setDefault(True)
    d = W.QPushButton("Disabled"); d.setEnabled(False)
    c = W.QCheckBox("Check"); c.setChecked(True)
    cb = W.QComboBox(); cb.addItems(["One", "Two", "Three"])
    s = W.QSlider(QtCore.Qt.Horizontal); s.setValue(40)
    pr = W.QProgressBar(); pr.setValue(60)
    sp = W.QSpinBox(); le = W.QLineEdit("Text field")
    rb = W.QRadioButton("Radio"); rb.setChecked(True)
    for r, row in enumerate([(W.QPushButton("Normal"), b, d), (c, rb, cb), (s, pr, sp), (le, W.QLabel("Label"), W.QToolButton())]):
        for k, w in enumerate(row):
            g.addWidget(w, r, k)
    tree = W.QTreeWidget(); tree.setHeaderLabels(["Name", "Size", "Kind"]); tree.setSortingEnabled(True)
    for j in range(60):
        it = W.QTreeWidgetItem([f"Item {j:03}", f"{j * 7} KB", "Document"]); tree.addTopLevelItem(it)
        if j % 6 == 0:
            for k in range(3):
                it.addChild(W.QTreeWidgetItem([f"child {k}", "1 KB", "File"]))
    tree.expandAll(); g.addWidget(tree, 4, 0, 1, 3)
    gb = W.QGroupBox("Group"); v = W.QVBoxLayout(gb); v.addWidget(W.QTextEdit("Some text\n" * 20)); g.addWidget(gb, 5, 0, 1, 3)
    win.statusBar().showMessage("Ready")
    return win


def pss_kb(pid="self"):
    for l in open(f"/proc/{pid}/smaps_rollup"):
        if l.startswith("Pss:"):
            return int(l.split()[1])


def cpu_ms():
    t = os.times(); return (t.user + t.system) * 1000


out = {"style": app.style().objectName(), "pid": os.getpid()}
if mode == "resize":
    steps = int(sys.argv[2]); w = gallery(0); w.resize(900, 640); w.move(40, 40); w.show()
    sizes = [(900 + 300 * abs(((i % 60) - 30) / 30), 640 + 200 * abs(((i % 60) - 30) / 30)) for i in range(steps)]
    st = {"i": 0}

    def start():
        T["paint"].clear(); T["t"].clear(); st["c0"] = cpu_ms(); st["w0"] = time.perf_counter()
        print("START", flush=True)          # the driver samples KWin's CPU now
        timer.start(16)

    def step():
        i = st["i"]
        if i >= steps:
            timer.stop(); wall = time.perf_counter() - st["w0"]
            p = sorted(T["paint"])
            out.update(steps=steps, wall_s=round(wall, 3), paints=len(p), cpu_ms=round(cpu_ms() - st["c0"], 1),
                       paint_med=round(p[len(p) // 2], 3), paint_p95=round(p[int(len(p) * .95)], 3),
                       paint_sum=round(sum(p), 1))
            print(json.dumps(out), flush=True); app.quit(); return
        w.resize(int(sizes[i][0]), int(sizes[i][1])); st["i"] += 1

    timer = QtCore.QTimer(); timer.timeout.connect(step)
    QtCore.QTimer.singleShot(2500, start)
elif mode == "windows":
    n = int(sys.argv[2]); ws = []
    for i in range(n):
        w = gallery(i); w.resize(700, 500); w.move(20 + 25 * i, 20 + 20 * i); w.show(); ws.append(w)

    def report():
        out.update(windows=n, pss_kb=pss_kb()); print(json.dumps(out), flush=True)
    QtCore.QTimer.singleShot(4000, report)       # then waits; the driver reads KWin's memory and ends us
app.exec()
