"""Draft UI parts (rough brainstorm versions): window buttons, controls, pointers, wallpapers, the logo and the Plasma
panel/popup look. Each function returns a preview SVG (a strip showing the part's states) for Atelier; the build turns
the picked variant into the real theme files later (Aurorae, Kvantum, Xcursor, Plasma style).
"""
from __future__ import annotations
from . import glyphs as GL
from .icons import STYLES, blur, glyph_at, lin, _shade

PEAR_UI = {
    "a": {"face": ("#62666c", "#45484d"), "edge": "#1f2023", "hi": 0.35, "accent": ("#5aa9f6", "#1d6fd1"), "r": 5,
          "bar": ("#4b4e53", "#35383c"), "text": "#e6e6e6", "track": "#2a2c2f", "gloss": True},
    "b": {"face": ("#4b4e52", "#4b4e52"), "edge": None, "hi": 0.0, "accent": ("#2f80ed", "#2f80ed"), "r": 5,
          "bar": ("#3d3f43", "#3d3f43"), "text": "#e2e2e2", "track": "#2b2d30", "gloss": False},
    "c": {"face": ("#43464b", "#3a3c40"), "edge": "#5a5d62", "hi": 0.08, "accent": ("#58a0ff", "#2d7cf0"), "r": 8,
          "bar": ("#3a3c40", "#2f3134"), "text": "#e8e8e8", "track": "#26282b", "gloss": False},
}
TRAFFIC = {"close": ("#ff6a5f", "#d3372c"), "min": ("#ffcf4a", "#d89a12"), "max": ("#5fd25a", "#24a12a")}


