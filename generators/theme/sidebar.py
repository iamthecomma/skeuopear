"""Finder sidebar icons (review 2, R2-9, user 2026-12-15): every place in the Dolphin / Open-Save sidebar shows a Skeuopear
SYMBOLIC icon (the approved thin weight 'b', 1.25 px stroke on the 24 px grid), never a folder icon. A new drawing only where
no symbolic glyph exists, shown to the user for approval before it ships.

Where the icon comes from: KIO (KFilePlacesModel) stores each place's icon name in ~/.local/share/user-places.xbel
(Home → user-home, Music → folder-music, …) and Dolphin shows those COLOUR folder icons. Changing the theme's folder-music
would also change ~/Music in the file view, so instead style/tools/sidebar_places.py points each place at a symbolic name
(table below) and the theme ships every such name (write()).
Devices (disks, sticks, discs, phones) are NOT covered: KIO takes their icon from Solid at run time, never from the xbel.

status: approved = an approved symbolic part already ships this name (aluminium-theme selection, variant b)
        glyph    = an approved glyph (or a new drawing the user approved), newly shipped under this name
        new      = a NEW drawing, pending the user's approval: not shipped (build skips it) until approved (none today)
"""
from __future__ import annotations
import sys
from pathlib import Path

# place, KDE default icon names in the xbel (what we replace), sidebar icon name, glyph, status
PLACES = [
    ("Home", ("user-home",), "user-home-symbolic", "house", "approved"),
    ("Desktop", ("user-desktop",), "user-desktop-symbolic", "monitor", "approved"),
    ("Documents", ("folder-documents",), "x-office-document-symbolic", "page-lines", "glyph"),
    ("Downloads", ("folder-downloads", "folder-download"), "download-symbolic", "download", "glyph"),
    ("Music", ("folder-music",), "audio-x-generic-symbolic", "note", "approved"),
    ("Pictures", ("folder-pictures",), "camera-photo-symbolic", "camera", "glyph"),
    ("Videos", ("folder-videos",), "video-x-generic-symbolic", "film", "approved"),
    ("Network", ("folder-network", "network-workgroup"), "network-workgroup-symbolic", "people", "approved"),
    ("Trash", ("user-trash",), "user-trash-symbolic", "trash", "approved"),
    ("Recent Files", ("document-open-recent",), "document-open-recent-symbolic", "clock", "glyph"),
    # pin-clock (new drawing, R2I) and calendar approved by the user in review 4 (pack R4-1 "dolphin-recentes", 2026-12-17)
    ("Recent Locations", ("folder-open-recent",), "folder-open-recent-symbolic", "pin-clock", "glyph"),
    # KIO adds these two INSTEAD of the Recent pair when the recentlyused:/ worker is missing (kfileplacesmodel.cpp,
    # KIO 6.32; seen in the R3D renders): the library's calendar glyph
    ("Modified Today", ("go-jump-today",), "go-jump-today-symbolic", "calendar", "glyph"),
    ("Modified Yesterday", ("view-calendar-day",), "view-calendar-day-symbolic", "calendar", "glyph"),
    ("Root (/)", ("folder-root", "folder-red"), "drive-harddisk-system-symbolic", "hdd+pear", "approved"),
    ("Public", ("folder-publicshare",), "emblem-shared-symbolic", "share", "glyph"),
    ("Templates", ("folder-templates",), "text-x-generic-template-symbolic", "ruler", "glyph"),
    ("Applications", ("folder-applications",), "view-app-grid-symbolic", "grid", "glyph"),
]
# KIO shows the trash place as bookmark icon + "-full" when the trash holds files (kfileplacesitem.cpp iconNameForBookmark)
EXTRA = [("user-trash-symbolic-full", "trash-full", "approved-glyph")]
# Dolphin draws its Trash row with FIXED names: DolphinPlacesModel::data() (dolphin src/dolphinplacesmodelsingleton.cpp)
# returns QIcon::fromTheme("user-trash" / "user-trash-full") for trash:/ and never reads the xbel name above, so the
# mapping alone left the colour basket there (BUGS P3-4, R4T 2026-12-17; Open/Save dialogs do read the xbel). The theme
# therefore ships the APPROVED symbolic bin (parts icons:user-trash[-full]-symbolic, as written by icons.approved_drafts)
# under the colour names in the small fixed folders only (16-24 px, 1x and @2x: sidebar / menu sizes, as the own glyphs).
# They ship as PNG, not SVG (R4Tc 2026-12-18, proven with a KF 6.32 probe): KIconLoader looks for <name>.png in EVERY
# size folder before it looks for any .svg, so the 32 px raster basket beat an SVG in places/16 (CI 50126903002 still
# drew the basket). A PNG of the asked size wins; the Dock and the desktop (32 px and up) keep the basket, icon_raster
# leaves a folder that already holds the name alone. The PNG cannot follow the colour scheme as an SVG does: it is
# drawn in the scheme's label colour (color.text.label, what KIconLoader paints the other places in). A Places panel set
# to 32 px or more in Dolphin's settings shows the basket again (not wired: that would change every large user-trash).
# Not KDE-Extensions=.svg,.png in index.theme: that flips every size to SVG first and undoes the raster pass.
SMALL = [("user-trash", "user-trash-symbolic"), ("user-trash-full", "user-trash-full-symbolic")]
# ART2 (user, pack ART1 "alone", 2026-12-18): USB disks and Recent Locations showed the COLOUR icons (rugged orange disk,
# folder with compass) in the sidebar / bar: "I want proper icons that fit the aesthetic". Same route as the bin: the
# approved symbolic drawing under the colour name, small fixed sizes only (Solid hands KIO the colour device names at
# run time; DolphinPlacesModel and the Open/Save sidebar ask 16-24 px). 32 px and up (Dock, desktop, big views) keep
# the colour drawings. (colour name, symbolic name, context folder)
SMALL_MORE = [("drive-harddisk-usb", "drive-harddisk-usb-symbolic", "devices"),
              ("drive-removable-media-usb", "drive-removable-media-usb-symbolic", "devices"),
              ("drive-removable-media-usb-pendrive", "drive-removable-media-usb-pendrive-symbolic", "devices"),
              ("drive-removable-media", "drive-removable-media-symbolic", "devices"),
              ("folder-open-recent", "folder-open-recent-symbolic", "places"),
              ("document-open-recent", "document-open-recent-symbolic", "places")]
