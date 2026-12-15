#!/usr/bin/env python3
"""Icon-size study (round SKEUOPEAR R1L2, 2026-12-15): measure the real icon set, compare the rules, fit F, draw the rows.

    python3 study.py OUTDIR        -> OUTDIR/{icons.json, criteria.json, criteria.md, rows.png, pair.png}

Fit set = the user's Dock (apps by KDE usage score, ARCHITECTURE 'What the user actually uses' + Trash + Launchpad).
Test set (held out, never used to fit) = every other approved Skeuopear app drawing + the other installed apps' own icons.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests/gallery") if "iconsize" in __file__ else str(Path(__file__).resolve().parent))
import packsafe as PS                                             # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure as M
import rules as R

DOCK = [  # (label, icon name) — the user's apps by use, 2026-12-12
    ("Dolphin", "org.kde.dolphin"), ("Brave", "brave-browser"), ("Trash", "user-trash"), ("Konsole", "org.kde.konsole"),
    ("KinoTime", "org.kinotime.KinoTime"), ("Atelier", "preferences-desktop-theme"), ("System Settings", "systemsettings"),
    ("Simplenote", "com.simplenote.Simplenote"), ("GrandmasVault", "org.grandmasvault.GrandmasVault"),
    ("Estante", "com.rogerioalmeida.Estante"), ("Partition Manager", "partitionmanager"), ("KMines", "org.kde.kmines"),
    ("Stemma", "org.stemma.Stemma"), ("Firefox", "firefox"), ("Spectacle", "spectacle"), ("Discover", "plasmadiscover"),
    ("Assistente", "app.assistente.claude.desk"), ("Fan Control", "fanctl"), ("Launchpad", "launchpad"),
    ("KWrite", "kwrite"), ("Filelight", "filelight"), ("Info Center", "hwinfo"),
]
TEST_APPS = ["org.kde.gwenview", "org.kde.okular", "org.kde.elisa", "org.kde.kcalc", "org.kde.kdenlive", "org.kde.kolourpaint",
             "org.kde.krdc", "org.kde.kmahjongg", "org.darktable.Darktable", "io.missioncenter.MissionCenter",
             "org.fedoraproject.MediaWriter", "com.valvesoftware.Steam", "io.neovim.nvim", "com.github.k4zmu2a.spacecadetpinball",
             "org.mozilla.Thunderbird", "libreoffice-writer", "libreoffice-calc", "vlc", "gimp", "inkscape", "krita",
             "org.kde.ark", "org.kde.kate", "org.kde.konversation", "org.kde.kdeconnect.app", "akregator", "kontact"]


def collect():
    idx = M.skeuopear_index()
    fit, test, seen_files = [], [], set()
    for label, name in DOCK:
        a, src = M.resolve(name, idx)
        if a is None:
            print("missing", label, name); continue
        fit.append(dict(label=label, name=name, src=src, **M.footprint(a), _a=a))
        seen_files.add(src)
    man = json.loads((M.AT / "drafts/manifest.json").read_text())
    for p in man["parts"]:
        if p["kind"] == "icons" and p["group"] in ("apps", "kde-apps", "places", "devices", "kde-settings"):
            n = p["names"][0]
            if n in idx and "skeuopear:" + idx[n].parent.name + "/" + idx[n].stem not in seen_files:
                src = "skeuopear:" + idx[n].parent.name + "/" + idx[n].stem
                seen_files.add(src)
                a = M.render_svg(idx[n])
                test.append(dict(label=p["part"], name=n, src=src, **M.footprint(a)))
    for n in TEST_APPS:
        a, src = M.resolve(n, idx)
        if a is not None and src not in seen_files:
            seen_files.add(src)
            test.append(dict(label=n.split(".")[-1], name=n, src=src, **M.footprint(a)))
    return fit, test


def fit_F(fit):
    best = None
    for alpha in np.linspace(0, 1, 21):
        for cap in np.linspace(0.84, 1.0, 17):
            sc = R.score(fit, R.scales(fit, "F", alpha=alpha, cap=cap))["score"]
            if best is None or sc < best[0]:
                best = (sc, float(alpha), float(cap))
    return best


def pair(fps, s, a="Dolphin", b="Brave"):
    i = next(k for k, f in enumerate(fps) if f["label"] == a)
    j = next(k for k, f in enumerate(fps) if f["label"] == b)
    W, H, A = R.after(fps, s)
    return dict(H=H[i] / H[j], W=W[i] / W[j], A=A[i] / A[j])


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    fit, test = collect()
    sc, alpha, cap = fit_F(fit)
    R.CAPS["F"] = round(cap, 3)
    params = {"F": dict(alpha=round(alpha, 2), cap=round(cap, 3))}
    rows = []
    for r in R.RULES:
        kw = dict(alpha=alpha) if r == "F" else {}
        sf, st = R.scales(fit, r, **kw), R.scales(test, r, **kw)
        rows.append(dict(rule=r, name=R.RULES[r], fit=R.score(fit, sf), test=R.score(test, st), pair=pair(fit, sf),
                         scales={f["label"]: round(float(x), 3) for f, x in zip(fit, sf)}))
    none = np.ones(len(fit))
    rows.insert(0, dict(rule="0", name="Today: no correction", fit=R.score(fit, none), test=R.score(test, np.ones(len(test))),
                        pair=pair(fit, none), scales={}))
    (out / "icons.json").write_text(json.dumps(dict(
        fit=[{k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items() if k != "_a"} for f in fit],
        test=[{k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()} for f in test]), indent=1, default=float))
    (out / "criteria.json").write_text(json.dumps(dict(params=params, rows=rows), indent=1, default=float))
    L = [f"Fit set: {len(fit)} Dock icons · test set (held out): {len(test)} icons · F fitted: alpha {alpha:.2f}, cap {cap:.3f}",
         "Score = RMS of the spreads (coefficient of variation) of visible height, width and optical size (√ solid area); lower = more even.",
         "Worst = the one icon furthest from the median on any of the three.",
         "", "| rule | Dock score | cvH | cvW | cvA | worst (Dock) | test score | test cvH | test cvW | test cvA | worst (test) | Dolphin/Brave H · W · A |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        f, t, p = r["fit"], r["test"], r["pair"]
        L.append(f"| {r['rule']} {r['name']} | **{f['score']:.3f}** | {f['cvH']:.3f} | {f['cvW']:.3f} | {f['cvA']:.3f} | "
                 f"{f['worst']:.0%} {fit[f['worst_i']]['label']} | "
                 f"**{t['score']:.3f}** | {t['cvH']:.3f} | {t['cvW']:.3f} | {t['cvA']:.3f} | {t['worst']:.0%} {test[t['worst_i']]['label']} | "
                 f"{p['H']:.2f} · {p['W']:.2f} · {p['A']:.2f} |")
    (out / "criteria.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    draw(out, fit, rows, alpha)
    draw_vertical(out, fit, alpha)
    draw_pair(out, fit, alpha)


def draw(out, fit, rows, alpha):
    from PySide6.QtGui import QImage, QPainter, QColor, QFont, QPen, QLinearGradient, QPainterPath
    from PySide6.QtCore import QRectF, Qt, QPointF
    M._qt()
    show = ["Dolphin", "Brave", "Trash", "Konsole", "System Settings", "KinoTime", "Firefox", "Atelier", "Launchpad"]
    sel = [next(f for f in fit if f["label"] == n) for n in show]
    DPR, ICON, GAP, LABW, ROWH = 2, 64, 14, 300, 112
    Wd = LABW + len(sel) * (ICON + GAP) + 30
    Hd = 60 + ROWH * len(rows)
    img = QImage(Wd * DPR, Hd * DPR, QImage.Format.Format_ARGB32_Premultiplied)
    img.setDevicePixelRatio(DPR)
    img.fill(QColor("#1b1d21"))
    p = QPainter(img); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    f = QFont("Ubuntu", 11); p.setFont(f)
    p.setPen(QColor("#e2e2e2"))
    for k, n in enumerate(show):
        p.drawText(QRectF(LABW + k * (ICON + GAP) - 10, 18, ICON + 20, 30), Qt.AlignmentFlag.AlignCenter, n.split()[0])
    for ri, r in enumerate(rows):
        y = 60 + ri * ROWH
        s = np.ones(len(fit)) if r["rule"] == "0" else R.scales(fit, r["rule"], **(dict(alpha=alpha) if r["rule"] == "F" else {}))
        smap = {fp["label"]: x for fp, x in zip(fit, s)}
        slab = QRectF(LABW - 12, y + 8, len(sel) * (ICON + GAP) + 10, ICON + 24)
        g = QLinearGradient(slab.topLeft(), slab.bottomLeft()); g.setColorAt(0, QColor(60, 64, 72, 210)); g.setColorAt(1, QColor(34, 36, 41, 230))
        path = QPainterPath(); path.addRoundedRect(slab, 10, 10); p.fillPath(path, g)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1)); p.drawLine(QPointF(slab.left() + 8, slab.top() + 0.5), QPointF(slab.right() - 8, slab.top() + 0.5))
        p.setPen(QColor("#e2e2e2")); p.setFont(QFont("Ubuntu", 11, QFont.Weight.Bold))
        p.drawText(QRectF(12, y + 6, LABW - 30, 24), Qt.AlignmentFlag.AlignLeft, f"{r['rule']} · {r['name']}"[:40])
        p.setFont(QFont("Ubuntu", 10)); p.setPen(QColor("#a8a8a8"))
        pr = r["pair"]
        p.drawText(QRectF(12, y + 30, LABW - 30, 64), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                   f"evenness {r['fit']['score']:.3f} (Dock) · {r['test']['score']:.3f} (test)\n"
                   f"Dolphin/Brave: height {pr['H']:.2f}, width {pr['W']:.2f}, weight {pr['A']:.2f}")
        for k, fp in enumerate(sel):
            # recentred on the visible bbox (what the Dock will do), scaled about the box centre
            _icon(p, fp, QRectF(LABW + k * (ICON + GAP), y + 20, ICON, ICON), smap[fp["label"]])
    p.end()
    print("rows.png dHash distance", PS.save(img, out / "rows.png"))



SHORT = {"0": "0 · today", "A": "A · height", "B": "B · longest side", "C": "C · box area", "D": "D · weight (D2)",
         "E": "E · solid area", "F": "F · fitted blend", "G": "G · recommended"}


def _icon(p, fp, box, sc):
    from PySide6.QtGui import QImage
    from PySide6.QtCore import QRectF
    a = fp["_a"]
    qi = QImage(a.tobytes(), a.shape[1], a.shape[0], a.shape[1] * 4, QImage.Format.Format_RGBA8888_Premultiplied).copy()
    n = box.width()
    dx, dy = (0.5 - fp["cx"]) * n, (0.5 - fp["cy"]) * n
    p.save(); p.translate(box.center()); p.scale(sc, sc); p.translate(dx, dy)
    p.drawImage(QRectF(-n / 2, -n / 2, n, n), qi); p.restore()
    # visible bbox after scaling and recentring
    w, h = fp["w"] * n * sc, fp["h"] * n * sc
    return QRectF(box.center().x() - w / 2, box.center().y() - h / 2, w, h)


def draw_vertical(out, fit, alpha, show_rules=("0", "A", "C", "D", "G")):
    """The user's Dock is on the LEFT (D3 comment): a column per rule, icons stacked as the vertical Dock does."""
    from PySide6.QtGui import QImage, QPainter, QColor, QFont, QPen, QLinearGradient, QPainterPath
    from PySide6.QtCore import QRectF, Qt, QPointF
    names = ["Dolphin", "Brave", "Trash", "Konsole", "System Settings", "KinoTime", "Firefox", "Atelier", "Launchpad"]
    sel = [next(f for f in fit if f["label"] == n) for n in names]
    DPR, ICON, GAP, COLW = 2, 56, 10, 150
    Wd, Hd = 40 + COLW * len(show_rules), 70 + len(sel) * (ICON + GAP) + 20 + 56
    img = QImage(Wd * DPR, Hd * DPR, QImage.Format.Format_ARGB32_Premultiplied); img.setDevicePixelRatio(DPR)
    img.fill(QColor("#1b1d21"))
    p = QPainter(img); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    p.fillRect(QRectF(0, 0, Wd, 42), QColor("#3a3e46"))                      # title band
    for ci, r in enumerate(show_rules):
        x = 20 + ci * COLW
        s = np.ones(len(fit)) if r == "0" else R.scales(fit, r, **(dict(alpha=alpha) if r == "F" else {}))
        smap = {fp["label"]: v for fp, v in zip(fit, s)}
        p.setPen(QColor("#e2e2e2")); p.setFont(QFont("Ubuntu", 11, QFont.Weight.Bold))
        title = SHORT[r]
        p.drawText(QRectF(x, 14, COLW - 10, 22), Qt.AlignmentFlag.AlignCenter, title)
        slab = QRectF(x + (COLW - 10 - ICON - 24) / 2, 50, ICON + 24, len(sel) * (ICON + GAP) + 10)
        g = QLinearGradient(slab.topLeft(), slab.topRight()); g.setColorAt(0, QColor(60, 64, 72, 210)); g.setColorAt(1, QColor(34, 36, 41, 230))
        path = QPainterPath(); path.addRoundedRect(slab, 10, 10); p.fillPath(path, g)
        cx = slab.center().x()
        for k, fp in enumerate(sel):
            box = QRectF(cx - ICON / 2, 58 + k * (ICON + GAP), ICON, ICON)
            _icon(p, fp, box, smap[fp["label"]])
        # two guide lines: the median visible width, to see who sticks out sideways
        W = np.median([fp["w"] * smap[fp["label"]] for fp in sel]) * ICON
        p.setPen(QPen(QColor(90, 160, 250, 110), 1, Qt.PenStyle.DashLine))
        for xx in (cx - W / 2, cx + W / 2):
            p.drawLine(QPointF(xx, slab.top() + 4), QPointF(xx, slab.bottom() - 4))
    band = QRectF(0, Hd - 56, Wd, 56)
    p.fillRect(band, QColor("#2c2f35"))
    p.setPen(QColor("#e2e2e2")); p.setFont(QFont("Ubuntu", 11))
    p.drawText(band.adjusted(20, 0, -20, 0), Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextWordWrap,
               "Dock on the left (the user's own layout): widths line up here. Dashed lines = the median visible width; "
               "an icon past them sticks out sideways.")
    p.end(); print("vertical.png dHash distance", PS.save(img, out / "vertical.png"))