def _svg(w, h, body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>'


def _cy(v):
    return STYLES["cyber"][v]


# ================================================================== shared control painter
class Paint:
    """Draws a rounded box in the variant's material; cyber variants draw hairlines with glow."""

    def __init__(self, theme, v):
        self.theme, self.v = theme, v
        self.defs = blur("gl", 2.2)
        self.n = 0
        if theme == "pear":
            u = PEAR_UI[v]
            self.u = u
            self.defs += lin("face", [(0, u["face"][0]), (1, u["face"][1])]) + lin("acc", [(0, u["accent"][0]), (1, u["accent"][1])])
            self.defs += lin("bar", [(0, u["bar"][0]), (1, u["bar"][1])])
        else:
            self.c = _cy(v)

    def box(self, x, y, w, h, r=None, on=False, hover=False, pressed=False, disabled=False, focus=False, round_=False):
        out = []
        if self.theme == "pear":
            u = self.u
            r = (h / 2 if round_ else (u["r"] if r is None else r))
            fill = "url(#acc)" if on else "url(#face)"
            op = ' opacity="0.45"' if disabled else ""
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{op}/>')
            if hover and not on:
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#fff" opacity="0.08"/>')
            if pressed:
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#000" opacity="0.22"/>')
            if u["gloss"] and not disabled:
                out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h / 2 - 1}" rx="{max(r - 1, 0)}" fill="#fff" opacity="{0.18 if not on else 0.28}"/>')
            if u["edge"]:
                out.append(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="{u["edge"]}"/>')
            if u["hi"]:
                out.append(f'<path d="M{x + r} {y + 1.5}h{w - 2 * r}" stroke="#fff" stroke-opacity="{u["hi"]}"/>')
            if focus:
                out.append(f'<rect x="{x - 2.5}" y="{y - 2.5}" width="{w + 5}" height="{h + 5}" rx="{r + 2.5}" fill="none" stroke="{u["accent"][0]}" stroke-width="3" stroke-opacity="0.75"/>')
        else:
            c = self.c
            line = c["line"]
            op = 0.35 if disabled else 1
            if c["frame"] == "dots" and not round_:
                k = min(5, h / 3)
                d = f"M{x + k} {y}h{w - 2 * k}l{k} {k}v{h - 2 * k}l{-k} {k}h{-(w - 2 * k)}l{-k} {-k}v{-(h - 2 * k)}z"
            else:
                rr = h / 2 if round_ else 1.5
                d = f"M{x + rr} {y}h{w - 2 * rr}a{rr} {rr} 0 0 1 {rr} {rr}v{h - 2 * rr}a{rr} {rr} 0 0 1 {-rr} {rr}h{-(w - 2 * rr)}a{rr} {rr} 0 0 1 {-rr} {-rr}v{-(h - 2 * rr)}a{rr} {rr} 0 0 1 {rr} {-rr}z"
            bg = c["glow"] if on else c["bg"]
            out.append(f'<path d="{d}" fill="{bg}" fill-opacity="{0.85 if on else 0.9}" opacity="{op}"/>')
            if c["fill"] and not on:
                for yy in range(int(y) + 2, int(y + h) - 1, 3):
                    out.append(f'<rect x="{x + 2}" y="{yy}" width="{w - 4}" height="1" fill="{c["fill"]}" opacity="0.12"/>')
            if hover or focus or on:
                out.append(f'<path d="{d}" fill="none" stroke="{c["glow"]}" stroke-width="3" opacity="0.7" filter="url(#gl)"/>')
            out.append(f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{1.4 if pressed else 1}" opacity="{op}"/>')
            if c["frame"] == "brackets" and w > 30 and not round_:
                b = 5
                out.append(f'<path d="M{x - 3} {y + b}v{-b - 3}h{b + 3}M{x + w + 3} {y + h - b}v{b + 3}h{-b - 3}" fill="none" stroke="{line}" stroke-width="1.2" opacity="{op}"/>')
        return "".join(out)

    def text(self, x, y, s, size=12, anchor="middle", on=False, dim=False):
        if self.theme == "pear":
            col = "#ffffff" if on else self.u["text"]
            fam = "sans-serif"
        else:
            col = "#00161a" if on else self.c["line"]
            fam = "monospace"
            s = s.upper()
        op = ' opacity="0.45"' if dim else ""
        return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" text-anchor="{anchor}" fill="{col}"{op}>{s}</text>'

    @property
    def acc(self):
        return self.u["accent"][0] if self.theme == "pear" else self.c["line"]

    @property
    def bg(self):
        return "#2b2c2f" if self.theme == "pear" else "#010405"


def _strip(theme, v, w, h, inner):
    p = Paint(theme, v)
    body = f'<rect width="{w}" height="{h}" fill="{p.bg}"/>' + inner(p)
    return _svg(w, h, body, p.defs)


# ================================================================== controls
def control(part, theme, v):
    W, H = 360, 84

    def labels(p, xs, words):
        return "".join(p.text(x, 78, wd, size=9, dim=True) for x, wd in zip(xs, words))

    def f(p):
        o = []
        if part == "button":
            for i, (k, kw) in enumerate((("Normal", {}), ("Hover", {"hover": True}), ("Pressed", {"pressed": True}),
                                         ("Default", {"on": True}), ("Off", {"disabled": True}))):
                x = 8 + i * 70
                o.append(p.box(x, 24, 62, 24, **kw) + p.text(x + 31, 40, "Button", on=kw.get("on"), dim=kw.get("disabled")))
                o.append(p.text(x + 31, 70, k, size=9, dim=True))
        elif part in ("checkbox", "radio"):
            rnd = part == "radio"
            for i, (k, on, mixed, dis) in enumerate((("Off", 0, 0, 0), ("On", 1, 0, 0), ("Mixed", 1, 1, 0), ("Dim off", 0, 0, 1), ("Dim on", 1, 0, 1))):
                x = 20 + i * 68
                o.append(p.box(x, 26, 18, 18, r=4, on=on, disabled=dis, round_=rnd))
                col = "#fff" if theme == "pear" else "#00161a"
                if on and mixed:
                    o.append(f'<path d="M{x + 5} {35}h8" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>')
                elif on and rnd:
                    o.append(f'<circle cx="{x + 9}" cy="35" r="3.6" fill="{col}"/>')
                elif on:
                    o.append(f'<path d="M{x + 4.5} 35.5l3 3 6-7" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
                o.append(p.text(x + 9, 70, k, size=9, dim=True))
        elif part == "combobox":
            for i, (k, kw) in enumerate((("Closed", {}), ("Hover", {"hover": True}), ("Focus", {"focus": True}))):
                x = 10 + i * 118
                o.append(p.box(x, 24, 104, 24, **kw) + p.text(x + 10, 40, "Choice", anchor="start"))
                o.append(p.box(x + 82, 26, 20, 20, on=True, r=4))
                col = "#fff" if theme == "pear" else "#00161a"
                o.append(f'<path d="M{x + 88} 34l4-4 4 4M{x + 88} 38l4 4 4-4" fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>')
                o.append(p.text(x + 52, 70, k, size=9, dim=True))
        elif part in ("lineedit", "spinbox"):
            for i, (k, kw) in enumerate((("Normal", {}), ("Focus", {"focus": True}), ("Disabled", {"disabled": True}))):
                x = 12 + i * 118
                if theme == "pear":
                    o.append(f'<rect x="{x}" y="24" width="104" height="24" rx="4" fill="{p.u["track"]}" stroke="{p.u["edge"] or "#55585c"}"/>')
                    if kw.get("focus"):
                        o.append(f'<rect x="{x - 2.5}" y="21.5" width="109" height="29" rx="6" fill="none" stroke="{p.acc}" stroke-width="3" stroke-opacity="0.75"/>')
                else:
                    o.append(p.box(x, 24, 104, 24, **kw))
                o.append(p.text(x + 8, 40, "Text" if part == "lineedit" else "42", anchor="start", dim=kw.get("disabled")))
                if part == "spinbox":
                    o.append(p.box(x + 86, 26, 16, 20, r=4) + f'<path d="M{x + 90} 34l4-4 4 4M{x + 90} 38l4 4 4-4" fill="none" stroke="{p.acc}" stroke-width="1.4"/>')
                if kw.get("focus") and part == "lineedit":
                    o.append(f'<path d="M{x + 40} 29v14" stroke="{p.acc}" stroke-width="1.2"/>')
                o.append(p.text(x + 52, 70, k, size=9, dim=True))
        elif part == "slider":
            for i, val in enumerate((0.3, 0.7)):
                y = 20 + i * 28
                o.append(p.box(20, y + 8, 320, 5, r=2.5))
                o.append(p.box(20, y + 8, 320 * val, 5, r=2.5, on=True))
                o.append(p.box(20 + 320 * val - 9, y + 1, 18, 18, round_=True, hover=i == 1))
        elif part == "progress":
            for i, val in enumerate((0.25, 0.65, 1.0)):
                y = 14 + i * 20
                o.append(p.box(20, y, 320, 9, r=4.5))
                o.append(p.box(20, y, 320 * val, 9, r=4.5, on=True))
        elif part == "scrollbar":
            o.append(p.box(20, 20, 10, 56, r=5) + p.box(20, 30, 10, 24, r=5, on=False, hover=True))
            o.append(p.box(50, 66, 290, 10, r=5) + p.box(120, 66, 90, 10, r=5, hover=True))
            o.append(p.text(200, 40, "overlay bars: shown while scrolling, fade out", size=10, dim=True))
        elif part == "tabs":
            for i, k in enumerate(("General", "Advanced", "About")):
                x = 30 + i * 100
                o.append(p.box(x, 26, 96, 24, on=i == 0, hover=i == 1) + p.text(x + 48, 42, k, on=i == 0))
        elif part == "segmented":
            o.append(p.box(30, 26, 300, 24))
            for i, k in enumerate(("Icons", "List", "Columns")):
                if i == 1:
                    o.append(p.box(30 + 100 * i, 26, 100, 24, on=True))
                if i:
                    o.append(f'<path d="M{30 + 100 * i} 30v16" stroke="#000" stroke-opacity="0.35"/>')
                o.append(p.text(80 + 100 * i, 42, k, on=i == 1))
        elif part == "menu":
            o.append(p.box(20, 4, 180, 76, r=6))
            for i, k in enumerate(("New Window", "Open…", "Close")):
                y = 12 + i * 22
                if i == 1:
                    o.append(p.box(24, y - 2, 172, 20, on=True, r=3))
                o.append(p.text(36, y + 12, k, anchor="start", on=i == 1))
            o.append(p.box(220, 22, 120, 30, r=6) + p.text(280, 41, "Tooltip text", size=11))
        elif part == "header":
            o.append(p.box(20, 22, 320, 22, r=0))
            for i, k in enumerate(("Name", "Size", "Date Modified")):
                o.append(p.text(28 + 100 * i, 37, k, anchor="start", size=11))
                if i:
                    o.append(f'<path d="M{22 + 100 * i} 26v14" stroke="{p.acc}" stroke-opacity="0.3"/>')
            o.append(f'<path d="M110 31l4 4 4-4" fill="none" stroke="{p.acc}" stroke-width="1.5"/>')
        elif part == "disclosure":
            for i, opn in enumerate((False, True)):
                x = 40 + i * 140
                d = f"M{x} 26l8 7-8 7z" if not opn else f"M{x - 3} 29l14 0-7 8z"
                o.append(f'<path d="{d}" fill="{p.acc if theme == "cyber" else "#bdbdbd"}"/>')
                o.append(p.text(x + 20, 38, "Folder", anchor="start"))
        elif part == "groupbox":
            o.append(p.box(20, 14, 320, 62, r=8))
            o.append(p.text(36, 32, "Group title", anchor="start", size=11))
        return "".join(o)

    return _strip(theme, v, W, H, f)


CONTROLS = ["button", "checkbox", "radio", "combobox", "lineedit", "spinbox", "slider", "progress", "scrollbar", "tabs",
            "segmented", "menu", "header", "disclosure", "groupbox"]


# ================================================================== window buttons + frame
def window_buttons(theme, v):
    W, H = 360, 96
    p = Paint(theme, v)
    o = [f'<rect width="{W}" height="{H}" fill="{p.bg}"/>']
    rows = (("Active", {}), ("Hover (glyphs)", {"hover": True}), ("Inactive", {"inactive": True}))
    for ri, (label, st) in enumerate(rows):
        y = 16 + ri * 28
        for bi, b in enumerate(("close", "min", "max")):
            cx = 22 + bi * 22
            o.append(_light(theme, v, b, cx, y, **st))
        o.append(p.text(100, y + 4, label, anchor="start", size=11))
    # full-size close button, for detail
    o.append(f'<g transform="translate(250 8) scale(4)">{_light(theme, v, "close", 10, 10, hover=True)}</g>')
    return _svg(W, H, "".join(o), p.defs + blur("gl", 1.5))


def _light(theme, v, b, cx, cy, hover=False, inactive=False):
    r = 6.5
    o = []
    if theme == "pear":
        top, bot = TRAFFIC[b] if not inactive else ("#6a6d72", "#55585c")
        gid = f"t{b}{v}{int(inactive)}"
        o.append(f'<defs><radialGradient id="{gid}" cx="0.5" cy="0.35" r="0.65"><stop offset="0" stop-color="{top}"/>'
                 f'<stop offset="1" stop-color="{bot}"/></radialGradient></defs>')
        if v == "a":
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})" stroke="#000" stroke-opacity="0.5" stroke-width="0.8"/>')
            o.append(f'<ellipse cx="{cx}" cy="{cy - 3}" rx="4" ry="2.4" fill="#fff" opacity="{0.0 if inactive else 0.55}"/>')
        elif v == "b":
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{bot if inactive else top}" stroke="{_shade(bot, -0.25)}" stroke-width="0.8"/>')
        else:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>')
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r - .6}" fill="none" stroke="#fff" stroke-opacity="0.25" stroke-width="0.8"/>')
        gc = "#4d0000" if b == "close" else ("#5a3b00" if b == "min" else "#0a4000")
    else:
        c = _cy(v)
        if c["frame"] == "dots":
            d = f"M{cx} {cy - r}l{r} {r}-{r} {r}-{r}-{r}z"
        elif c["frame"] == "scan":
            d = f"M{cx - r + 1} {cy - r + 1}h{2 * r - 2}v{2 * r - 2}h{-(2 * r - 2)}z"
        else:
            d = f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"
        filled = c["fill"] and not inactive
        o.append(f'<path d="{d}" fill="{c["glow"] if filled else c["bg"]}" stroke="{c["line"]}" stroke-width="1" opacity="{0.4 if inactive else 1}"/>')
        if not inactive:
            o.append(f'<path d="{d}" fill="none" stroke="{c["glow"]}" stroke-width="2.5" opacity="0.6" filter="url(#gl)"/>')
        gc = "#00161a" if filled else c["line"]
    if hover:
        k = 2.6
        if b == "close":
            o.append(f'<path d="M{cx - k} {cy - k}l{2 * k} {2 * k}M{cx + k} {cy - k}l{-2 * k} {2 * k}" stroke="{gc}" stroke-width="1.3" stroke-linecap="round"/>')
        elif b == "min":
            o.append(f'<path d="M{cx - k - .5} {cy}h{2 * k + 1}" stroke="{gc}" stroke-width="1.4" stroke-linecap="round"/>')
        else:
            o.append(f'<path d="M{cx - k} {cy}h{2 * k}M{cx} {cy - k}v{2 * k}" stroke="{gc}" stroke-width="1.4" stroke-linecap="round"/>')
    return "".join(o)


