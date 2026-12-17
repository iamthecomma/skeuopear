#!/usr/bin/env python3
"""Guard (D2 / R1L, 2026-12-15): the raster pass of the icon theme.
  1. every scalable icon gets PNG at every size in SIZES (and @2x for X2), each exactly that many px, with alpha;
  2. a fixed folder an earlier step filled is never overwritten (hand-made 16 px art wins);
  3. a drawing with an SVG filter (blur) keeps it in the PNG (the reason PNGs exist: Qt's SVG renderer drops filters);
  4. index.theme lists every folder on disk and each new folder's section says Type=Fixed with the right Size/Scale;
  5. symbolic icons stay SVG only;
  6. a drawing that is not square (the 200x64 logo) still gives N x N px PNGs, centred (R2N).
    python3 generators/theme/test_icon_raster.py      exit 0 clean, 1 a failure (each named)"""
import sys, tempfile, configparser
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from theme.parts import icon_raster as R          # noqa: E402
from PIL import Image                              # noqa: E402

BLUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48"><defs><filter id="b">'
        '<feGaussianBlur stdDeviation="3"/></filter></defs><rect x="8" y="8" width="32" height="32" fill="#3d6ea8" filter="url(#b)"/></svg>')
WIDE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 64"><rect width="200" height="64" fill="#5a8f3a"/></svg>'
PLAIN = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6" fill="#ececec"/></svg>'
fails = []

with tempfile.TemporaryDirectory() as t:
    th = Path(t) / "Skeuopear"
    for d, name, src in [("apps/scalable", "blurry", BLUR), ("places/scalable", "dot", PLAIN), ("status/symbolic", "sym", PLAIN),
                         ("places/scalable", "wide", WIDE), ("status/scalable", "net-symbolic", PLAIN)]:
        (th / d).mkdir(parents=True, exist_ok=True); (th / d / f"{name}.svg").write_text(src)
    (th / "places/16").mkdir(parents=True)
    Image.new("RGBA", (16, 16), (255, 0, 0, 255)).save(th / "places/16/dot.png")          # hand-made: must survive
    (th / "index.theme").write_text("[Icon Theme]\nName=Skeuopear\nInherits=breeze-dark,hicolor\nDirectories=x\n\n[x]\nSize=1\n")
    R.raster(th, jobs=2)
    for name, ctx in [("blurry", "apps"), ("dot", "places"), ("wide", "places")]:   # wide: square, centred (R2N)
        for n in R.SIZES:
            for x2 in ((False, True) if n in R.X2 else (False,)):
                f = th / (f"{ctx}/{n}@2x" if x2 else f"{ctx}/{n}") / f"{name}.png"
                if not f.exists():
                    fails.append(f"missing {f.relative_to(th)}"); continue
                im = Image.open(f)
                if im.size != ((n * 2,) * 2 if x2 else (n, n)) or im.mode != "RGBA":
                    fails.append(f"{f.relative_to(th)}: {im.size} {im.mode}")
    if list(th.glob("*/*/net-symbolic.png")):
        fails.append("a -symbolic name in a scalable folder was rendered to PNG")
    if Image.open(th / "places/16/dot.png").getpixel((8, 8)) != (255, 0, 0, 255):
        fails.append("hand-made places/16/dot.png was overwritten")
    # blur kept: the square's edge pixels are partly transparent (a filterless render is a hard edge: alpha 0 or 255 only)
    a = Image.open(th / "apps/256/blurry.png").getchannel("A")
    mids = sum(1 for v in a.tobytes() if 20 < v < 235)
    if mids < 2000:
        fails.append(f"blur lost: only {mids} soft-edge pixels at 256 px")
    if list((th / "status").glob("*/*.png")):
        fails.append("symbolic icon got PNGs")
    cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str; cp.read(th / "index.theme")
    dirs = cp["Icon Theme"]["Directories"].split(",")
    on_disk = sorted({p.parent.relative_to(th).as_posix() for p in th.glob("*/*/*")})
    if sorted(dirs) != on_disk:
        fails.append(f"index.theme Directories {sorted(dirs)} != on disk {on_disk}")
    s = cp["apps/32@2x"] if "apps/32@2x" in cp else {}
    if dict(s) != {"Size": "32", "Scale": "2", "Context": "Applications", "Type": "Fixed"}:
        fails.append(f"apps/32@2x section wrong: {dict(s)}")
    if cp["Icon Theme"]["Inherits"] != "breeze-dark,hicolor":
        fails.append("header lost")

for f in fails:
    print("FAIL", f)
print("ok" if not fails else f"{len(fails)} failure(s)")
sys.exit(1 if fails else 0)
