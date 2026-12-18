#!/usr/bin/env python3
"""Build the theme parts that ship in the system image into a root tree (usr/share/..., etc/xdg/...).
Purpose: the image's Containerfile runs this at build time; nothing is written into any home folder. A part's files go
  to usr/share/<rel>; the defaults it declares (ctx.defaults) become /etc/xdg/<file> keys, so a fresh user gets them
  with an empty ~/.config. Also writes usr/share/skeuopear/defaults.json: what the fresh-user test expects to read.
Invariants: only parts in IMAGE_PARTS run (NOT_YET says what the others still need); picks are read from the
  vendored approved picks (vendor/picks, vendor/refresh.py), never from a private checkout; a missing token or an approved
  pick with no file stops the build; output is byte-identical for the same inputs.
Icons (parts icons + icon_raster, R2N): theme "Skeuopear" in /usr/share/icons, kdeglobals [Icons] Theme=Skeuopear
  for new users; PNG at the standard sizes + @2x beside the SVGs, symbolic icons SVG only.
Look-and-feel (part lnf, runs last): the Skeuopear global theme package, also the DEFAULT one (kdeglobals [KDE]
  LookAndFeelPackage), so plasmashell builds a NEW user's desktop from its contents/layouts script (top bar, no stock
  panel; the Dock, desktop icons and Spotlight are user units that start only for that layout: shell/session/). An
  existing user's panels are never touched (Plasma runs a layout script only when the user has no layout yet).
Repo data, installed by RULE (a later branch that adds a file in one of these places ships with no image edit):
  <any>/data/xdg/<path>             INI fragment merged into /etc/xdg/<path> (checked key by key by tests/fresh_user.py);
                                    fragments override generated parts; two fragments setting one key differently = error
  <any>/data/kconf_update/*         /usr/share/kconf_update/ (KDE's per-account migration: kded6 runs each .upd once per
                                    account at its next login; ANIM1 skeuopear-motion-rivals drops stale stock-rival keys)
  style/data/*.colors               /usr/share/color-schemes/ (kdeglobals' ColorScheme gets that scheme's colour groups)
  style/data/konsole/               *.profile, *.colorscheme -> /usr/share/konsole/; konsolerc -> merged into /etc/xdg
                                    ("Skeuopear Musgo" green = DefaultProfile: his Live comment 2026-12-18 04:30, STYLE1; graphite Skeuopear = optional)
  style/data/fontconfig/*.conf      /etc/fonts/conf.d/
  style/tools/gen_dolphin.py        run against the base's /usr/bin/dolphin: top-level INI files (dolphinrc, kdeglobals
                                    ...) merged into /etc/xdg, kxmlgui5/ -> /usr/share/kxmlgui5/ (skipped, and said
                                    so in defaults.json, where there is no dolphin: local runs outside the image)
  kwin/{effects,scripts}/<x>/       packages with metadata.json -> /usr/share/kwin/{effects,scripts}/<Id>
  style/tools/sidebar_places.py     -> /usr/share/skeuopear/ + sidebar-places.json (generators/theme/sidebar.py's table):
                                    a new account's first user-places.xbel gets the symbolic places (R3F; image/rootfs)
  gtk/titlebuttons/*.css            -> /usr/share/skeuopear/gtk/ (GTK title-bar layer, INTEG1)
  plasma/battery-b-undo.sh          -> /usr/share/skeuopear/ (removes the top-bar battery B for one account, R1C12)
  (generated) login screen          /usr/lib/plasmalogin/plasmalogin.conf.d/50-skeuopear.conf from the lock-screen defaults (GREET1)
    python3 generators/image_build.py --out <root dir>
"""
from __future__ import annotations
import argparse, configparser, importlib, io, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generators"))
from theme.core import Ctx, Picks, Tokens   # noqa: E402