def window_frame(theme, v):
    W, H = 360, 150
    p = Paint(theme, v)
    o = [f'<rect width="{W}" height="{H}" fill="{"#1a1b1d" if theme == "pear" else "#000"}"/>']
    if theme == "pear":
        u = PEAR_UI[v]
        r = {"a": 6, "b": 10, "c": 12}[v]
        o.append(f'<rect x="20" y="16" width="320" height="120" rx="{r}" fill="#2e3033"/>')
        o.append(f'<path d="M20 {16 + r}a{r} {r} 0 0 1 {r} {-r}h{320 - 2 * r}a{r} {r} 0 0 1 {r} {r}v{30 - r}H20z" fill="url(#bar)"/>')
        if u["gloss"]:
            o.append(f'<path d="M{20 + r} 17h{320 - 2 * r}" stroke="#fff" stroke-opacity="0.3"/>')
        o.append('<path d="M20 46h320" stroke="#000" stroke-opacity="0.5"/>')
        o.append(f'<rect x="20.5" y="16.5" width="319" height="119" rx="{r}" fill="none" stroke="#000" stroke-opacity="0.6"/>')
    else:
        c = _cy(v)
        o.append(p.box(20, 16, 320, 120, r=0))
        o.append(f'<path d="M20 46h320" stroke="{c["line"]}" stroke-opacity="0.6"/>')
        if c["frame"] == "dots":
            o += [f'<circle cx="{x}" cy="46" r="2" fill="{c["line"]}"/>' for x in (20, 340)]
    for bi, b in enumerate(("close", "min", "max")):
        o.append(_light(theme, v, b, 38 + bi * 20, 31))
    o.append(p.text(180, 35, "Window Title", size=12))
    return _svg(W, H, "".join(o), p.defs + blur("gl", 1.5))


