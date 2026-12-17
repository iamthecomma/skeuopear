"""Icon theme, raster pass: every scalable icon the icons part wrote also ships as PNG at the standard sizes, 1x and @2x.
Why (ARCHITECTURE "Icons", 2026-12-12): Qt's SVG renderer has no filters (blur, drop shadows, masks render flat or wrong),
librsvg has them; pre-rendered PNG is what KIconLoader picks first at a fixed size, the SVG stays as the scalable fallback.
Rules: a fixed-size folder some earlier step already filled (own glyphs, art/icons/<ctx>/<N>) wins, never overwritten;
symbolic icons stay SVG (KIconLoader recolours them); one ImageMagick run per icon (big render once, then every size from it).
Owner: round SKEUOPEAR (D2 / R1L, 2026-12-15). Tested by: generators/theme/test_icon_raster.py."""
import os, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ._paint import magick
from .icons import section

ORDER = 31                      # after icons (30), before lnf (gathers defaults last)
PURPOSE = "icons as PNG at 16-256 px, 1x and @2x (librsvg), SVG kept as the scalable fallback"
SIZES = (16, 22, 24, 32, 48, 64, 128, 256)
X2 = (16, 22, 24, 32, 48, 64, 128)            # 256@2x = 512 px: no KDE view asks for it, the SVG covers it
BIG = 512                                    # the one render every size is resized from
JOBS = int(os.environ.get("ICON_RASTER_JOBS", "2"))   # S10: 2 on the 9,2; the image build (CI) sets nproc


def _svg_px(svg: Path) -> float:
    """The drawing's own size in px (viewBox, else width), so the big render is drawn at >= BIG px, never upscaled."""
    head = svg.read_text(errors="replace")[:2000]
    m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', head)
    if m:
        return max(float(m.group(1)), float(m.group(2)))
    m = re.search(r'\swidth="([\d.]+)(px)?"', head)
    return float(m.group(1)) if m else 48.0


def plan(theme: Path) -> dict[Path, list[tuple[str, int]]]:
    """svg -> [(fixed folder, px)] still to write. Folders: <ctx>/<N> and <ctx>/<N>@2x beside <ctx>/scalable."""
    todo = {}
    for svg in sorted(theme.glob("*/scalable/*.svg")):
        if svg.stem.endswith("-symbolic"):     # a symbolic NAME stays SVG wherever it lives (tray placeholders put theirs
            continue                           # in status/scalable: R2N)
        ctx = svg.parent.parent.name
        jobs = []
        for n in SIZES:
            for x2 in ((False, True) if n in X2 else (False,)):
                d = f"{ctx}/{n}@2x" if x2 else f"{ctx}/{n}"
                if not (theme / d / f"{svg.stem}.png").exists() and not (theme / d / f"{svg.stem}.svg").exists():
                    jobs.append((d, n * 2 if x2 else n))
        if jobs:
            todo[svg] = jobs
    return todo


def render_one(theme: Path, svg: Path, jobs: list[tuple[str, int]]):
    """One magick run per icon; a pixel size two folders want (N@2x = 2N px: 16@2x = 32 ...) is rendered once and the
    second file is a hard link to it (R2N: same bytes, half the image layer for those sizes)."""
    density = max(96, round(96 * BIG / _svg_px(svg)))
    first: dict[int, tuple[str, int]] = {}
    twins: list[tuple[str, str]] = []
    for d, px in jobs:
        if px in first:
            twins.append((first[px][0], d))
        else:
            first[px] = (d, px)
    jobs = list(first.values())
    # a drawing that is not square (the logo, 200x64, also serves start-here*) is centred on a square canvas: a fixed-size
    # folder promises N x N px (R2N: CI 49676307637 found 16x5 .. 256x82)
    ops = ["-background", "none", "-density", density, f"svg:{svg}", "-resize", f"{BIG}x{BIG}", "-gravity", "center",
           "-extent", f"{BIG}x{BIG}", "-write", "mpr:big", "+delete"]
    *rest, last = jobs
    for d, px in rest:
        (theme / d).mkdir(parents=True, exist_ok=True)
        ops += ["mpr:big", "-filter", "Lanczos", "-resize", f"{px}x{px}", "-write", f"png32:{theme / d / (svg.stem + '.png')}", "+delete"]
    d, px = last
    (theme / d).mkdir(parents=True, exist_ok=True)
    ops += ["mpr:big", "-filter", "Lanczos", "-resize", f"{px}x{px}"]
    magick(*ops, out=f"png32:{theme / d / (svg.stem + '.png')}")
    for src, d in twins:
        (theme / d).mkdir(parents=True, exist_ok=True)
        os.link(theme / src / f"{svg.stem}.png", theme / d / f"{svg.stem}.png")


def reindex(theme: Path):
    """Rewrite index.theme's Directories and sections from the folders on disk (the icons part wrote the header)."""
    idx = theme / "index.theme"
    head = []
    for ln in idx.read_text().splitlines():
        if ln.startswith("Directories="):
            break
        head.append(ln)
    used = sorted({p.parent.relative_to(theme).as_posix() for p in theme.glob("*/*/*") if p.suffix in (".png", ".svg")})
    lines = head + ["Directories=" + ",".join(used), ""]
    for d in used:
        lines += section(d)
    idx.write_text("\n".join(lines))


def raster(theme: Path, jobs: int = JOBS) -> int:
    todo = plan(theme)
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(lambda kv: render_one(theme, *kv), todo.items()))
    reindex(theme)
    return sum(len(v) for v in todo.values())


def build(ctx):
    theme = ctx.build / f"icons/{ctx.id}"
    if not (theme / "index.theme").exists():
        return []
    n = raster(theme)
    ctx.notes.append(f"icon_raster: {n} PNGs written")
    return []                   # the icons part already returned icons/<id>
