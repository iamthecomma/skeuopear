"""Write the draft candidates (3 rough variants per part) for Skeuopear or Cyberpear, plus a manifest Atelier reads.

    python3 -m drafts.make pear      (run from aluminium-theme/tools)  -> aluminium-theme/drafts/
    python3 -m drafts.make cyber                                      -> cybermac/drafts/   (the Cyberpear repo)

Parts follow Mountain Lion's own parts (Atelier › Global Themes), grouped so one drawing covers its aliases
(folder-music + folder-music-with-items; every archive type = one archive drawing with its own label).
Parts that are already ours or free and fit stay as they are ("fixed": "keep"); a part round 1 does not draw keeps the
stock icon ("fixed": "fallback") until an object module (drafts/objects/) draws it, which clears the mark (launchpad:
drawn in IC3, Lift-off approved and built). Nothing here copies, traces or recolours Apple art.
"""
from __future__ import annotations
import json, shutil, sys, time
from pathlib import Path

from . import icons as IC, ui as UI, sounds as SN

PROJECTS = Path.home() / "Claude/Software Projects"
# Skeuopear drafts live in the checkout this file runs from (a worktree writes its own drafts, never main's:
# round SKEUOPEAR SR found the hard-coded main path would have written a worktree's redraws into main).
OUT = {"pear": Path(__file__).resolve().parents[2] / "drafts", "cyber": PROJECTS / "cybermac/drafts"}
TITLE = {"pear": "Skeuopear", "cyber": "Cyberpear"}


