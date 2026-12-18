"""Dolphin's menu and context-menu action glyphs (ART1, 2026-12-18; RUN2/BUGS P3-3): the 20 action names a new user's
Dolphin still got from Breeze (tests/icon_census.py on the 2015's live theme: configure, document-new, edit-copy, ...).
Same family and rules as toolbar_glyphs.py (R3D): our own drawings on the 22 px grid (content x, y 5..16), shipped in the
16 px box by the shift -3, every straight edge on a whole pixel, visible box an even number of pixels centred on (8, 8)
after the shift; only diagonals and curves are antialiased. Menus ask for 16 px, so actions/16 + actions/16@2x
(Fixed) win over Breeze there; at 22 px and up Breeze still answers (other apps' toolbars) until a larger set is drawn.

Two looks of the same shapes (Atelier pack ART1, item "Dolphin menus"):
  line   1 px outlines only, as the toolbar's own glyphs (back/forward, new tab, icons view)
  solid  the same outlines with the inside of each body filled at 30 %, so small shapes read as objects
Nothing ships until the user picks one: APPROVED = None -> write() writes nothing (test: test_menu_glyphs.py).
"""
from __future__ import annotations
import math
from pathlib import Path
from .toolbar_glyphs import SIZE, SHIFT, CLS, _rect, _box

APPROVED: str | None = "line"   # pack ART1 answer "menus" (user 2026-12-18)
LOOKS = ("line", "solid")
FILL = 0.3                       # "solid": inside of a body


def _line(d, w=1.0):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="butt" {CLS}/>'


