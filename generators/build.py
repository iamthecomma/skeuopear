#!/usr/bin/env python3
"""Build "Skeuopear" (was "Pearluminium", "Pear Aluminium", before that "Aluminium Dark"): the open, publishable global theme.

Purpose: generate every theme file from ONE source, design/tokens.json, plus the drafts the user approved in Atelier
  (selection/review.json), check the result for Apple art, and (only when asked) copy it into the user's folders.
Owner: round SKEUOPEAR (aluminium-theme). Holds: the theme's identity (id, name, version, authors) and the install list.
Invariants: a missing token or an approved pick with no file stops the build (no defaults, no skips); nothing outside
  build/ is touched without --install / --uninstall; --install never APPLIES the theme (the user picks it in System Settings).
Never: hand-edited colours in a theme file; Apple art (skeuo-library's checker must pass, --strict).
Extend by: a module in tools/theme/parts/ (contract in parts/__init__.py); build.py itself does not change.
Tested by: tools/theme/test_core.py, test_fresh.py, test_kvantum.py, test_dock_icons.py (after a build); test_repro.py (two builds
  byte-identical); test_art_allow.py (ATELIER-ART-ALLOW.txt = the committed art the build reads); the checker; nested-KWin
  shots (round SKEUOPEAR SD).

    tools/build.py              build into build/ and run the Apple-art checker (nothing outside the repo is touched)
    tools/build.py --install    also copy into ~/.local/share and ~/.config (System Settings > Global Themes; NOT applied)
    tools/build.py --uninstall  remove the installed copies (and the earlier ids' copies the desktop no longer uses)
"""
from __future__ import annotations
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from theme.core import Ctx, Tokens, Picks, TokenError, PickError   # noqa: E402
from theme.parts import all_parts                                   # noqa: E402

BUILD = ROOT / "build"
HOME = Path.home()
CHECKER = HOME / "Claude/Software Projects/skeuo-library/tools/check_no_apple_assets.py"

ID, NAME = "Skeuopear", "Skeuopear"   # renamed 2026-12-01 (user: "the first version of Pearluminium, RENAMED Skeuopear")
OLD_IDS = ["Pearluminium", "PearAluminium", "AluminiumDark"]  # earlier ids; removed on --install / --uninstall unless still in use
DESC = "Graphite aluminium desktop: top menu bar, side Dock, popups with brushed-metal bars. Made by Claude Opus 5.5 and Rogério de Almeida Lima"
VERSION = "0.5.0"
LICENSE = "GPL-3.0-or-later"          # user, 2026-11-12: "people can use and mod this freely"
AUTHORS = [{"Name": "Claude Opus 5.5"}, {"Name": "Rogério de Almeida Lima"}]   # user, 2026-11-12: Claude first
MANIFEST = "installed.json"           # build/installed.json: what --install copies where (also what --uninstall removes)


def dest(rel: str) -> Path:
    return HOME / ".config" / rel[len("_config/"):] if rel.startswith("_config/") else HOME / ".local/share" / rel


def old_paths(old: str) -> list[Path]:
    return [HOME / ".local/share/color-schemes" / f"{old}.colors", HOME / ".local/share/plasma/desktoptheme" / old,
            HOME / ".local/share/icons" / old, HOME / ".local/share/plasma/look-and-feel" / old]


def old_ids_in_use() -> set[str]:
    """Earlier ids the desktop still points at: their installed copies must stay, or the running desktop loses its theme."""
    keys = [("kdeglobals", "KDE", "LookAndFeelPackage"), ("kdeglobals", "General", "ColorScheme"),
            ("kdeglobals", "Icons", "Theme"), ("plasmarc", "Theme", "name")]
    used = set()
    for f, g, k in keys:
        try:
            v = subprocess.run(["kreadconfig6", "--file", f, "--group", g, "--key", k],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            continue
        used |= {o for o in OLD_IDS if v == o}
    return used


def remove(p: Path):
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)


def build() -> tuple[int, list[str], Ctx | None]:
    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir()
    ctx = Ctx(root=ROOT, build=BUILD, T=Tokens(ROOT / "design/tokens.json"), picks=Picks(ROOT), id=ID, name=NAME, desc=DESC,
              version=VERSION, license=LICENSE, authors=AUTHORS)
    made = []
    try:
        for part in all_parts():
            rels = part.build(ctx)
            print(f"  {part.__name__.rsplit('.', 1)[-1]:10} {part.PURPOSE}")
            made += rels
    except (TokenError, PickError) as e:
        print(f"build stopped: {e}", file=sys.stderr)
        return 1, [], None
    for p in BUILD.rglob("*"):
        if p.name.startswith("!!APPLE"):
            print(f"Apple marker found in the build: {p}", file=sys.stderr)
            return 1, [], None
    if subprocess.run([sys.executable, str(CHECKER), "--strict", str(BUILD), str(ROOT / "art")]).returncode != 0:
        print("Apple art found: nothing installed.", file=sys.stderr)
        return 1, [], None
    (BUILD / MANIFEST).write_text(json.dumps({"id": ID, "version": VERSION, "paths": made}, indent=1) + "\n")
    for n in ctx.notes:
        print("  note:", n)
    print(f"built {BUILD}")
    return 0, made, ctx


def main(argv):
    install, uninstall = "--install" in argv, "--uninstall" in argv
    busy = old_ids_in_use() if (install or uninstall) else set()
    for o in sorted(busy):
        print(f"kept the old {o} copies: the desktop still uses them (pick {NAME} in System Settings, then --install again)",
              file=sys.stderr)
    if install or uninstall:
        for old in OLD_IDS:                 # the theme's earlier names: never leave two copies installed
            if old not in busy:
                for p in old_paths(old):
                    remove(p)
    if uninstall:
        m = BUILD / MANIFEST
        rels = json.loads(m.read_text())["paths"] if m.exists() else []
        if not rels:
            print("no build/installed.json: run tools/build.py first, so the uninstall knows what was installed", file=sys.stderr)
            return 1
        for rel in rels:
            remove(dest(rel))
        print("removed:", ", ".join(str(dest(r)) for r in rels))
        return 0
    rc, made, ctx = build()
    if rc or not install:
        return rc
    for rel in made:
        src, dst = BUILD / rel, dest(rel)
        remove(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree(src, dst, symlinks=True) if src.is_dir() else shutil.copy2(src, dst))
        print("  installed", dst)
    subprocess.run(["gtk-update-icon-cache", "-f", "-q", str(dest(f"icons/{ID}"))], check=False)
    print(f"installed, NOT applied: pick {NAME} in System Settings > Colours & Themes > Global Theme.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
