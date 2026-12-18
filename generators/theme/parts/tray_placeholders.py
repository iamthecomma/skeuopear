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
Never: a colour class (ColorScheme-Text) on the glyphs: Plasma would recolour them white. Drawn here in code, no art files.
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


# Tray names Breeze answers from outside status/ (devices/, actions/), so names() never saw them (ART1 census 2026-12-18 on
# the 2015's live theme): drawn in this family too (grey, 1.8 px, no colour class), from the drafts glyph vocabulary.
EXTRA = {"network-wireless-offline": None, "network-vpn": "vpn", "notifications": "bell",
         "notifications-disabled": "bell-off", "notifications-symbolic": "bell", "notifications-disabled-symbolic": "bell-off",
         "klipper-symbolic": "clipboard", "brightness-high-symbolic": "sun", "brightness-low-symbolic": "sun"}
# Not here: kdeconnectindicator (our colour app drawing ships as PNG, which KIconLoader takes before any SVG of ours).


def _vocab(glyph_name: str, c: str) -> str:
    import sys
    gen = Path(__file__).resolve().parents[2]
    if str(gen) not in sys.path:
        sys.path.insert(0, str(gen))
    from theme import launcher_glyphs  # noqa: F401  (registers vpn, bell-off in the vocabulary)
    from drafts import glyphs as GL
    return GL.render(glyph_name, stroke=c, width=1.8, scale=22 / 24)


def glyph(name: str, c: str, bat: dict | None = None) -> str:
    """Battery names: Skeuopear's one battery drawing (_battery.py, the top-bar B's body, R3G); EXTRA: their glyph; the
    rest: Wi-Fi."""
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
    got |= set(EXTRA)
    return (sorted(got), "Breeze status names + EXTRA") if len(got) > len(EXTRA) else (sorted(set(FALLBACK) | set(EXTRA)), "built-in list (no Breeze here)")


def build(ctx):
    grey = ctx.T("color.text.dim")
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