# ================================================================== pointers
ARROW = "M0 0v17l4.2-4 2.8 6.4 2.6-1.1-2.7-6.2h5.8z"
CURSORS = {  # part -> (Xcursor names it covers, recipe)
    "default": (["default", "arrow", "left_ptr", "top_left_arrow"], "arrow"),
    "pointer": (["pointer", "hand1", "hand2", "pointing_hand"], "hand"),
    "text": (["text", "ibeam", "xterm"], "ibeam"),
    "vertical-text": (["vertical-text"], "ibeam-v"),
    "wait": (["wait", "watch"], "spinner"),
    "progress": (["progress", "left_ptr_watch", "half-busy"], "arrow+spinner"),
    "help": (["help", "question_arrow", "whats_this"], "arrow+?"),
    "copy": (["copy", "dnd-copy"], "arrow++"),
    "alias": (["alias", "link", "dnd-link"], "arrow+link"),
    "context-menu": (["context-menu"], "arrow+menu"),
    "not-allowed": (["not-allowed", "forbidden", "crossed_circle", "no-drop", "dnd-no-drop"], "no"),
    "crosshair": (["crosshair", "cross", "tcross"], "cross"),
    "cell": (["cell", "plus"], "cell"),
    "move": (["move", "fleur", "size_all", "all-scroll", "dnd-move"], "move"),
    "grab": (["grab", "openhand"], "openhand"),
    "grabbing": (["grabbing", "closedhand"], "fist"),
    "zoom-in": (["zoom-in"], "zoom+"),
    "zoom-out": (["zoom-out"], "zoom-"),
    "ns-resize": (["ns-resize", "n-resize", "s-resize", "v_double_arrow", "sb_v_double_arrow", "size_ver", "top_side", "bottom_side"], "dbl:90"),
    "ew-resize": (["ew-resize", "e-resize", "w-resize", "h_double_arrow", "sb_h_double_arrow", "size_hor", "left_side", "right_side"], "dbl:0"),
    "nesw-resize": (["nesw-resize", "ne-resize", "sw-resize", "fd_double_arrow", "size_bdiag", "top_right_corner", "bottom_left_corner"], "dbl:-45"),
    "nwse-resize": (["nwse-resize", "nw-resize", "se-resize", "bd_double_arrow", "size_fdiag", "top_left_corner", "bottom_right_corner"], "dbl:45"),
    "col-resize": (["col-resize", "split_h"], "split:0"),
    "row-resize": (["row-resize", "split_v"], "split:90"),
}


def _cur_colours(theme, v):
    if theme == "pear":
        return {"a": ("#000000", "#ffffff", "#4ea1f3"), "b": ("#ffffff", "#000000", "#2f80ed"), "c": ("#2b2d31", "#f2f2f2", "#5aa9f6")}[v]
    c = _cy(v)
    return (c["bg"] if not c["fill"] else c["glow"], c["line"], c["line"])


