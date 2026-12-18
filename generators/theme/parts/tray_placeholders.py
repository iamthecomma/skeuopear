"""Tray placeholders: network and battery status icons drawn as the NEUTRAL GREY placeholders the user approved for the
top bar until their own icons are approved (DECIDED "Battery/Wi-Fi in the bar: grey placeholders", SC1: the Wi-Fi glyph =
three arcs + dot, in color.text.dim). Owner: round SKEUOPEAR (RVI).
Battery (R3G, user pack R3-2 2026-12-17): no longer a placeholder: every battery-* name is Skeuopear's one battery
drawing (_battery.py: the top-bar B's wide body, level fill, amber <= 20 % / red <= 10 % by the level the name says,
bolt for -charging and plug for -charged in the body's middle), so popups, Settings and notifications match the bar.
Why: with no icon theme of ours, the tray shows Breeze's status icons, whose disconnected/low states are red.
Two routes, both covered, because Plasma reads tray icons from either:
  1. icon theme `<id>` (Inherits=breeze-dark,hicolor) with ONLY status/scalable network-* and battery-* icons: one per
     name Breeze has in status/ (so every state an applet asks for), everything else falls through to Breeze dark;
  2. the Plasma style's icons/network.svg: one element per id of the stock style's icons/network.svgz (Plasma themes
     fall back to that file for a missing one, and it carries Wi-Fi/mobile states).
Colour (ART2, user pack ART1 "bandeja", 2026-12-18: "everything in the taskbar should have the same colour"): every
bar glyph is drawn in color.text.label, the colour the bar's menu text is drawn in (measured: the Skeuopear Plasma style has
no colors file, so the panel text is the scheme's Window/Header ForegroundNormal = color.text.label #e2e2e2); was the
dimmer color.text.dim. Hard-coded, not a colour class, because icon_raster also renders these to PNG.
States (ART2): Wi-Fi off = dimmed arcs + a slash in full colour; Do Not Disturb = a crescent moon (not a struck bell). Drawn here in code, no art files.
The `icons` part (approved drawings, in the image since R2N) writes the same icons/<id> after this one (ORDER 30): its
index.theme keeps listing status/scalable, and icon_raster renders these glyphs to PNG too (grey, same drawing)."""
import gzip, math, re
from pathlib import Path
from . import _battery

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


SLASHED = re.compile(r"disconnected|offline|unavailable|-off$|-off-|no-route")


def wifi(name: str, c: str, cx=11.0, cy=16.0) -> str:
    """SC1's wifi_glyph: arcs r 3/7/11 from 50 to 130 degrees, 1.8 px round caps, dot r 1.6. Off states and arcs above
    the signal level at 35 % (as SC1's network popup draws weaker networks); Wi-Fi off / disconnected (SLASHED) also get
    a full-colour slash over the dimmed arcs (ART2; no mask: KSvg/QtSvg)."""
    lv, off = level(name), bool(OFF.search(name.removesuffix("-symbolic")))
    out = []
    for i, r in enumerate((3, 7, 11)):
        on = not off and (lv is None or lv >= (i + .5) / 3 or (i == 0 and lv > 0))
        a, b = math.radians(50), math.radians(130)
        x1, y1, x2, y2 = cx + r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(b), cy - r * math.sin(b)
        out.append(f'<path d="M{x1:.2f} {y1:.2f}A{r} {r} 0 0 0 {x2:.2f} {y2:.2f}" fill="none" stroke="{c}" '
                   f'stroke-width="1.8" stroke-linecap="round" opacity="{1 if on else .35}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{c}" opacity="{.35 if off else 1}"/>')
    if SLASHED.search(name.removesuffix("-symbolic")):   # arcs already at 35 %: the slash reads over them, no mask
        out.append(f'<path d="M4.5 4.5L17.5 17.5" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>')
    return "".join(out)


# Tray names Breeze answers from outside status/ (devices/, actions/), so names() never saw them (ART1 census 2026-12-18 on
# the 2015's live theme): drawn in this family too (grey, 1.8 px, no colour class), from the drafts glyph vocabulary.
EXTRA = {"network-wireless-offline": None, "network-vpn": "vpn", "notifications": "bell",
         "notifications-disabled": "moon", "notifications-symbolic": "bell", "notifications-disabled-symbolic": "moon",
         "klipper-symbolic": "clipboard", "brightness-high-symbolic": "sun", "brightness-low-symbolic": "sun",
         # ART2: Disks & Devices' own tray icon (Breeze's until now): a USB stick in the family
         "device-notifier": "pendrive"}
