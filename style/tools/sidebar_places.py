#!/usr/bin/env python3
"""Point the Finder sidebar places at Skeuopear symbolic icons (review 2, R2-9), or back.

Usage: sidebar_places.py [--xbel FILE] [--revert] [--dry-run] [--with-pending]
FILE defaults to $XDG_DATA_HOME/user-places.xbel (~/.local/share/user-places.xbel), which KIO writes on first use and
Dolphin, the Open/Save dialogs and every KDE places list read. Only icons that are still KIO's default for that place are
changed (a place the user gave his own icon keeps it). Each change is recorded per bookmark (href → original icon) in
FILE.skeuopear-orig.json; --revert restores exactly those originals and touches nothing it did not change (a bookmark the
user gave a symbolic icon himself stays). A copy FILE.skeuopear-bak is kept before the first change. Run it while no Dolphin/dialog is open (KIO rewrites the file from memory when it saves).
--with-pending also maps the places whose NEW drawing awaits approval (preview renders only).
Table and reasons: generators/theme/sidebar.py.
"""
import json, os, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
# In the image (R3F) this file lies in /usr/share/skeuopear/ beside sidebar-places.json, written by generators/image_build.py
# from the same table; in the repo the table is imported from generators/theme/sidebar.py.
TABLE = HERE / "sidebar-places.json"


def tables(with_pending: bool) -> tuple[dict[str, str], dict[str, str]]:
    """(KDE default icon → sidebar icon, sidebar icon → KIO's first default: the no-record revert)."""
    if TABLE.is_file():
        t = json.loads(TABLE.read_text())
        return (t["mapping_with_pending"] if with_pending else t["mapping"]), t["back"]
    sys.path.insert(0, str(HERE.parents[1] / "generators"))
    from theme import sidebar
    return sidebar.mapping(with_pending=with_pending), sidebar.back()

ICON = re.compile(r'(<bookmark:icon\s+name=")([^"]*)(")')
BOOKMARK = re.compile(r'<bookmark\s[^>]*?href="([^"]*)".*?</bookmark>', re.S)


def patch(text: str, table: dict[str, str], record: dict[str, str] | None = None,
          revert: bool = False) -> tuple[str, list[str]]:
    """Forward: replace icons found in table, noting href → original in record (first original wins).
    revert with a record: only bookmarks listed there whose icon is still the one we set go back to the original."""
    changed = []

    def in_bookmark(bm):
        href = bm.group(1)

        def one(m):
            cur = m.group(2)
            if revert and record is not None:
                if href not in record or table.get(record[href]) != cur:
                    return m.group(0)
                new = record[href]
            else:
                new = table.get(cur)
                if not new:
                    return m.group(0)
                if record is not None:
                    record.setdefault(href, cur)
            changed.append(f"{cur} → {new}")
            return m.group(1) + new + m.group(3)
        return ICON.sub(one, bm.group(0))
    return BOOKMARK.sub(in_bookmark, text), changed


def main(argv):
    xbel = pathlib.Path(argv[argv.index("--xbel") + 1]) if "--xbel" in argv else \
        pathlib.Path(os.environ.get("XDG_DATA_HOME", pathlib.Path.home() / ".local/share")) / "user-places.xbel"
    revert = "--revert" in argv
    table, back = tables(with_pending=revert or "--with-pending" in argv)  # revert also undoes pending-preview runs
    if not xbel.is_file():
        print(f"{xbel}: not there yet (KIO writes it the first time a places list opens); nothing to do")
        return 0
    rec_f = xbel.with_name(xbel.name + ".skeuopear-orig.json")
    record = json.loads(rec_f.read_text()) if rec_f.is_file() else None
    text = xbel.read_text()
    if revert and record is None:
        # no record file (patched before records existed): fall back to KIO's first default per symbolic name
        new, changed = patch(text, back)
    else:
        record = record if record is not None else {}
        new, changed = patch(text, table, record, revert)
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
    if revert:
        record = {}  # reverted (or left alone because the user changed it since): forgotten; an empty record also
                     # keeps a 2nd --revert from falling back to the name table
    rtmp = rec_f.with_name(rec_f.name + ".tmp")
    rtmp.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    os.replace(rtmp, rec_f)
    print(f"wrote {xbel} ({len(changed)} icons)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
