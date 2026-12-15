"""Window decoration (Aurorae SVG theme): the approved SK1 'a' Alumínio title bar and 14 px glass-bead buttons.
Mechanism = fedora-mac-desktop themes/decoration/make_aurorae.py (9-slice frame with the shadow in the padding, hairline
just outside the window, no side/bottom border: kwinrc BorderSize=None, transparent centre, tiled noise); its comments
explain each number of that layout. What is Skeuopear's: every colour/size from design/tokens.json (color.titlebar,
color.lights, size.titlebar/light_*, radius.window*, shadow.window_*, texture.grain), corners rounded top AND bottom
(SK1 answer), the beads drawn in code (no Apple art), no line under the title (the Kvantum toolbar band carries the
same metal on, SK1 'one surface'; W3).
Owner: round SKEUOPEAR. Never: a colour typed here. Button slots: kwinrc ButtonsOnLeft=XIB (close, minimise, keep-below
carrying the green bead; Mac Features W1/W5 set them and turn keep-below into full screen)."""
from PIL import Image, ImageDraw, ImageFilter
from ._paint import vgrad, add_grain, rgba, uri, svg_doc

ORDER = 35
PURPOSE = "window frame + buttons (Aurorae, SK1 Alumínio, 14 px beads)"
PL, PR, PT, PB = 22, 22, 14, 30        # shadow padding (as make_aurorae.py)
HL = 1                                 # hairline just outside the window
BS = 2                                 # buttons are drawn at 2x and scaled into their 1x box


def bar(T, w, active):
    st = "active" if active else "inactive"
    H = T("size.titlebar"); stops = T(f"color.titlebar.{st}.stops")[:2]
    im = vgrad(w, H, stops)
    im = add_grain(im, T, T(f"color.titlebar.{st}.grain_opacity"))
    ImageDraw.Draw(im).line((0, 0, w, 0), fill=rgba(T(f"color.titlebar.{st}.highlight")))
    return im


def frame(T, active):
    """A 600x300 window (shadow, bar, hairline, both corner pairs rounded), sliced into the 9 FrameSvg parts."""
    TITLE = T("size.titlebar"); rt, rb = T("radius.window"), T("radius.window_bottom")
    sh = T("shadow.window_active" if active else "shadow.window_inactive")
    W, H = PL + 600 + PR, PT + TITLE + 300 + PB
    x0, y0, x1, y1 = PL - HL, PT - HL, W - PR + HL, H - PB + HL
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if rt != rb:
        raise NotImplementedError("radius.window != radius.window_bottom: draw the two corner pairs separately first")

    def shape(box, val):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle((box[0], box[1], box[2] - 1, box[3] - 1), rt, fill=val)
        return m

    s = shape((x0, y0 + sh["dy"], x1, y1 + sh["dy"]), sh["alpha"]).filter(ImageFilter.GaussianBlur(sh["blur"]))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 255)); shadow.putalpha(s)
    im.alpha_composite(shadow)
    under = shape((x0, y0, x1, y1), 255)                 # no shadow under the window itself
    im.putalpha(Image.composite(Image.new("L", (W, H), 0), im.getchannel("A"), under))
    # the window: hairline ring, then the bar inside it
    st = "active" if active else "inactive"
    hair = T("color.window.hairline_active") if active else T(f"color.titlebar.{st}.line")
    win = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    win.paste(Image.new("RGBA", (W, H), rgba(hair)), (0, 0), shape((x0, y0, x1, y1), 255))
    inner = shape((x0 + HL, y0 + HL, x1 - HL, y1 - HL), 255)
    body = Image.new("RGBA", (W, H), rgba(T("color.window.body")))
    body.paste(bar(T, x1 - x0 - 2 * HL, active), (x0 + HL, y0 + HL))
    win.paste(body, (0, 0), inner)
    im.alpha_composite(win)
    # below the title the client covers the window: keep it see-through (only shadow + hairline in the side pieces)
    hole = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hole).rectangle((x0 + HL, y0 + HL + TITLE, x1 - HL - 1, y1 - HL - 1 - rb), fill=255)
    ImageDraw.Draw(hole).rectangle((x0 + HL + rb, y1 - HL - 1 - rb, x1 - HL - 1 - rb, y1 - HL - 1), fill=255)
    im.putalpha(Image.composite(Image.new("L", (W, H), 0), im.getchannel("A"), hole))
    C, Tp, B, M = PL + 24, PT + TITLE, PB, 150
    cx, cy = W // 2, (Tp + H - B) // 2
    parts = {"topleft": (0, 0, C, Tp), "top": (cx - M, 0, cx + M, Tp), "topright": (W - C, 0, W, Tp),
             "left": (0, cy - 50, C, cy + 50), "center": (C, Tp, W - C, H - B), "right": (W - C, cy - 50, W, cy + 50),
             "bottomleft": (0, H - B, C, H), "bottom": (cx - M, H - B, cx + M, H), "bottomright": (W - C, H - B, W, H)}
    return im, parts


