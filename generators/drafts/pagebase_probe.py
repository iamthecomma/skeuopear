#!/usr/bin/env python3
"""Fast page-base probe (R1C13): draws the page family's approved drawings with a style, renders each once at 512 px
(ImageMagick, as icon_raster does), resizes to the raster sizes and counts dHash look-alikes (<= 4 bits, the checker's
rule) against skeuo-library's denylist, split into document-page targets and the rest. Iteration aid only; the verdict
is pagebase_check.py (full build + the real checker).
    python3 generators/drafts/pagebase_probe.py STYLE [STYLE ...]
"""
import collections, io, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import pagebase_check as PC                       # noqa: E402
from theme.core import Picks                      # noqa: E402
LIB = Path.home() / "Claude/Software Projects/skeuo-library"
sys.path.insert(0, str(LIB / "tools"))
import check_no_apple_assets as CK                # noqa: E402

PX = (24, 32, 44, 48, 64, 96, 128, 256, 512)
DOC = ("PDFThumbnail", "sart-254", "sart-222")


def hashes(svg_text):
    with tempfile.TemporaryDirectory() as td:
        s = Path(td) / "i.svg"
        s.write_text(svg_text)
        big = subprocess.run(["magick", "-background", "none", "-density", "192", f"svg:{s}", "-resize", "512x512",
                              "-gravity", "center", "-extent", "512x512", "png32:-"], capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(big)).convert("RGBA")
    out = {}
    for n in PX:
        b = io.BytesIO()
        im.resize((n, n), Image.LANCZOS).save(b, "PNG")
        out[n] = CK.dhash(b.getvalue())
    return out


def main():
    _, looks = CK.load_denylist()
    picks = Picks(PC.PICKS)
    fam = PC.family(picks)
    for style in sys.argv[1:]:
        doc_hits, other = collections.Counter(), collections.Counter()
        mind = 99
        for p, v, mod in fam:
            for n, h in hashes(PC.draw(mod, v, style)).items():
                for k, path in looks.items():
                    d = bin(h ^ k).count("1")
                    if any(t in path for t in DOC):
                        mind = min(mind, d)
                    if d <= 4:
                        (doc_hits if any(t in path for t in DOC) else other)[p["part"]] += 1
                        break
        print(f"{style:12s} doc-page hits {sum(doc_hits.values()):3d} {dict(doc_hits)} | other {sum(other.values())} "
              f"{dict(other)} | closest doc-page distance {mind}")


if __name__ == "__main__":
    main()
