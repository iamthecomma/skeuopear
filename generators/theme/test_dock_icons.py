#!/usr/bin/env python3
"""Guard (round SKEUOPEAR ST, 2026-12-02): every icon the Dock's own widgets ask for comes from the built Skeuopear theme.

Bugs it stops returning:
  * icons.py wrote Context=Apps (apps/scalable) and Context=Preferences: KIconLoader drops a folder whose Context it does
    not know, so EVERY approved Skeuopear app and settings icon fell through to Papirus, and the Dock's Launchpad tile
    showed '?' (no 'launchpad' anywhere else). A plain "the file exists in build/" check passed while this was live:
    that is why part 2 RESOLVES each name the way KDE does instead of looking for files.
  * the Dock's Trash drew Apple PNGs by file path under every theme (fixed in fedora-mac-desktop; its own guard,
    dock/check_widget_art.py, stops the file path; this one checks the names it now asks for are ours).

  1. every section of build/icons/Skeuopear/index.theme has a Context KIconLoader knows (icons.KDE_CONTEXTS), and
     icons.section() refuses a folder with no Context (a new folder kind must be given one, never guessed);
  2. for each Dock widget of fedora-mac-desktop (its dockIcons literals, read with dock/check_widget_art.dock_icons()):
     the first name of every chain, resolved by kiconfinder6 with Skeuopear as the only installed theme of the home
     folder, gives a file under build/icons/Skeuopear (KIconLoader shortens a name dash by dash inside the active theme
     before it tries the inherited ones, so 'user-trash-dock' -> Skeuopear's user-trash). Missing kiconfinder6, a
     missing fedora-mac-desktop checkout or a widget repo without check_widget_art.py = FAIL, never a skip.

    python3 tools/build.py && python3 tools/theme/test_dock_icons.py     exit 0 clean, 1 a failure (each named)
"""
import configparser, importlib.util, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
from theme import core                     # noqa: E402
from theme.parts import icons              # noqa: E402

THEME = ROOT / "build/icons/Skeuopear"
fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
    if not cond:
        fails.append(name)


def contexts():
    idx = THEME / "index.theme"
    if not idx.is_file():
        check("built theme present", False, f"{idx} missing: run tools/build.py first")
        return
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(idx)
    dirs = cp["Icon Theme"]["Directories"].split(",")
    bad = [f"{d}: Context={cp[d].get('Context')}" for d in dirs if cp[d].get("Context") not in icons.KDE_CONTEXTS]
    check(f"1a. all {len(dirs)} icon folders carry a Context KIconLoader knows", not bad, "; ".join(bad[:6]))
    try:
        icons.section("nosuchcontext/scalable")
        check("1b. section() refuses a folder with no Context", False, "it returned a section")
    except ValueError:
        check("1b. section() refuses a folder with no Context", True)


def widget_icons() -> dict:
    try:
        fmd = core.sibling("fedora-mac-desktop")
    except core.SourceError as e:
        check("2. fedora-mac-desktop checkout", False, str(e))
        return {}
    guard = fmd / "dock/check_widget_art.py"
    if not guard.is_file():
        check("2. fedora-mac-desktop dock/check_widget_art.py", False, f"{guard} missing (Dock widgets name no icons)")
        return {}
    spec = importlib.util.spec_from_file_location("check_widget_art", guard)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    found = mod.dock_icons(fmd)
    missing = sorted(set(mod.widgets(fmd)) - set(found))
    check("2. every Dock widget declares its dockIcons", not missing, ", ".join(missing))
    return found


def resolves(chains: dict):
    exe = shutil.which("kiconfinder6")
    if not exe:
        check("2. kiconfinder6 present (resolves names as KDE does)", False, "install kf6-kiconthemes")
        return
    if not THEME.is_dir():
        return
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "data/icons").mkdir(parents=True)
        (t / "data/icons/Skeuopear").symlink_to(THEME)
        (t / "cfg").mkdir()
        (t / "cfg/kdeglobals").write_text("[Icons]\nTheme=Skeuopear\n")
        env = {k: v for k, v in os.environ.items() if k != "DBUS_SESSION_BUS_ADDRESS"}
        env.update(XDG_DATA_HOME=str(t / "data"), XDG_DATA_DIRS="/usr/share", XDG_CONFIG_HOME=str(t / "cfg"),
                   XDG_CACHE_HOME=str(t / "cache"), QT_QPA_PLATFORM="offscreen")
        for w, keys in sorted(chains.items()):
            for key, chain in sorted(keys.items()):
                got = subprocess.run([exe, chain[0]], env=env, capture_output=True, text=True).stdout.strip()
                ours = bool(got) and Path(got).resolve().is_relative_to(THEME.resolve())
                check(f"2. {w} '{key}': {chain[0]} -> Skeuopear", ours,
                      f"KDE answers {got or 'nothing'!r}" + (" (another theme)" if got and not ours else ""))


def main() -> int:
    contexts()
    resolves(widget_icons())
    print("FAILED: " + ", ".join(fails) if fails else "all passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