def pointer(part, theme, v):
    body_c, edge_c, acc = _cur_colours(theme, v)
    recipe = CURSORS[part][1]
    glow = theme == "cyber"

    def shape(d, tf=""):
        s = f'<path d="{d}" transform="{tf}" fill="{body_c}" stroke="{edge_c}" stroke-width="1.3" stroke-linejoin="round"/>'
        if glow:
            s = f'<path d="{d}" transform="{tf}" fill="none" stroke="{acc}" stroke-width="3" opacity="0.6" filter="url(#gl)"/>' + s
        elif v == "c":
            s = f'<path d="{d}" transform="{tf} translate(0.6 1.2)" fill="#000" opacity="0.35" filter="url(#gl)"/>' + s
        return s

    o = []
    small_arrow = "translate(5 4)"
    if recipe.startswith("arrow"):
        o.append(shape(ARROW, small_arrow))
        extra = recipe[6:]
        if extra:
            o.append(f'<g transform="translate(15 15)">{_badge(extra, body_c, edge_c, acc)}</g>')
    elif recipe == "hand":
        d = "M9 3.5c0-1.4 2.2-1.4 2.2 0V11l.2-1.2c.2-1.2 2.1-1.1 2.1.2l.1 1.2c.3-1 2-.9 2 .3v1c.4-.9 1.9-.6 1.9.5V18c0 2.8-1.8 4.5-4.8 4.5h-1.3c-2 0-3.3-.9-4.3-2.5L4.6 15.4c-.7-1.1.8-2.2 1.7-1.2L9 17z"
        o.append(shape(d, "translate(2 1)"))
    elif recipe in ("openhand", "fist"):
        d = ("M7 11V6.5c0-1.3 2-1.3 2 0V10V4.5c0-1.3 2-1.3 2 0V10V5c0-1.3 2-1.3 2 0v5.5V7c0-1.3 2-1.3 2 0v8c0 3.5-2 6-5.5 6H11c-2 0-3.2-.8-4.2-2.4L4.5 15c-.7-1.1.8-2.2 1.7-1.2L7 14.8z"
             if recipe == "openhand" else
             "M7 12.5V10c0-1 1.8-1 1.8 0V9c0-1 2-1 2 0v-.5c0-1 2-1 2 0V9c0-1 2-1 2 0v6c0 3.5-2 6-5.5 6H11c-2.6 0-4-1.6-4-4z")
        o.append(shape(d, "translate(3 0)"))
    elif recipe.startswith("ibeam"):
        d = "M8 4h3l1 1 1-1h3M12 5v14M8 20h3l1-1 1 1h3M10 12h4"
        tf = "rotate(90 12 12)" if recipe.endswith("-v") else ""
        o.append(f'<path d="{d}" transform="{tf}" fill="none" stroke="{edge_c}" stroke-width="3.2" stroke-linecap="round"/>')
        o.append(f'<path d="{d}" transform="{tf}" fill="none" stroke="{body_c}" stroke-width="1.5" stroke-linecap="round"/>')
    elif recipe == "spinner":
        o.append(_spinner(12, 12, 9, acc, edge_c if theme == "pear" else _cy(v)["bg"], theme))
    elif recipe in ("no",):
        # every dark edge first, then every red part: the bar's red runs into the ring's red (one piece), and no dark
        # edge cuts across the joint (round 1 drew the bar's edge over the ring: a rough notch where they met)
        bar = "M6.34 6.34L17.66 17.66"       # from the ring's centre line to the ring's centre line
        o.append(f'<circle cx="12" cy="12" r="8" fill="none" stroke="{edge_c}" stroke-width="5"/>'
                 f'<path d="{bar}" stroke="{edge_c}" stroke-width="5" stroke-linecap="butt"/>'
                 f'<circle cx="12" cy="12" r="8" fill="none" stroke="#e0473c" stroke-width="2.6"/>'
                 f'<path d="{bar}" stroke="#e0473c" stroke-width="2.6" stroke-linecap="butt"/>')
    elif recipe in ("cross", "cell"):
        w = 1.4 if recipe == "cross" else 3.6
        d = "M12 2v20M2 12h20" if recipe == "cross" else "M12 4v16M4 12h16"
        o.append(f'<path d="{d}" stroke="{edge_c}" stroke-width="{w + 2}" stroke-linecap="square"/><path d="{d}" stroke="{body_c}" stroke-width="{w}"/>')
    elif recipe == "move":
        d = "M12 2l3 3.5h-2V11h5.5V9L22 12l-3.5 3v-2H13v5.5h2L12 22l-3-3.5h2V13H5.5v2L2 12l3.5-3v2H11V5.5H9z"
        o.append(shape(d))
    elif recipe.startswith("zoom"):
        o.append(f'<circle cx="10" cy="10" r="6.5" fill="{body_c}" fill-opacity="0.5" stroke="{edge_c}" stroke-width="3.6"/>'
                 f'<circle cx="10" cy="10" r="6.5" fill="none" stroke="{body_c}" stroke-width="1.6"/>'
                 f'<path d="M15 15l6 6" stroke="{edge_c}" stroke-width="5" stroke-linecap="round"/><path d="M15 15l6 6" stroke="{body_c}" stroke-width="2.6" stroke-linecap="round"/>'
                 f'<path d="M7 10h6{"M10 7v6" if recipe.endswith("+") else ""}" stroke="{acc}" stroke-width="1.8"/>')
    elif recipe.startswith("dbl"):
        a = recipe.split(":")[1]
        d = "M2 12l4.5-4.5V10.5h11V7.5L22 12l-4.5 4.5v-3h-11v3z"
        o.append(shape(d, f"rotate({a} 12 12)"))
    elif recipe.startswith("split"):
        a = recipe.split(":")[1]
        d = "M10.5 4v6H6.5V7.5L2 12l4.5 4.5V14h4v6h3v-6h4v2.5L22 12l-4.5-4.5V10h-4V4z"
        o.append(shape(d, f"rotate({a} 12 12)"))
    big = "".join(o)
    W, H = 200, 64
    bg = "#3a3c40" if theme == "pear" else "#000"
    body = (f'<rect width="{W}" height="{H}" fill="{bg}"/><rect x="100" width="100" height="{H}" fill="#9a9a9a"/>'
            f'<g transform="translate(14 8) scale(2)">{big}</g><g transform="translate(118 8) scale(2)">{big}</g>')
    return _svg(W, H, body, blur("gl", 0.9))


