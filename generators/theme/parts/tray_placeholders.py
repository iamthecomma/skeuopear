"""Tray placeholders: network and battery status icons drawn as the NEUTRAL GREY placeholders the user approved for the
top bar until their own icons are approved (DECIDED "Battery/Wi-Fi in the bar: grey placeholders", SC1: the Wi-Fi glyph =
three arcs + dot, the battery glyph = outline + level + nub, both in color.text.dim). Owner: round SKEUOPEAR (RVI).
Why: with no icon theme of ours, the tray shows Breeze's status icons, whose disconnected/low states are red.
Two routes, both covered, because Plasma reads tray icons from either:
  1. icon theme `<id>` (Inherits=breeze-dark,hicolor) with ONLY status/scalable network-* and battery-* icons: one per
     name Breeze has in status/ (so every state an applet asks for), everything else falls through to Breeze dark;
  2. the Plasma style's icons/network.svg: one element per id of the stock style's icons/network.svgz (Plasma themes
     fall back to that file for a missing one, and it carries Wi-Fi/mobile states).
Never: a colour class (ColorScheme-Text) on the glyphs: Plasma would recolour them white. Drawn here in code, no art files.
Retire: the `icons` part (approved drawings, NOT_YET in the image) writes the same icons/<id> after this one (ORDER 30)
and its index.theme replaces this one's: when it joins IMAGE_PARTS it must list status/scalable too (or draw these names)."""
import gzip, math, re
from pathlib import Path

ORDER = 25
PURPOSE = "tray placeholders (grey network/battery status icons until approved ones exist)"
BREEZE = [Path("/usr/share/icons/breeze-dark/status"), Path("/usr/share/icons/breeze/status")]
STOCK_NET = Path("/usr/share/plasma/desktoptheme/default/icons/network.svgz")
FALLBACK = (["network-wired", "network-wired-activated", "network-wired-disconnected", "network-offline",
             "network-unavailable", "network-wireless-disconnected", "network-limited", "network-vpn"]
            + [f"network-wireless-{n}" for n in (0, 20, 40, 60, 80, 100)]
            + [f"battery-{n:03d}{c}" for n in range(0, 101, 10) for c in ("", "-charging")] + ["battery-missing"])
OFF = re.compile(r"disconnected|offline|unavailable|-off$|-off-|error|missing|no-route|limited|acquiring|-0(-|$)|-00(-|$)")


def level(name: str):
    """0..1 from the name (battery-070-charging -> .7, network-wireless-60 -> .6), None if it names none."""
    words = {"full": 1, "good": .8, "medium": .5, "low": .2, "caution": .1, "empty": 0, "missing": 0,
             "excellent": 1, "ok": .6, "weak": .3, "none": 0}
    for part in name.removesuffix("-symbolic").split("-")[1:]:
        if part.isdigit():
            return min(int(part), 100) / 100
        if part in words:
            return words[part]
    return None


def wifi(name: str, c: str, cx=11.0, cy=16.0) -> str:
    """SC1's wifi_glyph: arcs r 3/7/11 from 50 to 130 degrees, 1.8 px round caps, dot r 1.6. Off states and arcs above
    the signal level at 35 % (as SC1's network popup draws weaker networks)."""
    lv, off = level(name), bool(OFF.search(name.removesuffix("-symbolic")))
    out = []
    for i, r in enumerate((3, 7, 11)):
        on = not off and (lv is None or lv >= (i + .5) / 3 or (i == 0 and lv > 0))
        a, b = math.radians(50), math.radians(130)
        x1, y1, x2, y2 = cx + r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(b), cy - r * math.sin(b)
        out.append(f'<path d="M{x1:.2f} {y1:.2f}A{r} {r} 0 0 0 {x2:.2f} {y2:.2f}" fill="none" stroke="{c}" '
                   f'stroke-width="1.8" stroke-linecap="round" opacity="{1 if on else .35}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{c}" opacity="{.35 if off else 1}"/>')
    return "".join(out)


def battery(name: str, c: str, x=0.0, y=5.5) -> str:
    """SC1's battery_glyph (22 x 11 outline, 1.2 px, radius 2.5; fill = level; nub 2 x 5), scaled to fit 22 px."""
    lv = level(name)
    lv = .72 if lv is None else lv
    s = 22 / 24.5
    g = (f'<g transform="translate({x} {y}) scale({s:.4f})">'
         f'<rect x=".6" y=".6" width="22" height="11" rx="2.5" fill="none" stroke="{c}" stroke-width="1.2"/>'
         f'<rect x="22.5" y="3.6" width="2" height="5" rx="1" fill="{c}"/>')
    if lv > 0:
        g += f'<rect x="2.6" y="2.6" width="{18 * lv:.2f}" height="7" rx="1" fill="{c}"/>'
    return g + "</g>"


def glyph(name: str, c: str) -> str:
    return battery(name, c) if name.startswith("battery") else wifi(name, c)


def names() -> tuple[list[str], str]:
    got = set()
    for d in BREEZE:
        for f in d.glob("*/*.svg") if d.is_dir() else []:
            if f.stem.startswith(("network-", "battery-")):
                got.add(f.stem)
    return (sorted(got), "Breeze status names") if got else (sorted(FALLBACK), "built-in list (no Breeze here)")


def build(ctx):
    grey = ctx.T("color.text.dim")
    made = []
    if True:   # icon theme route
        rel = f"icons/{ctx.id}"
        d = ctx.build / rel / "status/scalable"; d.mkdir(parents=True, exist_ok=True)
        lst, src = names()
        for n in lst:
            (d / f"{n}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" '
                                        f'viewBox="0 0 22 22">{glyph(n, grey)}</svg>\n')
        (ctx.build / rel / "index.theme").write_text(
            f"[Icon Theme]\nName={ctx.name}\nComment={ctx.desc} (tray placeholders; everything else is Breeze dark)\n"
            "Inherits=breeze-dark,hicolor\nDirectories=status/scalable\n\n"
            "[status/scalable]\nSize=22\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Status\n")
        ctx.defaults.append(("[kdeglobals][Icons]", {"Theme": ctx.id}))
        ctx.notes.append(f"tray placeholders: icon theme {ctx.id} with {len(lst)} grey network/battery icons ({src})")
        made.append(rel)
    ids = re.findall(r'id="(network-[^"]+|flightmode-[^"]+)"', gzip.decompress(STOCK_NET.read_bytes()).decode()) \
        if STOCK_NET.exists() else [n for n in FALLBACK if n.startswith("network-")]
    style = ctx.build / f"plasma/desktoptheme/{ctx.id}"
    if style.is_dir():
        cells = []
        for i, n in enumerate(dict.fromkeys(ids)):
            x, y = (i % 16) * 24, (i // 16) * 24
            cells.append(f'<g id="{n}"><rect x="{x}" y="{y}" width="22" height="22" fill="none"/>'
                         f'<g transform="translate({x} {y})">{glyph(n, grey)}</g></g>')
        rows = (len(cells) + 15) // 16
        (style / "icons").mkdir(exist_ok=True)
        (style / "icons/network.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{16 * 24}" height="{rows * 24}">' + "".join(cells) + "</svg>\n")
        ctx.notes.append(f"tray placeholders: Plasma style icons/network.svg, {len(cells)} elements")
        made.append(f"plasma/desktoptheme/{ctx.id}/icons")   # image_build copies each part's own outputs right after it
    return made