def _back_to_review(it: dict, new_round: int, hist: list) -> dict:
    """A redone part goes back to To review: the answer moves to history; the options the user ADDED from other drawings
    (items[key]["extra"], Atelier 0.21.0) stay, they are not ours to redraw (REVIEW-AU1 R8-1; round SKEUOPEAR SD)."""
    out = {"pick": "", "status": "", "comment": "", "round": new_round, "updated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "history": hist}
    if it.get("extra"):
        out["extra"] = it["extra"]
    return out
REF_THEME = "FedoraMountainLionDark"

APPS = [  # part, names, glyph, accent
    ("calculator", ["accessories-calculator", "org.kde.kcalc"], "calculator", "#f39a2b"),
    ("archiver", ["ark", "org.kde.ark"], "archive", "#b5834a"),
    ("file-manager", ["system-file-manager", "dolphin", "org.kde.dolphin"], "pear-split", "#3d8ee0"),
    ("help", ["help-browser"], "lifebuoy", "#e04a3f"),
    ("system-info", ["org.kde.kinfocenter", "hwinfo"], "chip", "#2aa19a"),
    ("terminal", ["utilities-terminal", "konsole", "org.kde.konsole"], "terminal", "#3a3d42"),
    ("wallet", ["kwalletmanager", "org.kde.kwalletmanager"], "wallet", "#9a6a3e"),
    ("text-editor", ["kwrite", "org.kde.kwrite"], "pencil", "#e0b53a"),
    ("log-viewer", ["utilities-log-viewer", "org.kde.kjournaldbrowser"], "log", "#7b8794"),
    ("remote-desktop", ["org.kde.krdc"], "remote", "#5b6cd8"),
    ("partitions", ["partitionmanager", "org.kde.partitionmanager"], "pie", "#3fae5a"),
    ("system-monitor", ["utilities-system-monitor", "org.kde.plasma-systemmonitor"], "pulse", "#2f9c63"),
    ("scanner", ["org.kde.skanpage"], "scanner", "#6b7a8f"),
    ("screenshot", ["spectacle", "org.kde.spectacle"], "screenshot", "#8a5ad8"),
    ("pref-accessibility", ["preferences-desktop-accessibility"], "accessibility", "#2f80ed"),
    ("pref-display", ["preferences-desktop-display"], "monitor", "#3b8fe0"),
    ("pref-keyboard", ["preferences-desktop-keyboard"], "keyboard", "#8a8f96"),
    ("pref-locale", ["preferences-desktop-locale"], "flag", "#3b8fe0"),
    ("pref-mouse", ["preferences-desktop-mouse"], "mouse", "#8a8f96"),
    ("pref-notification", ["preferences-desktop-notification"], "bell", "#e5534b"),
    ("pref-search", ["preferences-desktop-search"], "magnifier", "#8a8f96"),
    ("pref-sound", ["preferences-desktop-sound", "preferences-system-sound"], "vol-high", "#8a8f96"),
    ("pref-theme", ["preferences-desktop-theme"], "palette", "#d0884a"),
    ("pref-touchpad", ["preferences-desktop-touchpad"], "touchpad", "#8a8f96"),
    ("pref-user", ["preferences-desktop-user"], "person", "#3b8fe0"),
    ("pref-wallpaper", ["preferences-desktop-wallpaper"], "picture", "#2aa19a"),
    ("pref-printer", ["preferences-devices-printer"], "printer", "#8a8f96"),
    ("pref-bluetooth", ["preferences-system-bluetooth"], "bluetooth", "#2f80ed"),
    ("pref-network", ["preferences-system-network"], "globe", "#3b8fe0"),
    ("pref-power", ["preferences-system-power"], "battery", "#3fae5a"),
    ("pref-time", ["preferences-system-time"], "clock", "#e5534b"),
    ("settings", ["systemsettings", "org.kde.systemsettings", "preferences-system"], "gear", "#8a8f96"),
    ("search", ["system-search"], "magnifier", "#8a8f96"),
]
OWN_KEEP = {"settings", "search"}          # Skeuopear already has our own drawings for these (Aluminium Dark 0.1.0)
# Round 1 leaves the Launchpad icon to the stock one; drafts/objects/launchpad.py draws it (round AC IC3, 2026-11-25) and the
# user approved a = Lift-off (selection/review.json icons:launchpad), so Skeuopear ships it. STORE-BOUNDS.md D4 is about the
# Launchpad applet (its C++ plugin can't go on the Store), not this icon.
ROUND1_STOCK = {"launchpad": "round 1 keeps the stock icon; drawn later by drafts/objects/launchpad.py (IC3), Lift-off approved"}

FOLDERS = [  # part, names, emblem (None = plain)
    ("folder", ["folder", "inode-directory", "folder-with-items", "inode-directory-with-items"], None),
    ("folder-open", ["folder-open"], "open"),
    ("folder-applications", ["folder-applications", "folder-applications-with-items"], "grid"),
    ("folder-burn", ["folder-burn", "folder-burn-with-items"], "flame"),
    ("folder-desktop", ["folder-desktop", "folder-desktop-with-items", "user-desktop", "user-desktop-with-items"], "monitor"),
    ("folder-development", ["folder-development", "folder-development-with-items"], "code"),
    ("folder-documents", ["folder-documents", "folder-documents-with-items"], "page-lines"),
    ("folder-download", ["folder-download", "folder-download-with-items"], "download"),
    ("folder-locked", ["folder-locked", "folder-locked-with-items"], "lock"),
    ("folder-music", ["folder-music", "folder-music-with-items"], "note"),
    ("folder-network", ["folder-network", "folder-network-with-items"], "globe"),
    ("folder-pictures", ["folder-pictures", "folder-pictures-with-items"], "camera"),
    ("folder-publicshare", ["folder-publicshare", "folder-publicshare-with-items"], "share"),
    ("folder-remote", ["folder-remote", "folder-remote-with-items"], "cloud"),
    ("folder-saved-search", ["folder-saved-search", "folder-saved-search-with-items"], "magnifier"),
    ("folder-smart", ["folder-smart", "folder-smart-with-items"], "gear"),
    ("folder-templates", ["folder-templates", "folder-templates-with-items"], "ruler"),
    ("folder-videos", ["folder-videos", "folder-videos-with-items"], "film"),
    ("user-home", ["user-home"], "house"),
]
THINGS = [  # part, group, names, glyph, accent, emblem
    ("network-server", "places", ["network-server"], "server", None, None),
    ("network-workgroup", "places", ["network-workgroup"], "people", None, None),
    ("trash", "places", ["user-trash", "trash-empty"], "trash", None, None),
    ("trash-full", "places", ["user-trash-full", "trash-full"], "trash-full", None, None),
    ("computer", "devices", ["computer"], "monitor", None, None),
    ("laptop", "devices", ["computer-laptop"], "laptop", None, None),
    ("drive-external", "devices", ["drive-external"], "hdd", "#f39a2b", None),
    ("drive-harddisk", "devices", ["drive-harddisk"], "hdd", None, None),
    ("drive-harddisk-system", "devices", ["drive-harddisk-system"], "hdd", "#9fd36a", "pear"),
    ("drive-harddisk-usb", "devices", ["drive-harddisk-usb"], "hdd", "#7cc0ff", "usb"),
    ("drive-optical", "devices", ["drive-optical"], "hdd", "#c0c0c0", "disc"),
    ("drive-removable", "devices", ["drive-removable-media", "drive-removable-media-usb"], "pendrive", None, None),
    ("media-flash", "devices", ["media-flash"], "sdcard", None, None),
    ("media-optical", "devices", ["media-optical"], "disc", "#b48cff", None),
    ("video-display", "devices", ["video-display"], "monitor", None, None),
]
BADGES = [("dialog-error", "error", "#e5534b"), ("dialog-information", "info", "#3b8fe0"), ("dialog-warning", "warning", "#f0b429"),
          ("media-eject", "eject", "#9aa0a6")]
DOCS = [  # part, names, label, glyph, accent
    ("archive", ["application-zip", "application-x-zip", "application-gzip", "application-x-gzip", "application-vnd.rar", "application-x-rar",
                 "application-x-7z-compressed", "application-x-bzip", "application-x-bzip2", "application-x-bzip-compressed-tar",
                 "application-x-compressed-tar", "application-x-tar", "application-x-xz", "application-x-xz-compressed-tar", "application-zstd"],
     "ZIP", "zipper", "#b5834a"),
    ("disk-image", ["application-x-cd-image", "application-x-iso9660-image", "application-x-apple-diskimage"], "ISO", "disc", "#8a8f96"),
    ("executable", ["application-x-executable"], "", "gear", "#6b7a8f"),
    ("shell-script", ["application-x-shellscript"], "SH", "terminal", "#3fae5a"),
    ("pdf", ["application-pdf"], "PDF", "page-lines", "#e5534b"),
    ("postscript", ["application-postscript", "image-x-eps"], "PS", "brush", "#d0884a"),
    ("font", ["font-x-generic", "font-otf", "font-ttf", "application-x-font-otf", "application-x-font-ttf"], "OTF", "aa", "#6b7a8f"),
    ("audio", ["audio-x-generic", "audio-flac", "audio-x-flac", "audio-mp4", "audio-mpeg", "audio-ogg", "audio-x-aiff", "audio-x-m4a",
               "audio-x-opus+ogg", "audio-x-vorbis+ogg", "audio-x-wav"], "MP3", "note", "#e2557b"),
    ("image", ["image-x-generic", "image-png", "image-jpeg", "image-gif", "image-bmp", "image-heif", "image-tiff", "image-webp",
               "image-vnd.microsoft.icon", "image-x-icns"], "PNG", "picture", "#2aa19a"),
    ("vector-image", ["image-svg+xml"], "SVG", "brush", "#d0884a"),
    ("layered-image", ["image-vnd.adobe.photoshop", "image-x-psd"], "PSD", "picture", "#3b6fd8"),
    ("video", ["video-x-generic", "video-mp4", "video-3gpp", "video-mpeg", "video-quicktime", "video-webm", "video-x-matroska", "video-x-msvideo"],
     "MP4", "film", "#8a5ad8"),
    ("text", ["text-x-generic", "text-plain"], "TXT", "lines", "#8a8f96"),
    ("rich-text", ["text-rtf", "application-rtf"], "RTF", "lines", "#3b8fe0"),
    ("log", ["text-x-log"], "LOG", "lines", "#7b8794"),
    ("html", ["text-html"], "HTML", "code", "#d0884a"),
    ("link", ["text-uri-list"], "URL", "link", "#3b8fe0"),
    ("calendar", ["text-calendar"], "ICS", "calendar", "#e5534b"),
    ("contact", ["text-vcard", "text-x-vcard"], "VCF", "card", "#8a8f96"),
    ("unknown", ["unknown", "application-octet-stream"], "", "question", "#8a8f96"),
]
EMB = {"applications": "grid", "burn": "flame", "desktop": "monitor", "development": "code", "documents": "page-lines", "download": "download",
       "locked": "lock", "music": "note", "network": "globe", "pictures": "camera", "publicshare": "share", "remote": "cloud",
       "saved-search": "magnifier", "smart": "gear", "templates": "ruler", "videos": "film", "drag-accept": "plus", "new": "plus",
       "visiting": "eye"}
SYM = {
    "accessories-calculator": "calculator", "application-x-executable": "diamond", "audio-card": "audio-card", "audio-card-usb": "audio-card+usb",
    "audio-headphones": "headphones", "audio-headset": "headset", "audio-input-microphone": "mic", "audio-input-microphone-high": "mic-high",
    "audio-input-microphone-medium": "mic-medium", "audio-input-microphone-low": "mic-low", "audio-input-microphone-low-zero": "mic",
    "audio-input-microphone-muted": "mic-muted", "audio-input-microphone-none": "mic-muted", "audio-off": "vol-muted", "audio-on": "vol-high",
    "audio-output-none": "vol-muted", "audio-ready": "speakers", "audio-recorder-off": "rec", "audio-recorder-on": "rec",
    "audio-recorder-paused": "pause", "audio-speakers": "speakers", "audio-volume-headphones": "headphones", "audio-volume-high": "vol-high",
    "audio-volume-high-danger": "vol-danger", "audio-volume-high-warning": "vol-danger", "audio-volume-low": "vol-low",
    "audio-volume-low-zero": "vol-off", "audio-volume-off": "vol-off", "audio-volume-medium": "vol-medium", "audio-volume-muted": "vol-muted",
    "audio-volume-muted-blocked": "vol-blocked", "audio-volume-muted-blocking": "vol-blocked", "audio-volume-muted-blocking-headphones": "headphones+error",
    "audio-volume-muted-headphones": "headphones+error", "audio-volume-overamplified": "vol-over", "audio-x-generic": "note",
    "computer-apple-ipad": "tablet", "computer-fail": "monitor+error", "computer": "monitor", "dialog-error": "error",
    "dialog-information": "info", "dialog-warning": "warning", "drive-harddisk-ieee1394": "hdd", "drive-harddisk-solidstate": "ssd",
    "drive-harddisk": "hdd", "drive-harddisk-system": "hdd+pear", "drive-harddisk-usb": "hdd+usb", "drive-optical": "disc",
    "drive-removable-media-pendrive": "pendrive", "drive-removable-media": "pendrive", "drive-removable-media-usb": "pendrive",
    "drive-removable-media-usb-pendrive": "pendrive", "folder": "folder", "folder-open": "folder-open", "font-select": "aa", "font-x-generic": "aa",
    "help-browser": "question", "image-crop": "crop", "image-denoise": "denoise", "image-filter": "filter", "image-loading": "hourglass",
    "image-red-eye": "redeye", "image-resize": "resize", "image-sharpen": "sharpen", "image-straighten": "straighten", "image-x-generic": "picture",
    "inode-directory": "folder", "media-eject": "eject", "media-flash": "sdcard", "media-optical": "disc", "media-optical-bd": "disc",
    "media-optical-cd-audio": "disc+note", "media-optical-dvd": "disc", "network-server": "server", "network-workgroup": "people",
    "preferences-desktop-accessibility": "accessibility", "preferences-desktop-display": "monitor", "preferences-desktop-display-randr": "displays-two",
    "preferences-desktop-keyboard-shortcuts": "keys", "preferences-desktop-keyboard": "keyboard", "preferences-desktop-locale": "flag",
    "preferences-desktop-wallpaper": "picture", "preferences-system-bluetooth-active": "bluetooth", "preferences-system-bluetooth-inactive": "bluetooth+error",
    "preferences-system-details": "details", "preferences-system-devices": "mouse", "preferences-system-network-proxy": "proxy",
    "preferences-system-network": "wifi", "preferences-system-notifications": "bell", "preferences-system-parental-controls": "shield-child",
    "preferences-system-power": "power", "preferences-system-privacy": "shield-key", "preferences-system-search": "magnifier",
    "preferences-system-sharing": "share", "preferences-system": "gear", "preferences-system-time": "clock", "system-file-manager": "pear-split",
    "system-search": "magnifier", "text-editor": "pencil", "text-html": "code", "text-x-generic": "lines", "text-x-systemd-unit": "page+gear",
    "user-desktop": "monitor", "user-home": "house", "user-trash-full": "trash-full", "user-trash": "trash", "utilities-system-monitor": "pulse",
    "utilities-terminal": "terminal", "video-display": "monitor", "video-joined-displays": "displays-joined", "video-single-display": "monitor",
    "video-x-generic": "film",
}


def symbolic_names() -> list[str]:
    """Mountain Lion's symbolic and panel icon names (read from the installed theme when Atelier's discovery is importable)."""
    try:
        sys.path.insert(0, str(PROJECTS / "atelier"))
        from atelier.themes import discover as D
        it = D.IconTheme.get(REF_THEME)
        return sorted(n for n in it.names() if n.endswith(("-symbolic", "-panel")) or n in ("audio-off", "audio-on", "audio-ready"))
    except Exception:  # noqa: BLE001
        return []


def sym_glyph(name: str) -> str | None:
    base = name
    for suf in ("-symbolic", "-panel"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    if base in SYM:
        return SYM[base]
    if base.startswith("folder-") and base[7:] in EMB:
        return "folder+" + EMB[base[7:]]
    if base.startswith("system-file-manager"):
        return "pear-split"
    return None


def sym_svg(st, spec, v):
    if "+" not in spec:
        return IC.symbolic(st, spec, v)
    a, b = spec.split("+")
    full = IC.symbolic(st, a, v)
    small = IC.GL.render(b, stroke="currentColor", width={"a": 1.8, "b": 1.25, "c": 2.3}[v], cls="ColorScheme-Text", x=12.5, y=12.5, scale=0.48)
    return full.replace("</svg>", small + "</svg>")


def catalogue(theme: str) -> list[dict]:
    """Every part: key, kind, group, part, names, render(st, v, out_path) -> filename, preview type, fixed decision."""
    P = []

    def add(kind, group, part, names, fn, preview="icon", fixed=None, note="", ref=None, ext="svg"):
        P.append({"kind": kind, "group": group, "part": part, "names": names, "fn": fn, "preview": preview, "fixed": fixed,
                  "note": note, "ref": ref if ref is not None else (names[0] if kind == "icons" and names else ""), "ext": ext})

    for part, names, g, acc in APPS:
        fixed = "keep" if theme == "pear" and part in OWN_KEEP else None
        add("icons", "apps", part, names, (lambda st, v, g=g, acc=acc: IC.tile(st, g, acc)), fixed=fixed,
            note="already our own drawing (Aluminium Dark 0.1.0)" if fixed else "")
    add("icons", "apps", "launchpad", ["launchpad"], None, fixed="fallback", note=ROUND1_STOCK["launchpad"])
    for part, names, emb in FOLDERS:
        add("icons", "places", part, names, (lambda st, v, emb=emb: IC.folder(st, None if emb == "open" else emb, open_=emb == "open")))
    for part, group, names, g, acc, emb in THINGS:
        add("icons", group, part, names, (lambda st, v, g=g, acc=acc, emb=emb: IC.thing(st, g, acc, emb)))
    for part, g, acc in BADGES:
        add("icons", "actions", part, [part], (lambda st, v, g=g, acc=acc: IC.badge(st, g, acc)))
    for part, names, label, g, acc in DOCS:
        add("icons", "mimetypes", part, names, (lambda st, v, label=label, g=g, acc=acc: IC.document(st, label, g, acc)),
            note="one drawing for the group; the build stamps each type's own label" if len(names) > 1 and label else "")
    add("icons", "brand", "logo", ["start-here", "start-here-kde", "start-here-kde-plasma"], (lambda st, v: UI.logo(theme, v)), preview="strip",
        note="menu-bar logo: our pear (never the Apple or Fedora mark)")
    groups: dict[str, list[str]] = {}
    for n in symbolic_names():
        g = sym_glyph(n)
        if g:
            groups.setdefault(g, []).append(n)
    for g, names in sorted(groups.items(), key=lambda kv: kv[1][0]):
        part = names[0].replace("-symbolic", "").replace("-panel", "") + "-symbolic"
        add("icons", "symbolic", part, names, (lambda st, v, g=g: sym_svg(st, g, v)), preview="symbolic")
    add("icons", "symbolic", "tray-icons", [], None, fixed="keep",
        note="the tray's own monochrome icons (Plasma style icons/*) are Breeze's (LGPL) and follow the colour scheme: they fit, kept")
    # ---- window buttons, controls, pointers, sounds, wallpaper, Plasma
    add("decoration", "window", "buttons", ["close", "minimize", "maximize", "restore", "keepbelow"],
        (lambda st, v: UI.window_buttons(theme, v)), preview="strip", ref="close")
    add("decoration", "window", "frame", ["decoration"], (lambda st, v: UI.window_frame(theme, v)), preview="strip", ref="decoration")
    for c in UI.CONTROLS:
        add("widget", "controls", c, [c], (lambda st, v, c=c: UI.control(c, theme, v)), preview="strip", ref=c)
    for part, (names, _r) in UI.CURSORS.items():
        add("cursor", "pointers", part, names, (lambda st, v, part=part: UI.pointer(part, theme, v)), preview="strip", ref=names[0])
    for ev in SN.MOTIFS:
        add("sound", "sounds", ev, [ev], ("sound", ev), preview="sound", ext="wav", ref=ev)
    add("wallpaper", "wallpaper", "wallpaper", ["wallpaper"], (lambda st, v: UI.wallpaper(theme, v)), preview="wallpaper", ref="")
    add("lnf", "screens", "splash", ["contents/splash"], (lambda st, v: UI.splash(theme, v)), preview="wallpaper", ref="",
        note="boot splash (KSplash, part of the global theme package: inside the Store bounds)")
    add("lnf", "screens", "lock-screen", ["contents/lockscreen"], (lambda st, v: UI.lockscreen(theme, v)), preview="wallpaper", ref="",
        note="lock screen look (global theme package)")
    if theme == "cyber":
        add("effect", "animations", "window-open-close", ["kwin scripted effect"], (lambda st, v: UI.animation(theme, v)), preview="strip", ref="",
            note="storyboard of a new window animation (a scripted KWin effect, allowed on the Store); minimise/maximise follow the picked idea")
        add("plasma", "plasma", "panel-and-popups", ["widgets/panel-background", "dialogs/background", "widgets/menubaritem", "widgets/tasks"],
            (lambda st, v: UI.plasma_panel(theme, v)), preview="strip", ref="")
    else:
        add("plasma", "plasma", "plasma-style", [], None, fixed="keep",
            note="Skeuopear's Plasma style (menu bar, Dock, popups) is already our own vector drawing (Aluminium Dark 0.1.0)")
    return P


def write(theme: str, overwrite_all: bool = False):
    """Round 1: draw every part from scratch. It wipes the drafts folder, so it refuses when a manifest is already there
    (non-destructive rule, 2026-11-25) unless --overwrite-all is given; redraw single parts with `make objects` instead."""
    out = OUT[theme]
    styles = IC.STYLES[theme]
    if (out / "manifest.json").exists() and not overwrite_all:
        raise SystemExit(f"{out}/manifest.json exists: `make {theme}` would wipe every drawing and review. Redraw parts with "
                         f"`python3 -m drafts.make objects {theme} PART[:a,b]` (keeps history). Override: --overwrite-all")
    if out.exists():
        for sub in out.iterdir():
            if sub.is_dir():
                shutil.rmtree(sub)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"format": 1, "theme": theme, "title": TITLE[theme], "ref_theme": REF_THEME,
                "variants": {v: s["name"] for v, s in styles.items()}, "generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "round": 1, "parts": []}
    n = 0
    for p in catalogue(theme):
        files = {}
        if p["fn"] is not None:
            d = out / p["kind"] / p["part"]
            d.mkdir(parents=True, exist_ok=True)
            for v, st in styles.items():
                f = d / f"{v}.{p['ext']}"
                if p["fn"][0] == "sound" if isinstance(p["fn"], tuple) else False:
                    SN.make(theme, v, p["fn"][1], f)
                else:
                    f.write_text(p["fn"](st, v))
                files[v] = f.relative_to(out).as_posix()
                n += 1
        manifest["parts"].append({"key": f"{p['kind']}:{p['part']}", "kind": p["kind"], "group": p["group"], "part": p["part"],
                                  "names": p["names"], "files": files, "preview": p["preview"], "fixed": p["fixed"] or "",
                                  "note": p["note"], "ref": p["ref"]})
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
    print(f"{TITLE[theme]}: {len(manifest['parts'])} parts, {n} draft files -> {out}")


def round2(theme: str = "pear"):
    """Redraw only the parts the user marked Redo all three / Needs work that have a round-2 drawing (skeuo.round2),
    in place: other parts' files and decisions are untouched. The redrawn parts go back to To review, their round-1
    review kept under "history"; a group comment moves to "group_history" once every redo part of its group is redrawn."""
    from . import skeuo as SK
    SK.APPS.update({a[0]: a[3] for a in APPS})
    SK.DOCS.update({part: (label, g, acc) for part, _names, label, g, acc in DOCS})
    out = OUT[theme]
    man_p, rev_p = out / "manifest.json", out.parent / "selection" / "review.json"
    man, rev = json.loads(man_p.read_text()), json.loads(rev_p.read_text())
    new_round = max(2, int(man.get("round", 1)))
    items = rev.setdefault("items", {})
    done, left = [], {}
    for part in man["parts"]:
        it = items.get(part["key"], {})
        if it.get("status") not in ("redo", "improve"):
            continue
        from . import history as H
        H.snapshot(part, it, reason="round2 redraw", root=out)
        files = {}
        if it.get("status") == "improve" and SK.round2(part["part"], "a") is None:
            # Needs work on a part drawn by the round-1 code: that code was fixed in place, draw it again with it
            cat = {p["kind"] + ":" + p["part"]: p for p in catalogue(theme)}.get(part["key"])
            if cat and cat["fn"] is not None:
                for v, st in IC.STYLES[theme].items():
                    f = out / part["kind"] / part["part"] / f"{v}.{cat['ext']}"
                    if isinstance(cat["fn"], tuple):
                        SN.make(theme, v, cat["fn"][1], f)
                    else:
                        f.write_text(cat["fn"](st, v))
                    files[v] = f.relative_to(out).as_posix()
        for v in ("a", "b", "c"):
            if len(files) == 3:
                break
            svg_ = SK.round2(part["part"], v)
            if svg_ is None:
                break
            f = out / part["kind"] / part["part"] / f"{v}.svg"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(svg_)
            files[v] = f.relative_to(out).as_posix()
        if len(files) != 3:
            left[part["group"]] = left.get(part["group"], 0) + 1
            continue
        part["files"], part["round"] = files, new_round
        names = SK.VARIANTS.get(part["group"])
        part["note"] = ((f"round {new_round}: " + (", ".join(f"{k} = {n}" for k, n in names.items()) + "; " if names else "") + "redrawn after your review") + (f" — you said: {it['comment']}" if it.get("comment") else ""))
        hist = it.get("history", []) + [{k: it.get(k, "") for k in ("pick", "status", "comment", "round", "updated")}]
        if elevate:
            items[part["key"]] = dict(it, round=new_round, history=hist)
            done.append(part["key"] + ":" + ",".join(designs) + " (elevated)")
            continue
        items[part["key"]] = _back_to_review(it, new_round, hist)
        done.append(part["key"])
    for g in list(rev.get("groups", {})):
        if g not in left and any(k for k in done if any(p["key"] == k and p["group"] == g for p in man["parts"])):
            rev.setdefault("group_history", {})[g] = rev["groups"].pop(g)
    man["round"] = new_round
    man["generated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    man_p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    rev_p.write_text(json.dumps(rev, indent=1, ensure_ascii=False) + "\n")
    print(f"{TITLE[theme]} round {new_round}: redrew {len(done)} parts; still waiting for a round-2 drawing: {left or 'none'}")


def objects_round(theme: str = "pear", only: list[str] | None = None, elevate: bool = False):
    """Redraw parts that have a round-3 object module (drafts/objects/): the ones marked Redo all three / Needs work, or the
    parts named in `only`. Non-destructive (round AC, 2026-11-25): the part's current files are first kept by
    drafts.history.snapshot (drafts/icons/<part>/r<round>/ + manifest "history"), then the new round takes the usual paths.
    `only` entries may name designs, "firewall:a,b": an improve round redraws just those and leaves the others as they were
    (their files, titles and bytes untouched). The earlier review is kept under "history", the part goes back to To review;
    each design's own name goes into the part's "titles".
    elevate=True (round Answers XI2, `make objects pear --elevate part:a …`): the SAME design redrawn only to pass the quality
    gate (the user: "be careful not to change them, just elevate the standard"). History is kept as usual, but the user's
    review (pick, status, comment) stays as it was, so an approved drawing stays approved; the note says what was elevated."""
    from .objects import REGISTRY
    from . import history as H
    out = OUT[theme]
    man_p, rev_p = out / "manifest.json", out.parent / "selection" / "review.json"
    man, rev = json.loads(man_p.read_text()), json.loads(rev_p.read_text())
    items = rev.setdefault("items", {})
    want = {}
    for o in only or []:
        name, _, ds = o.partition(":")
        want[name] = [d for d in ds.split(",") if d] or None
    done = []
    for part in man["parts"]:
        mod = REGISTRY.get(part["part"]) if part["kind"] == "icons" else None
        it = items.get(part["key"], {})
        if mod is None or (only and part["part"] not in want) or (not only and it.get("status") not in ("redo", "improve")):
            continue
        designs = want.get(part["part"]) or list(mod.DESIGNS)
        bad = [d for d in designs if d not in mod.DESIGNS]
        if bad:
            raise SystemExit(f"{part['part']}: no design {', '.join(bad)} in {mod.__name__} (has {', '.join(mod.DESIGNS)})")
        svgs = {v: mod.DESIGNS[v]() for v in designs}          # draw first: a failing module leaves nothing half-written
        H.snapshot(part, it, reason=("elevate " if elevate else "redraw ") + ("all" if designs == list(mod.DESIGNS) else ",".join(designs)),
                   root=out)
        new_round = int(part.get("round", 1)) + 1
        files = dict(part.get("files") or {}) if want.get(part["part"]) else {}
        titles = dict(part.get("titles") or {}) if want.get(part["part"]) else {}
        for v, svg in svgs.items():
            f = out / part["kind"] / part["part"] / f"{v}.svg"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(svg)
            files[v] = f.relative_to(out).as_posix()
            titles[v] = mod.TITLES.get(v, v)
        part["files"], part["round"], part["titles"] = dict(sorted(files.items())), new_round, dict(sorted(titles.items()))
        if part.get("fixed") in ("todo", "keep", "fallback"):   # drawn for the first time (KDE part, or a part that kept
            part["fixed"] = ""                                   # an older drawing / the stock icon until now, IC3)
        what = (f"redrew {', '.join(designs)}; " if want.get(part["part"]) else "three different objects, drawn entirely in code — ")
        if elevate:
            what = f"{', '.join(designs)} elevated to the quality gate, same design (your review kept); "
        part["note"] = (f"{part['what']} — " if part.get("what") else "") + (f"round {new_round}: {what}"
                        + ", ".join(f"{k} = {n}" for k, n in part["titles"].items())
                        + (f" — you said: {it['comment']}" if it.get("comment") else ""))
        hist = it.get("history", []) + [{k: it.get(k, "") for k in ("pick", "status", "comment", "round", "updated")}]
        if elevate:                                   # same design, standard raised: the user's review stays as it was
            items[part["key"]] = dict(it, round=new_round, history=hist)
            done.append(part["key"] + ":" + ",".join(designs) + " (elevated)")
            continue
        items[part["key"]] = _back_to_review(it, new_round, hist)
        done.append(part["key"] + ("" if not want.get(part["part"]) else ":" + ",".join(designs)))
    man["round"] = max(int(man.get("round", 1)), max((p.get("round", 1) for p in man["parts"]), default=1))
    man["generated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    man_p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    rev_p.write_text(json.dumps(rev, indent=1, ensure_ascii=False) + "\n")
    print(f"{TITLE[theme]}: redrew {len(done)} parts as objects: {', '.join(done) or 'none'}")


def sound_round(theme: str, only: list[str]):
    """Redo named sound designs, "trash-empty:b" (round SKEUOPEAR SR: the user asked b's pitch lower). Same rules as
    objects_round: the current files go to history first, only the named designs are rewritten (others keep their bytes),
    the earlier review moves to the item's history and the part goes back to To review."""
    from . import history as H
    out = OUT[theme]
    man_p, rev_p = out / "manifest.json", out.parent / "selection" / "review.json"
    man, rev = json.loads(man_p.read_text()), json.loads(rev_p.read_text())
    items = rev.setdefault("items", {})
    want = {n: [d for d in ds.split(",") if d] for n, _, ds in (o.partition(":") for o in only)}
    done = []
    for part in man["parts"]:
        if part["kind"] != "sound" or part["part"] not in want:
            continue
        designs = want.pop(part["part"])
        if not designs or any(d not in part["files"] for d in designs):
            raise SystemExit(f"{part['part']}: name the designs to redo, one of {', '.join(part['files'])}")
        it = items.get(part["key"], {})
        H.snapshot(part, it, reason="redo " + ",".join(designs), root=out)
        new_round = int(part.get("round", 1)) + 1
        for v in designs:
            SN.make(theme, v, part["ref"], out / part["files"][v])
        part["round"] = new_round
        part["note"] = (f"round {new_round}: redid {', '.join(designs)}"
                        + (f" — you said: {it['comment']}" if it.get("comment") else ""))
        hist = it.get("history", []) + [{k: it.get(k, "") for k in ("pick", "status", "comment", "round", "updated")}]
        items[part["key"]] = _back_to_review(it, new_round, hist)
        done.append(part["key"] + ":" + ",".join(designs))
    if want:
        raise SystemExit(f"no such sound part: {', '.join(want)}")
    man["generated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    man_p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    rev_p.write_text(json.dumps(rev, indent=1, ensure_ascii=False) + "\n")
    print(f"{TITLE[theme]}: redid sounds {', '.join(done)}")


def kde_merge(theme: str = "pear"):
    """Add the KDE icon inventory (docs/kde-icon-inventory.json, made by tools/kde_inventory.py) to the manifest without
    touching any existing drawing or review: new parts arrive as fixed "todo" (Atelier: Not drawn yet) in the "kde-*"
    groups, aliases are appended to the names of the parts that already exist. Run it again after a new inventory;
    parts already merged keep their files, round and titles (only their names are refreshed)."""
    out = OUT[theme]
    inv = json.loads((out.parent / "docs/kde-icon-inventory.json").read_text())
    man_p = out / "manifest.json"
    man = json.loads(man_p.read_text())
    by_part = {p["part"]: p for p in man["parts"] if p["kind"] == "icons"}
    added = aliased = 0
    for part, names in inv["aliases"].items():
        p = by_part.get(part)
        if p is None:
            continue
        new = [n for n in names if n not in p["names"]]
        p["names"] += new
        p["kde_aliases"] = list(dict.fromkeys(p.get("kde_aliases", []) + names))   # so kde_inventory.py can tell them apart
        aliased += len(new)
    for q in inv["parts"]:
        p = by_part.get(q["part"])
        if p is not None and not p["group"].startswith("kde-"):
            raise SystemExit(f"KDE part {q['part']} clashes with an existing part in {p['group']}")
        what = q["title"] or ""
        if p is None:
            p = {"key": f"icons:{q['part']}", "kind": "icons", "group": q["group"], "part": q["part"], "names": [], "files": {},
                 "preview": "icon", "fixed": "todo", "note": "", "ref": q["ref"], "round": 0, "priority": q["priority"]}
            man["parts"].append(p)
            by_part[q["part"]] = p
            added += 1
        p["names"] = list(dict.fromkeys(p["names"] + q["names"]))
        p["what"] = what
        p["priority"] = q["priority"]
        if p.get("fixed") == "todo":
            p["note"] = (f"{what} — " if what else "") + f"KDE inventory priority {q['priority']}: not drawn yet"
    man["generated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    man_p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print(f"{TITLE[theme]}: {added} KDE parts added, {aliased} aliases appended; manifest has {len(man['parts'])} parts")


if __name__ == "__main__":
    if sys.argv[1:2] == ["kde"]:              # make kde pear
        kde_merge(*(sys.argv[2:3] or ["pear"]))
    elif sys.argv[1:2] == ["round2"]:
        round2(*(sys.argv[2:3] or ["pear"]))
    elif sys.argv[1:2] == ["sound"]:          # make sound pear trash-empty:b
        sound_round(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["objects"]:        # make objects pear [part ...]
        rest = [a for a in sys.argv[3:] if a != "--elevate"]
        objects_round(*(sys.argv[2:3] or ["pear"]), only=rest or None, elevate="--elevate" in sys.argv)
    else:
        args = [a for a in sys.argv[1:] if a != "--overwrite-all"]
        for t in (args or ["pear"]):
            write(t, overwrite_all="--overwrite-all" in sys.argv)