def decoration_svg(T):
    out, y = [], 0
    for active, prefix in ((True, "decoration"), (False, "decoration-inactive")):
        im, parts = frame(T, active)
        for name, box in parts.items():
            piece = im.crop(box)
            if name == "center":
                piece = Image.new("RGBA", piece.size, (0, 0, 0, 0))
            w, h = piece.size
            out.append(f'<image id="{prefix}-{name}" x="0" y="{y}" width="{w}" height="{h}" xlink:href="{uri(piece)}"/>')
            y += h + 4
    TITLE = T("size.titlebar")
    for active, prefix in ((True, "decoration-maximized"), (False, "decoration-maximized-inactive")):
        out.append(f'<image id="{prefix}-center" x="0" y="{y}" width="300" height="{TITLE}" xlink:href="{uri(bar(T, 300, active))}"/>')
        y += TITLE + 4
    out.append(f'<rect id="hint-tile-center" x="0" y="{y}" width="1" height="1" fill="none"/>')
    return svg_doc(out, PL + 600 + PR, y + 2)


def bead(T, kind, state, box):
    """One glass bead at 2x (SK1 Look('a').light, colours from color.lights). state: normal|hover|pressed|inactive|disabled."""
    from PySide6.QtCore import Qt, QRectF, QPointF
    from PySide6.QtGui import QImage, QPainter, QColor, QPen, QBrush, QRadialGradient, QLinearGradient, QGuiApplication
    QGuiApplication.instance() or QGuiApplication(["skeuopear-build"])

    def C(h, a=1.0):
        c = QColor(h); c.setAlphaF(a); return c
    n = box * BS
    img = QImage(n, n, QImage.Format_RGBA8888_Premultiplied); img.fill(Qt.transparent)
    p = QPainter(img); p.setRenderHints(QPainter.Antialiasing); p.scale(BS, BS); p.setPen(Qt.NoPen)
    d = T("size.light_diameter"); r = d / 2; cx = cy = box / 2
    grey = state in ("inactive", "disabled")
    hi, base, dark = T("color.lights.inactive") if grey else T(f"color.lights.{kind}")
    p.setBrush(C("#ffffff", .10)); p.drawEllipse(QPointF(cx, cy + .8), r + .6, r + .6)     # etch below
    p.setBrush(C("#000000", .55)); p.drawEllipse(QPointF(cx, cy), r + .6, r + .6)           # socket
    g = QRadialGradient(cx, cy + r * .55, r * 1.25)
    g.setColorAt(0, QColor(hi)); g.setColorAt(.55, QColor(base)); g.setColorAt(1, QColor(dark))
    p.setBrush(QBrush(g)); p.drawEllipse(QPointF(cx, cy), r - .2, r - .2)
    if state == "pressed":
        p.setBrush(C("#000000", .28)); p.drawEllipse(QPointF(cx, cy), r - .2, r - .2)
    cap = QRectF(cx - r * .62, cy - r * .9, r * 1.24, r * .78)
    lg = QLinearGradient(0, cap.top(), 0, cap.bottom())
    lg.setColorAt(0, C("#ffffff", .85 if not grey else .45)); lg.setColorAt(1, C("#ffffff", .04))
    p.setBrush(QBrush(lg)); p.drawEllipse(cap)
    if state in ("hover", "pressed"):
        gc = C(T(f"color.lights.glyph.{kind}"), .85)
        k, wdt = d * .2, max(1.1, d * .085)
        pen = QPen(gc, wdt); pen.setCapStyle(Qt.RoundCap); p.setPen(pen)
        if kind == "close":
            p.drawLine(QPointF(cx - k, cy - k), QPointF(cx + k, cy + k)); p.drawLine(QPointF(cx + k, cy - k), QPointF(cx - k, cy + k))
        elif kind == "min":
            p.drawLine(QPointF(cx - k - .6, cy), QPointF(cx + k + .6, cy))
        else:
            p.drawLine(QPointF(cx - k - .3, cy), QPointF(cx + k + .3, cy)); p.drawLine(QPointF(cx, cy - k - .3), QPointF(cx, cy + k + .3))
    if state == "disabled":
        p.setCompositionMode(QPainter.CompositionMode_DestinationIn); p.fillRect(QRectF(0, 0, box, box), C("#000000", .45))
    p.end()
    q = img.convertToFormat(QImage.Format_RGBA8888)
    return Image.frombuffer("RGBA", (n, n), bytes(q.constBits()), "raw", "RGBA", q.bytesPerLine(), 1).copy()