ID = NAME = "Skeuopear"
# icons (R2N): the 339 approved drawings + our own top-bar glyph, vendored (vendor/picks, vendor/glyphs) and art-checked,
# after tray_placeholders (same icons/<id> folder: approved drawings win, the grey placeholders stay for the rest);
# icon_raster renders every scalable icon to PNG 16-256 px, 1x and @2x; Breeze dark stays the only fallback (Inherits);
# battery_bar (R3G) is no longer built: battery B reverted (user 2026-12-18), the tray's stock battery shows our icons
IMAGE_PARTS = ["colors", "plasma", "tray_placeholders", "cursors", "sounds", "wallpaper", "icons", "icon_raster", "lnf"]
NOT_YET = {   # part -> what it still needs before it can run in public CI
    "aurorae": "replaced by frame/", "kvantum": "replaced by style/",
}
PICKS = ROOT / "generators/vendor/picks"
LNF_ONLY = {"Desktop", "Wallpaper"}   # ctx.defaults heads that only the look-and-feel package reads


def ini(text: str) -> dict[str, dict[str, str]]:
    cp = configparser.ConfigParser(interpolation=None, strict=False, comment_prefixes=("#", ";"), empty_lines_in_values=False)
    cp.optionxform = str
    cp.read_string(text)
    return {g: dict(cp[g]) for g in cp.sections()}


def install_data(out: Path, share: Path, made: list[str], frags: list[tuple[str, str, dict]], notes: list[str]) -> None:
    """The repo data rules of the docstring. frags gets (source, /etc/xdg file, groups) for every INI fragment."""
    def put(src: Path, rel: str, base: Path = share) -> None:
        dst = base / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
        if base == share:
            made.append(rel)
    for d in sorted(ROOT.glob("**/data/xdg")):
        for f in sorted(q for q in d.rglob("*") if q.is_file()):
            if ".git" not in f.parts:
                frags.append((str(f.relative_to(ROOT)), str(f.relative_to(d)), ini(f.read_text())))
    for f in sorted(ROOT.glob("**/data/kconf_update/*")):
        if f.is_file() and ".git" not in f.parts:
            put(f, f"kconf_update/{f.name}")
    for f in sorted((ROOT / "style/data").glob("*.colors")):
        put(f, f"color-schemes/{f.name}")
    for f in sorted((ROOT / "style/data/konsole").glob("*")):
        if f.suffix in (".profile", ".colorscheme"):
            put(f, f"konsole/{f.name}")
        elif f.name.endswith("rc"):
            frags.append((str(f.relative_to(ROOT)), f.name, ini(f.read_text())))
    for f in sorted((ROOT / "style/data/fontconfig").glob("*.conf")):
        put(f, f"fonts/conf.d/{f.name}", out / "etc")
        notes.append(f"fontconfig: /etc/fonts/conf.d/{f.name}")
    # Finder sidebar places for NEW users (R3F): the tool + its table; image/rootfs's user unit skeuopear-new-user-places
    # runs it once on the account's first user-places.xbel (only accounts made from /etc/skel carry its marker)
    from theme import sidebar
    put(ROOT / "style/tools/sidebar_places.py", "skeuopear/sidebar_places.py")
    (share / "skeuopear").mkdir(parents=True, exist_ok=True)
    (share / "skeuopear/sidebar-places.json").write_text(json.dumps(sidebar.table_json(), indent=1, sort_keys=True) + "\n")
    made.append("skeuopear/sidebar-places.json")
    # GTK title-bar layer (INTEG1): gtk/titlebuttons/gtk-{3,4}.0.css, copied per account by image/rootfs's gtk4-assets unit
    for f in sorted((ROOT / "gtk/titlebuttons").glob("*.css")):
        put(f, f"skeuopear/gtk/{f.name}")
    # battery B undo (R1C12): per account, run in the user's Plasma session (plasma/README.md)
    put(ROOT / "plasma/battery-b-undo.sh", "skeuopear/battery-b-undo.sh")
    # ...and the same undo + our clock (CAL1) once for every EXISTING account: NOT as Plasma update scripts any more (BOOT1
    # 2026-12-18: an update script that removes a widget runs inside plasmashell's startup and leaves its panel never ready
    # -> no menu bar, no desktop icons). image/rootfs/usr/libexec/skeuopear/pre-shell-layout does both on the layout file
    # before plasmashell starts, and puts KEEP1's Keep in Dock bridge after Kickoff
    # (ExecStartPre, plasma-plasmashell.service.d/40-skeuopear-pre-shell-layout.conf).
    dolphin = Path("/usr/bin/dolphin")
    if dolphin.exists():
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([sys.executable, "-I", str(ROOT / "style/tools/gen_dolphin.py"), td, "--dolphin", str(dolphin)],
                           check=True, stdout=subprocess.DEVNULL)
            for f in sorted(Path(td).iterdir()):
                if f.is_dir():
                    for g in sorted(q for q in f.rglob("*") if q.is_file()):
                        put(g, str(g.relative_to(td)))
                else:
                    frags.append((f"gen_dolphin:{f.name}", f.name, ini(f.read_text())))
    else:
        notes.append("gen_dolphin skipped: no /usr/bin/dolphin (not built in the base image)")
    for kind in ("effects", "scripts"):
        for m in sorted((ROOT / "kwin" / kind).glob("*/metadata.json")):
            if (m.parent / "CMakeLists.txt").exists():  # C++ plugin (skeuopear_maximise): built via image/components.txt (RVJ)
                continue
            pid = json.loads(m.read_text())["KPlugin"]["Id"]
            put(m.parent, f"kwin/{kind}/{pid}")


