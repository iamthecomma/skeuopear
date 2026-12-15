#!/usr/bin/env python3
"""Icon footprint measurement (round SKEUOPEAR R1L2, 2026-12-15): what each Dock icon really fills of its square box.

The Dock, Launchpad and desktop icons draw every icon into the same square box, so the visible size is how much of its own
canvas each artwork fills. This module measures that once per icon: bbox width/height, silhouette area (ink with holes
filled, so outline drawings count as their shape), solid area (silhouette with gaps < 6 % of the box closed) and ink area, all as fractions of the box. `rules.py` turns them into
one scale factor per icon. Reference implementation for the C++ port in macdock's IconProvider (cache per name+size).

Resolution order = the shipped one (ARCHITECTURE: our own icons, Breeze the only fallback): the Skeuopear drawing the user
approved in Theme Drafts (aluminium-theme selection/review.json) for that name, else breeze-dark/breeze/hicolor through
QIcon (the app's own icon). Papirus and third-party Mac-like themes are never read (not ours / not shipped).
"""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
PROJ = Path.home() / "Claude/Software Projects"
AT = PROJ / "aluminium-theme"
BOX = 256
CLOSE = 0.06          # gap the eye bridges, fraction of the box
ALPHA_INK = 96          # body: soft drop shadows (alpha < ~0.38) are not part of what the eye reads as the icon

_qapp = None


def _qt():
    global _qapp
    from PySide6.QtGui import QGuiApplication, QIcon
    if _qapp is None:
        _qapp = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
        QIcon.setThemeSearchPaths(["/usr/share/icons", str(Path.home() / ".local/share/icons"),
                                   "/var/lib/flatpak/exports/share/icons"])
        QIcon.setThemeName("breeze-dark")
        QIcon.setFallbackThemeName("hicolor")
        from PySide6.QtGui import QFontDatabase           # labels in Ubuntu (pack D2 UI font; local copy, not shipped)
        for f in sorted((Path.home() / ".cache/D2/fonts").glob("Ubuntu-*.ttf")):
            QFontDatabase.addApplicationFont(str(f))
    return QIcon


def skeuopear_index() -> dict[str, Path]:
    """name -> approved drawing (Theme Drafts pick; same_meaning shared drawings respected for the names they serve)."""
    man = json.loads((AT / "drafts/manifest.json").read_text())
    rv = json.loads((AT / "selection/review.json").read_text())["items"]
    out = {}
    served = {}                                            # tools/same_meaning.json: one meaning, one icon
    sm = AT / "tools/same_meaning.json"
    by_part = {p["part"]: p for p in man["parts"] if p["kind"] == "icons"}
    for e in (json.loads(sm.read_text()).get("shared", []) if sm.is_file() else []):
        srv = e["drawing"]["part"]
        pick = e["drawing"].get("design") or rv.get("icons:" + srv, {}).get("pick")
        f = AT / "drafts/icons" / srv / f"{pick}.svg"
        for part in e["parts"]:
            served[part] = f
    for part, f in served.items():
        if f.is_file():
            for n in by_part.get(part, {}).get("names", []):
                out[n] = f
    for p in man["parts"]:
        if p["part"] in served:
            continue
        if p["kind"] != "icons" or p.get("group") in ("symbolic",) or p["part"].endswith("-symbolic"):
            continue
        r = rv.get("icons:" + p["part"], {})
        if r.get("status") != "approve" or not r.get("pick"):
            continue
        f = AT / "drafts/icons" / p["part"] / f"{r['pick']}.svg"
        if f.is_file():
            for n in p["names"]:
                out.setdefault(n, f)
    return out


def render_svg(path: Path, px: int = BOX) -> np.ndarray:
    import gi
    gi.require_version("Rsvg", "2.0")
    from gi.repository import Rsvg
    import cairo
    h = Rsvg.Handle.new_from_file(str(path))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, px, px)
    cr = cairo.Context(surf)
    vp = Rsvg.Rectangle(); vp.x = vp.y = 0; vp.width = vp.height = px
    h.render_document(cr, vp)
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(px, surf.get_stride() // 4, 4)[:, :px]
    return a[..., [2, 1, 0, 3]].copy()          # premultiplied BGRA -> RGBA (premultiplied; fine for alpha + drawing)


def render_theme(name: str, px: int = BOX) -> tuple[np.ndarray | None, str]:
    QIcon = _qt()
    from PySide6.QtGui import QImage
    if name.startswith("/"):
        ic = QIcon(name)
    else:
        ic = QIcon.fromTheme(name)
    if ic.isNull():
        return None, "missing"
    img = ic.pixmap(px, px).toImage().convertToFormat(QImage.Format.Format_RGBA8888_Premultiplied)
    if img.width() != px:                                 # PNG-only icons smaller than px: Qt returns the biggest; scale up
        from PySide6.QtCore import Qt
        img = img.scaled(px, px, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    w, h = img.width(), img.height()
    arr = np.frombuffer(img.constBits(), np.uint8, img.bytesPerLine() * h).reshape(h, img.bytesPerLine() // 4, 4)[:, :w]
    out = np.zeros((px, px, 4), np.uint8)
    y0, x0 = (px - h) // 2, (px - w) // 2
    out[y0:y0 + h, x0:x0 + w] = arr
    src = ic.name() or name
    return out, src


def footprint(rgba: np.ndarray, thr: int = ALPHA_INK) -> dict:
    from scipy.ndimage import binary_closing, binary_fill_holes
    a = rgba[..., 3]
    n = a.shape[0]
    ink = a > thr
    ys, xs = np.nonzero(ink)
    if len(xs) == 0:
        return dict(w=0, h=0, cx=.5, cy=.5, sil=0, ink=0)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sil = binary_fill_holes(ink)
    # 'solid': the shape the eye reads — gaps and notches narrower than ~6 % of the box closed (pencil tips, flame bites,
    # wicker holes), then holes filled. Padded so closing never glues the shape to the canvas edge.
    r = max(1, round(CLOSE * n))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = xx * xx + yy * yy <= r * r
    padded = np.pad(sil, r + 1)
    solid = binary_fill_holes(binary_closing(padded, structure=disk))[r + 1:-r - 1, r + 1:-r - 1] | sil
    return dict(w=(x1 - x0) / n, h=(y1 - y0) / n, cx=(x0 + x1) / 2 / n, cy=(y0 + y1) / 2 / n,
                sil=float(sil.mean()), solid=float(solid.mean()), ink=float(ink.mean()))


def resolve(name: str, idx: dict[str, Path]) -> tuple[np.ndarray | None, str]:
    if name in idx:
        return render_svg(idx[name]), "skeuopear:" + idx[name].parent.name + "/" + idx[name].stem
    arr, src = render_theme(name)
    return arr, ("theme:" + src if arr is not None else "missing")
