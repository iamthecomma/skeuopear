#!/usr/bin/env python3
"""Page-base check (round SKEUOPEAR R1C13, 2026-12-17): which approved icons draw on the shared printed-page sheet
(drafts/objects/doc.sheet), and does the page base look like Apple's document page to skeuo-library's checker?

    python3 generators/drafts/pagebase_check.py --style current|<candidate> --out <dir> [--library <skeuo-library>]

Steps: every approved icon part (generators/vendor/picks) whose object module draws its pick is drawn twice, with the
current sheet and with a sheet whose page is filled red; the parts whose drawing changes are the page family. Those are
drawn with the chosen style into a copy of the picks, built as the image builds them (icons part: every name, its own
label; icon_raster: PNG 16-256 + @2x), then check_no_apple_assets.py runs on the family's PNGs. Prints the counts.
Writes only under --out. Nothing here copies, traces or recolours Apple art: the checker only compares hashes.
"""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "generators"))
from drafts.objects import REGISTRY, doc        # noqa: E402
from theme.core import Picks                    # noqa: E402
from theme.parts import icons as IP, icon_raster as IR   # noqa: E402

PICKS = ROOT / "generators/vendor/picks"


def draw(mod, v, style):
    old = doc.STYLE
    doc.STYLE = style
    try:
        return mod.DESIGNS[v]()
    finally:
        doc.STYLE = old


def family(picks: Picks):
    """[(part, letter, module)] of approved picks whose drawing uses the page sheet."""
    out = []
    for p in picks.manifest["parts"]:
        if p["kind"] != "icons":
            continue
        got = picks.approved(p) if picks.item(p["key"]).get("status") == "approve" else None
        mod = REGISTRY.get(p["part"])
        if not got or mod is None or got[0] not in getattr(mod, "DESIGNS", {}):
            continue
        v = got[0]
        if draw(mod, v, "current") != draw(mod, v, "probe"):
            out.append((p, v, mod))
    return out


class Ctx:
    def __init__(self, picks):
        self.picks, self.root, self.notes = picks, ROOT, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="current")
    ap.add_argument("--out", required=True)
    ap.add_argument("--library", default=str(Path.home() / "Claude/Software Projects/skeuo-library"))
    ap.add_argument("--no-raster", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    shutil.rmtree(out, ignore_errors=True)
    tmp = out / "picks"
    shutil.copytree(PICKS, tmp)
    picks = Picks(tmp)
    fam = family(picks)
    names = set()
    for p, v, mod in fam:
        f = picks.options(p)[v]
        f.write_text(draw(mod, v, a.style))
        names.update(p["names"])
    print(f"page family: {len(fam)} parts ({', '.join(p['part'] + ':' + v for p, v, _ in fam)})")
    theme = out / "theme"
    theme.mkdir()
    ctx = Ctx(Picks(tmp))
    IP.approved_drafts(ctx, theme)
    # keep only the family's names (the rest is unchanged by the page base)
    fam_names = set()
    for p, v, _ in fam:
        fam_names.update(p["names"])
    # same_meaning extras: a served part's names come under the server's drawing
    for svg in list(theme.glob("*/scalable/*.svg")):
        src = svg.read_text()
        if svg.stem not in fam_names and 'data-pear-page' not in src:
            svg.unlink()
    kept = sorted(s.stem for s in theme.glob("*/scalable/*.svg"))
    print(f"names drawn on the page: {len(kept)}")
    (out / "names.txt").write_text("\n".join(kept) + "\n")
    if a.no_raster:
        return 0
    todo = IR.plan(theme)
    for svg, jobs in todo.items():
        IR.render_one(theme, svg, jobs)
    r = subprocess.run([sys.executable, str(Path(a.library) / "tools/check_no_apple_assets.py"), str(theme)],
                       capture_output=True, text=True)
    (out / "checker.txt").write_text(r.stdout + r.stderr)
    warns = re.findall(r"^WARN\s+(\S+)\n\s+looks like (\S+)", r.stdout, re.M)
    fails = re.findall(r"^FAIL\s+(\S+)", r.stdout, re.M)
    hit = sorted({Path(w).stem for w, _ in warns})
    print(f"checker: {len(fails)} exact, {len(warns)} look-alike over {sum(1 for _ in theme.rglob('*.png'))} PNGs; "
          f"{len(hit)} names: {' '.join(hit)}")
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
