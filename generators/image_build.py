#!/usr/bin/env python3
"""Build the theme parts that ship in the system image into a root tree (usr/share/..., etc/xdg/...).
Purpose: the image's Containerfile runs this at build time; nothing is written into any home folder. A part's files go
  to usr/share/<rel>; the defaults it declares (ctx.defaults) become /etc/xdg/<file> keys, so a fresh user gets them
  with an empty ~/.config. Also writes usr/share/skeuopear/defaults.json: what the fresh-user test expects to read.
Invariants: only parts in IMAGE_PARTS run (NOT_YET says what the others still need); picks are read from the
  vendored approved picks (vendor/picks, vendor/refresh.py), never from a private checkout; a missing token or an approved
  pick with no file stops the build; output is byte-identical for the same inputs.
Look-and-feel (part lnf, runs last): the Skeuopear global theme package, also the DEFAULT one (kdeglobals [KDE]
  LookAndFeelPackage), so plasmashell builds a NEW user's desktop from its contents/layouts script (top bar, no stock
  panel; the Dock, desktop icons and Spotlight are user units that start only for that layout: shell/session/). An
  existing user's panels are never touched (Plasma runs a layout script only when the user has no layout yet).
Repo data, installed by RULE (a later branch that adds a file in one of these places ships with no image edit):
  <any>/data/xdg/<path>             INI fragment merged into /etc/xdg/<path> (checked key by key by tests/fresh_user.py);
                                    fragments override generated parts; two fragments setting one key differently = error
  style/data/*.colors               /usr/share/color-schemes/ (kdeglobals' ColorScheme gets that scheme's colour groups)
  style/data/konsole/               *.profile, *.colorscheme -> /usr/share/konsole/; konsolerc -> merged into /etc/xdg
  style/data/fontconfig/*.conf      /etc/fonts/conf.d/
  style/tools/gen_dolphin.py        run against the base's /usr/bin/dolphin: top-level INI files (dolphinrc, kdeglobals
                                    ...) merged into /etc/xdg, kxmlgui5/ -> /usr/share/kxmlgui5/ (skipped, and said
                                    so in defaults.json, where there is no dolphin: local runs outside the image)
  kwin/{effects,scripts}/<x>/       packages with metadata.json -> /usr/share/kwin/{effects,scripts}/<Id>
  kwin/motion-lab/effects/r1g_<x>/  -> /usr/share/kwin/effects/skeuopear-<x> (Id rewritten), except LAB_DROPPED
    python3 generators/image_build.py --out <root dir>
"""
from __future__ import annotations
import argparse, configparser, importlib, io, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generators"))
from theme.core import Ctx, Picks, Tokens   # noqa: E402

ID = NAME = "Skeuopear"
IMAGE_PARTS = ["colors", "plasma", "cursors", "sounds", "wallpaper", "lnf"]
NOT_YET = {   # part -> what it still needs before it can run in public CI
    "icons": "339 approved drawings vendored + art-reviewed, and the own top-bar glyphs that today come from the private "
             "skeuo-library checkout (the same repo as its Apple study assets: copy only original-icons/<own>/glyph.svg, "
             "checked by check_no_apple_assets.py --strict); until then Breeze icons (the only fallback)",
    "aurorae": "replaced by frame/", "kvantum": "replaced by style/",
}
PICKS = ROOT / "generators/vendor/picks"
LNF_ONLY = {"Desktop", "Wallpaper"}   # ctx.defaults heads that only the look-and-feel package reads
LAB_DROPPED = {"r1g_open": "open/close = stock scale with kwinrc values (DECIDED, R1C5 2026-12-15)"}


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
            pid = json.loads(m.read_text())["KPlugin"]["Id"]
            put(m.parent, f"kwin/{kind}/{pid}")
    for m in sorted((ROOT / "kwin/motion-lab/effects").glob("r1g_*/metadata.json")):
        lab = m.parent.name
        if lab in LAB_DROPPED:
            notes.append(f"kwin effect {lab} not shipped: {LAB_DROPPED[lab]}")
            continue
        pid = "skeuopear-" + lab.removeprefix("r1g_")
        put(m.parent, f"kwin/effects/{pid}")
        md = json.loads(m.read_text()); md["KPlugin"]["Id"] = pid
        md["KPlugin"]["Name"] = "Skeuopear " + md["KPlugin"].get("Name", pid).removeprefix("R1G ").removeprefix("r1g ")
        (share / f"kwin/effects/{pid}/metadata.json").write_text(json.dumps(md, indent=4, sort_keys=True) + "\n")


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
        for name in IMAGE_PARTS:
            parts_made = importlib.import_module(f"theme.parts.{name}").build(ctx)
            made += parts_made
            for rel in parts_made:
                if rel.startswith("_config/"):
                    raise SystemExit(f"{rel}: a part wrote user config; image parts declare ctx.defaults instead")
                src, dst = Path(td) / rel, share / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst, **({"symlinks": True} if src.is_dir() else {}))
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
    man = share / "skeuopear/defaults.json"
    man.parent.mkdir(parents=True, exist_ok=True)
    man.write_text(json.dumps({"files": sorted(made), "defaults": expected, "notes": notes}, indent=1, sort_keys=True) + "\n")
    return {"files": made, "defaults": expected, "notes": notes}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    r = build(a.out)
    print(json.dumps(r, indent=1))
