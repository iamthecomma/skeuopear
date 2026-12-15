"""Quality kit (2026-11-25): drawing helpers that avoid the faults the user found in the 2026-11-25 Theme Drafts review.
READ docs/ICON-DESIGN-GUIDE.md § Quality directives first; `python3 -m drafts.qa` checks the result.

Every helper here exists because of one observed fault (at the 128 px card size, 1 unit = 0.5 px):
  * rod()          — a rod/wire/antenna/handle. Two strokes with side rims under 1.5 units became a "pixel ladder" on
                     diagonals (remote-desktop a's antenna, the enamel tiles' gold wire). Core ≥ 4, rims ≥ 1.5, the light
                     is a narrower stripe offset towards the top-left, never a thin line centred on the core.
  * round_rim()    — the edge of anything round. Stacks of three or more thin concentric contours (dark rim, light ring,
                     dark ring) looked rough on every circle (dialog-error a, filelight b). One dark rim ≥ 2.4, one band
                     ≥ 8 lit by a gradient, then the face.
  * crescent()     — a highlight along a curve, as a FILLED tapered band. Thin white arc strokes flicker in and out
                     along a curve (dialog-error a, filelight b, partitions a).
  * snap()         — level and plumb edges on the 2-unit grid (= whole pixels at 128) so they stay sharp.
  * level_line()   — a hairline is allowed only level or plumb and snapped; this refuses anything else.
Do not tilt objects by a few degrees (0.5–15°): draw them straight, or clearly tilted (> 15°).
"""
from __future__ import annotations
import math

from .kit import Icon, circle, f, shade

GRID = 2.0          # 1 px at the 128 px card
RIM = 2.4           # dark rim around a silhouette, total width (1.2 px at 128): use solid(..., rw=RIM / 2)
ROD_CORE_MIN = 4.0
ROD_RIM_MIN = 1.5
BAND_MIN = 8.0


def snap(v: float, g: float = GRID) -> float:
    return round(v / g) * g


def rod(ic: Icon, d: str, core: float = 5.0, rim: float = 1.6, dark: str = "#1d1f22",
        body: str = "#a9b0b8", light: str = "#f4f6f8", cap: str = "round"):
    """A cylinder along path d: dark rim, body colour, and a light stripe on the upper-left third of the core.
    The stripe is a narrower stroke of the same path shifted by a quarter of the core towards the top-left, so it never sits
    in the middle with thin dark edges on both sides."""
    core = max(core, ROD_CORE_MIN)
    rim = max(rim, ROD_RIM_MIN)
    lc = f' stroke-linecap="{cap}" stroke-linejoin="round"'
    ic.path(d, stroke=dark, sw=core + 2 * rim, extra=lc)
    ic.path(d, stroke=body, sw=core, extra=lc)
    off = core * 0.22
    ic.path(d, stroke=light, sw=max(core * 0.38, 1.6), op=0.85, extra=lc + f' transform="translate({f(-off)} {f(-off)})" '
            f'data-qa="hairline rod"')


def round_rim(ic: Icon, cx: float, cy: float, r: float, band: float = BAND_MIN, rim: float = RIM,
              dark: str = "#1d1f22", lit: str = "#f6f7f8", mid: str = "#b6bcc3", shade_: str = "#5d636a"):
    """Outer edge of a round object. Returns the face radius (draw the face from there).
    One dark rim, one band lit from the top-left by a gradient (so the 'light ring' is a gradient, not a second contour)."""
    band = max(band, BAND_MIN)
    ic.path(circle(cx, cy, r + rim), fill=dark)
    ic.path(circle(cx, cy, r), fill=ic.lin([(0, lit), (0.45, mid), (1, shade_)],
                                           cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7))
    inner = r - band
    # the band's inner edge: a soft step (dark where the band shades the face, light at the bottom-right), 2 units wide
    ic.path(circle(cx, cy, inner + 2), fill=ic.lin([(0, shade(dark, 0.15)), (1, shade(mid, -0.1))],
                                                   cx - inner, cy - inner, cx + inner, cy + inner))
    return inner


def crescent(ic: Icon, cx: float, cy: float, r: float, width: float, a0: float, a1: float, colour: str = "#ffffff",
             op: float = 0.7):
    """A highlight hugging a circle of radius r between angles a0..a1 (degrees, clockwise from 3 o'clock), tapering to points
    at both ends: a filled shape, so its weight is the same all along the curve. width ≥ 3."""
    width = max(width, 3.0)
    n = 24
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        w = width * math.sin(math.pi * t) ** 0.8
        outer.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        inner.append((cx + (r - w) * math.cos(a), cy + (r - w) * math.sin(a)))
    pts = outer + inner[::-1]
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
    ic.path(d, fill=colour, op=op)


def level_line(ic: Icon, x0, y0, x1, y1, colour: str, w: float = 1.0, op=None):
    """A hairline (fine detail: page rules, seams, pleats). Only level or plumb, snapped to the pixel grid so it stays sharp."""
    if abs(x1 - x0) > 1e-6 and abs(y1 - y0) > 1e-6:
        raise ValueError("level_line: hairlines must be level or plumb; draw diagonals with rod() or as filled shapes")
    if abs(y1 - y0) < 1e-6:                      # level: centre the line on a pixel row
        y = snap(y0) + (w / 2 if w <= GRID / 2 else 0)
        y0 = y1 = y
    else:
        x = snap(x0) + (w / 2 if w <= GRID / 2 else 0)
        x0 = x1 = x
    ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=colour, sw=w, op=op)
