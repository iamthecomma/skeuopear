#!/usr/bin/env python3
"""Offscreen widget gallery -> PNGs, compared with tests/golden/.
Purpose: catch any change in how Qt widgets draw under the image's defaults (style, colours, fonts) without a screen.
  Runs as a fresh user inside the image (QT_QPA_PLATFORM=offscreen, QT_QPA_PLATFORMTHEME=kde, so /etc/xdg applies).
    gallery.py --out DIR [--golden DIR] [--update]
  --update writes the renders into --golden (review them before committing). Exit 1 = a render differs or is missing.
No PNG in --golden at all = bootstrap: renders are written and the check passes (first run only).
Tolerance: a pixel differs when any channel differs by > TOL; a render fails when > MAX_FRAC of its pixels differ.
"""
import argparse, json, os, sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_PLATFORMTHEME", "kde")
from PySide6.QtCore import Qt                                       # noqa: E402
from PySide6.QtGui import QImage                                    # noqa: E402
from PySide6 import QtWidgets as W                                  # noqa: E402

TOL, MAX_FRAC = 8, 0.002


def pages():
    def buttons():
        w = W.QWidget(); l = W.QGridLayout(w)
        b = W.QPushButton("Default"); b.setDefault(True); l.addWidget(b, 0, 0)
        l.addWidget(W.QPushButton("Button"), 0, 1)
        d = W.QPushButton("Disabled"); d.setEnabled(False); l.addWidget(d, 0, 2)
        t = W.QToolButton(); t.setText("Tool"); l.addWidget(t, 0, 3)
        c = W.QCheckBox("Check"); c.setChecked(True); l.addWidget(c, 1, 0)
        l.addWidget(W.QCheckBox("Off"), 1, 1)
        r = W.QRadioButton("Radio"); r.setChecked(True); l.addWidget(r, 1, 2)
        cb = W.QComboBox(); cb.addItems(["Popup", "Two"]); l.addWidget(cb, 1, 3)
        return w
    def inputs():
        w = W.QWidget(); l = W.QFormLayout(w)
        l.addRow("Text", W.QLineEdit("Hello"))
        sp = W.QSpinBox(); sp.setValue(42); l.addRow("Spin", sp)
        s = W.QSlider(Qt.Horizontal); s.setValue(60); l.addRow("Slider", s)
        p = W.QProgressBar(); p.setValue(70); l.addRow("Progress", p)
        return w
    def views():
        w = W.QWidget(); l = W.QHBoxLayout(w)
        lw = W.QListWidget(); lw.addItems([f"Item {i}" for i in range(12)]); lw.setCurrentRow(1); l.addWidget(lw)
        tw = W.QTabWidget(); g = W.QGroupBox("Group"); W.QVBoxLayout(g).addWidget(W.QLabel("Label text"))
        tw.addTab(g, "First"); tw.addTab(W.QWidget(), "Second"); l.addWidget(tw)
        return w
    return {"buttons": buttons, "inputs": inputs, "views": views}


def diff(a: QImage, b: QImage):
    if a.size() != b.size():
        return 1.0, None
    a = a.convertToFormat(QImage.Format_RGBA8888); b = b.convertToFormat(QImage.Format_RGBA8888)
    ba, bb = bytes(a.constBits()), bytes(b.constBits())
    n = a.width() * a.height(); bad = 0
    out = QImage(a.size(), QImage.Format_RGBA8888); out.fill(Qt.black)
    for i in range(n):
        o = i * 4
        if max(abs(ba[o + k] - bb[o + k]) for k in range(4)) > TOL:
            bad += 1; out.setPixel(i % a.width(), i // a.width(), 0xffff0000)
    return bad / n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--golden", type=Path, default=Path(__file__).resolve().parent / "golden")
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()
    app = W.QApplication(sys.argv[:1])
    a.out.mkdir(parents=True, exist_ok=True)
    report, fail = {"style": app.style().name(), "font": app.font().toString(),
                    "window": app.palette().window().color().name(), "renders": {}}, False
    bootstrap = not a.update and not any(a.golden.glob("*.png"))   # no goldens at all yet: render, report, pass
    report["bootstrap"] = bootstrap
    for name, make in pages().items():
        w = make(); w.setAttribute(Qt.WA_DontShowOnScreen); w.resize(520, 220); w.show(); app.processEvents()
        img = w.grab().toImage(); png = a.out / f"{name}.png"; img.save(str(png))
        gold = a.golden / f"{name}.png"
        if a.update:
            a.golden.mkdir(parents=True, exist_ok=True); img.save(str(gold)); report["renders"][name] = "updated"; continue
        if bootstrap:
            report["renders"][name] = "rendered (bootstrap: no goldens yet)"; continue
        if not gold.exists():
            report["renders"][name] = "NO GOLDEN"; fail = True; continue
        frac, d = diff(img, QImage(str(gold)))
        ok = frac <= MAX_FRAC
        report["renders"][name] = f"{'ok' if ok else 'DIFFERS'} ({frac:.4%} px)"
        if not ok:
            fail = True
            if d is not None:
                d.save(str(a.out / f"{name}.diff.png"))
    (a.out / "gallery.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
