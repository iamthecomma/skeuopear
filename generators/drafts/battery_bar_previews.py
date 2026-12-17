"""R3B design previews: a top-bar battery whose charge reads at a glance (user 2026-12-17 via UC3: "the battery icon in the top
bar does not allow a quick read of the battery %"). PREVIEWS ONLY: nothing here is wired into the image.

Each option is drawn in code (no art files, no Apple glyph) on a crop of a REAL top-bar shot (RUN2/RVI/2015-desktop.png,
1280 x 800, 25 px bar), between the Wi-Fi placeholder and the tray chevron, at 1x and 2x, for the states
100 / 64 / 18 / 5 % on battery, 64 % charging and full on AC. The 2x background is the 1x shot upscaled (Lanczos): only
the battery drawing is a true 2x render.

    python3 -m generators.drafts.battery_bar_previews <shot.png> <out dir>
"""
from __future__ import annotations
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BAR_H = 25
SPLIT = 1149                     # between the Wi-Fi placeholder (ends 1147) and the tray chevron (starts 1156)
LEFT0, RIGHT1 = 1060, 1280       # strip taken from the shot
BG_X = 960                       # an empty stretch of bar used under the battery drawing
TEXT = "#ececec"                 # color.topbar.text (the clock)
GLYPH = "#8e8e8e"                # color.text.dim (today's grey placeholders, Wi-Fi included)
AMBER = "#f5a623"                # low (<= 20 %)
RED = "#ff5c50"                  # critical (<= 10 %)
FONT = "Ubuntu"
STATES = [("100 %", 100, "bat"), ("64 %", 64, "bat"), ("18 %", 18, "bat"), ("5 %", 5, "bat"),
          ("64 % charging", 64, "chg"), ("full, on AC", 100, "ac")]
BOLT = "M3.6 0L0 5.8h2.7L1.9 10.4 6.2 4.4H3.4L4.3 0z"          # 6.2 x 10.4


def tone(p: int, step: bool) -> str | None:
    if not step:
        return None
    return RED if p <= 10 else AMBER if p <= 20 else None


def bolt(x, y, fill, stroke="#262626", s=1.0):
    return (f'<path transform="translate({x} {y}) scale({s})" d="{BOLT}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{1.1 / s:.2f}" stroke-linejoin="round" paint-order="stroke"/>')


def plug(x, y, c):
    """Mains plug, 7 x 10: two pins, body, cable."""
    return (f'<g fill="{c}"><rect x="{x + 1.2}" y="{y}" width="1.2" height="3" rx=".5"/>'
            f'<rect x="{x + 4.6}" y="{y}" width="1.2" height="3" rx=".5"/>'
            f'<path d="M{x} {y + 3}h7v2.6a3.5 3.5 0 0 1-2.6 3.4V{y + 10.4}h-1.8V{y + 9}A3.5 3.5 0 0 1 {x} {y + 5.6}z"/></g>')


def outline(x, y, w, h, c, lv, fill, r=2.6, sw=1.2):
    """Battery body w x h (outer), nub on the right, inner fill = level."""
    g = (f'<rect x="{x + sw / 2}" y="{y + sw / 2}" width="{w - sw}" height="{h - sw}" rx="{r}" fill="none" '
         f'stroke="{c}" stroke-width="{sw}"/>'
         f'<rect x="{x + w + .4}" y="{y + h / 2 - 2.4}" width="1.8" height="4.8" rx=".8" fill="{c}"/>')
    iw = w - 2 * sw - 2
    if lv > 0:
        g += (f'<rect x="{x + sw + 1}" y="{y + sw + 1}" width="{max(iw * lv, 1.2):.2f}" height="{h - 2 * sw - 2}" '
              f'rx="{max(r - 1.6, .6)}" fill="{fill}"/>')
    return g


def text(x, y, s, c, size=13, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{c}" '
            f'text-anchor="{anchor}">{s}</text>')


# ---- the options: each returns (width in 1x px, svg body) for one state -------------------------------------------
def opt_a(p, mode):
    """Plasma's own 'Show battery percentage on icon when not fully charged' (config only): the stock applet lays a
    small badge (smallest readable font) over the lower part of the 16 px icon; no badge once fully charged."""
    w = 22
    lv = p / 100
    s = 16 / 22
    g = (f'<g transform="translate({(w - 16) / 2} 5) scale({s:.4f})"><g transform="translate(0 5.5) scale({22 / 24.5:.4f})">'
         f'{outline(0, 0, 23.2, 12.2, GLYPH, lv, GLYPH, r=2.5)}</g></g>')
    if mode == "chg":
        g += bolt(w / 2 - 3.1, 6.2, TEXT, s=.8)
    if mode != "ac":                                          # the stock applet hides the badge once fully charged on AC
        lab = f"{p}%"
        bw = 6.0 * len(lab) + 2
        g += (f'<rect x="{w - bw + 3}" y="13.2" width="{bw}" height="9.6" rx="2" fill="#1c1c1c" fill-opacity=".88"/>'
              + text(w + 3 - bw / 2, 21.2, lab, TEXT, size=10, anchor="middle"))
    return w + 3, g


