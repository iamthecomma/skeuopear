#!/usr/bin/env python3
"""sidebar_places.py: idempotent, exact revert, leaves the user's own icons alone (RVD review). Run: python3 THIS"""
import pathlib, subprocess, sys, tempfile

T = pathlib.Path(__file__).resolve().parents[2] / "tools/sidebar_places.py"


def bm(href, icon):
    return (f'<bookmark href="{href}"><title>x</title><info><metadata owner="http://freedesktop.org">'
            f'<bookmark:icon name="{icon}"/></metadata></info></bookmark>\n')


XBEL = ('<?xml version="1.0" encoding="UTF-8"?>\n<xbel xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks">\n'
        + bm("file:///h", "user-home") + bm("file:///h/Desktop", "user-desktop") + bm("file:///h/Music", "folder-music")
        + bm("file:///h/Downloads", "folder-download") + bm("remote:/", "network-workgroup") + bm("trash:/", "user-trash")
        + bm("recentlyused:/locations", "folder-open-recent")
        + bm("file:///h/Songs", "audio-x-generic-symbolic") + bm("file:///h/Work", "folder") + "</xbel>\n")


def run(f, *a):
    return subprocess.run([sys.executable, str(T), "--xbel", str(f), *a], capture_output=True, text=True, check=True).stdout


def main():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "user-places.xbel"
        f.write_text(XBEL)
        run(f, "--dry-run"); bad += [] if f.read_text() == XBEL else ["dry-run wrote"]
        run(f); first = f.read_text()
        if "folder-music" in first or 'name="user-home"' in first: bad.append("not patched")
        if 'name="folder-open-recent-symbolic"' not in first: bad.append("Recent Locations (pin-clock, approved R4-1) not mapped")
        if "no change" not in run(f): bad.append("2nd run not idempotent")
        run(f, "--revert"); bad += [] if f.read_text() == XBEL else ["revert not byte-identical"]
        run(f, "--revert"); bad += [] if f.read_text() == XBEL else ["2nd revert changed the file"]
        run(f, "--with-pending"); run(f, "--revert"); bad += [] if f.read_text() == XBEL else ["pending revert"]
        run(f); f.write_text(f.read_text().replace("user-home-symbolic", "go-home")); run(f, "--revert")
        if 'name="go-home"' not in f.read_text(): bad.append("revert overwrote a later user change")
    print("sidebar_places:", "OK" if not bad else "FAIL " + "; ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
