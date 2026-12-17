"""Skeuopear's ONE battery drawing (helper, not a part): the top-bar battery "B" and every battery-* status icon.
User (pack R3-2, 2026-12-17 02:30): option B = the number inside a wider battery, the level fills behind it, a bolt
(charging) or a plug (on AC, not charging) to its left; amber at <= 20 %, red at <= 10 %; "this battery icon must
integrate with the Skeuopear icon pack". So the outline, level fill, bolt and plug are drawn HERE, in the icon pack's
own drawing code (bolt/plug = glyphs.py "bolt"/"plug" on its 24 grid; the body = glyphs.py "battery" widened to hold a
number), and both users read this module:
  - parts/tray_placeholders.py: the theme's battery-* status icons (every name Breeze has), so popups, System Settings
    and notifications show the same battery as the bar;
  - parts/battery_bar.py: the plasmoid org.skeuopear.battery (QML) gets its geometry, colours and bolt/plug SVGs from
    geometry()/side_svg() at build time; it never has numbers of its own.
Geometry = R3B's option B preview (generators/drafts/battery_bar_previews.py on branch r3b, the picture the user chose):
1x px in the 25 px bar, body 30 x 14 outer, 1.3 px outline, radius 3.4, nub 1.8 x 4.8, number Ubuntu Medium 10.5 px.
Colours come from design/tokens.json (color.battery, color.text.dim, color.topbar.text), never from here.
Never: an Apple battery glyph or its proportions (SAFETY S5); a colour class on the icons (Plasma would recolour them)."""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # generators/ (image_build already has it)
from drafts import glyphs   # noqa: E402

# ---- B in the bar, 1x px ------------------------------------------------------------------------------------------
W, H, SW, R = 30.0, 14.0, 1.3, 3.4          # body outer size, outline width, corner radius
NUB_GAP, NUB_W, NUB_H, NUB_R = 0.4, 1.8, 4.8, 0.8
PAD = 1.0                                     # outline inner edge -> level fill
FILL_R = 1.8
FONT_PX, FONT_WEIGHT, NUM_DX, NUM_BASE = 10.5, 500, -0.6, 10.6   # number: size, Medium, optical centre shift, baseline
BAR_TOP = 5.5                                 # body top inside the 25 px bar content (R3B)
SIDE_SCALE = 0.5                              # the 24-grid bolt/plug at half size (10.4 px tall)
SIDE_GAP = {"bolt": 2.8, "plug": 3.0}         # bolt/plug right edge -> body
LEAD, TRAIL = 2.0, 6.0                        # before the bolt/plug (or 3.0 before a bare body), after the nub
SIDE_TOP = 7.3
# ---- status icons (22 px): same body, outline as thick as the pack's glyph stroke (glyphs.py width 1.8) -----------
ICON_SW, ICON_PAD = 1.6, 0.8                  # at 22 px (the glyph stroke 1.8 on 24 = 1.65 px); thinner pad: the level
                                              # must read at 16 px (with B's 1x 1.3 + 1.0 it was a 3.6 px sliver)
ICON_SIDE_SCALE = 0.42                        # bolt/plug in the body's middle (where the bar shows the number)