def opt_b(p, mode, step=True):
    """Number inside a wider battery (30 x 14 at 1x); the level still fills behind the number; colour step <= 20 %
    (outline, fill and number). Charging bolt / mains plug sit left of the battery, as in C and D."""
    w, h, y0 = 30, 14, 5.5
    pre, x0 = "", 3
    if mode == "chg":
        pre, x0 = bolt(2, 7.3, TEXT, stroke="none"), 11
    elif mode == "ac":
        pre, x0 = plug(2, 7.3, GLYPH), 12
    c = tone(p, step)
    g = pre + outline(x0, y0, w, h, c or GLYPH, p / 100, c or "#5a5a5a", r=3.4, sw=1.3)
    g += text(x0 + w / 2 - .6, y0 + 10.6, str(p), c or TEXT, size=10.5, weight=500, anchor="middle")
    return x0 + w + 6, g


def opt_c(p, mode, step=True):
    """The 16 px grey glyph + the number beside it in the clock's font (Ubuntu 13 px); colour step <= 20 % on the
    number and the fill."""
    c = tone(p, step)
    num = f"{p}%"
    tw = 7.6 * len(str(p)) + 9.5
    x = 2
    pre = ""
    if mode == "chg":
        pre, x = bolt(2, 7.3, TEXT, stroke="none"), 11
    elif mode == "ac":
        pre, x = plug(2, 7.3, GLYPH), 12
    g = pre + text(x, 19, num, c or TEXT)
    gx = x + tw + 3
    s = 16 / 22
    g += (f'<g transform="translate({gx} 5) scale({s:.4f})"><g transform="translate(0 5.5) scale({22 / 24.5:.4f})">'
          f'{outline(0, 0, 23.2, 12.2, c or GLYPH, p / 100, c or GLYPH, r=2.5)}</g></g>')
    return int(gx + 16 + 4), g


def opt_d(p, mode, step=True):
    """No battery outline: the number in the clock's font with a thin level line under it (track = full width)."""
    c = tone(p, step)
    num = f"{p}%"
    x = 3
    pre = ""
    if mode == "chg":
        pre, x = bolt(2, 7.3, TEXT, stroke="none"), 11
    elif mode == "ac":
        pre, x = plug(2, 7.3, GLYPH), 12
    lw = 30
    g = pre + text(x + lw / 2, 18.4, num, c or TEXT, anchor="middle")
    g += (f'<rect x="{x}" y="20.6" width="{lw}" height="1.8" rx=".9" fill="{GLYPH}" fill-opacity=".35"/>'
          f'<rect x="{x}" y="20.6" width="{max(lw * p / 100, 1.8):.2f}" height="1.8" rx=".9" fill="{c or TEXT}"/>')
    return x + lw + 4, g


OPTIONS = {
    "A": ("Plasma's own badge on the icon", opt_a, "applet config only (showPercentage=true)"),
    "B": ("Number inside a wider battery", opt_b, "own compact view (QML) + colour-step"),
    "C": ("Number beside the grey battery", opt_c, "own compact view (QML) + colour-step"),
    "D": ("Number with a level line under it", opt_d, "own compact view (QML) + colour-step"),
}


# ---- rendering ---------------------------------------------------------------------------------------------------
def render_svg(body: str, w: int, scale: int) -> Image.Image:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * scale}" height="{BAR_H * scale}" '
           f'viewBox="0 0 {w} {BAR_H}">{body}</svg>')
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "a.svg", Path(d) / "a.png"
        src.write_text(svg)
        subprocess.run(["magick", "-background", "none", f"RSVG:{src}", f"PNG32:{out}"], check=True)
        return Image.open(out).convert("RGBA")