def _badge(kind, body_c, edge_c, acc):
    o = [f'<rect x="0" y="0" width="9" height="9" rx="2" fill="{acc}" stroke="{edge_c}" stroke-width="0.8"/>']
    w = "#ffffff"
    if kind == "+":
        o.append(f'<path d="M4.5 2v5M2 4.5h5" stroke="{w}" stroke-width="1.4"/>')
    elif kind == "?":
        o.append(f'<text x="4.5" y="7.6" font-size="8" font-weight="bold" font-family="sans-serif" text-anchor="middle" fill="{w}">?</text>')
    elif kind == "link":
        o.append(f'<path d="M2.5 6.5l4-4M3.8 2.5h2.7v2.7" fill="none" stroke="{w}" stroke-width="1.2"/>')
    elif kind == "menu":
        o.append(f'<path d="M2 3h5M2 4.8h5M2 6.6h5" stroke="{w}" stroke-width="0.9"/>')
    elif kind == "spinner":
        return _spinner(4.5, 4.5, 4.2, acc, edge_c, "pear")
    return "".join(o)


def _spinner(cx, cy, r, acc, edge, theme):
    """Wait indicator: 8 segments of one colour fading round the ring (never a multicoloured wheel: that is Apple's)."""
    import math
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{edge}" opacity="0.9"/>']
    for i in range(8):
        a = i * math.pi / 4
        x0, y0 = cx + r * .38 * math.cos(a), cy + r * .38 * math.sin(a)
        x1, y1 = cx + r * .8 * math.cos(a), cy + r * .8 * math.sin(a)
        o.append(f'<path d="M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}" stroke="{acc}" stroke-width="{r * .22:.2f}" stroke-linecap="round" opacity="{0.2 + i * 0.1:.2f}"/>')
    return "".join(o)