def build(out: Path) -> dict:
    share = out / "usr/share"
    frags: list[tuple[str, str, dict]] = []
    notes: list[str] = []
    made: list[str] = []
    install_data(out, share, made, frags, notes)
    with tempfile.TemporaryDirectory() as td:
        ctx = Ctx(root=ROOT, build=Path(td), T=Tokens(ROOT / "design/tokens.json"), picks=Picks(PICKS), id=ID, name=NAME,
                  desc="Skeuopear", version="0", license="GPL-3.0-or-later", authors=[])
        ctx.fragments = frags     # lnf puts the fragments' look keys (style, colours, frame) in the global theme too
        built: list[str] = []
        for name in IMAGE_PARTS:
            parts_made = importlib.import_module(f"theme.parts.{name}").build(ctx)
            for rel in parts_made:
                if rel.startswith("_config/"):
                    raise SystemExit(f"{rel}: a part wrote user config; image parts declare ctx.defaults instead")
            built += parts_made
        made += built
        # copied only after the LAST part: a later part may add to an earlier one's folder (icon_raster writes the PNGs
        # into icons/<id>; until R2N each folder was copied right after its own part, so the image got the SVGs only)
        for rel in dict.fromkeys(built):   # a folder two parts wrote (icons/<id>: tray_placeholders, icons) once
            src, dst = Path(td) / rel, share / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():   # cp -a keeps symlinks AND hard links (icon_raster's same-size twins); copytree splits them
                subprocess.run(["cp", "-a", "--no-target-directory", str(src), str(dst)], check=True)
            else:
                shutil.copy2(src, dst)
        notes += ctx.notes
    expected: dict[str, dict[str, dict[str, str]]] = {}
    for where, keys in ctx.defaults:
        m = re.fullmatch(r"\[([^\]]+)\]\[(.+)\]", where)
        if not m or m[1] in LNF_ONLY:   # global-theme-only keys (the lnf package's contents/defaults), no /etc/xdg file
            continue
        expected.setdefault(m[1], {}).setdefault(m[2], {}).update({k: str(v) for k, v in keys.items()})
    owner: dict[tuple[str, str, str], tuple[str, str]] = {}
    for src, fname, groups in frags:   # fragments override generated parts; fragment vs fragment must agree
        for g, keys in groups.items():
            for k, v in keys.items():
                prev = owner.get((fname, g, k))
                if prev and prev[1] != v:
                    raise SystemExit(f"/etc/xdg/{fname} [{g}] {k}: {prev[0]} says {prev[1]!r}, {src} says {v!r}")
                owner[(fname, g, k)] = (src, v)
                expected.setdefault(fname, {}).setdefault(g, {})[k] = v
    scheme = expected.get("kdeglobals", {}).get("General", {}).get("ColorScheme")
    if scheme:   # apps read colours from kdeglobals' colour groups, not from the scheme's name: copy them in
        cp = configparser.ConfigParser(interpolation=None, strict=False); cp.optionxform = str
        cp.read_string((share / f"color-schemes/{scheme}.colors").read_text())
        for g in cp.sections():
            if g.startswith("Colors:") or g in ("WM",):
                expected["kdeglobals"].setdefault(g, {}).update(dict(cp[g]))
    for fname, groups in expected.items():
        cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str
        for g, keys in groups.items():
            cp[g] = keys
        buf = io.StringIO(); cp.write(buf, space_around_delimiters=False)
        f = out / "etc/xdg" / fname
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"# Skeuopear system defaults (generators/image_build.py). Users override in ~/.config/{fname}.\n"
                     + buf.getvalue())
    notes.append(login_screen(out, expected))
    man = share / "skeuopear/defaults.json"
    man.parent.mkdir(parents=True, exist_ok=True)
    man.write_text(json.dumps({"files": sorted(made), "defaults": expected, "notes": notes}, indent=1, sort_keys=True) + "\n")
    return {"files": made, "defaults": expected, "notes": notes}


