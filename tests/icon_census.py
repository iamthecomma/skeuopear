#!/usr/bin/env python3
"""Icon census (RVL): which theme answers the icon names the shell asks for, as a NEW user (KIconLoader via kiconfinder6).
Run inside the image as the test user (fresh HOME, QT_QPA_PLATFORM=offscreen). Prints JSON: per area the count of names
Skeuopear answers, Breeze answers (fallback), other (hicolor/pixmaps) and none, plus the fallback names.
Areas (name sources, all read from the image itself):
  launchpad  Icon= of every visible .desktop in /usr/share/applications (Launchpad and the Dock show these)
  dolphin    Dolphin's own toolbar/menu/places icon names (list below) + XDG user folders
  mime       icon of every type in /usr/share/mime/types (type-with-dash) and its generic-icon (Dolphin's file icons)
  mime_common  the mime icons of the types a fresh home is likely to hold (list below)
  topbar     Icon of every Plasma applet (metadata.json) + the tray's status names (network, battery, volume, ...)
Not a guess at what a given session shows: names only, each resolved once, sizes not compared."""
import configparser, json, os, subprocess, sys
from pathlib import Path

DOLPHIN = """go-previous go-next go-up go-home view-list-icons view-list-details view-list-tree view-split-left-right
edit-find application-menu view-preview view-hidden configure edit-copy edit-cut edit-paste edit-delete edit-undo
edit-rename folder-new document-new list-add tab-new tab-close window-close zoom-in zoom-out view-refresh
user-home user-desktop user-trash user-trash-full folder folder-documents folder-download folder-music folder-pictures
folder-videos folder-templates folder-publicshare folder-open network-workgroup document-open-recent drive-harddisk
drive-removable-media media-optical media-flash tag system-search utilities-terminal dialog-information
dialog-warning dialog-error emblem-symbolic-link emblem-locked emblem-readonly emblem-favorite""".split()
MIME_COMMON = """inode/directory text/plain text/html text/markdown text/x-python application/pdf application/zip
application/x-tar application/gzip application/x-iso9660-image image/png image/jpeg image/svg+xml image/gif video/mp4
video/x-matroska audio/mpeg audio/flac audio/x-wav application/vnd.oasis.opendocument.text
application/vnd.oasis.opendocument.spreadsheet application/vnd.oasis.opendocument.presentation application/x-shellscript
application/x-executable application/json application/xml text/x-csrc application/x-desktop application/octet-stream
application/msword application/vnd.openxmlformats-officedocument.wordprocessingml.document""".split()
TRAY = """network-wireless-signal-excellent network-wireless-signal-good network-wireless-signal-ok network-wireless-signal-weak
network-wireless-offline network-wired network-wired-activated network-offline network-vpn battery-100 battery-080
battery-060 battery-040 battery-020 battery-010 battery-100-charging battery-full ac-adapter audio-volume-high
audio-volume-medium audio-volume-low audio-volume-muted audio-headphones bluetooth bluetooth-active bluetooth-disabled
notifications notifications-disabled preferences-desktop-notification-bell input-keyboard input-mouse system-shutdown
system-reboot system-log-out system-lock-screen system-suspend system-switch-user""".split()


def desktop_icons():
    out = set()
    for f in Path("/usr/share/applications").glob("*.desktop"):
        cp = configparser.RawConfigParser(strict=False, interpolation=None)
        try:
            cp.read(f, encoding="utf-8")
            d = cp["Desktop Entry"]
        except Exception:
            continue
        if d.get("NoDisplay", "").lower() == "true" or d.get("Hidden", "").lower() == "true" or not d.get("Icon"):
            continue
        if d.get("OnlyShowIn") and "KDE" not in d.get("OnlyShowIn"):
            continue
        if not d["Icon"].startswith("/"):
            out.add(d["Icon"])
    return out


def mime_icons(types=None):
    generic = {}
    g = Path("/usr/share/mime/generic-icons")
    if g.exists():
        for ln in g.read_text().splitlines():
            if ":" in ln:
                t, i = ln.split(":", 1)
                generic[t] = i
    if types is None:
        types = Path("/usr/share/mime/types").read_text().split()
    # what KIO/Dolphin shows: the type's own icon if the theme has it, else the generic one: ask both
    return {t: (t.replace("/", "-"), generic.get(t) or (t.split("/")[0] + "-x-generic")) for t in types}


def applet_icons():
    out = set()
    for m in Path("/usr/share/plasma/plasmoids").glob("*/metadata.json"):
        try:
            i = json.loads(m.read_text()).get("KPlugin", {}).get("Icon")
        except Exception:
            continue
        if i and not i.startswith("/"):
            out.add(i)
    return out


CACHE = {}


def where(name):
    if name not in CACHE:
        p = subprocess.run(["kiconfinder6", name], capture_output=True, text=True,
                           env={**os.environ, "QT_QPA_PLATFORM": "offscreen"}).stdout.strip()
        CACHE[name] = ("ours" if "/icons/Skeuopear/" in p else "breeze" if "/icons/breeze" in p
                       else "none" if not p else "other")
    return CACHE[name]


def tally(names):
    res = {"ours": 0, "breeze": 0, "other": 0, "none": 0}
    fb = []
    for n in sorted(names):
        w = where(n)
        res[w] += 1
        if w == "breeze":
            fb.append(n)
    res["total"] = len(names)
    res["breeze_names"] = fb
    return res


def tally_mime(m):
    res = {"ours": 0, "breeze": 0, "other": 0, "none": 0}
    fb = []
    for t, (own, gen) in sorted(m.items()):
        a = where(own)   # KIO: the type's own name first (ours, then Breeze); missing there -> the generic name
        w = a if a in ("ours", "breeze") else where(gen)
        res[w] += 1
        if w == "breeze":
            fb.append(own)
    res["total"] = len(m)
    res["breeze_names"] = fb
    return res


xdg = [f"folder-{x}" for x in ("documents", "download", "music", "pictures", "videos", "templates", "publicshare")]
out = {
    "launchpad": tally(desktop_icons()),
    "dolphin": tally(set(DOLPHIN) | set(xdg)),
    "mime_common": tally_mime(mime_icons(MIME_COMMON)),
    "mime": tally_mime(mime_icons()),
    "topbar": tally(applet_icons() | set(TRAY)),
}
print(json.dumps(out, indent=1))
