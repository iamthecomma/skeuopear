"""Draft icon families, drawn from scratch in code (rough brainstorm versions for the user to pick from in Atelier).

Every function returns a complete 128x128 SVG string. A style is one of the dicts in STYLES; each theme has three
(variants a, b, c). Skeuopear = the Mountain Lion look on dark; Cyberpear = the same parts as a cyan CRT skin.
QtSvg (what KDE draws icons with) renders gradients and feGaussianBlur; nothing else fancy is used.
"""
from __future__ import annotations
from . import glyphs as GL

S = 128
STYLES = {
    "pear": {
        "a": {"name": "Glossy 10.8", "mode": "aqua", "gloss": True,
              "folder": ("#a9d4f5", "#6fb0e6", "#5b9bd5", "#3f7fbf"), "emboss": ("#3a74b0", "#d6ecfc"),
              "paper": ("#ffffff", "#e9e9e9", "#b9b9b9"), "ink": "#4a4a4a",
              "metal": ("#f4f4f4", "#c9c9c9", "#8e8e8e"), "outline": "#4b4b4b", "tile": "medallion"},
        "b": {"name": "Graphite", "mode": "aqua", "gloss": False,
              "folder": ("#7b828b", "#5d636b", "#4a4f56", "#3a3e44"), "emboss": ("#2b2e33", "#8e959e"),
              "paper": ("#4a4d52", "#3b3e43", "#24262a"), "ink": "#d8d8d8",
              "metal": ("#8a8d92", "#5c5f64", "#36383c"), "outline": "#1c1d20", "tile": "graphite"},
        "c": {"name": "Soft modern", "mode": "aqua", "gloss": False,
              "folder": ("#74bdf7", "#5aaaf0", "#4b98e0", "#3a86cf"), "emboss": ("#2f78c2", None),
              "paper": ("#fbfbfb", "#f1f1f1", "#cfcfcf"), "ink": "#6a6a6a",
              "metal": ("#e2e2e2", "#c4c4c4", "#a6a6a6"), "outline": "#6a6a6a", "tile": "squircle"},
    },
    "cyber": {
        "a": {"name": "Neon hairline", "mode": "cyber", "line": "#8ff7ff", "glow": "#2fe6ff", "bg": "#03080b", "fill": None,
              "frame": "brackets", "sw": 2.2},
        "b": {"name": "Phosphor fill", "mode": "cyber", "line": "#b8fbff", "glow": "#36d6e6", "bg": "#041014", "fill": "#36d6e6",
              "frame": "scan", "sw": 3.0},
        "c": {"name": "Teal HUD", "mode": "cyber", "line": "#5fd3c9", "glow": "#1f9e95", "bg": "#020b0a", "fill": None,
              "frame": "dots", "sw": 1.6},
    },
}


def svg(body: str, defs: str = "", size=S) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<defs>{defs}</defs>{body}</svg>')


def lin(id_, stops, x1=0, y1=0, x2=0, y2=1):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def blur(id_, sd):
    return f'<filter id="{id_}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{sd}"/></filter>'


SHADOW = blur("sh", 2.2)


def drop(shape: str, dy=3, op=0.45) -> str:
    """A soft contact shadow under a shape (same shape, black, blurred, shifted)."""
    return f'<g transform="translate(0 {dy})" opacity="{op}" filter="url(#sh)">{shape}</g>'


def glyph_at(name, box, colour, width=1.8, fill_opacity=None, extra=""):
    x, y, w = box
    return GL.render(name, stroke=colour, width=width * w / 24, x=x, y=y, scale=w / 24, fill_opacity=fill_opacity, extra=extra)