LOGIN_DROPIN = "usr/lib/plasmalogin/plasmalogin.conf.d/50-skeuopear.conf"


def login_screen(out: Path, expected: dict) -> str:
    """GREET1: the login screen (plasmalogin 6.8 greeter) looks like the lock screen, for every account.
    The greeter's QML is compiled into /usr/libexec/plasma-login-greeter (no theme/LnF key, no package to swap); what it
    reads is plasmalogin's own config: [Greeter] WallpaperPluginId, ShowClock and the wallpaper plugin's group. Fedora's
    kde-settings-plasmalogin ships /usr/lib/plasmalogin/defaults.conf with the Fedora wallpaper; files in
    /usr/lib/plasmalogin/plasmalogin.conf.d/ are layered after it and win (measured in a nested KWin: the stock wallpaper
    process drew Fedora's, with this file it drew ours). /etc/plasmalogin.conf (System Settings > Login Screen) still
    wins over this file. Values are copied from the lock screen's defaults (/etc/xdg/kscreenlockerrc), one source."""
    lock = expected.get("kscreenlockerrc", {})
    plugin = lock.get("Greeter", {}).get("WallpaperPlugin")
    wall = lock.get(f"Greeter][Wallpaper][{plugin}][General", {}) if plugin else {}
    if not plugin or not wall.get("Image"):
        raise SystemExit("login screen: /etc/xdg/kscreenlockerrc has no lock-screen wallpaper to copy (part lnf)")
    clock = lock.get("Greeter][LnF][General", {}).get("alwaysShowClock", "true")
    text = ("# Skeuopear (generators/image_build.py, GREET1): the login screen looks like the lock screen (same wallpaper\n"
            "# and clock as /etc/xdg/kscreenlockerrc). Overrides Fedora's /usr/lib/plasmalogin/defaults.conf;\n"
            "# System Settings > Login Screen (/etc/plasmalogin.conf) still wins.\n"
            f"[Greeter]\nShowClock={clock}\nWallpaperPluginId={plugin}\n\n"
            f"[Greeter][Wallpaper][{plugin}][General]\nImage={wall['Image']}\nPreviewImage={wall['Image']}\n")
    f = out / LOGIN_DROPIN
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    return f"login screen: /{LOGIN_DROPIN} (wallpaper {wall['Image']}, clock {clock})"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    r = build(a.out)
    print(json.dumps(r, indent=1))