SMALL_SIZES = (16, 22, 24)
# Devices for reference (Solid names → approved symbolic parts); not wired, see module doc
DEVICES = [("hard disk", "drive-harddisk", "hdd"), ("SSD", "drive-harddisk-solidstate", "ssd"),
           ("USB disk", "drive-harddisk-usb", "hdd+usb"), ("USB stick", "drive-removable-media-usb-pendrive", "pendrive"),
           ("optical disc", "media-optical", "disc"), ("SD card", "media-flash", "sdcard"), ("server share", "network-server", "server")]
TINT = "#9fb7dc"     # design/tokens.json color.sidebar_icon (unused so far; review-3 option)
NEUTRAL = "#dedede"  # the approved symbolic set's colour


def svg(glyph: str, color: str = NEUTRAL) -> str:
    """The approved symbolic drawing (drafts/icons.symbolic, variant b) of glyph, composites 'a+b' as drafts/make.sym_svg."""
    gen = Path(__file__).resolve().parents[1]
    if str(gen) not in sys.path:
        sys.path.insert(0, str(gen))
    from drafts import icons as IC, make as M
    st = IC.STYLES["pear"]["b"]
    return M.sym_svg(st, glyph, "b").replace("{color:#dedede}", "{color:%s}" % color)


def shipped(include_new: bool = False) -> list[tuple[str, str]]:
    """(icon name, glyph) the theme ships for the sidebar beyond the approved parts; new drawings only if include_new."""
    out = [(n, g) for _p, _d, n, g, s in PLACES if s == "glyph" or (include_new and s == "new")]
    return out + [(n, g) for n, g, _s in EXTRA]


def write(out: Path, include_new: bool = False, color: str = NEUTRAL, also_approved: bool = False) -> str:
    """Write <out>/places/symbolic/<name>.svg; returns the icon folder. also_approved: write the approved names too
    (test themes that do not contain the approved build)."""
    d = out / "places" / "symbolic"
    d.mkdir(parents=True, exist_ok=True)
    items = shipped(include_new)
    if also_approved:
        items += [(n, g) for _p, _d, n, g, s in PLACES if s == "approved"]
    for n, g in items:
        (d / f"{n}.svg").write_text(svg(g, color))
    return "places/symbolic"


def write_small(out: Path, color: str = NEUTRAL) -> list[str]:
    """Render the approved symbolic bins written in <out>/status/symbolic to places/<N>[@2x]/user-trash[-full].png
    (SMALL; N px, @2x 2N px) in color; returns the folders. A missing approved file stops the build (no silent colour
    basket)."""
    from .parts._paint import magick
    import tempfile
    dirs = []
    for name, sym, ctxd in [(n, y, "places") for n, y in SMALL] + SMALL_MORE:
        found = sorted(out.glob(f"*/symbolic/{sym}.svg"), key=lambda f: f.parent.parent.name != "status")
        src = found[0] if found else out / "status" / "symbolic" / f"{sym}.svg"
        if not src.is_file():
            raise FileNotFoundError(f"{src}: approved part icons:{sym} not built, Dolphin's Trash row would fall back to colour")
        text = src.read_text()
        if "{color:#dedede}" not in text:
            raise ValueError(f"{src}: no ColorScheme-Text rule {{color:#dedede}} to colour the PNG with")
        with tempfile.TemporaryDirectory() as t:
            tinted = Path(t) / f"{sym}.svg"
            tinted.write_text(text.replace("{color:#dedede}", "{color:%s}" % color))
            for n in SMALL_SIZES:
                for x in ("", "@2x"):
                    d = out / ctxd / f"{n}{x}"
                    d.mkdir(parents=True, exist_ok=True)
                    px = n * 2 if x else n
                    (d / f"{name}.svg").unlink(missing_ok=True)
                    magick("-background", "none", "-density", max(96, round(96 * px * 4 / 24)), f"svg:{tinted}",
                           "-filter", "Lanczos", "-resize", f"{px}x{px}", "-gravity", "center", "-extent", f"{px}x{px}",
                           out=f"png32:{d / (name + '.png')}")
                    dirs.append(f"{ctxd}/{n}{x}")
    return sorted(set(dirs))


def mapping(with_pending: bool = False) -> dict[str, str]:
    """KDE default place icon → sidebar icon (approved + glyph; new ones only once approved, or with_pending for previews)."""
    return {old: n for _p, olds, n, _g, s in PLACES if with_pending or s != "new" for old in olds}


def back() -> dict[str, str]:
    """Sidebar icon → KIO's first default name (sidebar_places.py --revert when no record file exists)."""
    out: dict[str, str] = {}
    for _p, olds, n, _g, _s in PLACES:
        out.setdefault(n, olds[0])
    return out


def table_json() -> dict:
    """What the image ships beside sidebar_places.py (usr/share/skeuopear/sidebar-places.json)."""
    return {"mapping": mapping(), "mapping_with_pending": mapping(with_pending=True), "back": back()}
