"""Plasma style: the menu bar (top), the side Dock and the popups.
Base = Mountain Lion's own vector Plasma style (fedora-mac-desktop make_plasma_theme.py at _mlbase.PIN: original art,
no Apple files; never read from ~/.local/share).
Skeuopear redraws the panel backgrounds from the tokens: the top bar = color.topbar (SC1 'A Alumínio', darker, same grain,
highlight and line as the title bar), the Dock slab = color.dock (SC1 'B Vidro fumê'). Same 9-slice layout and margin
hints as make_plasma_theme.py panel_svg() (its comments explain the north margins and the popup mask).
Owner: round SKEUOPEAR. Never: a colour typed here."""
import json, re, shutil, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from ._paint import vgrad, hgrad, add_grain, rgba, uri, svg_doc
from . import _mlbase

ORDER = 20
PURPOSE = "Plasma style (top bar + Dock from the tokens, popups from Mountain Lion's own vector style)"
BASE = "FedoraMountainLionDark"            # the generator's folder for Mountain Lion Dark
SS = 2              # pieces at 2x, so they stay crisp on HiDPI (as make_plasma_theme.py)
BAR_H = 26          # the menu bar panel's visible thickness at 1x (features C3: 27 px panel incl. the hairline under it)


def topbar(T, H=BAR_H, W=40):
    tb = "color.topbar"
    im = vgrad(W * SS, H * SS, T(f"{tb}.stops"), round(255 * T(f"{tb}.alpha")))
    if T(f"{tb}.grain"):
        im = add_grain(im, T, T("color.titlebar.active.grain_opacity"))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W * SS, SS - 1), fill=rgba(T(f"{tb}.highlight")))
    d.rectangle((0, (H - 1) * SS, W * SS, H * SS), fill=rgba(T(f"{tb}.line")))
    return im


def dockslab(T, opaque, S=48):
    dk = "color.dock"; r = T("radius.dock") * SS
    a = 1.0 if opaque else T(f"{dk}.alpha")
    face = hgrad(S * SS, S * SS, T(f"{dk}.stops"), round(255 * a))
    if T(f"{dk}.grain"):
        face = add_grain(face, T, 0.8)
    mask = Image.new("L", face.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, S * SS - 1, S * SS - 1), r, fill=255)
    out = Image.new("RGBA", face.size, (0, 0, 0, 0)); out.paste(face, (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.line((r, SS, S * SS - r, SS), fill=rgba("#ffffff", T(f"{dk}.highlight_alpha")), width=SS)    # top glint
    d.rounded_rectangle((0, 0, S * SS - 1, S * SS - 1), r, outline=rgba(T(f"{dk}.edge"), T(f"{dk}.edge_alpha")), width=SS)
    return out


def sliced(prefix, im, m, x0, y0):
    W, H = im.width // SS, im.height // SS
    parts = {"topleft": (0, 0, m, m), "top": (m, 0, W - 2 * m, m), "topright": (W - m, 0, m, m),
             "left": (0, m, m, H - 2 * m), "center": (m, m, W - 2 * m, H - 2 * m), "right": (W - m, m, m, H - 2 * m),
             "bottomleft": (0, H - m, m, m), "bottom": (m, H - m, W - 2 * m, m), "bottomright": (W - m, H - m, m, m)}
    out, x = [], x0
    for name, (px, py, pw, ph) in parts.items():
        if pw <= 0 or ph <= 0:
            continue
        piece = im.crop((px * SS, py * SS, (px + pw) * SS, (py + ph) * SS))
        pid = f"{prefix}-{name}" if prefix else name
        out.append(f'<image id="{pid}" x="{x}" y="{y0}" width="{pw}" height="{ph}" preserveAspectRatio="none" xlink:href="{uri(piece)}"/>')
        x += pw + 8
    return out, H


def hints(prefix, x0, y0, l, t, r, b):
    p = f"{prefix}-" if prefix else ""
    return [f'<rect id="{p}hint-left-margin" x="{x0}" y="{y0}" width="{l}" height="1" fill="none"/>',
            f'<rect id="{p}hint-top-margin" x="{x0 + 10}" y="{y0}" width="1" height="{t}" fill="none"/>',
            f'<rect id="{p}hint-right-margin" x="{x0 + 20}" y="{y0}" width="{r}" height="1" fill="none"/>',
            f'<rect id="{p}hint-bottom-margin" x="{x0 + 30}" y="{y0}" width="1" height="{b}" fill="none"/>']


def panel_svg(T, opaque):
    body, y = [], 0
    bar = topbar(T)
    for prefix in ("north", "", "south"):
        els, h = sliced(prefix, bar, 2, 0, y)
        body += els + hints(prefix, 200, y, 2, 1, 2, 0 if prefix == "north" else 1)
        y += h + 6
    short = bar.copy(); short.paste((0, 0, 0, 0), (0, short.height - SS, short.width, short.height))
    els, h = sliced("mask-north", short, 2, 0, y); body += els; y += h + 6
    slab = dockslab(T, opaque)
    for prefix in ("west", "east"):
        els, h = sliced(prefix, slab, 8, 0, y)
        body += els + hints(prefix, 200, y, 4, 6, 4, 6)
        y += h + 6
    return svg_doc(body, 260, y)


def build(ctx):
    rel = f"plasma/desktoptheme/{ctx.id}"
    out = ctx.build / rel
    with tempfile.TemporaryDirectory() as td:
        shutil.copytree(_mlbase.generate("plasma", Path(td)) / BASE, out, symlinks=False)
    md = json.loads((out / "metadata.json").read_text())
    md["KPlugin"].update({"Id": ctx.id, "Name": ctx.name, "Description": ctx.desc, "Version": ctx.version,
                          "Authors": ctx.authors, "License": ctx.license})
    (out / "metadata.json").write_text(json.dumps(md, indent=1) + "\n")
    for sub, opaque in (("", False), ("translucent/", False), ("opaque/", True), ("solid/", True)):
        f = out / sub / "widgets/panel-background.svg"
        if f.parent.is_dir():
            f.write_text(panel_svg(ctx.T, opaque))
    # PERF2 (user 2026-12-18 "popups cannot run too slowly"; decided alone): no blur/contrast behind our popups and bar.
    # The dialog and menu-bar faces are opaque (alpha 255), so KWin's blur + contrast passes under them were invisible,
    # yet re-ran on every frame a popup or the bar repainted (Kickoff scrolling, popup fades) on a GPU with no preemption.
    rc = out / "plasmarc"
    rc.write_text(re.sub(r"(\[(?:ContrastEffect|BlurBehindEffect)\][^\[]*?)enabled=true", r"\1enabled=false",
                         rc.read_text()))
    ctx.defaults.append(("[plasmarc][Theme]", {"name": ctx.id}))
    return [rel]