# ================================================================== wallpaper, logo, Plasma panel
def wallpaper(theme, v):
    W, H = 640, 400
    if theme == "pear":
        if v == "a":
            defs = lin("sky", [(0, "#1b2333"), (0.55, "#2c3a52"), (1, "#141821")]) + blur("b", 30)
            body = ('<rect width="640" height="400" fill="url(#sky)"/>'
                    '<path d="M-40 260C120 170 260 300 420 210S640 160 700 190V400H-40z" fill="#3c6fb0" opacity="0.35" filter="url(#b)"/>'
                    '<path d="M-40 300C140 240 300 330 460 270S660 250 700 260V400H-40z" fill="#6a4fb0" opacity="0.28" filter="url(#b)"/>')
        elif v == "b":
            defs = lin("al", [(0, "#4a4d52"), (1, "#2b2d31")])
            lines = "".join(f'<rect y="{y}" width="640" height="1" fill="#ffffff" opacity="{0.015 + (y * 7 % 5) * 0.006:.3f}"/>' for y in range(0, 400, 2))
            body = (f'<rect width="640" height="400" fill="url(#al)"/>{lines}'
                    + glyph_at("pear", (250, 130, 140), "#ffffff", width=0.9, extra=' opacity="0.10"'))
        else:
            defs = lin("n", [(0, "#0f1c24"), (1, "#24343d")]) + blur("b", 6)
            body = ('<rect width="640" height="400" fill="url(#n)"/>'
                    '<path d="M0 280Q160 230 320 270T640 250V400H0z" fill="#1d2b33"/>'
                    '<path d="M0 320Q200 280 380 320T640 300V400H0z" fill="#16222a"/>'
                    '<circle cx="470" cy="110" r="38" fill="#e8e3d0" opacity="0.85" filter="url(#b)"/>')
        return _svg(W, H, body, defs)
    c = _cy(v)
    defs = blur("g", 2)
    o = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    if v == "a":          # perspective grid to a horizon
        for i in range(-12, 13):
            o.append(f'<path d="M320 200L{320 + i * 60} 400" stroke="{c["line"]}" stroke-opacity="0.25"/>')
        y = 200.0
        k = 4.0
        while y < 400:
            o.append(f'<path d="M0 {y:.1f}H640" stroke="{c["line"]}" stroke-opacity="0.25"/>')
            y += k; k *= 1.35
        o.append(f'<path d="M0 200H640" stroke="{c["glow"]}" stroke-width="3" filter="url(#g)"/>')
    elif v == "b":        # halftone pear
        import math
        for gy in range(0, H, 8):
            for gx in range(0, W, 8):
                top = math.hypot(gx - 320, gy - 150) / 62          # pear = a small circle over a big one
                bot = math.hypot(gx - 320, gy - 255) / 105
                dd = min(top, bot)
                r = max(0.0, 3.6 * (1 - dd ** 4))
                if 300 <= gx <= 330 and 60 <= gy <= 95:          # the stem
                    r = 2.2
                if r > 0.3:
                    o.append(f'<circle cx="{gx}" cy="{gy}" r="{r:.1f}" fill="{c["glow"]}"/>')
    else:                 # circuit traces with dot joints
        import random
        rnd = random.Random(7)
        for _ in range(28):
            x, y = rnd.randrange(0, W, 20), rnd.randrange(0, H, 20)
            d = f"M{x} {y}"
            for _ in range(4):
                if rnd.random() < 0.5:
                    x += rnd.choice((-1, 1)) * rnd.randrange(20, 120, 20)
                else:
                    y += rnd.choice((-1, 1)) * rnd.randrange(20, 80, 20)
                d += f"L{x} {y}"
            o.append(f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-opacity="0.35"/><circle cx="{x}" cy="{y}" r="2.5" fill="{c["line"]}" opacity="0.7"/>')
    return _svg(W, H, "".join(o), defs)


def logo(theme, v):
    """The menu-bar logo (Plasma's start-here): our pear, in place of the Apple / Fedora mark."""
    W, H = 200, 64
    if theme == "pear":
        col = {"a": "#f2f2f2", "b": "#c9c9c9", "c": "#9fd36a"}[v]
        g = {"a": "pear", "b": "pear-split", "c": "pear"}[v]
        fo = {"a": 1, "b": None, "c": 0.9}[v]
        bar = '<rect width="200" height="64" fill="#2e3033"/><rect width="200" height="22" fill="#3b3d41"/>'
        body = bar + glyph_at(g, (6, 2, 18), col, width=1.6, fill_opacity=fo) + glyph_at(g, (120, 4, 56), col, width=1.6, fill_opacity=fo)
        return _svg(W, H, body)
    c = _cy(v)
    body = (f'<rect width="200" height="64" fill="{c["bg"]}"/>' + glyph_at("pear", (120, 4, 56), c["glow"], width=3, extra=' filter="url(#gl)" opacity="0.7"')
            + glyph_at("pear", (120, 4, 56), c["line"], width=1.4) + glyph_at("pear", (6, 2, 18), c["line"], width=1.6))
    return _svg(W, H, body, blur("gl", 2))


def plasma_panel(theme, v):
    """Cyberpear only: menu bar + Dock + popup in the variant's frame language (Skeuopear keeps its own Plasma style)."""
    W, H = 360, 200
    p = Paint(theme, v)
    c = _cy(v)
    o = [f'<rect width="{W}" height="{H}" fill="#000"/>', p.box(0, 0, 360, 22, r=0), p.text(12, 15, "Pear", anchor="start", size=10),
         p.text(50, 15, "File", anchor="start", size=10), p.text(84, 15, "Edit", anchor="start", size=10),
         p.box(44, 3, 32, 16, on=True, r=2), p.text(60, 15, "File", size=10, on=True),
         p.text(348, 15, "THU 10:33", anchor="end", size=10)]
    o.append(p.box(44, 26, 150, 90, r=4))
    for i, k in enumerate(("New Window", "Open…", "Close")):
        o.append(p.text(56, 46 + i * 22, k, anchor="start", size=10))
    o.append(p.box(4, 60, 30, 130, r=4))
    for i in range(4):
        o.append(f'<rect x="9" y="{68 + i * 30}" width="20" height="20" fill="none" stroke="{c["line"]}" stroke-opacity="0.7"/>')
    o.append(f'<circle cx="34" cy="78" r="2" fill="{c["glow"]}"/>')
    o.append(p.box(220, 60, 120, 60, r=4) + p.text(280, 82, "Notification", size=10) + p.text(280, 100, "Copy done", size=9, dim=True))
    return _svg(W, H, "".join(o), p.defs)


# ================================================================== splash, lock screen, animation storyboards
def splash(theme, v):
    """Boot splash (ksplash): logo + a progress element, 3 ideas per theme."""
    W, H = 480, 300
    if theme == "pear":
        bg = {"a": "#1c1e22", "b": "#2b2d31", "c": "#121418"}[v]
        col = {"a": "#f0f0f0", "b": "#d6d6d6", "c": "#9fd36a"}[v]
        o = [f'<rect width="{W}" height="{H}" fill="{bg}"/>', glyph_at("pear", (204, 90, 72), col, width=1.5, fill_opacity=1 if v != "b" else None)]
        if v == "a":
            o.append('<rect x="180" y="200" width="120" height="6" rx="3" fill="#44474c"/><rect x="180" y="200" width="70" height="6" rx="3" fill="#e8e8e8"/>')
        elif v == "b":
            o.append(_spinner(240, 212, 11, "#d6d6d6", bg, "pear"))
        else:
            o.append('<text x="240" y="214" font-family="sans-serif" font-size="13" fill="#8a8f96" text-anchor="middle">Skeuopear</text>')
            o.append('<rect x="200" y="226" width="80" height="2" fill="#2f3237"/><rect x="200" y="226" width="34" height="2" fill="#9fd36a"/>')
        return _svg(W, H, "".join(o))
    c = _cy(v)
    o = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    if v == "a":
        o += [glyph_at("pear", (204, 70, 72), c["glow"], width=3, extra=' filter="url(#gl)" opacity="0.7"'), glyph_at("pear", (204, 70, 72), c["line"], width=1.3),
              f'<text x="240" y="186" font-family="monospace" font-size="12" letter-spacing="3" fill="{c["line"]}" text-anchor="middle">CYBERPEAR // BOOT</text>']
        o += [f'<rect x="{150 + i * 12}" y="204" width="9" height="12" fill="{c["line"]}" opacity="{1 if i < 9 else 0.18}"/>' for i in range(15)]
    elif v == "b":
        lines = ["> mounting /home ........ ok", "> starting plasma ....... ok", "> loading skin ...... 61%"]
        o += [f'<text x="40" y="{60 + i * 22}" font-family="monospace" font-size="13" fill="{c["line"]}">{t}</text>' for i, t in enumerate(lines)]
        o += [f'<rect x="0" y="{y}" width="{W}" height="1" fill="{c["fill"]}" opacity="0.08"/>' for y in range(0, H, 3)]
        o.append(glyph_at("pear", (380, 190, 70), c["line"], width=1.6, fill_opacity=0.4))
    else:
        o += [f'<circle cx="240" cy="150" r="{r}" fill="none" stroke="{c["line"]}" stroke-opacity="{op}" stroke-dasharray="{da}"/>'
              for r, op, da in ((70, 0.9, "4 6"), (56, 0.5, "60 20"), (90, 0.25, "2 10"))]
        o += [glyph_at("pear", (216, 126, 48), c["line"], width=1.6),
              f'<text x="240" y="262" font-family="monospace" font-size="11" letter-spacing="2" fill="{c["line"]}" text-anchor="middle">SYNC 61%</text>']
    return _svg(W, H, "".join(o), blur("gl", 3))


def lockscreen(theme, v):
    W, H = 480, 300
    if theme == "pear":
        o = [f'<rect width="{W}" height="{H}" fill="{ {"a": "#1d2431", "b": "#2c2e32", "c": "#14191f"}[v]}"/>',
             '<text x="240" y="92" font-family="sans-serif" font-size="44" font-weight="300" fill="#f2f2f2" text-anchor="middle">10:33</text>',
             '<text x="240" y="116" font-family="sans-serif" font-size="13" fill="#b9b9b9" text-anchor="middle">Thursday, 12 November</text>']
        av = {"a": '<circle cx="240" cy="170" r="26" fill="#5b6f8f" stroke="#fff" stroke-opacity="0.8" stroke-width="2"/>',
              "b": '<rect x="214" y="144" width="52" height="52" rx="12" fill="#5c6066"/>',
              "c": '<circle cx="240" cy="170" r="26" fill="#3a4a3a"/>'}[v]
        o += [av, glyph_at("person", (226, 156, 28), "#e8e8e8", width=1.6),
              '<rect x="170" y="212" width="140" height="26" rx="13" fill="#000" fill-opacity="0.35" stroke="#fff" stroke-opacity="0.25"/>',
              '<text x="186" y="230" font-family="sans-serif" font-size="12" fill="#9a9a9a">Password</text>']
        return _svg(W, H, "".join(o))
    c = _cy(v)
    p = Paint("cyber", v)
    o = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>',
         f'<text x="240" y="90" font-family="monospace" font-size="40" fill="{c["line"]}" text-anchor="middle">10:33</text>',
         f'<text x="240" y="114" font-family="monospace" font-size="11" letter-spacing="2" fill="{c["line"]}" text-anchor="middle" opacity="0.7">THU 12 NOV // LOCKED</text>',
         p.box(150, 140, 180, 100, r=0),
         p.text(166, 162, "Subject", anchor="start", size=10), p.text(314, 162, "User", anchor="end", size=10),
         p.text(166, 180, "Access", anchor="start", size=10), p.text(314, 180, "Pending", anchor="end", size=10),
         p.box(166, 196, 148, 24, focus=True), p.text(176, 212, "Passkey _", anchor="start", size=10)]
    return _svg(W, H, "".join(o), p.defs)