# ================================================================== Cyberpear: one renderer for every family
def _cyber(st, glyph, *, shape="tile", label="", accent=None):
    line, glow = st["line"], accent or st["glow"]
    defs = blur("gl", 3.2) + blur("gl2", 1.2)
    body = []
    if shape == "folder":
        outline = "M14 34a6 6 0 0 1 6-6h28l8 8h52a6 6 0 0 1 6 6v58a6 6 0 0 1-6 6H20a6 6 0 0 1-6-6z"
    elif shape == "page":
        outline = "M30 10h46l24 24v84H30z M76 10v24h24"
    elif shape == "tile":
        outline = "M14 14h100v100H14z" if st["frame"] != "dots" else "M20 12h88l8 8v88l-8 8H20l-8-8V20z"
    else:
        outline = ""
    if outline:
        if st["fill"]:
            body.append(f'<path d="{outline}" fill="{st["bg"]}"/>')
            # phosphor scan lines inside the shape
            lines = "".join(f'<rect x="14" y="{y}" width="100" height="1.4" fill="{st["fill"]}" opacity="0.16"/>' for y in range(14, 116, 4))
            body.append(f'<g>{lines}</g>')
        else:
            body.append(f'<path d="{outline}" fill="{st["bg"]}" fill-opacity="0.85"/>')
        body.append(f'<path d="{outline}" fill="none" stroke="{glow}" stroke-width="{st["sw"] + 2}" opacity="0.55" filter="url(#gl)"/>')
        body.append(f'<path d="{outline}" fill="none" stroke="{line}" stroke-width="{st["sw"] * 0.6:.2f}"/>')
    if st["frame"] == "brackets" and shape == "tile":
        b = "M8 26V8h18M102 8h18v18M120 102v18h-18M26 120H8v-18"
        body.append(f'<path d="{b}" fill="none" stroke="{line}" stroke-width="2.4"/>')
    if st["frame"] == "dots":
        for x, y in ((12, 20), (20, 12), (108, 12), (116, 20), (116, 108), (108, 116), (20, 116), (12, 108)):
            body.append(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{line}"/>')
    gbox = {"folder": (36, 46, 56), "page": (41, 44, 48), "tile": (30, 30, 68), "none": (14, 14, 100)}[shape]
    w = st["sw"] / 1.2
    body.append(glyph_at(glyph, gbox, glow, width=w + 2.4, extra=' filter="url(#gl)" opacity="0.8"'))
    body.append(glyph_at(glyph, gbox, line, width=w, fill_opacity=0.55 if st["fill"] else None))
    if label:
        y = 108 if shape == "page" else 120
        body.append(f'<text x="{65 if shape == "page" else 64}" y="{y}" font-family="monospace" font-size="15" font-weight="bold" '
                    f'letter-spacing="1.5" text-anchor="middle" fill="{line}">{label}</text>')
    return svg("".join(body), defs)


# ================================================================== Skeuopear families
def folder(st, emblem=None, open_=False):
    if st["mode"] == "cyber":
        return _cyber(st, emblem or "folder", shape="folder" if emblem else "none")
    c0, c1, c2, c3 = st["folder"]
    defs = SHADOW + lin("fb", [(0, c2), (1, c3)]) + lin("ff", [(0, c0), (1, c1)])
    back = "M10 30a6 6 0 0 1 6-6h30a6 6 0 0 1 5 2.5l5 6.5h56a6 6 0 0 1 6 6v64a6 6 0 0 1-6 6H16a6 6 0 0 1-6-6z"
    front = "M10 46a6 6 0 0 1 6-6h96a6 6 0 0 1 6 6v58a6 6 0 0 1-6 6H16a6 6 0 0 1-6-6z" if not open_ else \
        "M18 52a6 6 0 0 1 6-5h94a5 5 0 0 1 5 6l-7 52a6 6 0 0 1-6 5H14a5 5 0 0 1-5-6z"
    body = [drop(f'<path d="{back}"/>'), f'<path d="{back}" fill="url(#fb)"/>',
            '<rect x="16" y="36" width="96" height="16" rx="3" fill="#ffffff" opacity="0.9"/>' if st["gloss"] else
            '<rect x="16" y="36" width="96" height="14" rx="3" fill="#ffffff" opacity="0.25"/>',
            f'<path d="{front}" fill="url(#ff)"/>']
    if st["gloss"]:
        body.append('<path d="M16 42h96a4 4 0 0 1 4 4v2H12v-2a4 4 0 0 1 4-4z" fill="#ffffff" opacity="0.55"/>')
    body.append(f'<path d="{front}" fill="none" stroke="#000" stroke-opacity="0.18" stroke-width="1"/>')
    if emblem:
        e, hi = st["emboss"]
        box = (42, 54, 44)
        if hi:
            body.append(glyph_at(emblem, (box[0], box[1] + 1.2, box[2]), hi, width=2.0, extra=' opacity="0.7"'))
        body.append(glyph_at(emblem, box, e, width=2.0))
    return svg("".join(body), defs)


def document(st, label="", glyph=None, accent="#3a78d8"):
    if st["mode"] == "cyber":
        return _cyber(st, glyph or "lines", shape="page", label=label)
    p0, p1, edge = st["paper"]
    defs = SHADOW + lin("pp", [(0, p0), (1, p1)]) + lin("fold", [(0, p1), (1, p0)], 0, 0, 1, 1)
    page = "M26 8h52l26 26v84a2 2 0 0 1-2 2H26a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z"
    body = [drop(f'<path d="{page}"/>', dy=2, op=0.4), f'<path d="{page}" fill="url(#pp)" stroke="{edge}" stroke-width="1"/>',
            f'<path d="M78 8v22a4 4 0 0 0 4 4h22" fill="url(#fold)" stroke="{edge}" stroke-width="1"/>']
    if st["tile"] == "graphite":          # coloured band at the top of dark paper
        body.append(f'<path d="M24 10a2 2 0 0 1 2-2h52v8H24z" fill="{accent}"/>')
    if glyph:
        body.append(glyph_at(glyph, (40, 40, 48), accent if st["tile"] != "squircle" else accent, width=2.2,
                             fill_opacity=0.9))
    if label:
        if st["tile"] == "squircle":
            body.append(f'<rect x="34" y="94" width="60" height="18" rx="5" fill="{accent}"/>')
            body.append(f'<text x="64" y="108" font-family="sans-serif" font-size="13" font-weight="bold" text-anchor="middle" fill="#fff">{label}</text>')
        else:
            body.append(f'<text x="64" y="110" font-family="sans-serif" font-size="14" font-weight="bold" text-anchor="middle" fill="{st["ink"]}">{label}</text>')
    return svg("".join(body), defs)


def tile(st, glyph, accent="#3a78d8", accent2=None):
    """App / preference-pane icon. a = aluminium medallion (System-Preferences-like round object), b = graphite tile
    with a coloured glyph, c = colour squircle with a white glyph."""
    if st["mode"] == "cyber":
        return _cyber(st, glyph, shape="tile")
    accent2 = accent2 or _shade(accent, -0.35)
    defs = SHADOW + lin("ac", [(0, _shade(accent, 0.25)), (1, accent2)])
    m0, m1, m2 = st["metal"]
    defs += lin("mt", [(0, m0), (0.5, m1), (1, m2)])
    body = []
    if st["tile"] == "medallion":
        body += [drop('<circle cx="64" cy="64" r="54"/>'), '<circle cx="64" cy="64" r="54" fill="url(#mt)" stroke="#5a5a5a" stroke-width="1.2"/>',
                 '<circle cx="64" cy="64" r="44" fill="url(#ac)"/>',
                 '<path d="M24 56a40 30 0 0 1 80 0z" fill="#fff" opacity="0.28"/>',
                 glyph_at(glyph, (36, 37, 56), "#ffffff", width=2.6, fill_opacity=0.95)]
    elif st["tile"] == "graphite":
        body += [drop('<rect x="10" y="10" width="108" height="108" rx="24"/>'),
                 '<rect x="10" y="10" width="108" height="108" rx="24" fill="url(#mt)"/>',
                 '<rect x="10.5" y="10.5" width="107" height="107" rx="23.5" fill="none" stroke="#ffffff" stroke-opacity="0.12"/>',
                 glyph_at(glyph, (30, 30, 68), accent, width=2.4, fill_opacity=0.9)]
    else:
        body += [drop('<rect x="10" y="10" width="108" height="108" rx="26"/>'),
                 '<rect x="10" y="10" width="108" height="108" rx="26" fill="url(#ac)"/>',
                 glyph_at(glyph, (30, 31, 68), "#000000", width=2.4, extra=' opacity="0.18"'),
                 glyph_at(glyph, (30, 29, 68), "#ffffff", width=2.4, fill_opacity=0.95)]
    return svg("".join(body), defs)


def thing(st, glyph, accent=None, emblem=None):
    """A device or object drawn as a solid thing: the glyph's outline thickened in a material (metal / graphite)."""
    if st["mode"] == "cyber":
        return _cyber(st, glyph, shape="none")
    m0, m1, m2 = st["metal"]
    defs = SHADOW + lin("mt", [(0, m0), (0.55, m1), (1, m2)])
    box = (8, 8, 112)
    body = [f'<g transform="translate(0 3)" opacity="0.45" filter="url(#sh)">{glyph_at(glyph, box, "#000", width=4.2)}</g>',
            glyph_at(glyph, box, st["outline"], width=4.6),
            glyph_at(glyph, box, "url(#mt)", width=3.0)]
    if st["gloss"]:
        body.append(glyph_at(glyph, (box[0], box[1] - 0.8, box[2]), "#ffffff", width=0.8, extra=' opacity="0.6"'))
    if accent:
        body.append(glyph_at(glyph, box, accent, width=1.0, extra=' opacity="0.55"'))
    if emblem:
        body.append('<circle cx="98" cy="98" r="22" fill="#1d1f22" stroke="#ffffff" stroke-opacity="0.25"/>')
        body.append(glyph_at(emblem, (84, 84, 28), accent or "#7cc0ff", width=2.4))
    return svg("".join(body), defs)


def badge(st, glyph, accent):
    """Dialog / action icons (error, info, warning, eject)."""
    if st["mode"] == "cyber":
        return _cyber(st, glyph, shape="none", accent=accent if st["frame"] == "dots" else None)
    defs = SHADOW + lin("ac", [(0, _shade(accent, 0.3)), (1, _shade(accent, -0.25))])
    body = [glyph_at(glyph, (6, 8, 116), "#000", width=3.5, extra=' opacity="0.4" filter="url(#sh)"')]
    if st["tile"] == "medallion":
        body += [glyph_at(glyph, (6, 6, 116), "url(#ac)", width=3.4, fill_opacity=1),
                 glyph_at(glyph, (6, 5, 116), "#ffffff", width=0.7, extra=' opacity="0.5"')]
    elif st["tile"] == "graphite":
        body += [glyph_at(glyph, (6, 6, 116), "#2a2c30", width=4.2), glyph_at(glyph, (6, 6, 116), accent, width=2.2)]
    else:
        body += [glyph_at(glyph, (6, 6, 116), accent, width=3.0)]
    return svg("".join(body), defs)


def symbolic(st, glyph, variant):
    """Monochrome icons recoloured by Plasma (class ColorScheme-Text). a = KDE weight, b = thin, c = bold duotone."""
    style = '<style>.ColorScheme-Text{color:#dedede}</style>'
    if st["mode"] == "cyber":
        style = f'<style>.ColorScheme-Text{{color:{st["line"]}}}</style>'
    w, fo = {"a": (1.8, None), "b": (1.25, None), "c": (2.3, 0.4)}[variant]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">{style}'
            + GL.render(glyph, stroke="currentColor", width=w, cls="ColorScheme-Text", fill_opacity=fo) + "</svg>")


def _shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"
