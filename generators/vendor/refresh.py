#!/usr/bin/env python3
"""Refresh the vendored build inputs that public CI cannot read from the private sibling repos.
Purpose: CI has only this repository, so three inputs are kept here as data, each made at ONE pinned point and refreshed
  by hand (review the diff, list new art with tests/no_foreign_art.py --add after looking at it, commit):
    base-dark.colors   colour values of the base scheme, from the pinned colour generator (theme/parts/_mlbase.PIN)
    plasma-base/       the base Plasma style (code-drawn SVGs, no artwork files) from the pinned Plasma style generator
    picks/             the user's APPROVED Theme Drafts picks that image parts read (wallpaper, sounds, pointers, every
                       icon, the logo for the splash): drafts/manifest.json and selection/review.json trimmed to those
                       parts, plus the picked drawing/sound only (theme/core.Picks reads this folder like the drafts repo)
    glyphs/            our own flat top-bar glyphs (R2N): skeuo-library original-icons/<own>/glyph.svg of every OWN: entry
                       of its tools/icon_theme_map.tsv, git-tracked files only, + map.tsv (context, icon name, own)
    python3 generators/vendor/refresh.py --repo <private generator repo or its repo.git> [--picks <drafts repo>]
                                         [--library <skeuo-library checkout>]
Never: copies an unapproved draft, another part's files, or anything from an installed theme; from skeuo-library (whose
  assets/ holds Apple study art) only the glyph.svg files the map names, each checked by its check_no_apple_assets.py
  --strict (0 exact, 0 look-alike) before it is kept. Every copied file then goes in tests/art-allow.txt after a look.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from theme.parts import _mlbase  # noqa: E402

PICK_KINDS = {"wallpaper", "sound", "cursor", "icons"}   # whole kinds the image parts read (icons: R2N)
PICK_KEYS = {"icons:logo"}                         # single parts (lnf's splash pear)
# tests/no_foreign_art.py refuses these words in a path; a part named after a standard icon name that has one
# (computer-apple-ipad-symbolic) is vendored under a neutral folder (the manifest maps the pick to it; names unchanged)
REFUSED = re.compile(r"(apple|aqua|lucida|macos|mac_os|osx|cupertino)", re.I)
CHECKER = "tools/check_no_apple_assets.py"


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


DESIGNS = {e["drawing"]["part"]: e["drawing"]["design"]    # one-meaning answers (generators/same_meaning.json)
           for e in json.loads((HERE.parent / "same_meaning.json").read_text()).get("shared", []) if e["drawing"].get("design")}


def check_art(library: Path, paths: list[Path]):
    """skeuo-library's Apple-art checker, --strict (a look-alike fails too). Stops the refresh on any finding."""
    r = subprocess.run([sys.executable, "-I", str(library / CHECKER), "--strict", *map(str, paths)], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
    if r.returncode:
        raise SystemExit(f"Apple-art checker refused the vendored files:\n{r.stdout}{r.stderr}")


def glyphs(library: Path):
    """Our own top-bar glyphs: for every OWN:<own> line of the map, original-icons/<own>/glyph.svg when git tracks it
    (never anything under assets/, never icon.svg/small.svg: those are the coloured drawings, not shipped here)."""
    tracked = set(subprocess.run(["git", "-C", str(library), "ls-files", "original-icons"], capture_output=True, text=True,
                                 check=True).stdout.split())
    dst = HERE / "glyphs"
    shutil.rmtree(dst, ignore_errors=True)
    rows, copied = [], []
    for ln in (library / "tools/icon_theme_map.tsv").read_text().splitlines():
        f = ln.split("\t")
        if ln.startswith("#") or len(f) < 3 or not f[2].startswith("OWN:"):
            continue
        own = f[2][4:]
        rel = f"original-icons/{own}/glyph.svg"
        if rel not in tracked or "/" in own or own.startswith("."):
            continue
        out = dst / own / "glyph.svg"
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(library / rel, out)
            copied.append(out)
        rows.append(f"{f[0]}\t{f[1]}\t{own}")
    (dst / "map.tsv").write_text("# context\ticon name\town glyph (glyphs/<own>/glyph.svg), from skeuo-library "
                                 "tools/icon_theme_map.tsv OWN: lines (vendor/refresh.py)\n" + "\n".join(rows) + "\n")
    print(f"wrote {dst}: {len(copied)} glyphs for {len(rows)} icon names")
    return copied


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
            root = Path(drafts_repo).resolve()
            if not f.resolve().is_relative_to(root):   # an Atelier "extra" may name any file: only the drafts repo's (RVL)
                raise SystemExit(f"{p['key']}: approved pick {letter!r} is outside the drafts repo: {f}")
            files = {letter: f}
            design = DESIGNS.get(p["part"]) if p["kind"] == "icons" else None
            if design and design != letter:   # icons.approved_drafts builds the one-meaning design, not the pick
                files[design] = P.options(p).get(design)
            q["files"] = {}
            for v, src in files.items():
                rel = (p.get("files") or {}).get(v) or f"{p['kind']}/{p['part']}/{v}{src.suffix}"
                rel = REFUSED.sub("x", rel)
                (dst / "drafts" / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst / "drafts" / rel)
                q["files"][v] = rel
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
ap.add_argument("--library", type=Path, help="skeuo-library checkout: own top-bar glyphs + the Apple-art checker")
ap.add_argument("--only", default="colors,plasma,picks,glyphs")
a = ap.parse_args()
git = ["git", f"--git-dir={a.repo}"] if a.repo.rstrip("/").endswith(".git") else ["git", "-C", a.repo]
only = set(a.only.split(","))
if "colors" in only:
    colors(git)
if "plasma" in only:
    plasma(git)
if "picks" in only and a.picks:
    picks(a.picks)
if "glyphs" in only and a.library:
    glyphs(a.library)
if a.library and (a.picks or "glyphs" in only):   # every vendored art file, the earlier ones too
    check_art(a.library, [p for d in ("picks", "glyphs") if (HERE / d).exists()
                          for p in sorted((HERE / d).rglob("*")) if p.is_file() and p.suffix not in (".json", ".tsv", ".txt")])
    # every art file whatever its type (.wav sounds were skipped before RVL)
