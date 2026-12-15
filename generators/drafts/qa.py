"""Icon quality gate (2026-11-25): lint + proof sheet for every colour icon drawn in code.

Written from the user's 2026-11-25 Theme Drafts notes ("weird line on the left and right side", "all circle icon generations
seem to have problems", "rough edges", "always double check each icon individually"). The rules it checks are explained, with
the evidence, in docs/ICON-DESIGN-GUIDE.md § Quality directives. Every icon session runs it on every part it draws:

    cd tools && QT_QPA_PLATFORM=offscreen python3 -m drafts.qa lint  <part|file.svg> ...      # exit 1 if anything FAILs
    cd tools && QT_QPA_PLATFORM=offscreen python3 -m drafts.qa proof OUT.png <part|file.svg> ... # what the user sees
    cd tools && QT_QPA_PLATFORM=offscreen python3 -m drafts.qa check OUT.png <part> ...       # both

A part name imports tools/drafts/objects/<part>.py and checks every design in DESIGNS (a, b, c, d …); `part:b` checks one.
The proof shows each design at 128 px 1:1 (the Atelier card size the user judges at), 64, 48, 32, 16, then the 128 px
rendering enlarged 3x pixel for pixel (where the user's "rough edges" are visible) and a smooth 1024 px crop.
A path may opt out of one rule with data-qa="<rule>" (e.g. data-qa="hairline" for a deliberate faint texture); say why in
the module. Opt-outs are listed in the report so they are seen.
"""
from __future__ import annotations
import importlib
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://www.w3.org/2000/svg}"
U = 256

# thresholds, in 256-unit drawing space (1 unit = 0.5 px at the 128 px card, 2 units = 1 px)
HAIR = 2.0          # a stroke thinner than this is a hairline (< 1 px at 128)
HAIR_WARN = 2.4
TILT_MIN, TILT_MAX = 0.5, 15.0   # a rotation in this range is a "slight tilt" (long stair steps)
NEAR_AXIS = (1.5, 12.0)          # straight edges this many degrees off horizontal/vertical …
NEAR_AXIS_LEN = 24.0             # … and at least this long
BAND_MIN = 8.0                   # concentric contours closer than this on a round shape = a thin band
MAX_TRANSLUCENT = 15
TINY = 2.0                       # filled shape whose bounding box is thinner than this


# ---------------------------------------------------------------------------------------------------------------- loading
def designs(arg: str) -> list[tuple[str, str]]:
    """(label, svg text) for a part name, part:letter, or an .svg file."""
    if arg.endswith(".svg"):
        return [(Path(arg).name, Path(arg).read_text())]
    part, _, only = arg.partition(":")
    mod = importlib.import_module(f"drafts.objects.{part.replace('-', '_')}")
    out = []
    for v, fn in mod.DESIGNS.items():
        if only and v != only:
            continue
        out.append((f"{part} {v} — {getattr(mod, 'TITLES', {}).get(v, '')}", fn()))
    return out


# ------------------------------------------------------------------------------------------------------- path geometry
_TOK = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def parse_path(d: str):
    """Returns (segments, curved, arcs): straight segments as ((x0,y0),(x1,y1)), whether any curve is present, and full
    circles/ellipses written as two half arcs (kit.circle / shapes.ellipse) as (cx, cy, rx, ry)."""
    toks = _TOK.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    segs, curved, arcs = [], False, []
    chords = []          # (start, end) of every curve piece: how much of the path is curved
    pend_arc = None

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "Zz":
                if (x, y) != (sx, sy):
                    segs.append(((x, y), (sx, sy)))
                x, y = sx, sy
                continue
        if cmd is None:
            i += 1; continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == "M":
            x, y = num() + ox, num() + oy; sx, sy = x, y
            cmd = "l" if rel else "L"
        elif c == "L":
            nx, ny = num() + ox, num() + oy; segs.append(((x, y), (nx, ny))); x, y = nx, ny
        elif c == "H":
            nx = num() + (x if rel else 0); segs.append(((x, y), (nx, y))); x = nx
        elif c == "V":
            ny = num() + (y if rel else 0); segs.append(((x, y), (x, ny))); y = ny
        elif c == "C":
            vals = [num() for _ in range(6)]; nx, ny = vals[4] + ox, vals[5] + oy; curved = True
            chords.append(((x, y), (nx, ny))); x, y = nx, ny
        elif c in "SQ":
            vals = [num() for _ in range(4)]; nx, ny = vals[2] + ox, vals[3] + oy; curved = True
            chords.append(((x, y), (nx, ny))); x, y = nx, ny
        elif c == "T":
            nx, ny = num() + ox, num() + oy; curved = True
            chords.append(((x, y), (nx, ny))); x, y = nx, ny
        elif c == "A":
            rx, ry, _rot, large, _sw = num(), num(), num(), num(), num()
            nx, ny = num() + ox, num() + oy
            curved = True
            chords.append(((x, y), (nx, ny)) if (nx, ny) != (x, y) else ((x, y), (x + 2 * rx, y)))
            # two half-arcs between diametrically opposite points = a full circle/ellipse
            if large == 1 and abs(ny - y) < 1e-6 and abs(abs(nx - x) - 2 * rx) < 0.05:
                if pend_arc and abs(pend_arc[0] - nx) < 1e-6:
                    arcs.append(((x + nx) / 2, y, rx, ry))
                    pend_arc = None
                else:
                    pend_arc = (x, y)
            x, y = nx, ny
        else:
            i += 1
    parse_path.chords = chords
    return segs, curved, arcs


