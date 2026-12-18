"""Launcher (Kickoff) and top-bar icons Breeze still drew (ART1, 2026-12-18; BUGW1 L10, RUN2/BUGS P3-3, census on the
2015's live theme): Kickoff's leave buttons (system-suspend/-reboot/-shutdown/-lock-screen/-switch-user, and log-out,
which shipped only as a 128 px picture), its tabs (bookmarks = Favorites, applications-all) and the two buttons beside its
search field (configure, window-pin); in the top bar the notification bell (on/off) and two network states.

Family: the approved symbolic set (drafts/glyphs.py vocabulary on the 24 px grid, thin weight 'b' = 1.25 px, one colour
from the colour scheme), the same one the Dolphin sidebar uses (sidebar.py), so the launcher's glyphs sit with it.
Shapes: where a name has two fair drawings, the pack (Atelier ART1, item "Launcher icons") shows both sets:
  A  moon, ring arrow, two people, door, star, tile grid, push pin
  B  "z z", two chasing arrows, person with arrows, bracket and arrow, ribbon, 3 x 3 dots, thumb tack
Unambiguous names (shut down = power, lock = padlock, settings = gear, bell) are the same in both.
Nothing ships until the user picks: APPROVED = None -> write() writes nothing (test: test_menu_glyphs.py).
The top-bar names (bell, VPN, Wi-Fi off) are not a choice: drawn in the tray's grey family (parts/tray_placeholders.py EXTRA).
"""
from __future__ import annotations
import sys
from pathlib import Path

APPROVED: str | None = None     # "A" | "B" once the user answers pack ART1
WIDTH = 1.25                    # approved symbolic weight 'b'
NEUTRAL = "#dedede"

_gen = Path(__file__).resolve().parents[1]
if str(_gen) not in sys.path:
    sys.path.insert(0, str(_gen))
from drafts import glyphs as GL   # noqa: E402

NEW = {
    "moon": ["p:M14.2 3.6A8.6 8.6 0 1 0 20.4 15.2A7 7 0 0 1 14.2 3.6Z"],
    "zz": ["p:M4.5 11.5h7l-7 8h7", "p:M14 4.5h5.5l-5.5 6h5.5"],
    "ring-arrow": ["p:M19.5 12A7.5 7.5 0 1 1 16.9 6.3", "f:M20 3v6.3h-6.3z"],
    "two-arrows": ["p:M4.5 12a7.5 7.5 0 0 1 12.9-5.2", "f:M20 3.3v6h-6z", "p:M19.5 12a7.5 7.5 0 0 1-12.9 5.2",
                   "f:M4 20.7v-6h6z"],
    "door": ["p:M14 7V3.5H5v17h9V17", "p:M10 12h11", "f:M21.8 12l-4-3.6v7.2z"],
    "bracket-arrow": ["p:M11 4H4.5v16H11", "p:M9 12h11", "f:M21.5 12l-4.5-4v8z"],
    "ribbon": ["p:M7 3.5h10v17l-5-4.2-5 4.2z"],
    "dots9": [f"C:{x},{y},1.6" for y in (6, 12, 18) for x in (6, 12, 18)],
    "tiles": ["r:4,4,6.5,6.5,1.6", "r:13.5,4,6.5,6.5,1.6", "r:4,13.5,6.5,6.5,1.6", "r:13.5,13.5,6.5,6.5,1.6"],
    "pushpin": ["p:M8.5 3.5h7", "p:M10 3.5v5.5l-3.5 4.5h11L14 9V3.5", "p:M12 13.5v7.5"],
    "tack": ["c:12,8.5,4.8", "p:M12 13.3v7.7"],
    "bell-off": ["@bell", "p:M4 3.5l16 17"],
    "wifi-off": ["@wifi", "p:M4 3.5l16 17"],
    "clipboard": ["r:5.5,4.5,13,17,2", "R:9,2.8,6,3.6,1.2", "p:M9 11h6M9 15h6"],
    "sun": ["c:12,12,3.6"] + [f"p:M{12 + 6.2 * c:.2f} {12 + 6.2 * s:.2f}L{12 + 8.6 * c:.2f} {12 + 8.6 * s:.2f}"
                              for c, s in ((1, 0), (.7071, .7071), (0, 1), (-.7071, .7071), (-1, 0), (-.7071, -.7071),
                                           (0, -1), (.7071, -.7071))],
    "vpn": ["@shield", "r:9,11,6,5,1", "p:M10.3 11V9.5a1.7 1.7 0 0 1 3.4 0V11"],
}
for _k, _v in NEW.items():
    GL.G.setdefault(_k, _v)