def bbox(name: str) -> tuple[float, float, float, float]:
    """x, y, w, h of a filled glyph (bolt, plug) on its 24 grid, from its own ops (paths: absolute points only)."""
    import re
    xs, ys = [], []
    for o in glyphs.ops(name):
        k, v = o[0], o[2:]
        if k == "R":
            x, y, w, h, _ = (float(a) for a in v.split(","))
            xs += [x, x + w]; ys += [y, y + h]
        elif k == "f":
            # walk the path: M/L/H/V absolute, h/v/a relative (only what bolt/plug use)
            cx = cy = 0.0
            for cmd, args in re.findall(r"([MLHVhvaAz])([^MLHVhvaAz]*)", v):
                n = [float(a) for a in re.findall(r"-?\d*\.?\d+", args)]
                if cmd in "ML":
                    for i in range(0, len(n), 2):
                        cx, cy = n[i], n[i + 1]; xs.append(cx); ys.append(cy)
                elif cmd == "H":
                    cx = n[0]; xs.append(cx)
                elif cmd == "V":
                    cy = n[0]; ys.append(cy)
                elif cmd == "h":
                    cx += n[0]; xs.append(cx)
                elif cmd == "v":
                    cy += n[0]; ys.append(cy)
                elif cmd == "a":
                    cx += n[5]; cy += n[6]; xs.append(cx); ys.append(cy)
                elif cmd == "A":
                    cx, cy = n[5], n[6]; xs.append(cx); ys.append(cy)
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def colours(T) -> dict:
    return {"text": T("color.topbar.text"), "dim": T("color.text.dim"), "fill": T("color.battery.fill"),
            "low": T("color.battery.low"), "critical": T("color.battery.critical"),
            "low_at": int(T("color.battery.low_at")), "critical_at": int(T("color.battery.critical_at"))}


def tone(pct: float, c: dict) -> str | None:
    """The colour step (outline, fill and number) or None for the plain grey/white look."""
    return c["critical"] if pct <= c["critical_at"] else c["low"] if pct <= c["low_at"] else None


def side_svg(name: str, colour: str, scale: float = SIDE_SCALE) -> str:
    """A bolt/plug as its own SVG, cropped to the glyph (QML Image source; w x h = bbox x scale)."""
    x, y, w, h = bbox(name)
    body = glyphs.render(name, stroke=colour, fill=colour)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * scale:.2f}" height="{h * scale:.2f}" '
            f'viewBox="{x} {y} {w} {h}">{body}</svg>\n')


def body_svg(x: float, y: float, lv: float, line: str, fill: str, sw: float = SW, w: float = W, h: float = H,
             r: float = R, opacity: float = 1.0, pad: float = PAD, fill_r: float = FILL_R) -> str:
    """Outline + nub + level fill (lv 0..1) at (x, y), outer size w x h."""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    g = (f'<g{op}><rect x="{x + sw / 2:.3f}" y="{y + sw / 2:.3f}" width="{w - sw:.3f}" height="{h - sw:.3f}" rx="{r}" '
         f'fill="none" stroke="{line}" stroke-width="{sw}"/>'
         f'<rect x="{x + w + NUB_GAP:.3f}" y="{y + h / 2 - NUB_H / 2:.3f}" width="{NUB_W}" height="{NUB_H}" '
         f'rx="{NUB_R}" fill="{line}"/>')
    iw, ih = w - 2 * sw - 2 * pad, h - 2 * sw - 2 * pad
    if lv > 0:
        g += (f'<rect x="{x + sw + pad:.3f}" y="{y + sw + pad:.3f}" width="{max(iw * lv, 1.2):.3f}" height="{ih:.3f}" '
              f'rx="{min(fill_r, ih / 2):.3f}" fill="{fill}"/>')
    return g + "</g>"


def side_at(name: str, x: float, y: float, colour: str, scale: float, halo: str | None = None) -> str:
    """The bolt/plug glyph with its bbox's top-left at (x, y)."""
    bx, by, _, _ = bbox(name)
    at = dict(x=x - bx * scale, y=y - by * scale, scale=scale)
    g = ""
    if halo:   # a thin dark edge under it, so a light bolt reads over the level fill (status icons)
        g = glyphs.render(name, stroke=halo, fill=halo, **at).replace(
            f'fill="{halo}"', f'fill="{halo}" stroke="{halo}" stroke-width="{1.6 / scale:.2f}" stroke-linejoin="round"')
    return g + glyphs.render(name, stroke=colour, fill=colour, **at)


def bar_layout(mode: str) -> dict:
    """Where things sit in the bar for a mode (bat / chg / ac): side glyph x, body x, total width (1x px)."""
    side = {"chg": "bolt", "ac": "plug"}.get(mode)
    if side:
        _, _, w, _ = bbox(side)
        x0 = LEAD + w * SIDE_SCALE + SIDE_GAP[side]
    else:
        x0 = 3.0
    return {"side": side, "side_x": LEAD, "body_x": x0, "width": x0 + W + TRAIL}


