#!/usr/bin/env python3
"""Review pictures for the top-bar fabric knobs (round SKEUOPEAR R1L2, 2026-12-15). Offscreen QPainter, code-drawn only.

    python3 tests/gallery/topbar_fabric_sheet.py OUTDIR  -> bar-default.png, sweep.png, zoom.png, sheet.json

sweep.png: one row per knob, the knob at 4 values with the others at DEFAULTS, each cell a real 22 px menu bar @2x with
menu text in Ubuntu (UI font, pack D2). zoom.png: 6x nearest crops of the same so the weave itself can be judged.
Fonts: Ubuntu from ~/.cache/D2/fonts (UFL; local, not shipped) if present, else Qt's fallback (said on the picture).
"""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests/gallery") if "iconsize" in __file__ else str(Path(__file__).resolve().parent))
import packsafe as PS                                             # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "generators/theme"))
import topbar_fabric as TF                                       # noqa: E402

SWEEP = [("weave_scale", [0.9, 1.4, 2.2, 3.4]), ("grain", [0.0, 0.35, 0.7, 1.0]), ("contrast", [0.15, 0.45, 0.75, 1.0]),
         ("highlight", [0.0, 0.35, 0.7, 1.0]), ("streaks", [0.0, 0.4, 0.75, 1.0]),
         ("tone", ["#1c2028", "#24262a", "#2c2c2c", "#1a2230"])]
MENU = ["Dolphin", "File", "Edit", "View", "Go", "Window", "Help"]


def _font():
    from PySide6.QtGui import QFontDatabase, QFont
    fam = None
    for f in sorted((Path.home() / ".cache/D2/fonts").glob("Ubuntu-*.ttf")):
        i = QFontDatabase.addApplicationFont(str(f))
        if i >= 0 and not fam:
            fam = QFontDatabase.applicationFontFamilies(i)[0]
    return fam or "sans-serif"


def _qimg(arr):
    from PySide6.QtGui import QImage
    a = np.ascontiguousarray(arr.round().astype(np.uint8))
    return QImage(a.data, a.shape[1], a.shape[0], a.shape[1] * 3, QImage.Format.Format_RGB888).copy()


def paint_bar(p, x, y, w, knobs: TF.Fabric, fam, S=2, menu=MENU):
    from PySide6.QtGui import QFont, QColor
    from PySide6.QtCore import QRectF, Qt, QPointF
    arr = TF.bar(knobs, w, 22, scale=S)
    img = _qimg(arr); img.setDevicePixelRatio(S)
    p.drawImage(QPointF(x, y), img)
    f = QFont(fam); f.setPixelSize(13); p.setFont(f)
    tx = x + 14
    for k, m in enumerate(menu):
        f.setWeight(QFont.Weight.Bold if k == 0 else QFont.Weight.Normal); p.setFont(f)
        r = QRectF(tx, y, 200, 21)
        p.setPen(QColor(0, 0, 0, 150)); p.drawText(r.translated(0, -1), Qt.AlignmentFlag.AlignVCenter, m)  # letterpress
        p.setPen(QColor("#ececec")); p.drawText(r, Qt.AlignmentFlag.AlignVCenter, m)
        tx += p.fontMetrics().horizontalAdvance(m) + 18
    f.setWeight(QFont.Weight.Normal); p.setFont(f)
    r = QRectF(x, y, w - 14, 21)
    p.setPen(QColor("#ececec")); p.drawText(r, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, "Mon 03:40")
    return arr