def draw_pair(out, fit, alpha, show_rules=("0", "D", "C", "G")):
    """Dolphin next to Brave, big, with each icon's visible box drawn: the test case of pack D2."""
    from PySide6.QtGui import QImage, QPainter, QColor, QFont, QPen
    from PySide6.QtCore import QRectF, Qt
    d = next(f for f in fit if f["label"] == "Dolphin"); b = next(f for f in fit if f["label"] == "Brave")
    DPR, ICON, COLW = 2, 128, 330
    Wd, Hd = 20 + COLW * len(show_rules), 250
    img = QImage(Wd * DPR, Hd * DPR, QImage.Format.Format_ARGB32_Premultiplied); img.setDevicePixelRatio(DPR)
    img.fill(QColor("#1b1d21"))
    p = QPainter(img); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    for ci, r in enumerate(show_rules):
        x = 20 + ci * COLW
        s = np.ones(len(fit)) if r == "0" else R.scales(fit, r, **(dict(alpha=alpha) if r == "F" else {}))
        smap = {fp["label"]: v for fp, v in zip(fit, s)}
        boxes = []
        for k, fp in enumerate((d, b)):
            box = QRectF(x + k * (ICON + 20), 50, ICON, ICON)
            p.setPen(QPen(QColor(255, 255, 255, 28), 1)); p.drawRect(box)
            boxes.append(_icon(p, fp, box, smap[fp["label"]]))
        p.setPen(QPen(QColor(90, 160, 250, 150), 1, Qt.PenStyle.DashLine))
        for bb in boxes:
            p.drawRect(bb)
        ratio_h, ratio_w = boxes[0].height() / boxes[1].height(), boxes[0].width() / boxes[1].width()
        p.setPen(QColor("#e2e2e2")); p.setFont(QFont("Ubuntu", 11, QFont.Weight.Bold))
        p.drawText(QRectF(x, 14, COLW - 20, 22), Qt.AlignmentFlag.AlignLeft, SHORT[r])
        p.setFont(QFont("Ubuntu", 10)); p.setPen(QColor("#a8a8a8"))
        p.drawText(QRectF(x, 190, COLW - 20, 44), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                   f"Dolphin ÷ Brave: height {ratio_h:.2f} · width {ratio_w:.2f}")
    p.end(); print("pair.png dHash distance", PS.save(img, out / "pair.png"))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
