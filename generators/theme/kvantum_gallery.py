#!/usr/bin/env python3
"""A throw-away window with every control in its states, for nested-KWin shots of the Kvantum theme (TESTPLAN-SE J10).
Purpose: show states real apps don't show reliably (disabled, checked, busy progress, both scroll bars, sorted header).
Owner: round SKEUOPEAR. Never installed, never in build/. Run inside the nested session: python3 kvantum_gallery.py [tab]
(tab 0 = controls, 1 = lists and scrolling)."""
import sys
from PySide6 import QtCore, QtWidgets as W

app = W.QApplication(sys.argv[:1])
win = W.QMainWindow(); win.setWindowTitle("Skeuopear controls"); win.resize(1000, 680)
mb = win.menuBar()
for name in ("File", "Edit", "View", "Help"):
    m = mb.addMenu(name)
    m.addAction("New"); m.addAction("Open…"); m.addSeparator()
    a = m.addAction("Checked item"); a.setCheckable(True); a.setChecked(True)
    d = m.addAction("Disabled item"); d.setEnabled(False)
tb = win.addToolBar("Main")
for t in ("Back", "Forward", "Share"):
    tb.addAction(t)
tb.addSeparator(); tb.addWidget(W.QLineEdit(placeholderText="Search"))

tabs = W.QTabWidget(); win.setCentralWidget(tabs)

# ---- tab 0: controls
page = W.QWidget(); g = W.QGridLayout(page); tabs.addTab(page, "Controls")
row = 0


def put(label, *ws):
    global row
    g.addWidget(W.QLabel(label), row, 0)
    for i, w in enumerate(ws):
        g.addWidget(w, row, i + 1)
    row += 1


b_def = W.QPushButton("Default"); b_def.setDefault(True)
b_dis = W.QPushButton("Disabled"); b_dis.setEnabled(False)
b_tog = W.QPushButton("Toggled"); b_tog.setCheckable(True); b_tog.setChecked(True)
put("Push buttons", W.QPushButton("Normal"), b_def, b_tog, b_dis)
c_on = W.QCheckBox("On"); c_on.setChecked(True)
c_tri = W.QCheckBox("Mixed"); c_tri.setTristate(True); c_tri.setCheckState(QtCore.Qt.PartiallyChecked)
c_dis = W.QCheckBox("Disabled on"); c_dis.setChecked(True); c_dis.setEnabled(False)
put("Check boxes", W.QCheckBox("Off"), c_on, c_tri, c_dis)
r_on = W.QRadioButton("On"); r_on.setChecked(True)
r_dis = W.QRadioButton("Disabled"); r_dis.setEnabled(False)
rg = W.QWidget(); rl = W.QHBoxLayout(rg); rl.setContentsMargins(0, 0, 0, 0); rl.addWidget(r_on); rl.addWidget(W.QRadioButton("Off"))
put("Radio buttons", rg, r_dis)
le_focus = W.QLineEdit("Focused field")
le_dis = W.QLineEdit("Disabled field"); le_dis.setEnabled(False)
put("Text fields", W.QLineEdit("Text"), le_focus, W.QLineEdit(placeholderText="Placeholder"), le_dis)
sp = W.QSpinBox(); sp.setValue(12)
sp_dis = W.QSpinBox(); sp_dis.setEnabled(False)
ds = W.QDoubleSpinBox(); ds.setValue(1.5)
put("Spin boxes", sp, ds, sp_dis)
cb = W.QComboBox(); cb.addItems(["Kind", "Name", "Date modified", "Size"])
cb_e = W.QComboBox(); cb_e.setEditable(True); cb_e.addItems(["Editable", "Other"])
cb_dis = W.QComboBox(); cb_dis.addItem("Disabled"); cb_dis.setEnabled(False)
put("Pop-up menus", cb, cb_e, cb_dis)
sl = W.QSlider(QtCore.Qt.Horizontal); sl.setValue(40)
sl_t = W.QSlider(QtCore.Qt.Horizontal); sl_t.setValue(70); sl_t.setTickPosition(W.QSlider.TicksBelow)
sl_dis = W.QSlider(QtCore.Qt.Horizontal); sl_dis.setValue(30); sl_dis.setEnabled(False)
put("Sliders", sl, sl_t, sl_dis)
pr = W.QProgressBar(); pr.setValue(60)
busy = W.QProgressBar(); busy.setRange(0, 0)
pr_dis = W.QProgressBar(); pr_dis.setValue(30); pr_dis.setEnabled(False)
put("Progress", pr, busy, pr_dis)
gb = W.QGroupBox("Group box"); gl = W.QVBoxLayout(gb); gl.addWidget(W.QCheckBox("Inside a group")); gl.addWidget(W.QLineEdit("Field in a group"))
tbtn = W.QToolButton(); tbtn.setText("Tool"); tbtn.setPopupMode(W.QToolButton.MenuButtonPopup); tbtn.setMenu(W.QMenu(tbtn))
put("Group, tool", gb, tbtn)
g.setRowStretch(row, 1)

# ---- tab 1: lists and scrolling
page2 = W.QWidget(); h = W.QHBoxLayout(page2); tabs.addTab(page2, "Lists")
tree = W.QTreeWidget(); tree.setHeaderLabels(["Name", "Date modified", "Size", "Kind"]); tree.setSortingEnabled(True)
for i in range(40):
    it = W.QTreeWidgetItem([f"Folder {i:02d}", "1 Dec 2026 22:%02d" % i, f"{i * 3} KB", "Folder"])
    for j in range(3):
        W.QTreeWidgetItem(it, [f"File {i}.{j}", "1 Dec 2026", "4 KB", "Document"])
    tree.addTopLevelItem(it)
tree.sortByColumn(0, QtCore.Qt.AscendingOrder)
tree.topLevelItem(1).setExpanded(True); tree.setCurrentItem(tree.topLevelItem(3))
h.addWidget(tree, 1)
sa = W.QScrollArea(); big = W.QLabel("A scroll area wider and taller than its view: both bars show."); big.setMinimumSize(900, 900)
big.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft); sa.setWidget(big)
h.addWidget(sa, 1)
lw = W.QListWidget(); lw.addItems([f"Item {i}" for i in range(30)]); lw.setCurrentRow(2)
h.addWidget(lw, 1)

win.statusBar().showMessage("Status bar")
tabs.setCurrentIndex(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
win.show()
(le_focus if tabs.currentIndex() == 0 else tree).setFocus()
app.exec()