def main(out: Path):
    from PySide6.QtGui import QGuiApplication, QImage, QPainter, QColor, QFont
    from PySide6.QtCore import QRectF, Qt
    out.mkdir(parents=True, exist_ok=True)
    app = QGuiApplication(sys.argv[:1])
    fam = _font()
    meta = {"font": fam, "defaults": TF.Fabric().to_dict(), "cells": []}
    # 1. the default bar, full width
    S = 2
    img = QImage(1000 * S, 22 * S, QImage.Format.Format_RGB32); img.setDevicePixelRatio(S)
    p = QPainter(img); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    arr = paint_bar(p, 0, 0, 1000, TF.Fabric(), fam); p.end(); print("bar-default.png dHash distance", PS.save(img, out / "bar-default.png"))
    meta["default_stats"] = TF.stats(arr)
    # 2. sweep: one row per knob
    CW, CH, LW, GAP = 330, 22, 120, 30
    W = LW + 4 * (CW + 12) + 10
    H = 40 + len(SWEEP) * (CH + GAP + 18)
    img = QImage(W * S, H * S, QImage.Format.Format_RGB32); img.setDevicePixelRatio(S); img.fill(QColor("#111214"))
    ZW = 2 * 90 + 8 + 24                                                         # true + stretched crop, gap
    zoom = QImage((4 * ZW + LW) * S, (40 + len(SWEEP) * (66 + 26)) * S, QImage.Format.Format_RGB32)
    zoom.setDevicePixelRatio(S); zoom.fill(QColor("#111214"))
    p = QPainter(img); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    p.fillRect(QRectF(0, 0, LW - 8, H), QColor("#2c2f35"))                    # knob-name column
    p.fillRect(QRectF(0, 0, W, 32), QColor("#3a3e46"))                        # title band
    pz = QPainter(zoom)
    lab = QFont(fam); lab.setPixelSize(12)
    for P in (p, pz):
        P.setFont(lab); P.setPen(QColor("#9a9a9a"))
        P.drawText(QRectF(10, 6, 900, 24), Qt.AlignmentFlag.AlignLeft,
                   "One knob moves per row; the others stay at the defaults (bold value = default). 22 px bar, Ubuntu 13 px." if P is p
                   else "Same cells, 6x zoom (nearest pixel) of a text-free part, @2x. Left = true colours; right = levels stretched x5 around the mean, ONLY to show the structure.")
    for ri, (knob, vals) in enumerate(SWEEP):
        y = 40 + ri * (CH + GAP + 18)
        yz = 40 + ri * (66 + 26)
        for P, yy in ((p, y), (pz, yz)):
            P.setFont(lab); P.setPen(QColor("#e2e2e2")); P.drawText(QRectF(10, yy, LW - 10, 22), Qt.AlignmentFlag.AlignVCenter, knob)
        for ci, v in enumerate(vals):
            kn = TF.Fabric.from_dict({knob: v})
            x = LW + ci * (CW + 12)
            arr = paint_bar(p, x, y, CW, kn, fam, menu=MENU[:4])
            st = TF.stats(arr[2 * S:-2 * S])
            default = v == TF.Fabric().to_dict()[knob]
            f2 = QFont(lab); f2.setBold(default); p.setFont(f2); p.setPen(QColor("#a8a8a8"))
            vs = v if isinstance(v, str) else f"{v:g}"
            p.drawText(QRectF(x, y + CH + 2, CW, 16), Qt.AlignmentFlag.AlignLeft,
                       f"{knob} {vs}   · mean {st['mean_rgb'][0]:.0f},{st['mean_rgb'][1]:.0f},{st['mean_rgb'][2]:.0f} · std {st['std']:.1f}")
            meta["cells"].append({"knob": knob, "value": v, **st})
            crop = np.ascontiguousarray(arr[:, 4:64])                              # 60 x 44 px of the @2x bar (whole height; bg only)
            stretched = np.clip(crop.mean((0, 1)) + 5 * (crop - crop.mean((0, 1))), 0, 255)
            for kk, c in enumerate((crop, stretched)):
                big = np.repeat(np.repeat(c, 3, 0), 3, 1)                           # 3x on @2x pixels = 6x at @1x
                qi = _qimg(big); qi.setDevicePixelRatio(S)
                pz.drawImage(QRectF(LW + ci * ZW + kk * 98, yz, big.shape[1] / S, big.shape[0] / S), qi)
            pz.setPen(QColor("#a8a8a8")); pz.drawText(QRectF(LW + ci * ZW, yz + 66 + 2, 190, 16),
                                                      Qt.AlignmentFlag.AlignLeft, vs)
    p.end(); pz.end()
    print("sweep.png dHash distance", PS.save(img, out / "sweep.png")); print("zoom.png dHash distance", PS.save(zoom, out / "zoom.png"))
    (out / "sheet.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({"font": fam, "default": meta["default_stats"]}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
