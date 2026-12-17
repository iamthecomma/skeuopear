#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3D (user pin 4, 2026-12-17): is every Finder-sidebar icon in the Skeuopear pack, and does it meet the pack's criteria?
    QT_QPA_PLATFORM=offscreen python3 style/tests/sidebar/criteria.py   → table on stdout, exit 1 on a failure
Per place of generators/theme/sidebar.py PLACES:
  in pack   = 'approved' names: the user's approved pick (vendor/picks selection/review.json, status approve) covers the
              name; 'glyph' names: the theme build writes them (sidebar.write, called by generators/theme/parts/icons.py);
              'new' = pending the user's approval (shipped only for previews)
  criteria  = the symbolic set's rules (sidebar.py doc; drafts/icons.symbolic): 24 px viewBox, weight b = 1.25 stroke,
              the first (main) stroke 1.25 where the glyph has strokes; ColorScheme-Text class (KIconLoader recolours it with the text colour), not a folder drawing;
  measured at the sidebar's 20 px (gen_dolphin PLACES_ICON) and 40 px (2x): visible box (alpha > 96) and its centre
  offset from the box centre."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "generators"))
from theme import sidebar  # noqa: E402
from PySide6.QtCore import QByteArray  # noqa: E402
from PySide6.QtGui import QGuiApplication, QImage, QPainter  # noqa: E402
from PySide6.QtSvg import QSvgRenderer  # noqa: E402
APP = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
PICKS = ROOT / "generators/vendor/picks"
man = json.loads((PICKS / "drafts/manifest.json").read_text())
items = json.loads((PICKS / "selection/review.json").read_text()).get("items", {})
approved = {n for p in man["parts"] if p["kind"] == "icons" and items.get(f"icons:{p['part']}", {}).get("status") == "approve"
            for n in p["names"]}
shipped = {n for n, _g in sidebar.shipped()}


def measure(svg, px):
    img = QImage(px, px, QImage.Format_ARGB32); img.fill(0)
    p = QPainter(img); QSvgRenderer(QByteArray(svg.encode())).render(p); p.end()
    pts = [(x, y) for y in range(px) for x in range(px) if (img.pixel(x, y) >> 24) & 255 > 96]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    w, h = max(xs) + 1 - min(xs), max(ys) + 1 - min(ys)
    return w, h, (min(xs) + max(xs) + 1) / 2 - px / 2, (min(ys) + max(ys) + 1) / 2 - px / 2


bad = 0
print(f"{'place':17s} {'icon name':33s} {'in pack':22s} {'criteria':9s} 20px box   centre dx,dy   40px box")
for place, _old, name, glyph, status in sidebar.PLACES:
    s = sidebar.svg(glyph)
    if status == "approved":
        where = "approved pick" if name in approved else "MISSING (not approved)"
    elif status == "glyph":
        where = "theme build" if name in shipped else "MISSING"
    else:
        where = "pending approval"
    strokes = re.findall(r'stroke-width="([0-9.]+)"', s)   # filled glyphs (note, grid) have none: weight applies to strokes
    ok = ('viewBox="0 0 24 24"' in s and all(abs(float(v) - 1.25) < 1e-3 for v in strokes[:1]) and "ColorScheme-Text" in s
          and "folder" not in glyph)
    w, h, dx, dy = measure(s, 20)
    w2, h2, *_ = measure(s, 40)
    bad += (not ok) or where.startswith("MISSING")
    print(f"{place:17s} {name:33s} {where:22s} {'ok' if ok else 'FAIL':9s} {w:2d}x{h:<2d}      {dx:+.1f},{dy:+.1f}      {w2}x{h2}")
sys.exit(1 if bad else 0)
