"""Pixel-hinted toolbar glyphs (R3D, the user's Dolphin pins 1 and 3, 2026-12-17): the Dolphin bar's icons were Breeze's,
rescaled by the style's optical rule (R1L2 rule G), so their 1 px strokes fell between pixels ("not as sharp as it could
be"), the new-tab glyph grew too big for its box, and their centres missed the face's centre. These are our own drawings
(no outline from any icon set), drawn on a 22 px grid (content x, y 5..16) and shipped in the 16 px box Dolphin's toolbar asks for
(gen_dolphin: [MainWindow][Toolbar mainToolBar] IconSize=16) by a whole-pixel shift of -3:

- every straight edge on a whole pixel at 1x (strokes of 1 px centred on .5, fills on integers), so at 2x (44 px) they
  land on whole pixels too: crisp at both scales; only the diagonals (chevrons, magnifier) are antialiased;
- the visible box of every glyph spans an EVEN number of pixels centred on the box (8,8 in the 16 px box), so on the 28 px tall, 44 px wide face
  (both even) its centre is the face's centre exactly; checked by generators/theme/test_toolbar_glyphs.py;
- visible size 10..12 px (the style used to scale Breeze's 16 px glyphs up to ~22 px by rule G; these are drawn 1:1).

The theme ships them in actions/16 and actions/16@2x (Fixed): an exact size in our theme wins over Breeze's, so menus
and context menus (16 px) show the same glyphs; at 22 px (other apps' toolbars) Breeze's own drawings still apply. The style draws an
icon 1:1 when it comes from such a folder of the current theme (skeuopearstyle.cpp hintedThemeIcon), never rescaled.
"""
from __future__ import annotations
from pathlib import Path

SIZE = 16   # the box shipped; the drawings below are on the 22 px grid, shifted by SHIFT
GRID, SHIFT = 22, -3
CLS = 'class="ColorScheme-Text"'
ST = f'fill="none" stroke="currentColor" stroke-width="1" {CLS}'
FL = f'fill="currentColor" {CLS}'


def _rect(x, y, w, h, op=None):
    o = f' opacity="{op}"' if op is not None else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {FL}{o}/>'


def _box(x, y, w, h):
    """1 px outline whose outer edge is the pixel box x..x+w-1, y..y+h-1"""
    # a filled frame (outer box minus inner box), not a stroked rect: QtSvg softens a stroked rect's corners (alpha 191)
    return f'<path d="M{x} {y}h{w}v{h}h{-w}z M{x + 1} {y + 1}v{h - 2}h{w - 2}v{-(h - 2)}z" fill-rule="evenodd" {FL}/>'


def _chevron(tip_x, back_x):
    # 6 px tall each way from y=11: arms from (back_x, 5.5) to (tip_x, 11) to (back_x, 16.5); square-ish ends
    return (f'<path d="M{back_x} 5.25L{tip_x} 11L{back_x} 16.75" fill="none" stroke="currentColor" stroke-width="1.25" '
            f'stroke-linecap="butt" stroke-linejoin="miter" {CLS}/>')


GLYPHS: dict[str, str] = {
    # back / forward: chevrons, 12 px tall (y 5..16), 6 px wide, centred on x 11
    "go-previous": _chevron(8.4, 13.9),
    "go-next": _chevron(13.6, 8.1),
    # icons view: 2 x 2 tiles of 5 px with a 2 px gutter (x, y 5..16)
    "view-list-icons": _box(5, 5, 5, 5) + _box(12, 5, 5, 5) + _box(5, 12, 5, 5) + _box(12, 12, 5, 5),
    # compact (Dolphin's "view-list-details"): 3 rows of a 2 px tile and a 2 px row line at 55 % (y 6..15, x 5..16)
    "view-list-details": "".join(_rect(5, y, 2, 2) + _rect(9, y, 8, 2, .55) for y in (6, 10, 14)),
    # details (Dolphin's "view-list-tree"): a header line and 3 indented rows, pitch 3 (y 6..15, x 5..16)
    "view-list-tree": _rect(5, 6, 12, 1) + "".join(_rect(5, y, 2, 1) + _rect(9, y, 8, 1) for y in (9, 12, 15)),
    # search: ring of 8 px (x, y 5..12) and a handle to 16,16
    "edit-find": (f'<circle cx="9.5" cy="9.5" r="3.9" fill="none" stroke="currentColor" stroke-width="1.2" {CLS}/>'
                  f'<path d="M12.4 12.4L16.75 16.75" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="butt" {CLS}/>'),
    # new tab: a tab outline 12 x 10 (x 5..16, y 6..15) with a + of 2 px bars inside
    "tab-new": _box(5, 6, 12, 10) + _rect(10, 8, 2, 6) + _rect(8, 10, 6, 2),
    # menu: three 2 px bars, 12 px wide (x 5..16, y 5..16)
    "application-menu": _rect(5, 5, 12, 2) + _rect(5, 10, 12, 2) + _rect(5, 15, 12, 2),
}


def svg(name: str, colour: str = "#dedede") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
            f'<style>.ColorScheme-Text{{color:{colour}}}</style><g transform="translate({SHIFT} {SHIFT})">{GLYPHS[name]}</g></svg>')


def write(out: Path) -> list[str]:
    """Write <out>/actions/16[@2x]/<name>.svg; returns the folders."""
    dirs = []
    for d in (f"actions/{SIZE}", f"actions/{SIZE}@2x"):
        (out / d).mkdir(parents=True, exist_ok=True)
        for n in GLYPHS:
            (out / d / f"{n}.svg").write_text(svg(n))
        dirs.append(d)
    return dirs