def _poly(d, w=1.0):
    """an outline on the symbolic set's rules: one path, round caps, round joins"""
    return (f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round" {CLS}/>')


# ART2 shapes (22 grid). House: roof apex (11, 5), 45-degree eaves to x 5 / 17; walls x 7.5 / 14.5 rise to the roof line
# (y 8.5) so they meet it; floor y 16.5 with a 2 px door (posts 9.5 / 12.5) in the same path as the walls.
HOUSE_ROOF = "M5 11L11 5L17 11"
HOUSE_WALLS = "M7.5 8.5V16.5H9.5V12.5H12.5V16.5H14.5V8.5"
# Up: a 1 px stem on pixel column 10 and a 45-degree head from the same apex, one path (crisp stem, joined head)
UP = "M10.5 16.5V5.5M5.5 10.5L10.5 5.5L15.5 10.5"
# Trash = the basket's outline: a flat open oval rim (seen from a little above), sides tapering only slightly (as the basket) to a rounded base, one weave band
BASKET_RIM = "M5 7C5 6.17 7.69 5.5 11 5.5S17 6.17 17 7 14.31 8.5 11 8.5 5 7.83 5 7Z"
BASKET_BODY = "M5 7L6 15.2Q6.2 16.5 7.5 16.5H14.5Q15.8 16.5 16 15.2L17 7"
BASKET_BAND = "M5.6 12Q11 13.6 16.4 12"
BASKET_INSIDE = "M5.5 8L6 15.2Q6.2 16.5 7.5 16.5H14.5Q15.8 16.5 16 15.2L16.5 8Q11 9.6 5.5 8Z"


def _fpath(d, op=None, rule="nonzero"):
    o = f' opacity="{op}"' if op is not None else ""
    return f'<path d="{d}" fill="currentColor" fill-rule="{rule}" {CLS}{o}/>'


def _circle(cx, cy, r, w=1.0):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="currentColor" stroke-width="{w}" {CLS}/>'


def _body(x, y, w, h, solid):
    """a 1 px box; solid: its inside at FILL"""
    return _box(x, y, w, h) + (_rect(x + 1, y + 1, w - 2, h - 2, FILL) if solid else "")


def _gear(cx, cy, ro, ri, n, hole):
    pts = []
    for i in range(n * 4):
        a = 2 * math.pi * i / (n * 4) - math.pi / 2
        r = ro if i % 4 in (0, 1) else ri
        pts.append(f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}")
    d = "M" + "L".join(pts) + "Z"
    if hole:
        d += f"M{cx + hole} {cy}a{hole} {hole} 0 1 0 {-2 * hole} 0a{hole} {hole} 0 1 0 {2 * hole} 0Z"
    return d


def _magnifier(sign: str, solid):
    ring = _circle(9.5, 9.5, 3.9, 1.2)
    fill = f'<circle cx="9.5" cy="9.5" r="3.3" fill="currentColor" opacity="{FILL}" {CLS}/>' if solid else ""
    handle = _line("M12.4 12.4L16.75 16.75", 1.6)
    mark = _rect(8, 9, 3, 1) + (_rect(9, 8, 1, 3) if sign == "+" else "")
    return fill + ring + handle + mark


def glyphs(look: str) -> dict[str, str]:
    s = look == "solid"
    return {
        # settings: an 8-tooth gear, outer 6 px radius, hole 2 px (x, y 5..17 incl. antialiasing)
        "configure": (_fpath(_gear(11, 11, 6, 4.4, 8, 2), rule="evenodd") if s else
                      _line(_gear(11, 11, 5.5, 4, 8, 0)) + _circle(11, 11, 1.8)),
        # new file: a page 10 x 12 with a 2 px plus
        "document-new": _body(6, 5, 10, 12, s) + _rect(10, 8, 2, 6) + _rect(8, 10, 6, 2),
        # copy: two pages 8 x 8, the back one only where the front does not cover it (x, y 5..16)
        "edit-copy": (_rect(5, 5, 8, 1) + _rect(5, 5, 1, 8) + _rect(12, 5, 1, 4) + _rect(5, 12, 4, 1)
                      + _body(9, 9, 8, 8, s)),
        # cut: scissors, two rings at the bottom, blades crossing to the top corners
        "edit-cut": (_circle(8, 14, 2.1) + _circle(14, 14, 2.1)
                     + _line("M9.3 12.3L15.25 5.25M12.7 12.3L6.75 5.25", 1.15)),
        # delete: Skeuopear's wicker basket as a line glyph (ART2), not a lidded bin
        "edit-delete": ((_fpath(BASKET_INSIDE, FILL) if s else "") + _poly(BASKET_BODY) + _poly(BASKET_RIM)
                        + _poly(BASKET_BAND)),
        # paste: a clipboard 10 x 11 with a solid clip and two text lines
        "edit-paste": _body(6, 6, 10, 11, s) + _rect(9, 5, 4, 3) + _rect(8, 10, 6, 1) + _rect(8, 13, 6, 1),
        # rename: a text field 12 x 6 and a text caret with serifs
        "edit-rename": (_box(5, 8, 12, 6) + (_rect(6, 9, 6, 4, FILL) if s else "")
                        + _rect(13, 6, 1, 10) + _rect(12, 6, 3, 1) + _rect(12, 15, 3, 1)),
        # undo: a hook arrow back to the left
        "edit-undo": (_line("M15.5 16.5V12.5A4 4 0 0 0 11.5 8.5H8", 1.25)
                      + _fpath("M5 8.5L8.75 5V12Z")),
        # home: the symbolic set's house (ART2): roof and walls joined, door in the wall path
        "go-home": ((_fpath("M7.5 9.2L11 5.7L14.5 9.2V16.5H7.5Z", FILL) if s else "")
                    + _poly(HOUSE_ROOF) + _poly(HOUSE_WALLS)),
        # up: 1 px stem + 45-degree head, one path, round caps/joins (ART2)
        "go-up": _poly(UP),
        # add: a 12 px plus of 2 px bars
        "list-add": _rect(10, 5, 2, 12) + _rect(5, 10, 12, 2),
        # close tab: the new-tab outline with a cross
        "tab-close": _body(5, 6, 12, 10, s) + _line("M8.5 8.5L13.5 13.5M13.5 8.5L8.5 13.5", 1.25),
        # tag: a label with a hole
        "tag": ((_fpath("M5.5 5.5H11L16.5 11L11 16.5L5.5 11Z", FILL) if s else "")
                + _line("M5.5 5.5H11L16.5 11L11 16.5L5.5 11Z") + _circle(8.5, 8.5, 1.1)),
        # hidden files: an eye, struck through
        "view-hidden": ((_fpath("M5 11Q11 4 17 11Q11 18 5 11Z", FILL) if s else "")
                        + _line("M5 11Q11 4 17 11Q11 18 5 11Z") + _circle(11, 11, 1.9) + _line("M6 16.5L16 5.5", 1.25)),
        # previews: a picture 12 x 10 with a hill and a sun
        "view-preview": (_body(5, 6, 12, 10, s) + _fpath("M6 15L9.5 10.5L12 13.5L13.5 12L16 15Z")
                         + f'<circle cx="13.5" cy="8.8" r="1.1" fill="currentColor" {CLS}/>'),
        # reload: a ring with an arrow head at the top right
        "view-refresh": (_line("M15.6 8.6A5.2 5.2 0 1 0 16.2 12", 1.25) + _fpath("M17 5V10H12Z")),
        # split: two panes 5 x 10 side by side
        "view-split-left-right": _body(5, 6, 5, 10, s) + _body(12, 6, 5, 10, s),
        # close window: a cross 10 px
        "window-close": _line("M6 6L16 16M16 6L6 16", 1.5),
        "zoom-in": _magnifier("+", s),
        "zoom-out": _magnifier("-", s),
    }


NAMES = tuple(glyphs("line"))


def svg(name: str, look: str = "line", colour: str = "#dedede") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
            f'<style>.ColorScheme-Text{{color:{colour}}}</style><g transform="translate({SHIFT} {SHIFT})">'
            f'{glyphs(look)[name]}</g></svg>')


def write(out: Path, look: str | None = None) -> list[str]:
    """Write <out>/actions/16[@2x]/<name>.svg in the approved look; nothing while APPROVED is None."""
    look = look or APPROVED
    if look is None:
        return []
    dirs = []
    for d in (f"actions/{SIZE}", f"actions/{SIZE}@2x"):
        (out / d).mkdir(parents=True, exist_ok=True)
        for n in NAMES:
            (out / d / f"{n}.svg").write_text(svg(n, look))
        dirs.append(d)
    return dirs