# The bar's pear (Kickoff's icon in the top bar, ART2): the logo's pear as a line glyph in this family, on a SQUARE 22
# canvas (the splash pear.svg is cropped to 12.7 x 19.2 units: loaders that rasterise at its nominal size and scale up
# drew it soft and thick on the Retina bar). PEAR_LOOK picks the stroke; pack ART2 item "pera" shows A / B / C.
PEAR_NAME = "skeuopear-pear-symbolic"
PEAR_LOOKS = {"A": (1.25, True), "B": (1.25, False), "C": (1.5, True)}   # stroke px, leaf filled
PEAR_LOOK = "A"     # decided alone (AUTONOMOUS, ART2): thinnest, the approved symbolic weight b; he asked for thinner


def pear(c: str, look: str = PEAR_LOOK) -> str:
    w, leaf = PEAR_LOOKS[look]
    g = _vocab("pear", c, w)
    if not leaf:   # the leaf as an outline too
        g = g.replace(f'fill="{c}"/>', f'fill="none" stroke="{c}" stroke-width="{w / (22 / 24):.3f}" stroke-linejoin="round"/>')
    return g


# Not here: kdeconnectindicator (our colour app drawing ships as PNG, which KIconLoader takes before any SVG of ours).


def _vocab(glyph_name: str, c: str, width: float = 1.8) -> str:
    import sys
    gen = Path(__file__).resolve().parents[2]
    if str(gen) not in sys.path:
        sys.path.insert(0, str(gen))
    from theme import launcher_glyphs  # noqa: F401  (registers vpn, bell-off in the vocabulary)
    from drafts import glyphs as GL
    return GL.render(glyph_name, stroke=c, width=width, scale=22 / 24)


def glyph(name: str, c: str, bat: dict | None = None) -> str:
    """Battery names: Skeuopear's one battery drawing (_battery.py, the top-bar B's body, R3G); EXTRA: their glyph; the
    rest: Wi-Fi."""
    if name == PEAR_NAME:
        return pear(c)
    if name.startswith("battery"):
        return _battery.status_glyph(name, level(name), bat)
    if EXTRA.get(name):
        return _vocab(EXTRA[name], c)
    return wifi(name, c)


def names() -> tuple[list[str], str]:
    got = set()
    for d in BREEZE:
        for f in d.glob("*/*.svg") if d.is_dir() else []:
            if f.stem.startswith(("network-", "battery-")):
                got.add(f.stem)
    got |= set(EXTRA) | {PEAR_NAME}
    return (sorted(got), "Breeze status names + EXTRA") if len(got) > len(EXTRA) + 1 else (sorted(set(FALLBACK) | set(EXTRA) | {PEAR_NAME}), "built-in list (no Breeze here)")


def build(ctx):
    grey = ctx.T("color.text.label")    # ART2: the bar's text colour (name kept: one colour for every bar glyph)
    bat = _battery.colours(ctx.T)
    made = []
    if True:   # icon theme route
        rel = f"icons/{ctx.id}"
        d = ctx.build / rel / "status/scalable"; d.mkdir(parents=True, exist_ok=True)
        lst, src = names()
        for n in lst:
            (d / f"{n}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" '
                                        f'viewBox="0 0 22 22">{glyph(n, grey, bat)}</svg>\n')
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
                         f'<g transform="translate({x} {y})">{glyph(n, grey, bat)}</g></g>')
        rows = (len(cells) + 15) // 16
        (style / "icons").mkdir(exist_ok=True)
        (style / "icons/network.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{16 * 24}" height="{rows * 24}">' + "".join(cells) + "</svg>\n")
        ctx.notes.append(f"tray placeholders: Plasma style icons/network.svg, {len(cells)} elements")
        made.append(f"plasma/desktoptheme/{ctx.id}/icons")   # image_build copies every part's outputs after the last part
    return made