# name -> (glyph in A, glyph in B); a '+' composite = glyph and a small badge (as drafts/make.sym_svg)
LAUNCHER = {
    "system-suspend": ("moon", "zz"),
    "system-reboot": ("ring-arrow", "two-arrows"),
    "system-shutdown": ("power", "power"),
    "system-lock-screen": ("lock", "lock"),
    "system-switch-user": ("people", "person+two-arrows"),
    "system-log-out": ("door", "bracket-arrow"),
    "bookmarks": ("star", "ribbon"),
    "favorites": ("star", "ribbon"),
    "applications-all": ("tiles", "dots9"),
    "configure": ("gear", "gear"),
    "window-pin": ("pushpin", "tack"),
}
SIZES = (16, 22, 24, 32)


def svg(glyph: str, colour: str = NEUTRAL, width: float = WIDTH) -> str:
    style = f'<style>.ColorScheme-Text{{color:{colour}}}</style>'
    body = ""
    main, _, badge = glyph.partition("+")
    if badge:   # main drawing shifted up-left a little, badge at the bottom right on a cleared disc
        body = GL.render(main, stroke="currentColor", width=width, cls="ColorScheme-Text", x=-1.5, y=-1.5, scale=0.92)
        body += GL.render(badge, stroke="currentColor", width=width, cls="ColorScheme-Text", x=12.5, y=12.5, scale=0.5)
    else:
        body = GL.render(main, stroke="currentColor", width=width, cls="ColorScheme-Text")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">{style}{body}</svg>'


def launcher_set(option: str) -> dict[str, str]:
    i = "AB".index(option)
    return {n: svg(g[i]) for n, g in LAUNCHER.items()}


PNG_NAMES = ("system-log-out", "favorites", "applications-all")   # ours exist as raster pictures: PNG beats SVG (sidebar.py)


def write(out: Path, option: str | None = None, label: str = NEUTRAL) -> list[str]:
    """actions/<N>[@2x] for the launcher set in the approved option (nothing while APPROVED is None): fixed sizes, so they win over Breeze's at the sizes Kickoff and the bar ask for, and over the 128 px
    log-out / favorites / applications-all pictures."""
    option = option or APPROVED
    if option is None:
        return []
    icons = launcher_set(option)
    dirs = []
    for s in SIZES:
        for x in ("", "@2x"):
            d = f"actions/{s}{x}"
            (out / d).mkdir(parents=True, exist_ok=True)
            for n, v in icons.items():
                if n in PNG_NAMES:
                    _png(v.replace("{color:%s}" % NEUTRAL, "{color:%s}" % label), out / d / f"{n}.png", s * (2 if x else 1))
                else:
                    (out / d / f"{n}.svg").write_text(v)
            dirs.append(d)
    return dirs


def _png(text: str, dest: Path, px: int):
    """KIconLoader takes a .png in any folder of the asked size before an .svg (sidebar.py R4Tc), and these three names
    already ship as raster pictures from 16 px up: so they ship as PNG in the label colour, as Dolphin's Trash row."""
    from .parts._paint import magick
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "g.svg"
        src.write_text(text)
        magick("-background", "none", "-density", max(96, round(96 * px * 4 / 24)), f"svg:{src}", "-filter", "Lanczos",
               "-resize", f"{px}x{px}", "-gravity", "center", "-extent", f"{px}x{px}", out=f"png32:{dest}")