def button_svg(T, kind, box):
    els, y = [], 0
    for state, prefix in (("normal", "active"), ("hover", "hover"), ("pressed", "pressed"), ("inactive", "inactive"),
                          ("disabled", "deactivated"), ("hover", "hover-inactive"), ("pressed", "pressed-inactive"),
                          ("disabled", "deactivated-inactive")):
        els.append(f'<image id="{prefix}-center" x="0" y="{y}" width="{box}" height="{box}" xlink:href="{uri(bead(T, kind, state, box))}"/>')
        y += box + 4
    return svg_doc(els, box, y)


def rc(T):
    TITLE = T("size.titlebar"); d = T("size.light_diameter")
    box = d + 2                                   # the bead plus its socket ring
    return box, f"""[General]
TitleAlignment=Center
TitleVerticalAlignment=Center
ActiveTextColor={",".join(map(str, T.rgb("color.text.title_active")))}
InactiveTextColor={",".join(map(str, T.rgb("color.text.title_inactive")))}
UseTextShadow=true
ActiveTextShadowColor=0,0,0
InactiveTextShadowColor=0,0,0
TextShadowOffsetX=0
TextShadowOffsetY={T("font.title.shadow.dy")}
Animation=120
Shadow=true

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
BorderTop=0
TitleEdgeTop=0
TitleEdgeBottom=0
TitleEdgeLeft={T("size.light_inset") - 1}
TitleEdgeRight={T("size.light_inset") - 1}
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized={T("size.light_inset") - 1}
TitleEdgeRightMaximized={T("size.light_inset") - 1}
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={TITLE}
ButtonWidth={box}
ButtonHeight={box}
ButtonSpacing={T("size.light_gap") - 2}
ButtonMarginTop={(TITLE - box) // 2}
ButtonMarginTopMaximized={(TITLE - box) // 2}
ExplicitButtonSpacer=10
PaddingLeft={PL}
PaddingRight={PR}
PaddingTop={PT}
PaddingBottom={PB}
"""


def build(ctx):
    T = ctx.T
    rel = f"aurorae/themes/{ctx.id}"
    d = ctx.build / rel; d.mkdir(parents=True, exist_ok=True)
    (d / "decoration.svg").write_text(decoration_svg(T))
    box, text = rc(T)
    (d / "close.svg").write_text(button_svg(T, "close", box))
    (d / "minimize.svg").write_text(button_svg(T, "min", box))
    z = button_svg(T, "max", box)
    for n in ("maximize", "restore", "keepbelow"):
        (d / f"{n}.svg").write_text(z)
    (d / f"{ctx.id}rc").write_text(text)
    (d / "metadata.desktop").write_text(f"""[Desktop Entry]
Name={ctx.name}
Comment=Graphite aluminium title bar with glass-bead buttons
X-KDE-PluginInfo-Author={", ".join(a["Name"] for a in ctx.authors)}
X-KDE-PluginInfo-Name={ctx.id}
X-KDE-PluginInfo-Version={ctx.version}
X-KDE-PluginInfo-License={ctx.license}
X-Plasma-API=javascript
X-Plasma-MainScript=code/main.qml
""")
    ctx.defaults.append(("[kwinrc][org.kde.kdecoration2]", {"library": "org.kde.kwin.aurorae.v2", "theme": f"__aurorae__svg__{ctx.id}"}))
    return [rel]
