#!/usr/bin/env python3
"""Point the Finder sidebar places at Skeuopear symbolic icons (review 2, R2-9), or back.

Usage: sidebar_places.py [--xbel FILE] [--revert] [--dry-run] [--with-pending]
FILE defaults to $XDG_DATA_HOME/user-places.xbel (~/.local/share/user-places.xbel), which KIO writes on first use and
Dolphin, the Open/Save dialogs and every KDE places list read. Only icons that are still KIO's default for that place are
changed (a place the user gave his own icon keeps it); --revert puts KIO's defaults back. A copy FILE.skeuopear-bak is kept
before the first change. Run it while no Dolphin/dialog is open (KIO rewrites the file from memory when it saves).
--with-pending also maps the places whose NEW drawing awaits approval (preview renders only).
Table and reasons: generators/theme/sidebar.py.
"""
import os, pathlib, re, shutil, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "generators"))
from theme import sidebar  # noqa: E402

ICON = re.compile(r'(<bookmark:icon\s+name=")([^"]*)(")')


def patch(text: str, table: dict[str, str]) -> tuple[str, list[str]]:
    changed = []

    def one(m):
        new = table.get(m.group(2))
        if not new:
            return m.group(0)
        changed.append(f"{m.group(2)} → {new}")
        return m.group(1) + new + m.group(3)
    return ICON.sub(one, text), changed


def main(argv):
    xbel = pathlib.Path(argv[argv.index("--xbel") + 1]) if "--xbel" in argv else \
        pathlib.Path(os.environ.get("XDG_DATA_HOME", pathlib.Path.home() / ".local/share")) / "user-places.xbel"
    table = sidebar.mapping(with_pending="--with-pending" in argv)
    if "--revert" in argv:
        back: dict[str, str] = {}
        for _p, olds, n, _g, _s in sidebar.PLACES:
            back.setdefault(n, olds[0])
        table = back
    if not xbel.is_file():
        print(f"{xbel}: not there yet (KIO writes it the first time a places list opens); nothing to do")
        return 0
    text = xbel.read_text()
    new, changed = patch(text, table)
    for c in changed:
        print(c)
    if not changed or "--dry-run" in argv:
        print("no change" if not changed else "dry run: file not written")
        return 0
    bak = xbel.with_name(xbel.name + ".skeuopear-bak")
    if not bak.exists():
        shutil.copy2(xbel, bak)
    tmp = xbel.with_name(xbel.name + ".tmp")
    tmp.write_text(new)
    os.replace(tmp, xbel)
    print(f"wrote {xbel} ({len(changed)} icons)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