def strip(shot: Image.Image, w: int, body: str, scale: int) -> Image.Image:
    """Real bar left of SPLIT + empty bar w px wide + real bar from SPLIT, battery drawing on the empty part."""
    bar = shot.crop((0, 0, shot.width, BAR_H + 1))
    left, right = bar.crop((LEFT0, 0, SPLIT, BAR_H + 1)), bar.crop((SPLIT, 0, RIGHT1, BAR_H + 1))
    mid = bar.crop((BG_X, 0, BG_X + w, BAR_H + 1))
    s = Image.new("RGB", (left.width + w + right.width, BAR_H + 1))
    s.paste(left, (0, 0)); s.paste(mid, (left.width, 0)); s.paste(right, (left.width + w, 0))
    if scale != 1:
        s = s.resize((s.width * scale, s.height * scale), Image.LANCZOS)
    s = s.convert("RGBA")
    s.alpha_composite(render_svg(body, w, scale), (left.width * scale, 0))
    return s.convert("RGB")


def lum(hexc: str) -> float:
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return round((la + .05) / (lb + .05), 2)


def label_font(size):
    for p in ("~/.local/share/fonts/ubuntu/Ubuntu-Regular.ttf", "/usr/share/fonts/ubuntu/Ubuntu-Regular.ttf"):
        if Path(p).expanduser().exists():
            return ImageFont.truetype(str(Path(p).expanduser()), size)
    return ImageFont.load_default()


def sheet_for(key, shot, out: Path):
    title, fn, needs = OPTIONS[key]
    rows = []
    for lab, p, mode in STATES:
        w, body = fn(p, mode)
        rows.append((lab, strip(shot, w, body, 1), strip(shot, w, body, 2)))
    W = 40 + max(r[1].width for r in rows) + 30 + max(r[2].width for r in rows) + 30
    H = 90 + sum(max(r[2].height, 40) + 34 for r in rows)
    sh = Image.new("RGB", (W, H), "#1b1b1d")
    d = ImageDraw.Draw(sh)
    d.text((30, 18), f"Option {key} — {title}", fill="#ececec", font=label_font(22))
    d.text((30, 50), f"left: real size (1x) · right: 2x · needs: {needs}", fill="#9a9a9a", font=label_font(14))
    y = 90
    for lab, a, b in rows:
        d.text((30, y), lab, fill="#b4b4b4", font=label_font(14))
        sh.paste(a, (40, y + 22)); sh.paste(b, (40 + a.width + 30, y + 22))
        y += max(b.height, 40) + 34
    sh.save(out / f"option-{key}.png")
    return rows


def main(shot_path, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    shot = Image.open(shot_path).convert("RGB")
    allrows = {k: sheet_for(k, shot, out) for k in OPTIONS}
    # comparison: options x states, 2x, cropped to the tray (Wi-Fi .. clock start)
    cells = {k: [r[2].crop((2 * (1120 - LEFT0), 0, r[2].width - 2 * (RIGHT1 - 1185), r[2].height)) for r in rows]
             for k, rows in allrows.items()}
    cw = max(c.width for cs in cells.values() for c in cs)
    ch = cells["A"][0].height
    W, H = 260 + len(STATES) * (cw + 16) + 20, 70 + len(OPTIONS) * (ch + 40) + 40
    sh = Image.new("RGB", (W, H), "#1b1b1d")
    d = ImageDraw.Draw(sh)
    d.text((20, 14), "Top-bar battery: options side by side (2x)", fill="#ececec", font=label_font(22))
    for j, (lab, _, _) in enumerate(STATES):
        d.text((260 + j * (cw + 16), 48), lab, fill="#b4b4b4", font=label_font(14))
    for i, (k, cs) in enumerate(cells.items()):
        y = 72 + i * (ch + 40)
        d.text((20, y + 8), f"{k} · {OPTIONS[k][0]}", fill="#ececec", font=label_font(14))
        for j, c in enumerate(cs):
            sh.paste(c, (260 + j * (cw + 16), y))
    sh.save(out / "comparison.png")
    bg = "#%02x%02x%02x" % shot.crop((BG_X, 0, BG_X + 40, BAR_H)).resize((1, 1), Image.BOX).getpixel((0, 0))
    nums = {"bar background (mean of the empty bar)": bg,
            "number #ececec on bar": contrast(TEXT, bg), "grey glyph #8e8e8e on bar": contrast(GLYPH, bg),
            "amber on bar": contrast(AMBER, bg), "red on bar": contrast(RED, bg),
            "B: number #ececec on grey fill #5a5a5a": contrast(TEXT, "#5a5a5a"),
            "B: number #1e1e1e on amber fill": contrast("#1e1e1e", AMBER),
            "A: number #ececec on badge #1c1c1c": contrast(TEXT, "#1c1c1c")}
    (out / "contrast.json").write_text(json.dumps(nums, indent=1) + "\n")
    print(json.dumps(nums, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