def _parse_transform(t: str):
    """(scale, rotation degrees) of an SVG transform list (enough for widths and tilts)."""
    scale, rot = 1.0, 0.0
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", t or ""):
        a = [float(v) for v in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", args)]
        if name == "rotate" and a:
            rot += a[0]
        elif name == "scale" and a:
            sx = a[0]; sy = a[1] if len(a) > 1 else sx
            scale *= math.sqrt(abs(sx * sy))
        elif name == "matrix" and len(a) == 6:
            scale *= math.sqrt(abs(a[0] * a[3] - a[1] * a[2]))
            rot += math.degrees(math.atan2(a[1], a[0]))
    return scale, rot


def _extreme(colour: str) -> bool:
    """A stroke colour that contrasts with almost anything under it: near white or near black (or a gradient: unknown → yes)."""
    c = colour.strip().lower()
    if c.startswith("url("):
        return True
    named = {"white": "#ffffff", "black": "#000000", "#fff": "#ffffff", "#000": "#000000"}
    c = named.get(c, c)
    if not re.fullmatch(r"#[0-9a-f]{6}", c):
        return False
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return lum > 215 or lum < 40


def _off_axis(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    if dx == 0 and dy == 0:
        return 0.0, 0.0
    ang = abs(math.degrees(math.atan2(dy, dx))) % 90
    return min(ang, 90 - ang), math.hypot(dx, dy)


# -------------------------------------------------------------------------------------------------------------- lint
def lint(svg: str):
    """Returns (fails, warns, notes) as lists of strings."""
    fails, warns, notes = [], [], []
    root = ET.fromstring(svg)
    for bad in ("filter", "clipPath", "mask", "text", "image", "foreignObject", "use"):
        if list(root.iter(NS + bad)):
            fails.append(f"forbidden <{bad}> (QtSvg / guide rule 10)")
    translucent = 0
    rounds = []           # (cx, cy, r, label)
    near_axis = 0
    tiny = 0
    optouts = []
    import collections
    counts = collections.Counter()
    last_stroke = {}

    def walk(el, scale, rot, gop):
        nonlocal translucent, near_axis, tiny
        t = el.get("transform")
        s, r = _parse_transform(t) if t else (1.0, 0.0)
        scale2, rot2 = scale * s, rot + r
        if t and r:
            a = abs(r) % 90
            a = min(a, 90 - a)
            if TILT_MIN <= a <= TILT_MAX:
                fails.append(f"slight tilt rotate({r:g}): rotate 0 or clearly (> {TILT_MAX:g}°), never a few degrees — "
                             "long stair-steps along every edge (text-editor c's notepad)")
        op = float(el.get("opacity", 1)) * gop
        if el.tag == NS + "path" or el.tag in (NS + "circle", NS + "ellipse", NS + "rect", NS + "line", NS + "polyline", NS + "polygon"):
            qa = (el.get("data-qa") or "").split()
            if qa:
                optouts.append(",".join(qa))
            fill, stroke = el.get("fill", "black"), el.get("stroke")
            d = el.get("d", "")
            segs, curved, arcs = parse_path(d) if d else ([], False, [])
            if el.tag == NS + "circle":
                arcs = [(float(el.get("cx", 0)), float(el.get("cy", 0)), float(el.get("r", 0)), float(el.get("r", 0)))]
            sw = float(el.get("stroke-width", 1)) * scale2 if stroke and stroke != "none" else 0.0
            chords = parse_path.chords if d else []
            L = lambda a: math.hypot(a[1][0] - a[0][0], a[1][1] - a[0][1])
            bent = sum(L(c) for c in chords) + sum(L(sg) for sg in segs if _off_axis(*sg)[0] > 0.5)
            total = bent + sum(L(sg) for sg in segs if _off_axis(*sg)[0] <= 0.5)
            if rot2 % 90:
                bent = total
            # hairlines: fine straight + axis-aligned, and as low-contrast interior texture; a short bend round a corner is fine.
            # FAIL = a long, high-contrast hairline along a curve or diagonal (dialog-error a's white arc, thin lamp rings).
            if stroke and stroke != "none" and fill == "none" and "hairline" not in qa and op > 0.35:
                mostly_bent = bent > 12 and bent > 0.4 * total
                if sw < HAIR and mostly_bent and bent >= 40 and op > 0.5 and _extreme(stroke):
                    fails.append(f"hairline {sw:.2f} along a curve/diagonal of {bent:.0f} units in {stroke} (min {HAIR:g}; draw it "
                                 f"≥ {HAIR_WARN:g} or as a filled crescent/band, or drop it): {d[:50]}…")
                elif sw < HAIR_WARN and mostly_bent:
                    counts["thin curved/diagonal strokes (check them in the 3x view; contour lines must be ≥ 2.4)"] += 1
            # rods: the same line stroked dark, then narrower and lighter on top. Along a curve/diagonal, a side rim under
            # 1.5 units (< 0.75 px at 128) becomes a ladder of light and dark pixels (remote-desktop a's right antenna).
            if stroke and stroke != "none" and fill == "none":
                prev = last_stroke.get(d)
                if prev and prev[0] > sw and sw < 4.0 and (prev[0] - sw) / 2 < 1.5 and bent > 20 and bent > 0.5 * total and "rod" not in qa:
                    fails.append(f"rod drawn as two strokes {prev[0]:.1f}/{sw:.1f} along a diagonal or curve: side rims "
                                 f"{(prev[0] - sw) / 2:.2f} wide turn into a pixel ladder on a core under 4. Draw it as a filled shape (kit2.rod) "
                                 f"with ≥ 1.5 rims, or widen it: {d[:40]}…")
                last_stroke[d] = (sw, stroke)
            # rims: solid() = same colour fill + round-joined stroke
            if stroke and stroke == fill and sw < 2.0 and "rim" not in qa:
                counts["dark rims under 1 px at 128 (rw < 1.0): fine on small parts, use rw ≥ 1.0 on the silhouette"] += 1
            for cx, cy, rx, ry in arcs:
                if "band" not in qa:
                    rounds.append((cx, cy, (rx + ry) / 2, d[:40]))
            for p, q in segs:
                a, L = _off_axis(p, q)
                if NEAR_AXIS[0] <= a <= NEAR_AXIS[1] and L >= NEAR_AXIS_LEN:
                    near_axis += 1
            if segs and fill not in ("none",) and not stroke:
                xs = [c for s_ in segs for c in (s_[0][0], s_[1][0])]
                ys = [c for s_ in segs for c in (s_[0][1], s_[1][1])]
                if xs and min(max(xs) - min(xs), max(ys) - min(ys)) * scale2 < TINY and not curved:
                    tiny += 1
            if op < 1:
                translucent += 1
        for ch in el:
            walk(ch, scale2, rot2, op if el.tag == NS + "g" else gop)

    walk(root, 1.0, 0.0, 1.0)
    # gradients with transparent stops used as overlays also count as translucent layers
    translucent += sum(1 for st in root.iter(NS + "linearGradient") if 'stop-opacity="0' in ET.tostring(st, encoding="unicode"))

    # concentric contours: 3+ round contours sharing a centre within BAND_MIN of each other
    rounds.sort()
    used = set()
    for i, (cx, cy, r, lab) in enumerate(rounds):
        if i in used:
            continue
        grp = [(r, j) for j, (x2, y2, r2, _) in enumerate(rounds) if abs(x2 - cx) < 0.6 and abs(y2 - cy) < 0.6]
        rs = sorted({round(v, 2) for v, _ in grp}, reverse=True)
        for j in range(len(rs) - 2):
            if rs[j] - rs[j + 2] < BAND_MIN and rs[j + 2] > 6:
                fails.append(f"stacked thin rings at ({cx:g},{cy:g}): radii {rs[j]:g}/{rs[j + 1]:g}/{rs[j + 2]:g} — three contours "
                             f"inside {BAND_MIN:g} units read as a rough edge (dialog-error a). One rim, one band ≥ {BAND_MIN:g}, "
                             f"light from a gradient")
                break
        used.update(j for _, j in grp)
    if near_axis:
        warns.append(f"{near_axis} long straight edge(s) {NEAR_AXIS[0]:g}–{NEAR_AXIS[1]:g}° off level/plumb: fine for ONE outline, "
                     f"but never with a second outline or highlight running beside it (calculator b's sides)")
    for k, v in counts.items():
        (warns if "strokes" in k else notes).append(f"{v} {k}")
    if translucent > MAX_TRANSLUCENT:
        warns.append(f"{translucent} translucent layers (guide: < {MAX_TRANSLUCENT}); use kit.mix() for repeated details")
    if tiny:
        notes.append(f"{tiny} filled shape(s) thinner than {TINY:g} units (< 1 px at 128): check they still read or drop them")
    if optouts:
        notes.append("opt-outs: " + "; ".join(sorted(set(optouts))))
    return fails, warns, notes


# ------------------------------------------------------------------------------------------------------------- proof
def proof(rows: list[tuple[str, str]], out: str):
    from PySide6.QtCore import QByteArray, QRectF, Qt
    from PySide6.QtGui import QColor, QFont, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer

    def render(svg, px):
        im = QImage(px, px, QImage.Format.Format_ARGB32_Premultiplied)
        im.fill(QColor("#232427"))                       # the Atelier card colour, so edges are judged on it
        p = QPainter(im); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, px, px)); p.end()
        return im

    sizes = (128, 64, 48, 32, 16)
    pad, lab = 14, 22
    W = pad + sum(s + pad for s in sizes) + 384 + pad + 384 + pad
    H = pad + len(rows) * (384 + lab + pad)
    big = QImage(W, H, QImage.Format.Format_ARGB32_Premultiplied); big.fill(QColor("#18181a"))
    p = QPainter(big)
    fnt = QFont(); fnt.setPixelSize(14); p.setFont(fnt)
    y = pad
    for title, svg in rows:
        f, w, _n = lint(svg)
        p.setPen(QColor("#ff6b5e" if f else ("#e0b040" if w else "#7fd18b")))
        p.drawText(pad, y + 15, f"{title}   lint: {len(f)} fail, {len(w)} warn")
        x = pad
        for s in sizes:
            p.drawImage(x, y + lab, render(svg, s))
            x += s + pad
        im = render(svg, 128).scaled(384, 384, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)
        p.drawImage(x, y + lab, im); x += 384 + pad
        hi = render(svg, 1024)
        p.drawImage(QRectF(x, y + lab, 384, 384), hi, QRectF(64, 96, 448, 448))   # top-left quarter, smooth
        y += 384 + lab + pad
    p.end()
    big.save(out)


def main(argv):
    if len(argv) < 2 or argv[0] not in ("lint", "proof", "check"):
        print(__doc__); return 2
    cmd, args = argv[0], argv[1:]
    out = None
    if cmd in ("proof", "check"):
        out, args = args[0], args[1:]
    rows = [r for a in args for r in designs(a)]
    bad = 0
    if cmd in ("lint", "check"):
        for title, svg in rows:
            f, w, n = lint(svg)
            print(f"{'FAIL' if f else ('warn' if w else 'ok  ')}  {title}")
            for m in f:
                print("   FAIL", m)
            for m in w:
                print("   warn", m)
            for m in n:
                print("   note", m)
            bad += bool(f)
    if out:
        from PySide6.QtGui import QGuiApplication
        _app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
        proof(rows, out)
        print("proof:", out)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