def bar_svg(pct: int, mode: str, c: dict, s: float = 1.0) -> str:
    """The whole B as the plasmoid draws it (for sheets/tests), 25 px tall at scale s."""
    L = bar_layout(mode)
    t = tone(pct, c)
    g = ""
    if L["side"]:
        g += side_at(L["side"], L["side_x"], SIDE_TOP, c["text"] if L["side"] == "bolt" else c["dim"], SIDE_SCALE)
    g += body_svg(L["body_x"], BAR_TOP, pct / 100, t or c["dim"], t or c["fill"])
    g += (f'<text x="{L["body_x"] + W / 2 + NUM_DX}" y="{BAR_TOP + NUM_BASE}" font-family="Ubuntu" '
          f'font-size="{FONT_PX}" font-weight="{FONT_WEIGHT}" fill="{t or c["text"]}" text-anchor="middle">{pct}</text>')
    w = L["width"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * s:.0f}" height="{25 * s:.0f}" '
            f'viewBox="0 0 {w} 25"><g>{g}</g></svg>\n')


def status_glyph(name: str, lv: float | None, c: dict, size: float = 22.0) -> str:
    """A battery-* status icon's drawing in a size x size box: the same body (wider than tall, nub right), level fill,
    the colour step by the level the NAME says (battery-020 amber, -010/-000 red), and for -charging a bolt / for
    -charged a plug in the body's middle, where the bar shows the number. battery-missing: faint outline, no fill."""
    stem = name.removesuffix("-symbolic")
    missing = "missing" in stem
    lv = .72 if lv is None else lv                  # profile icons (no level): as the placeholders were
    t = None if missing else tone(round(lv * 100), c)
    total = W + NUB_GAP + NUB_W
    k = (size - 0.8) / total
    w, h = W * k, H * k
    x, y = 0.4, (size - h) / 2
    sw = ICON_SW * size / 22
    g = body_svg(x, y, 0 if missing else lv, t or c["dim"], t or c["dim"], sw=sw, w=w, h=h, r=R * k * 1.15,
                 opacity=.45 if missing else 1, pad=ICON_PAD * size / 22, fill_r=FILL_R * k)
    side = "bolt" if stem.endswith("-charging") or "-charging-" in stem else "plug" if "charged" in stem else None
    if side:
        bx, by, bw, bh = bbox(side)
        sc = ICON_SIDE_SCALE * size / 22
        g += side_at(side, x + w / 2 - bw * sc / 2, y + h / 2 - bh * sc / 2, c["text"], sc, halo="#262626")
    return g


def geometry_js(c: dict) -> str:
    """contents/ui/geometry.js for the plasmoid: every number and colour it draws with (generated, never edited)."""
    import json
    lay = {m: bar_layout(m) for m in ("bat", "chg", "ac")}
    side = {}
    for n in ("bolt", "plug"):
        _, _, w, h = bbox(n)
        side[n] = {"w": round(w * SIDE_SCALE, 3), "h": round(h * SIDE_SCALE, 3)}
    data = {"W": W, "H": H, "SW": SW, "R": R, "NUB_GAP": NUB_GAP, "NUB_W": NUB_W, "NUB_H": NUB_H, "NUB_R": NUB_R,
            "PAD": PAD, "FILL_R": FILL_R, "FONT_PX": FONT_PX, "FONT_WEIGHT": FONT_WEIGHT, "NUM_DX": NUM_DX,
            "NUM_BASE": NUM_BASE, "BAR_TOP": BAR_TOP, "SIDE_TOP": SIDE_TOP, "layout": lay, "side": side, "colour": c}
    return (".pragma library\n// GENERATED by generators/theme/parts/_battery.py (Skeuopear icon pack's battery drawing). Do not edit.\n"
            f"var G = {json.dumps(data, indent=1, sort_keys=True)};\n")
