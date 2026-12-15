#!/usr/bin/env python3
"""Refresh the vendored build inputs that public CI cannot read from the private sibling repos.
Purpose: CI has only this repository, so three inputs are kept here as data, each made at ONE pinned point and refreshed
  by hand (review the diff, list new art with tests/no_foreign_art.py --add after looking at it, commit):
    base-dark.colors   colour values of the base scheme, from the pinned colour generator (theme/parts/_mlbase.PIN)
    plasma-base/       the base Plasma style (code-drawn SVGs, no artwork files) from the pinned Plasma style generator
    picks/             the user's APPROVED Theme Drafts picks that image parts read (wallpaper, sounds, pointers, the logo
                       for the splash): drafts/manifest.json and selection/review.json trimmed to those parts, plus the
                       picked drawing/sound only (theme/core.Picks reads this folder like the drafts repo)
    python3 generators/vendor/refresh.py --repo <private generator repo or its repo.git> [--picks <drafts repo>]
Never: copies an unapproved draft, another part's files, or anything from an installed theme.
"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from theme.parts import _mlbase  # noqa: E402

PICK_KINDS = {"wallpaper", "sound", "cursor"}      # whole kinds the image parts read
PICK_KEYS = {"icons:logo"}                         # single parts (lnf's splash pear)


def run_gen(git, kind, out):
    src = subprocess.run(git + ["show", f"{_mlbase.PIN}:{_mlbase.GEN[kind]}"], capture_output=True, check=True).stdout
    (out.parent / "gen.py").write_bytes(src)
    env = {k: v for k, v in __import__("os").environ.items() if k != "METAL"}
    subprocess.run([sys.executable, str(out.parent / "gen.py"), str(out)], check=True, capture_output=True, env=env)
    return out


def colors(git):
    with tempfile.TemporaryDirectory() as td:
        text = (run_gen(git, "colors", Path(td) / "out") / _mlbase.ML_COLORS).read_text()
    lines = [l for l in text.splitlines() if not l.startswith("#")]
    lines = ["ColorScheme=base-dark" if l.startswith("ColorScheme=") else "Name=base-dark" if l.startswith("Name=") else l
             for l in lines]
    (HERE / "base-dark.colors").write_text(
        f"# Base colour scheme (colour values only), generated at pinned commit {_mlbase.PIN[:12]} by vendor/refresh.py.\n"
        "# Do not edit: theme/parts/colors.py sets every role the tokens define over these values.\n" + "\n".join(lines) + "\n")
    print("wrote", HERE / "base-dark.colors")


def plasma(git):
    dst = HERE / "plasma-base"
    with tempfile.TemporaryDirectory() as td:
        got = run_gen(git, "plasma", Path(td) / "out") / _mlbase.PLASMA_BASE
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(got, dst)
    (dst / "VENDORED.txt").write_text(f"Base Plasma style generated at pinned commit {_mlbase.PIN[:12]} by vendor/refresh.py.\n"
                                      "Do not edit: theme/parts/plasma.py redraws the panel backgrounds from the tokens.\n")
    print("wrote", dst)


def picks(drafts_repo: Path):
    from theme.core import Picks
    P = Picks(drafts_repo)
    dst = HERE / "picks"
    shutil.rmtree(dst, ignore_errors=True)
    parts, items = [], {}
    for p in P.manifest["parts"]:
        if p["kind"] not in PICK_KINDS and p["key"] not in PICK_KEYS:
            continue
        got = P.approved(p)
        q = dict(p)
        q.pop("preview", None)
        if got is None:
            q["files"] = {}
            items[p["key"]] = {"status": P.item(p["key"]).get("status", "")}
        else:
            letter, f = got
            rel = (p.get("files") or {}).get(letter) or f"{p['kind']}/{p['part']}/{letter}{f.suffix}"
            (dst / "drafts" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst / "drafts" / rel)
            q["files"] = {letter: rel}
            items[p["key"]] = {"status": "approve", "pick": letter}
        parts.append(q)
    (dst / "drafts/manifest.json").write_text(json.dumps({"parts": parts}, indent=1, ensure_ascii=False) + "\n")
    (dst / "selection").mkdir(parents=True, exist_ok=True)
    (dst / "selection/review.json").write_text(json.dumps({"items": items}, indent=1, sort_keys=True) + "\n")
    (dst / "VENDORED.txt").write_text(
        "Approved Theme Drafts picks the image parts read (vendor/refresh.py --picks). Do not edit: refresh from the drafts "
        "repo after the user approves new picks in Atelier.\n")
    print(f"wrote {dst}: {len(parts)} parts, {sum(1 for i in items.values() if i['status'] == 'approve')} approved")


ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True, help="private generator repo (or its repo.git)")
ap.add_argument("--picks", type=Path, help="drafts repo holding drafts/manifest.json and selection/review.json")
ap.add_argument("--only", default="colors,plasma,picks")
a = ap.parse_args()
git = ["git", f"--git-dir={a.repo}"] if a.repo.rstrip("/").endswith(".git") else ["git", "-C", a.repo]
only = set(a.only.split(","))
if "colors" in only:
    colors(git)
if "plasma" in only:
    plasma(git)
if "picks" in only and a.picks:
    picks(a.picks)
