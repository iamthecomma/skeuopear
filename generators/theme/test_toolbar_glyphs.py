"""R3D: the toolbar glyphs are crisp and centred at 1x (16 px) and 2x (32 px). Run: python3 -m pytest generators/theme/test_toolbar_glyphs.py
Measured on QtSvg renders (what KIconLoader draws with): visible box = alpha > 96 (as the style's optical rule);
centre must be the box centre 8.0 (x and y, 1x px) within 0.25 px; straight-edged glyphs must have >= 90 % of their ink
pixels fully opaque (alpha >= 250) at 1x and 2x, diagonal ones (chevrons, magnifier: antialiased by nature) >= 3 % - they are only checked for centring."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
pytest.importorskip("PySide6")
from PySide6.QtCore import QByteArray
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from theme import toolbar_glyphs as TG

APP = QGuiApplication.instance() or QGuiApplication(["t", "-platform", "offscreen"])
DIAGONAL = {"go-previous", "go-next", "edit-find"}


def measure(name, scale):
    n = TG.SIZE * scale
    img = QImage(n, n, QImage.Format_ARGB32); img.fill(0)
    p = QPainter(img); QSvgRenderer(QByteArray(TG.svg(name).encode())).render(p); p.end()
    a = [[(img.pixel(x, y) >> 24) & 255 for x in range(n)] for y in range(n)]
    vis = [(x, y) for y in range(n) for x in range(n) if a[y][x] > 96]
    xs, ys = [v[0] for v in vis], [v[1] for v in vis]
    # crisp = ink pixels at a full level: opaque, or the glyph's own flat 55 % tint (compact view's row lines)
    ink = [a[y][x] for y in range(n) for x in range(n) if a[y][x] > 0]
    flat = lambda v: v >= 250 or abs(v - round(.55 * 255)) <= 3
    return {"cx": (min(xs) + max(xs) + 1) / 2 / scale, "cy": (min(ys) + max(ys) + 1) / 2 / scale,
            "w": (max(xs) + 1 - min(xs)) / scale, "h": (max(ys) + 1 - min(ys)) / scale,
            "solid": sum(flat(v) for v in ink) / len(ink)}


@pytest.mark.parametrize("name", sorted(TG.GLYPHS))
@pytest.mark.parametrize("scale", [1, 2])
def test_centred_and_crisp(name, scale):
    m = measure(name, scale)
    c = TG.SIZE / 2
    assert abs(m["cx"] - c) <= 0.25 and abs(m["cy"] - c) <= 0.25, m
    assert m["solid"] >= (0.03 if name in DIAGONAL else 0.90), m
    assert 8 <= max(m["w"], m["h"]) <= 13, m


if __name__ == "__main__":
    for n in sorted(TG.GLYPHS):
        for s in (1, 2):
            m = measure(n, s); print(f"{n:20s} {s}x  centre {m['cx']:.2f},{m['cy']:.2f}  box {m['w']:.1f}x{m['h']:.1f}  solid {m['solid']:.0%}")
