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

APPROVED: str | None = None     # "line" | "solid" once the user answers pack ART1
LOOKS = ("line", "solid")
FILL = 0.3                       # "solid": inside of a body


def _line(d, w=1.0):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="butt" {CLS}/>'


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
        # delete: a bin, lid 12 px with a 4 px handle, body 10 x 10 with two slats
        "edit-delete": (_rect(9, 5, 4, 1) + _rect(5, 6, 12, 1) + _body(6, 7, 10, 10, s)
                        + _rect(9, 9, 1, 6) + _rect(12, 9, 1, 6)),
        # paste: a clipboard 10 x 11 with a solid clip and two text lines
        "edit-paste": _body(6, 6, 10, 11, s) + _rect(9, 5, 4, 3) + _rect(8, 10, 6, 1) + _rect(8, 13, 6, 1),
        # rename: a text field 12 x 6 and a text caret with serifs
        "edit-rename": (_box(5, 8, 12, 6) + (_rect(6, 9, 6, 4, FILL) if s else "")
                        + _rect(13, 6, 1, 10) + _rect(12, 6, 3, 1) + _rect(12, 15, 3, 1)),
        # undo: a hook arrow back to the left
        "edit-undo": (_line("M15.5 16.5V12.5A4 4 0 0 0 11.5 8.5H8", 1.25)
                      + _fpath("M5 8.5L8.75 5V12Z")),
        # home: a roof (antialiased) over a 8 x 7 house with a 2 px door
        "go-home": (_line("M5 11.25L11 5.6L17 11.25", 1.25) + _body(7, 10, 8, 7, s) + _rect(10, 13, 2, 4)),
        # up: a 2 px stem and an antialiased head
        "go-up": _rect(10, 8, 2, 9) + _line("M5.6 10.9L11 5.6L16.4 10.9", 1.4),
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
