#!/usr/bin/env python3
"""Build the theme parts that ship in the system image into a root tree (usr/share/..., etc/xdg/...).
Purpose: the image's Containerfile runs this at build time; nothing is written into any home folder. A part's files go
  to usr/share/<rel>; the defaults it declares (ctx.defaults) become /etc/xdg/<file> keys, so a fresh user gets them
  with an empty ~/.config. Also writes usr/share/skeuopear/defaults.json: what the fresh-user test expects to read.
Invariants: only parts in IMAGE_PARTS run (the others still need the Atelier picks or private inputs; see NOT_YET);
  a missing token stops the build; output is byte-identical for the same inputs.
    python3 generators/image_build.py --out <root dir>
"""
from __future__ import annotations
import argparse, configparser, importlib, io, json, re, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "generators"))
from theme.core import Ctx, Tokens   # noqa: E402

ID = NAME = "Skeuopear"
IMAGE_PARTS = ["colors"]
NOT_YET = {   # part -> what it still needs before it can run in public CI
    "plasma": "vendored base Plasma style (pinned private generator output, like vendor/base-dark.colors)",
    "icons": "Atelier picks (selection/review.json) + drafts manifest in this repo",
    "cursors": "Atelier picks", "sounds": "Atelier picks", "wallpaper": "Atelier picks",
    "lnf": "the parts above", "aurorae": "replaced by frame/", "kvantum": "replaced by style/",
}


def build(out: Path) -> dict:
    share = out / "usr/share"
    with tempfile.TemporaryDirectory() as td:
        ctx = Ctx(root=ROOT, build=Path(td), T=Tokens(ROOT / "design/tokens.json"), picks=None, id=ID, name=NAME,
                  desc="Skeuopear", version="0", license="GPL-3.0-or-later", authors=[])
        made = []
        for name in IMAGE_PARTS:
            made += importlib.import_module(f"theme.parts.{name}").build(ctx)
        for rel in made:
            if rel.startswith("_config/"):
                raise SystemExit(f"{rel}: a part wrote user config; image parts declare ctx.defaults instead")
            src, dst = Path(td) / rel, share / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
    expected: dict[str, dict[str, dict[str, str]]] = {}
    for where, keys in ctx.defaults:
        m = re.fullmatch(r"\[([^\]]+)\]\[(.+)\]", where)
        if not m:
            raise SystemExit(f"default {where!r}: image defaults need a file ('[file][Group]')")
        expected.setdefault(m[1], {}).setdefault(m[2], {}).update({k: str(v) for k, v in keys.items()})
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
    man.write_text(json.dumps({"files": sorted(made), "defaults": expected}, indent=1, sort_keys=True) + "\n")
    return {"files": made, "defaults": expected}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    r = build(a.out)
    print(json.dumps(r, indent=1))