def animation(theme, v, which="open"):
    """A storyboard: 5 frames of a window-open effect (Cyberpear's own animations, KWin scripted effects)."""
    c = _cy(v)
    W, H = 600, 130
    o = [f'<rect width="{W}" height="{H}" fill="#000"/>']
    names = {"a": "CRT power-on", "b": "Scanline wipe", "c": "Pixel assemble"}
    for i in range(5):
        t = i / 4
        x0, y0, w, h = 12 + i * 118, 20, 104, 80
        o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#05080a" stroke="#1a2a2c"/>')
        cx, cy = x0 + w / 2, y0 + h / 2
        if v == "a":          # a dot -> a horizontal line -> the full window, with bloom fading
            ww = 4 + (w - 12) * min(1, t * 2)
            hh = 2 + (h - 12) * max(0, t * 2 - 1)
            o.append(f'<rect x="{cx - ww / 2:.1f}" y="{cy - hh / 2:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="{c["glow"]}" opacity="{1 - t * 0.7:.2f}" filter="url(#gl)"/>')
            o.append(f'<rect x="{cx - ww / 2:.1f}" y="{cy - hh / 2:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="none" stroke="{c["line"]}"/>')
        elif v == "b":        # the frame draws first, then rows fill top to bottom
            o.append(f'<rect x="{x0 + 6}" y="{y0 + 6}" width="{w - 12}" height="{h - 12}" fill="none" stroke="{c["line"]}" stroke-dasharray="{(w + h) * 2 * min(1, t * 2):.0f} 999"/>')
            rows = min(int((h - 14) / 3), int((h - 14) / 3 * max(0, t * 1.6 - 0.4)))
            o += [f'<rect x="{x0 + 8}" y="{y0 + 8 + r * 3}" width="{w - 16}" height="2" fill="{c["fill"] or c["line"]}" opacity="0.5"/>' for r in range(rows)]
        else:                 # blocks fly in from scattered positions and lock into the grid
            import random
            rnd = random.Random(i + 3)
            for gy in range(4):
                for gx in range(6):
                    tx, ty = x0 + 8 + gx * 15, y0 + 8 + gy * 16
                    sx, sy = tx + rnd.uniform(-40, 40) * (1 - t), ty + rnd.uniform(-30, 30) * (1 - t)
                    if rnd.random() < 0.3 + t:
                        o.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="13" height="14" fill="{c["line"]}" opacity="{0.25 + 0.6 * t:.2f}"/>')
        o.append(f'<text x="{cx}" y="{y0 + h + 18}" font-family="monospace" font-size="9" fill="{c["line"]}" text-anchor="middle" opacity="0.7">{int(t * 220)} MS</text>')
    o.append(f'<text x="12" y="13" font-family="monospace" font-size="10" fill="{c["line"]}">{names[v].upper()} — WINDOW OPEN (CLOSE = REVERSED)</text>')
    return _svg(W, H, "".join(o), blur("gl", 2.5))
