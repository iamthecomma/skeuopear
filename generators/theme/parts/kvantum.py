"""Controls (Kvantum theme): buttons, fields, menus, scroll bars, tabs, lists, headers, tool tips... as the SC1 board draws them.
Purpose: write Kvantum's Skeuopear.kvconfig + Skeuopear.svg so every Qt app's controls look like the board (sc1-1/1b/2/6/6b,
  SK1 'a': graphite capsules, glossy blue default/selection, dark inset fields, toolbar band continuing the title bar).
Owner: round SKEUOPEAR (aluminium-theme). Holds: nothing of its own; every colour/size/radius comes from ctx.T and each
  shape from the board generator's class Skin (~/Claude/Memories/Sketches/skeuopear/_src/sc1.py), ported here: same
  drawing rules, same literal alphas (named below, "as Skin"), so the theme and the board cannot disagree.
Invariants: every element id is emitted once (Sheet asserts); every id of Kvantum's built-in default theme
  (tools/theme/kvantum_default_ids.txt) exists in our SVG, or Kvantum would paint its Enlightenment look there (build()
  asserts); a frame's slice sizes in the SVG and in the kvconfig come from ONE table (GEO), so pieces are never stretched
  by a size mismatch.
Never: Apple art or anything from Mountain Lion's Kvantum PNGs (only its key NAMES and 9-slice layout idea, fedora-mac-desktop
  themes/kvantum/make_kvantum.py); a colour typed here (only black/white for shades, as Skin); writing kvantum.kvconfig
  (the user's own file: which theme is active is the installer's/user's step).
Extend by: a new element = a paint function + a GEO row + its kvconfig section in sections(); the guard test names it.
Tested by: tools/theme/test_kvantum.py (default ids covered, every section's elements exist); nested-KWin shots per
  plan 2026-12-01-skeuopear status/TESTPLAN-SE.md.
Kvantum mechanics this relies on (read in Kvantum's source, plan status/HANDOVER-SE2.md): frame pieces are
  <frame.element>-<state>[-inactive]-<side>, the interior <interior.element>-<state>[-inactive]; a missing id falls back
  exact -> without -inactive -> state replaced by normal -> Kvantum's default theme. States: normal, focused (= mouse over),
  pressed, toggled (= on/selected), disabled. Art is QPainter at 2x embedded as PNG <image>s, 1 SVG unit = 1 logical px.
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from ._paint import uri, svg_doc, add_grain, vgrad
from ..core import hex_rgb

ORDER = 40
PURPOSE = "controls (Kvantum theme, SC1 board's Skin)"
STYLE_KEY = "Skeuopear"   # the patched plugin's fixed key (fedora-mac-desktop themes/kvantum, round SF e6a3798): it forces
                         # this theme and ignores kvantum.kvconfig's theme and its [Applications] (no ML theme in Konsole)
S2 = 2                  # art scale: device px per logical px (hairlines stay 1 device px sharp on this 1x screen and at 2x)

# tokens.json "derive" rules, as numbers (the token file states them in words: derive.hover / derive.disabled)
HOVER = 0.08            # derive.hover: the normal face mixed 8 % toward white
DISABLED = 0.45         # derive.disabled: the normal drawing at 45 % opacity

# The board's own drawing literals (sc1.py class Skin), named once here; same values, so theme == board
GLOSS_END = .04         # Skin._face: the top gloss fades to white .04
ACCENT_EDGE_A = .75     # Skin.button / tabs: accent face edge alpha
CHECK_EDGE_A = .7       # Skin.check: box edge alpha
CHECK_GLOSS = .16       # Skin.check: gloss on the graphite box
CHECK_GLOSS_ON = .3     # Skin.check: gloss on the blue (checked) box
SEL_SHADE_H, SEL_SHADE_A = 4, .4   # Skin.segmented: selected segment, 4 px black shade at the top
SEP_A = .7              # Skin.segmented: separator between segments (control.edge)
FILL_GLOSS_PLUS, FILL_GLOSS_END, FILL_EDGE_A = .1, .03, .6   # Skin.fill_accent
KNOB_SHADOW_A, KNOB_GLOSS = .35, .45                          # Skin.knob
TRACK_HOVER_A = .06     # Skin.scrollbar: faint track under the hovered thumb
HEADER_TOP_A, HEADER_SEP_A = .10, .6                          # Skin.header
GROUP_BG_PLUS = .06     # Skin.groupbox: black at groupbox.bg_alpha + .06
TOOLTIP_TOP_A, TOOLTIP_TEXT_SHADOW_A = .12, .4                # Skin.tooltip
MENU_GLOSS_END = .03    # Skin.menu: highlight gloss end
ROW_HOVER_A = .06       # hovered list row: white .06 (same faintness as the scroll track; the board shows no hover row)

GEO = {   # element: (canvas w, h, frame left, top, right, bottom) in logical px; kvconfig frame sizes come from here
    "button": (40, 22, 5, 3, 5, 3), "tbutton": (40, 22, 5, 3, 5, 3), "tab": (40, 22, 5, 3, 5, 3),
    "lineedit": (40, 22, 3, 3, 3, 3), "spin": (15, 22, 5, 5, 5, 5), "focus": (40, 22, 5, 5, 5, 5),
    "menuitem": (40, 20, 3, 1, 3, 1), "menubaritem": (40, 20, 3, 3, 3, 3), "header": (40, 20, 0, 1, 0, 1),
    "itemview": (40, 22, 0, 1, 0, 0), "scrollbarslider": (40, 11, 6, 0, 6, 0), "scrollgroove": (40, 11, 6, 0, 6, 0),
    "slider": (40, 6, 3, 2, 3, 2), "progress": (40, 10, 5, 4, 5, 4), "progress-pattern": (40, 10, 5, 4, 5, 4),
    "group": (40, 40, 7, 7, 7, 7), "tabframe": (40, 40, 7, 7, 7, 7), "common": (12, 12, 1, 1, 1, 1),
    "statusbar": (40, 22, 0, 1, 0, 0), "toolbar": (128, 36, 0, 0, 0, 1),
}
# Menu rows: stock Kvantum floors a row at font height + 8 (Kvantum.cpp CT_MenuItem, "as in qcommonstyle"): 26 px under
# Noto 10 pt (SE6). [General] menuitem_theme_height (fedora-mac-desktop skeuopear-controls.patch, round SI) drops that floor:
# a row = max(text height, icon box) + menuitem frame top+bottom, at least min_height = size.menu_row. Kvantum's icon box
# in a menu with icons is 16 + 2 = 18 px (CT_MenuItem "backward compatibility"), Inter 10 pt (the theme's font) 16 px, so
# the frame's top/bottom are 1: 18 + 1 + 1 = the board's 20 (SI2 offscreen: 22 with 2+2). The slice size only matters
# when a row is taller than the 20-px art (fonts over 18 px): then the edges stretch, arcs included, by a few px.


# ------------------------------------------------------------------ Qt drawing (helpers as sk1.py, values from T)
def _qt():
    from PySide6 import QtCore, QtGui
    QtGui.QGuiApplication.instance() or QtGui.QGuiApplication(["skeuopear-build"])
    return QtCore, QtGui


def C(h, a=1.0):
    _, G = _qt(); c = G.QColor(h); c.setAlphaF(a); return c


def rgba(h, a):
    """Kvantum's #RRGGBBAA (Kvantum.cpp getFromRGBA): colour h at opacity a."""
    return f"{h[:7]}{round(255 * a):02x}"


def mix(h1, h2, t):
    a, b = hex_rgb(h1), hex_rgb(h2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def hover(stops):
    return [mix(s, "#ffffff", HOVER) for s in stops]


def rr(x, y, w, h, r):
    Q, G = _qt(); p = G.QPainterPath(); p.addRoundedRect(Q.QRectF(x, y, w, h), r, r); return p


def lg(y0, y1, stops):
    _, G = _qt(); g = G.QLinearGradient(0, y0, 0, y1)
    for t, c in stops:
        g.setColorAt(t, c if isinstance(c, G.QColor) else G.QColor(c))
    return G.QBrush(g)


def grad(stops, y, h):
    n = len(stops) - 1 or 1
    return lg(y, y + h, [(i / n, s) for i, s in enumerate(stops)])


def stroke_rr(p, x, y, w, h, r, colour, width=1.0):
    """A line of `width` just inside the box (sk1.stroke_rr)."""
    Q, G = _qt(); p.setPen(G.QPen(colour, width)); p.setBrush(Q.Qt.NoBrush); k = width / 2
    p.drawPath(rr(x + k, y + k, w - width, h - width, max(r - k, 0))); p.setPen(Q.Qt.NoPen)


def paint(w, h, fn, scale=S2, opacity=1.0):
    """Run fn(p) on a transparent w x h (logical) canvas at `scale`; returns a PIL RGBA image."""
    Q, G = _qt()
    img = G.QImage(w * scale, h * scale, G.QImage.Format_RGBA8888_Premultiplied); img.fill(Q.Qt.transparent)
    p = G.QPainter(img); p.setRenderHints(G.QPainter.Antialiasing); p.scale(scale, scale); p.setPen(Q.Qt.NoPen)
    p.setOpacity(opacity)
    fn(p); p.end()
    q = img.convertToFormat(G.QImage.Format_RGBA8888)
    return Image.frombuffer("RGBA", (q.width(), q.height()), bytes(q.constBits()), "raw", "RGBA", q.bytesPerLine(), 1).copy()


class Skin:
    """sc1.py Skin's control painters, one element canvas at a time. The board draws a face h tall plus a 1 px etch below
    (h+1); an element must fit its widget, so here the face is h-1 tall and the etch is the canvas's last row (SE2 dec. 4)."""

    def __init__(self, T):
        self.T = T

    def _face(self, p, x, y, w, h, r, face, edge, edge_a, gloss, pressed=False):
        T = self.T; Q, G = _qt()
        p.setBrush(C("#ffffff", T("color.control.etch_below_alpha"))); p.drawPath(rr(x, y + 1, w, h, r))
        p.setBrush(grad(face, y, h)); p.drawPath(rr(x, y, w, h, r))
        if not pressed:
            p.setBrush(lg(y, y + h / 2, [(0, C("#ffffff", gloss)), (1, C("#ffffff", GLOSS_END))]))
            p.drawPath(rr(x + 1, y + 1, w - 2, h / 2 - .5, r - 1))
        stroke_rr(p, x, y, w, h, r, C(edge, edge_a))

    def capsule(self, w, h, r, face, edge, edge_a, gloss, pressed=False, shade=False, opacity=1.0):
        """Push button / tab / tool button / spin face (Skin._face); shade = Skin.segmented's selected-segment top shade."""
        def fn(p):
            self._face(p, 0, 0, w, h - 1, r, face, edge, edge_a, gloss, pressed)
            if shade:
                p.setBrush(lg(0, SEL_SHADE_H, [(0, C("#000000", SEL_SHADE_A)), (1, C("#000000", 0))])); p.drawPath(rr(0, 0, w, h - 1, r))
        return paint(w, h, fn, opacity=opacity)

    def field(self, w, h, focus=False, opacity=1.0):
        """Skin.field (radius.field). The focus ring is drawn INSIDE the box: Kvantum cannot paint outside a widget (SE dec. 6)."""
        T = self.T; r = T("radius.field")

        def fn(p):
            hh = h - 1
            p.setBrush(C("#ffffff", T("color.field.etch_below_alpha"))); p.drawPath(rr(0, 1, w, hh, r))
            p.setBrush(C(T("color.field.bg"))); p.drawPath(rr(0, 0, w, hh, r))
            p.setBrush(lg(0, 3, [(0, C("#000000", T("color.field.inner_shadow_alpha"))), (1, C("#000000", 0))])); p.drawPath(rr(0, 0, w, hh, r))
            stroke_rr(p, 0, 0, w, hh, r, C("#000000", T("color.field.edge_alpha")))
            if focus:
                stroke_rr(p, 0, 0, w, hh, r, C(T("color.accent.focus_ring"), T("color.accent.focus_ring_alpha")), 2.0)
        return paint(w, h, fn, opacity=opacity)

    def check(self, on, tri, radio, accent, hov=False, opacity=1.0):
        """Skin.check: size.check box (+1 etch row); on = blue face + white mark (accent=False: inactive window, graphite)."""
        T = self.T; Q, G = _qt(); s = T("size.check"); r = s / 2 if radio else T("radius.check")
        acc = (on or tri) and accent
        face = T("color.accent.face") if acc else T("color.control.face")
        face = hover(face) if hov else face

        def fn(p):
            self._face(p, 0, 0, s, s, r, face, T("color.accent.edge") if acc else T("color.control.edge"), CHECK_EDGE_A,
                       CHECK_GLOSS_ON if acc else CHECK_GLOSS)
            self.mark(p, s, on, tri, radio, T("color.text.on_accent"), 2.0)
        return paint(s + 1, s + 1, fn, opacity=opacity)

    def mark(self, p, s, on, tri, radio, colour, width):
        Q, G = _qt()
        if not (on or tri):
            return
        if radio:
            p.setBrush(C(colour)); p.drawEllipse(Q.QPointF(s / 2, s / 2), 3, 3); return
        pen = G.QPen(C(colour), width); pen.setCapStyle(Q.Qt.RoundCap); pen.setJoinStyle(Q.Qt.RoundJoin); p.setPen(pen)
        if tri:
            p.drawLine(Q.QPointF(3.6, s / 2), Q.QPointF(s - 3.6, s / 2))
        else:
            p.drawPolyline([Q.QPointF(3.6, 7.4), Q.QPointF(6, 10), Q.QPointF(10.6, 4)])
        p.setPen(Q.Qt.NoPen)

    def accent_row(self, w, h, r, face=None):
        """Skin.menu highlight: accent gradient + top-half gloss (menu items, menu bar items)."""
        T = self.T; face = face or T("color.accent.face")

        def fn(p):
            p.setBrush(grad(face, 0, h)); p.drawPath(rr(0, 0, w, h, r))
            p.setBrush(lg(0, h / 2, [(0, C("#ffffff", T("color.accent.gloss_top"))), (1, C("#ffffff", MENU_GLOSS_END))]))
            p.drawPath(rr(0, 0, w, h, r) & rr(0, 0, w, h / 2, 0))
        return paint(w, h, fn)

    def track(self, p, x, y, w, h, r):
        T = self.T
        p.setBrush(C("#ffffff", T("color.control.etch_below_alpha"))); p.drawPath(rr(x, y + 1, w, h, r))
        p.setBrush(grad(T("color.track.bg"), y, h)); p.drawPath(rr(x, y, w, h, r))
        stroke_rr(p, x, y, w, h, r, C("#000000", T("color.track.edge_alpha")))

    def fill_accent(self, p, x, y, w, h, r, active=True):
        T = self.T
        p.setBrush(C("#ffffff", T("color.control.etch_below_alpha"))); p.drawPath(rr(x, y + 1, w, h, r))
        p.setBrush(grad(T("color.accent.face") if active else T("color.control.face"), y, h)); p.drawPath(rr(x, y, w, h, r))
        p.setBrush(lg(y, y + h / 2, [(0, C("#ffffff", T("color.accent.gloss_top") + FILL_GLOSS_PLUS)), (1, C("#ffffff", FILL_GLOSS_END))]))
        p.drawPath(rr(x + .5, y + .5, w - 1, h / 2, r))
        stroke_rr(p, x, y, w, h, r, C(T("color.accent.edge") if active else "#000000", FILL_EDGE_A))

    def knob(self, hov=False, opacity=1.0):
        T = self.T; Q, G = _qt(); d = T("size.slider_knob"); n = d + 1; cx, cy = n / 2, d / 2
        face = hover(T("color.knob.face")) if hov else T("color.knob.face")

        def fn(p):
            p.setBrush(C("#000000", KNOB_SHADOW_A)); p.drawEllipse(Q.QPointF(cx, cy + 1), d / 2, d / 2)
            p.setBrush(grad(face, cy - d / 2, d)); p.drawEllipse(Q.QPointF(cx, cy), d / 2, d / 2)
            p.setBrush(lg(cy - d / 2, cy, [(0, C("#ffffff", KNOB_GLOSS)), (1, C("#ffffff", .02))]))
            p.drawEllipse(Q.QRectF(cx - d * .32, cy - d / 2 + 1, d * .64, d * .42))
            p.setPen(G.QPen(C(T("color.knob.edge"), T("color.knob.edge_alpha")), 1)); p.setBrush(Q.Qt.NoBrush)
            p.drawEllipse(Q.QPointF(cx, cy), d / 2 - .5, d / 2 - .5); p.setPen(Q.Qt.NoPen)
        return paint(n, n, fn, opacity=opacity), n

    def popup(self, kind, body_h=None):
        """Menu / tool tip with its shadow, for Kvantum's <el>-shadow-* frame (SE2: depth D = 2 x blur, frame F = radius):
        returns (art with shadow, body-only art, F, D, W, H). Body = Skin.menu / Skin.tooltip surface."""
        T = self.T; Q, G = _qt()
        F = T(f"radius.{kind}"); sh = T(f"shadow.{kind}"); D = 2 * sh["blur"]; M = F + D
        W = 2 * M + 24; bh = body_h or (W - 2 * D); H = 2 * D + bh; bw = W - 2 * D

        def body(p, x, y, w, h):
            shape = rr(x, y, w, h, F)
            if kind == "menu":
                p.setBrush(C(T("color.menu.bg"), T("color.menu.bg_alpha"))); p.drawPath(shape)
                p.fillRect(Q.QRectF(x + F, y + 1, w - 2 * F, 1), C("#ffffff", T("color.menu.top_hairline_alpha")))
                edge = C(T("color.menu.edge"), T("color.menu.edge_alpha"))
            else:
                p.setBrush(grad(T("color.tooltip.bg"), y, h)); p.drawPath(shape)
                p.fillRect(Q.QRectF(x + F, y + 1, w - 2 * F, 1), C("#ffffff", TOOLTIP_TOP_A))
                edge = C(T("color.tooltip.edge"), T("color.tooltip.edge_alpha"))
            p.setPen(G.QPen(edge, 1)); p.setBrush(Q.Qt.NoBrush); p.drawPath(shape); p.setPen(Q.Qt.NoPen)

        # shadow: blurred rounded rect offset dy, as sk1.blur_shadow (PIL gaussian)
        m = Image.new("L", (W * S2, H * S2), 0)
        ImageDraw.Draw(m).rounded_rectangle((D * S2, (D + sh["dy"]) * S2, (D + bw) * S2 - 1, (D + sh["dy"] + bh) * S2 - 1),
                                            F * S2, fill=sh["alpha"])
        m = m.filter(ImageFilter.GaussianBlur(sh["blur"] * S2))
        full = Image.new("RGBA", m.size, (0, 0, 0, 255)); full.putalpha(m)
        full = Image.alpha_composite(full, paint(W, H, lambda p: body(p, D, D, bw, bh)))
        ow = 2 * F + 24
        only = paint(ow, bh, lambda p: body(p, .5, .5, ow - 1, bh - 1))
        return full, only, F, D, W, H, ow, bh


# ------------------------------------------------------------------ the SVG sheet (ML's Sheet mechanism, own code)
class Sheet:
    ROW_W = 1200

    def __init__(self):
        self.els, self.ids = [], set()
        self.x = self.y = self.row = 0

    def _claim(self, eid, w, h):
        assert eid not in self.ids, f"Kvantum element {eid!r} emitted twice"
        self.ids.add(eid)
        if self.x + w > self.ROW_W:
            self.x, self.y, self.row = 0, self.y + self.row + 4, 0
        pos = (self.x, self.y); self.x += w + 4; self.row = max(self.row, h)
        return pos

    def put(self, eid, im, w, h):
        x, y = self._claim(eid, w, h)
        self.els.append(f'<image id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" '
                        f'xlink:href="{uri(im)}"/>')

    def vector(self, eid, w, h, body=""):
        """SVG markup in local 0..w x 0..h with an invisible full box, so Kvantum fits the whole box (not the glyph's
        own bounds) into the control's rect (ML Sheet.vector: without it a glyph is stretched)."""
        x, y = self._claim(eid, w, h)
        self.els.append(f'<g id="{eid}" transform="translate({x},{y})"><path style="opacity:0" d="M0,0 H{w} V{h} H0 Z"/>{body}</g>')

    def frame(self, name, im, geo, scale=S2, centre=True):
        """9-slice im (geo = GEO row) into name-<side> pieces + the centre `name` (Kvantum's interior)."""
        w, h, l, t, r, b = geo
        assert im.size == (w * scale, h * scale), f"{name}: art {im.size} is not {w}x{h} at {scale}x"
        assert l + r < w and t + b < h, f"{name}: frame {l},{t},{r},{b} leaves no interior in {w}x{h}"
        xs, ys = (0, l, w - r, w), (0, t, h - b, h)
        sides = (("topleft", "top", "topright"), ("left", None, "right"), ("bottomleft", "bottom", "bottomright"))
        for j in range(3):
            for i in range(3):
                side = sides[j][i]
                if side is None and not centre:
                    continue
                eid = name if side is None else f"{name}-{side}"
                pw, ph = xs[i + 1] - xs[i], ys[j + 1] - ys[j]
                if not pw or not ph:          # a 0-px side is never drawn; the placeholder keeps the default theme out
                    self.vector(eid, max(pw, 1), max(ph, 1)); continue
                self.put(eid, im.crop((xs[i] * scale, ys[j] * scale, xs[i + 1] * scale, ys[j + 1] * scale)), pw, ph)

    def empty_frame(self, name, geo):
        w, h = geo[:2]
        self.frame(name, Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)), geo)

    def doc(self):
        return svg_doc(self.els, self.ROW_W, self.y + self.row + 4)


# ------------------------------------------------------------------ vector glyphs
def _stroke(colour, alpha, d, width=1.4):
    return (f'<path style="fill:none;stroke:{colour};stroke-opacity:{alpha};stroke-width:{width};stroke-linecap:round;'
            f'stroke-linejoin:round" d="{d}"/>')


def _fill(colour, alpha, d):
    return f'<path style="fill:{colour};fill-opacity:{alpha}" d="{d}"/>'


CHEVRON = {"down": "M1.5,3 L4.5,6 L7.5,3", "up": "M1.5,6 L4.5,3 L7.5,6", "left": "M6,1.5 L3,4.5 L6,7.5",
           "right": "M3,1.5 L6,4.5 L3,7.5", "plus": "M4.5,1.5 V7.5 M1.5,4.5 H7.5", "minus": "M1.5,4.5 H7.5"}


# ------------------------------------------------------------------ the elements
def elements(T, sheet):
    sk = Skin(T); c = lambda k: T(f"color.control.{k}")
    ac = lambda k: T(f"color.accent.{k}")
    STATES = ("normal", "focused", "pressed", "toggled", "disabled")

    # push buttons (PanelButtonCommand, ComboBox, ToolboxTab): Skin.button
    w, h = GEO["button"][:2]; r = T("radius.button")
    btn = lambda face, pressed=False, shade=False, op=1.0: sk.capsule(w, h, r, face, c("edge"), c("edge_alpha"), c("gloss_top"), pressed, shade, op)
    for st, im in (("normal", btn(c("face"))), ("focused", btn(hover(c("face")))), ("pressed", btn(c("face_pressed"), True)),
                   ("toggled", btn(c("face_selected"), True, True)), ("disabled", btn(c("face"), op=DISABLED)),
                   ("normal-inactive", btn(c("face_inactive"))), ("focused-inactive", btn(hover(c("face_inactive"))))):
        sheet.frame(f"button-{st}", im, GEO["button"])
    # default button: Kvantum draws button-default(-<side>) over any state (no state, no -inactive: Kvantum limit)
    sheet.frame("button-default", sk.capsule(w, h, r, ac("face"), ac("edge"), ACCENT_EDGE_A, ac("gloss_top")), GEO["button"])
    sheet.vector("button-default-indicator", 9, 9)          # no extra badge: the blue face says "default"

    # toolbar buttons on the band (ToolbarButton): Skin.segmented(band=True) - band face, no gloss; selected = dark + shade
    tb = lambda face, gloss, pressed=False, shade=False, op=1.0: sk.capsule(w, h, r, face, c("edge"), c("edge_alpha"), gloss, pressed, shade, op)
    for st, im in (("normal", tb(c("face_band"), 0, False)), ("focused", tb(hover(c("face_band")), 0)),
                   ("pressed", tb(c("face_selected"), 0, True, True)), ("toggled", tb(c("face_selected"), 0, True, True)),
                   ("disabled", tb(c("face_band"), 0, op=DISABLED))):
        sheet.frame(f"tbutton-{st}", im, GEO["tbutton"])
    sheet.vector("tbutton-separator", 1, 22, _fill(c("edge"), SEP_A, "M0,0 H1 V22 H0 Z"))
    sheet.vector("tbutton-separator-top", 22, 1, _fill(c("edge"), SEP_A, "M0,0 H22 V1 H0 Z"))
    sheet.vector("tbutton-separator-bottom", 22, 1, _fill(c("edge"), SEP_A, "M0,0 H22 V1 H0 Z"))

    # tabs: Skin.tabs (separate capsules; current = blue, graphite face_default_inactive in an inactive window)
    tab = lambda face, edge, ea, gloss, pressed=False, op=1.0: sk.capsule(w, h, T("radius.tabs"), face, edge, ea, gloss, pressed, False, op)
    for st, im in (("normal", tab(c("face"), c("edge"), c("edge_alpha"), c("gloss_top"))),
                   ("focused", tab(hover(c("face")), c("edge"), c("edge_alpha"), c("gloss_top"))),
                   ("pressed", tab(c("face_pressed"), c("edge"), c("edge_alpha"), c("gloss_top"), True)),
                   ("toggled", tab(ac("face"), ac("edge"), ACCENT_EDGE_A, ac("gloss_top"))),
                   ("disabled", tab(c("face"), c("edge"), c("edge_alpha"), c("gloss_top"), op=DISABLED)),
                   ("toggled-inactive", tab(c("face_default_inactive"), c("edge"), c("edge_alpha"), c("gloss_top")))):
        sheet.frame(f"tab-{st}", im, GEO["tab"])
    x = lambda col, a: _stroke(col, a, "M4.5,4.5 L9.5,9.5 M9.5,4.5 L4.5,9.5")
    disc = lambda a: f'<circle cx="7" cy="7" r="6.5" style="fill:#ffffff;fill-opacity:{a}"/>'
    for st, body in (("normal", x(c("text"), .8)), ("focused", disc(.2) + x("#ffffff", 1)), ("pressed", disc(.34) + x("#ffffff", 1)),
                     ("disabled", x(c("text"), .3)), ("toggled", x(T("color.text.on_accent"), .9))):
        sheet.vector(f"tab-close-{st}", 14, 14, body)
    sheet.vector("tab-tear", 1, 1)

    # fields: Skin.field
    lw, lh = GEO["lineedit"][:2]
    for st, im in (("normal", sk.field(lw, lh)), ("focused", sk.field(lw, lh, True)), ("disabled", sk.field(lw, lh, opacity=DISABLED))):
        sheet.frame(f"lineedit-{st}", im, GEO["lineedit"])

    # spin buttons: Skin.spinbox's arrow part (graphite face, black edge)
    sw, sh_ = GEO["spin"][:2]
    spin = lambda face, pressed=False, op=1.0: sk.capsule(sw, sh_, r, face, "#000000", c("edge_alpha"), c("gloss_top"), pressed, False, op)
    for st, im in (("normal", spin(c("face"))), ("focused", spin(hover(c("face")))), ("pressed", spin(c("face_pressed"), True)),
                   ("disabled", spin(c("face"), op=DISABLED))):
        sheet.frame(f"spin-{st}", im, GEO["spin"])

    # focus ring (Focus): 2 px accent ring on the button's outline (inside the widget: Kvantum cannot paint outside)
    fw, fh = GEO["focus"][:2]
    ring = paint(fw, fh, lambda p: stroke_rr(p, 0, 0, fw, fh - 1, r, C(ac("focus_ring"), ac("focus_ring_alpha")), 2.0))
    sheet.frame("focus", ring, GEO["focus"])

    # check boxes / radios: Skin.check; menus: the bare mark (sc1-1 View menu)
    for radio in (False, True):
        k = "radio" if radio else "checkbox"
        kinds = (("", False, False), ("checked-", True, False)) + ((("tristate-", False, True),) if not radio else ())
        for pre, on, tri in kinds:
            sheet.put(f"{k}-{pre}normal", sk.check(on, tri, radio, True), 15, 15)
            sheet.put(f"{k}-{pre}focused", sk.check(on, tri, radio, True, hov=True), 15, 15)
            sheet.put(f"{k}-{pre}disabled", sk.check(on, tri, radio, True, opacity=DISABLED), 15, 15)
            if on or tri:
                sheet.put(f"{k}-{pre}normal-inactive", sk.check(on, tri, radio, False), 15, 15)
                sheet.put(f"{k}-{pre}focused-inactive", sk.check(on, tri, radio, False, hov=True), 15, 15)
            s = T("size.check")
            for st, col in (("normal", T("color.menu.text")), ("focused", T("color.text.on_accent")),
                            ("pressed", T("color.text.on_accent")), ("disabled", T("color.menu.text_disabled"))):
                sheet.put(f"menu-{k}-{pre}{st}", paint(s + 1, s + 1, lambda p, col=col: sk.mark(p, s, on, tri, radio, col, 1.6)), 15, 15)

    # menus: Skin.menu surface, shadow in the frame (menu-shadow-*), hints = how much of each side is shadow
    for kind in ("menu", "tooltip"):
        full, only, F, D, W, H, ow, oh = sk.popup(kind, T("size.tooltip_h") if kind == "tooltip" else None)
        M = F + D
        sheet.frame(f"{kind}-shadow", full, (W, H, M, M, M, M), centre=False)
        sheet.frame(f"{kind}-normal", only, (ow, oh, F, F, F, F))     # opaque fallback + the interior both modes use
        # ML measured Kvantum placing popups 1 px to the right of their shadow box: its LEFT hint is D+1 (make_kvantum.py)
        sheet.vector(f"{kind}-shadow-hint-left", D + 1, 1); sheet.vector(f"{kind}-shadow-hint-right", D, 1)
        sheet.vector(f"{kind}-shadow-hint-top", 1, D); sheet.vector(f"{kind}-shadow-hint-bottom", 1, D)
    mw, mh = GEO["menuitem"][:2]
    hi = sk.accent_row(mw, mh, T("radius.menu_item"))
    for st in ("focused", "pressed", "toggled"):
        sheet.frame(f"menuitem-{st}", hi, GEO["menuitem"])
    for st in ("normal", "disabled"):
        sheet.empty_frame(f"menuitem-{st}", GEO["menuitem"])
    sg = T("size.menu_separator_gap")
    sheet.vector("menuitem-separator", 20, sg, _fill(T("color.menu.separator"), 1, f"M0,{sg // 2} H20 V{sg // 2 + 1} H0 Z"))
    tri = {"right": "M2,0.5 L7,4.5 L2,8.5 Z", "left": "M7,0.5 L2,4.5 L7,8.5 Z"}
    for d, path in tri.items():
        for st, col in (("normal", T("color.menu.text")), ("focused", T("color.text.on_accent")), ("pressed", T("color.text.on_accent")),
                        ("toggled", T("color.text.on_accent")), ("disabled", T("color.menu.text_disabled"))):
            sheet.vector(f"menuitem-{d}-{st}", 9, 9, _fill(col, 1, path))
    for st in ("normal", "focused"):
        sheet.vector(f"menuitem-tearoff-{st}", 20, 4)
    # in-window menu bars (KWrite...): window body, the open title = the menu highlight
    sheet.vector("menubar-normal", 10, 10, _fill(T("color.window.body"), 1, "M0,0 H10 V10 H0 Z"))
    bw_, bh_ = GEO["menubaritem"][:2]
    bar_hi = sk.accent_row(bw_, bh_, T("radius.menu_item"))
    for st in ("pressed", "toggled"):
        sheet.frame(f"menubaritem-{st}", bar_hi, GEO["menubaritem"])
    for st in ("normal", "focused", "disabled"):
        sheet.empty_frame(f"menubaritem-{st}", GEO["menubaritem"])

    # list / tree rows (ItemView): sidebar + Finder rows, square; selected = selection gradient + top line
    iw, ih = GEO["itemview"][:2]

    def row(stops):
        def fn(p):
            p.setBrush(grad(stops, 0, ih)); p.drawRect(0, 0, iw, ih)
            p.fillRect(0, 0, iw, 1, C("#ffffff", T("color.selection.top_line_alpha")))
        return paint(iw, ih, fn)
    act, ina = row(T("color.selection.active")), row(T("color.selection.inactive"))
    for st in ("toggled", "pressed"):
        sheet.frame(f"itemview-{st}", act, GEO["itemview"]); sheet.frame(f"itemview-{st}-inactive", ina, GEO["itemview"])
    sheet.frame("itemview-focused", paint(iw, ih, lambda p: p.fillRect(0, 0, iw, ih, C("#ffffff", ROW_HOVER_A))), GEO["itemview"])
    for st in ("normal", "disabled"):
        sheet.empty_frame(f"itemview-{st}", GEO["itemview"])

    # column headers: Skin.header
    hw, hh = GEO["header"][:2]

    def head(stops, op=1.0):
        def fn(p):
            p.fillRect(0, 0, hw, hh, grad(stops, 0, hh)); p.fillRect(0, 0, hw, 1, C("#ffffff", HEADER_TOP_A))
            p.fillRect(0, hh - 1, hw, 1, C(T("color.header.edge")))
        return paint(hw, hh, fn, opacity=op)
    for st, im in (("normal", head(T("color.header.face"))), ("focused", head(hover(T("color.header.face")))),
                   ("pressed", head(T("color.header.sorted"))), ("toggled", head(T("color.header.sorted"))),
                   ("disabled", head(T("color.header.face"), DISABLED))):
        sheet.frame(f"header-{st}", im, GEO["header"])
    sheet.vector("header-separator", 1, hh, _fill("#000000", HEADER_SEP_A, f"M0,3 H1 V{hh - 3} H0 Z"))
    for d in ("down", "up"):
        for st in STATES:
            col = T("color.text.dim") if st == "disabled" else ac("focus_ring")
            sheet.vector(f"harrow-{d}-{st}", 9, 9, _stroke(col, 1, CHEVRON[d]))
            if st != "disabled":
                sheet.vector(f"harrow-{d}-{st}-inactive", 9, 9, _stroke(T("color.text.dim"), 1, CHEVRON[d]))

    # arrows (IndicatorArrow, spin arrows, scroll arrows if any): chevrons in the control text colour
    for d, path in CHEVRON.items():
        for st, col in (("normal", c("text")), ("focused", "#ffffff"), ("pressed", c("text")),
                        ("toggled", T("color.text.on_accent")), ("disabled", T("color.text.dim"))):
            sheet.vector(f"arrow-{d}-{st}", 9, 9, _stroke(col, 1, path, 1.3))
            if d == "down":
                # a QToolButton's menu part OUTSIDE a toolbar (group DropDownButton) asks for <indicator>-<state> with no
                # "-down" (Kvantum.cpp PE_IndicatorButtonDropDown adds "-down" only for ToolbarButton): without these ids
                # the split arrow was missing (SE5 run1 gallery "Tool")
                sheet.vector(f"arrow-{st}", 9, 9, _stroke(col, 1, path, 1.3))
    # popup-button double chevrons (Skin.chevrons), on the graphite face: the board's blue cap needs a plugin key (SF)
    dbl = "M2.5,3.5 L5.5,0.5 L8.5,3.5 M2.5,7.5 L5.5,10.5 L8.5,7.5"
    for st in STATES:
        glyph = _stroke(T("color.text.dim") if st == "disabled" else c("text"), 1, dbl)
        sheet.vector(f"carrow-down-{st}", 11, 11, glyph)
        # combos are group ComboBox, not ToolbarButton, so Kvantum.cpp PE_IndicatorButtonDropDown asks for
        # carrow-<state> (no "-down"): run1 drew NO combo arrow with only carrow-down-* (SE5; source read by SE6)
        sheet.vector(f"carrow-{st}", 11, 11, glyph)
    # disclosure triangles (TreeExpander): Skin.disclosure, closed = plus, open = minus
    s = T("size.disclosure")
    shapes = {"plus": f"M{s * .2},0 L{s * .9},{s / 2} L{s * .2},{s} Z", "minus": f"M0,{s * .2} L{s},{s * .2} L{s / 2},{s * .9} Z"}
    for k, path in shapes.items():
        for st, col in (("normal", T("color.text.label")), ("focused", "#ffffff"), ("pressed", T("color.text.label")),
                        ("toggled", T("color.text.on_accent")), ("disabled", T("color.text.dim"))):
            sheet.vector(f"disc-{k}-{st}", s, s, _fill(col, 1, path))

    # scroll bars (transient): Skin.scrollbar - thin thumb at rest, wide on hover over a faint track. Kvantum draws the
    # horizontal art and turns it for vertical bars, so the thumbs are centred across the bar (same both ways).
    gw, gh = GEO["scrollbarslider"][:2]; thin, wide = T("size.scroll_thin") - 4, T("size.scroll_hover") - 4

    def thumb(th, a):
        y = (gh - th) / 2
        return paint(gw, gh, lambda p: (p.setBrush(C(T("color.scrollbar.thumb"), a)), p.drawPath(rr(2, y, gw - 4, th, th / 2))))
    sb = T("color.scrollbar")
    for st, im in (("normal", thumb(thin, sb["thumb_alpha"])), ("focused", thumb(wide, sb["thumb_alpha_hover"])),
                   ("pressed", thumb(wide, sb["thumb_alpha_hover"])), ("disabled", thumb(thin, sb["thumb_alpha"] * DISABLED))):
        sheet.frame(f"scrollbarslider-{st}", im, GEO["scrollbarslider"])
    groove = paint(gw, gh, lambda p: (p.setBrush(C("#ffffff", TRACK_HOVER_A)), p.drawPath(rr(0, 0, gw, gh, gh / 2))))
    for st in ("normal", "focused", "pressed"):
        sheet.frame(f"scrollgroove-{st}", groove, GEO["scrollgroove"])
    sheet.empty_frame("scrollgroove-disabled", GEO["scrollgroove"])
    for st in ("normal", "focused", "pressed"):
        sheet.vector(f"grip-{st}", 1, 1)

    # sliders: Skin.track + Skin.fill_accent (toggled = the filled part) + Skin.knob
    lw_, lh_ = GEO["slider"][:2]; tr = T("radius.slider_track"); th_ = T("size.slider_track")
    trk = lambda op=1.0: paint(lw_, lh_, lambda p: sk.track(p, 0, 0, lw_, th_, tr), opacity=op)
    fil = lambda active, op=1.0: paint(lw_, lh_, lambda p: sk.fill_accent(p, 0, 0, lw_, th_, tr, active), opacity=op)
    sheet.frame("slider-normal", trk(), GEO["slider"]); sheet.frame("slider-disabled", trk(DISABLED), GEO["slider"])
    sheet.frame("slider-toggled", fil(True), GEO["slider"]); sheet.frame("slider-toggled-inactive", fil(False), GEO["slider"])
    sheet.frame("slider-toggled-disabled", fil(True, DISABLED), GEO["slider"])
    for st, (im, n) in (("normal", sk.knob()), ("focused", sk.knob(True)), ("pressed", sk.knob(True)),
                        ("disabled", sk.knob(opacity=DISABLED))):
        sheet.put(f"slidercursor-{st}", im, n, n)
    sheet.vector("slider-tick-normal", 1, 4, _fill(T("color.text.dim"), 1, "M0,0 H1 V4 H0 Z"))
    sheet.vector("slider-topglow-normal", 1, 1); sheet.vector("slider-bottomglow-normal", 1, 1)

    # progress bars: Skin.progress (track + accent fill)
    pw_, ph_ = GEO["progress"][:2]; pr = T("radius.progress"); pth = T("size.progress_h")
    sheet.frame("progress-normal", paint(pw_, ph_, lambda p: sk.track(p, 0, 0, pw_, pth, pr)), GEO["progress"])
    sheet.frame("progress-disabled", paint(pw_, ph_, lambda p: sk.track(p, 0, 0, pw_, pth, pr), opacity=DISABLED), GEO["progress"])
    pat = lambda active, op=1.0: paint(pw_, ph_, lambda p: sk.fill_accent(p, 0, 0, pw_, pth, pr, active), opacity=op)
    sheet.frame("progress-pattern-normal", pat(True), GEO["progress-pattern"])
    sheet.frame("progress-pattern-normal-inactive", pat(False), GEO["progress-pattern"])
    sheet.frame("progress-pattern-disabled", pat(True, DISABLED), GEO["progress-pattern"])

    # group boxes and tab pages: Skin.groupbox
    gw2, gh2 = GEO["group"][:2]; g = T("color.groupbox")

    def gbox(p):
        rad = T("radius.groupbox")
        p.setBrush(C("#000000", g["bg_alpha"] + GROUP_BG_PLUS)); p.drawPath(rr(0, 0, gw2, gh2, rad))
        stroke_rr(p, 0, 0, gw2, gh2, rad, C("#ffffff", g["edge_alpha"]))
    gim = paint(gw2, gh2, gbox)
    sheet.frame("group-normal", gim, GEO["group"]); sheet.frame("tabframe-normal", gim, GEO["tabframe"])

    # plain frames (GenericFrame), splitters, status bar
    cw, ch = GEO["common"][:2]
    sheet.frame("common-normal", paint(cw, ch, lambda p: stroke_rr(p, 0, 0, cw, ch, 0, C(T("color.window.divider")))), GEO["common"])
    for st in ("normal", "focused", "pressed"):
        sheet.vector(f"splitter-{st}", 1, 10, _fill(T("color.window.divider"), 1, "M0,0 H1 V10 H0 Z"))
        sheet.vector(f"splitter-grip-{st}", 1, 1)
    stw, sth = GEO["statusbar"][:2]

    def status(p):
        p.fillRect(0, 0, stw, sth, grad(T("color.window.statusbar"), 0, sth)); p.fillRect(0, 0, stw, 1, C(T("color.window.divider")))
    sheet.frame("statusbar-normal", paint(stw, sth, status), GEO["statusbar"])

    # the toolbar band: title-bar metal continued (SK1 'one surface', W3), at 1x like aurorae.bar() so the grain matches
    tw, th2 = GEO["toolbar"][:2]
    for st, name in (("active", "toolbar-normal"), ("inactive", "toolbar-normal-inactive")):
        tbar = T(f"color.titlebar.{st}")
        im = add_grain(vgrad(tw, th2, tbar["stops"][1:3]), T, tbar["grain_opacity"])
        ImageDraw.Draw(im).line((0, th2 - 1, tw, th2 - 1), fill=hex_rgb(tbar["line"]) + (255,))
        sheet.frame(name, im, GEO["toolbar"], scale=1)
    sheet.vector("toolbar-handle", 5, 5); sheet.vector("toolbar-separator", 5, 5)

    # MDI / dock title bars, size grip, dial: minimal neutral parts so Kvantum's default theme never shows
    sheet.put("titlebar-normal", paint(20, 20, lambda p: p.fillRect(0, 0, 20, 20, grad(T("color.titlebar.inactive.stops")[:2], 0, 20))), 20, 20)
    sheet.put("titlebar-focused", paint(20, 20, lambda p: p.fillRect(0, 0, 20, 20, grad(T("color.titlebar.active.stops")[:2], 0, 20))), 20, 20)
    sheet.vector("dock-normal", 10, 10, _fill(T("color.window.body"), 1, "M0,0 H10 V10 H0 Z"))
    mdi = {"close": "M3,3 L9,9 M9,3 L3,9", "minimize": "M3,6 H9", "maximize": "M3,3 H9 V9 H3 Z", "restore": "M3,5 H7 V9 H3 Z M5,3 H9 V7",
           "shade": "M3,7 L6,4 L9,7"}
    for k, path in mdi.items():
        for st, col in (("normal", T("color.text.label")), ("focused", "#ffffff"), ("pressed", T("color.text.label")),
                        ("disabled", T("color.text.dim"))):
            sheet.vector(f"mdi-{k}-{st}", 12, 12, _stroke(col, 1, path, 1.2))
    sheet.vector("mdi-menu-normal", 12, 12, _stroke(T("color.text.label"), 1, "M3,4 H9 M3,6 H9 M3,8 H9", 1.2))
    sheet.vector("sizegrip-normal", 12, 12)
    tk = T("color.track.bg")
    sheet.vector("dial", 40, 40, f'<circle cx="20" cy="20" r="19" style="fill:{tk[1]};stroke:#000000;stroke-opacity:{T("color.track.edge_alpha")}"/>')
    sheet.vector("dial-handle", 8, 8, f'<circle cx="4" cy="4" r="3.5" style="fill:{T("color.knob.face")[0]}"/>')
    sheet.vector("dial-notches", 1, 1)


# ------------------------------------------------------------------ the kvconfig
def sections(T):
    """[(section, {key: value})], every value from T or GEO; written with every key explicit (Kvantum would otherwise
    take a missing key from its default theme's section, e.g. a blue hover text)."""
    c, tx = (lambda k: T(f"color.control.{k}")), (lambda k: T(f"color.text.{k}"))
    ls = T("font.label_shadow")
    shadow = {"text.shadow": True, "text.shadow.xshift": 0, "text.shadow.yshift": ls["dy"], "text.shadow.color": ls["color"],
              "text.shadow.alpha": round(255 * ls["alpha"]), "text.shadow.depth": 1}
    noshadow = {"text.shadow": False}

    def frame(el, interior=None, geo=None, **kw):
        l, t, r, b = (GEO[geo or el][2:] if (geo or el) in GEO else (0, 0, 0, 0))
        d = {"frame": True, "frame.element": el, "frame.top": t, "frame.bottom": b, "frame.left": l, "frame.right": r,
             "frame.expansion": 0, "interior": True, "interior.element": interior or el}
        d.update(kw); return d

    def text(normal, focus=None, press=None, toggle=None, margins=(0, 0, 8, 8), sh=None):
        d = {"text.normal.color": normal, "text.focus.color": focus or normal, "text.press.color": press or normal,
             "text.toggle.color": toggle or normal, "text.margin.top": margins[0], "text.margin.bottom": margins[1],
             "text.margin.left": margins[2], "text.margin.right": margins[3], "text.iconspacing": 4, "text.bold": False}
        d.update(sh if sh is not None else noshadow); return d

    none = {"frame": False, "interior": False}
    sel = tx("on_accent")
    ctl = text(c("text"), toggle=sel, sh=shadow)
    # text.disabled.color (skeuopear-controls.patch): a disabled button's label = its normal text at 45 %, like the rest of
    # the board's disabled button; without it Kvantum uses the palette's one disabled.text.color (1.8:1 on the face, SE7 P2)
    btn = {**frame("button"), "indicator.element": "arrow", "indicator.size": 9, "min_height": T("size.control_h"), **ctl,
           "text.disabled.color": rgba(c("text"), DISABLED)}
    mF = T("radius.menu")
    gen_window = T("color.window.body")
    content = T("color.window.content")
    f0, f1 = c("face")
    out = [
        ("%General", {
            "author": "Claude Opus 5.5, Rogério de Almeida Lima", "comment": "Skeuopear: graphite aluminium controls (SC1 board)",
            "x11drag": "menubar_and_primary_toolbar", "respect_DE": True, "alt_mnemonic": True,
            # left_tabs + center_normal_tabs: the patched plugin (dialog-tabs.patch, polishing.cpp) then stops a dialog's tab
            # bar stretching its tabs over the whole width and centres them like the board (sc1-2); with left_tabs=false
            # KWrite's Configure tabs filled the width (SE6 run2). center_doc_tabs keeps Konsole/Dolphin tabs centred.
            "left_tabs": True, "center_doc_tabs": True,
            "composite": True, "translucent_windows": False, "blurring": False, "popup_blurring": False,
            "menu_shadow_depth": 2 * T("shadow.menu.blur"), "tooltip_shadow_depth": 2 * T("shadow.tooltip.blur"),
            "spread_menuitems": False, "menu_separator_height": T("size.menu_separator_gap"), "submenu_overlap": 0,
            "reduce_menu_opacity": 0, "menubar_mouse_tracking": True, "combo_menu": True, "hide_combo_checkboxes": False,
            # skeuopear-controls.patch keys (absent in stock Kvantum = ignored): rows as tall as the board's (see GEO), and a
            # pop-up button's list opens with its current item over the button (Qt 6.11 Wayland put it below the button)
            "menuitem_theme_height": True, "combo_popup_over_button": True,
            "scroll_width": T("size.scroll_hover"), "scroll_min_extent": 36, "scroll_arrows": False,
            "transient_scrollbar": True, "transient_groove": True, "scrollbar_in_view": False,
            "slider_width": T("size.slider_track") + 1, "slider_handle_width": T("size.slider_knob") + 1,
            "slider_handle_length": T("size.slider_knob") + 1, "check_size": T("size.check") + 1,
            "progressbar_thickness": T("size.progress_h") + 1, "splitter_width": 1,
            # the fill gets the whole groove rect; without it Kvantum insets it by the groove's frame (4+4 of 10 px)
            # and the fill was a 1-px line (SE5 nested run1, Kvantum.cpp CE_ProgressBarContents)
            "spread_progressbar": True,
            "vertical_spin_indicators": True, "spin_button_width": T("size.spin_arrows_w"), "inline_spin_indicators": False,
            "button_icon_size": 16, "toolbar_icon_size": 16, "small_icon_size": 16, "large_icon_size": 32,
            "layout_spacing": 6, "layout_margin": 9, "attach_active_tab": False, "embedded_tabs": False,
            "joined_inactive_tabs": False, "center_normal_tabs": True, "group_toolbar_buttons": True, "toolbutton_style": 0,
            "animate_states": True, "no_inactiveness": False, "dark_titlebar": True, "fill_rubberband": False,
            # Mountain Lion's patched plugin (key names only): segmented tool buttons, path bar box
            "segmented_toolbar_buttons": True, "path_box": True,
        }),
        ("GeneralColors", {
            "window.color": gen_window, "base.color": content, "alt.base.color": mix(content, "#ffffff", .03),
            "button.color": f1, "light.color": f0, "mid.light.color": mix(f0, f1, .5), "mid.color": f1,
            "dark.color": mix(f1, "#000000", .5), "shadow.color": c("edge"),
            "highlight.color": T("color.selection.active")[1], "inactive.highlight.color": T("color.selection.inactive")[1],
            "text.color": tx("label"), "window.text.color": tx("label"), "button.text.color": c("text"),
            "disabled.text.color": T("color.menu.text_disabled"), "tooltip.base.color": T("color.tooltip.bg")[1],
            "tooltip.text.color": T("color.tooltip.text"), "highlight.text.color": sel, "link.color": T("color.popup.link"),
            "link.visited.color": T("color.popup.link"), "progress.indicator.text.color": sel,
            "progress.inactive.indicator.text.color": tx("label"), "placeholder.text.color": tx("dim"),
            "sidebar.color": T("color.window.sidebar"),
        }),
        # normal_default_pushbutton: Kvantum draws a default button's label BOLD unless this is set (Kvantum.cpp
        # CE_PushButtonLabel); the board's blue default button (sc1-6b) has regular text
        ("Hacks", {"respect_darkness": True, "frameless_dolphin_view": True, "transparent_dolphin_view": False,
                   "transparent_ktitle_label": True, "transparent_menutitle": True, "iconless_pushbutton": True,
                   "normal_default_pushbutton": True, "disabled_icon_opacity": round(100 * DISABLED), "tint_on_mouseover": 0,
                   "no_selection_tint": True, "kcapacitybar_as_progressbar": True}),
        ("PanelButtonCommand", btn),
        ("PanelButtonTool", btn),
        ("ToolboxTab", btn),
        ("DropDownButton", {**btn, "indicator.element": "arrow"}),
        ("ComboBox", {**btn, "indicator.element": "carrow", "indicator.size": 11, **text(c("text"), toggle=sel, margins=(0, 0, 10, 4), sh=shadow)}),
        ("ToolbarComboBox", {**btn, "indicator.element": "carrow", "indicator.size": 11, **text(c("text"), toggle=sel, margins=(0, 0, 10, 4), sh=shadow)}),
        ("ToolbarButton", {**frame("tbutton"), "indicator.element": "arrow", "indicator.size": 9, **ctl}),
        ("IndicatorSpinBox", {**frame("spin"), "indicator.element": "arrow", "indicator.size": 9, **text(c("text"))}),
        ("IndicatorArrow", {"indicator.element": "arrow", "indicator.size": 9}),
        ("RadioButton", {"frame": False, "interior": True, "interior.element": "radio", **text(tx("label"), margins=(0, 0, 4, 4))}),
        ("CheckBox", {"frame": False, "interior": True, "interior.element": "checkbox", **text(tx("label"), margins=(0, 0, 4, 4))}),
        ("Focus", {**frame("focus"), "interior": False, "frame.patternsize": 0}),
        ("GenericFrame", {**frame("common"), "interior": False, **text(tx("label"))}),
        ("LineEdit", {**frame("lineedit"), **text(tx("field"), margins=(0, 0, 4, 4))}),
        ("ToolbarLineEdit", {**frame("lineedit"), **text(tx("field"), margins=(0, 0, 4, 4))}),
        ("Tab", {**frame("tab"), "indicator.element": "tab", "indicator.size": 14, **text(c("text"), toggle=sel, margins=(0, 0, 10, 10), sh=shadow)}),
        ("TabFrame", {**frame("tabframe"), **text(tx("label"))}),
        ("TabBarFrame", {**none, **text(tx("label"))}),
        ("TreeExpander", {**none, "indicator.element": "disc", "indicator.size": T("size.disclosure")}),
        ("HeaderSection", {**frame("header"), "indicator.element": "harrow", "indicator.size": 9, **text(c("text"), margins=(0, 0, 8, 8))}),
        ("SizeGrip", {"indicator.element": "sizegrip"}),
        ("Toolbar", {**frame("toolbar"), "indicator.element": "toolbar", "indicator.size": 5,
                     "interior.x.patternsize": GEO["toolbar"][0], **text(tx("label"))}),
        ("Slider", {**frame("slider"), **text(tx("label"))}),
        ("SliderCursor", {"frame": False, "interior": True, "interior.element": "slidercursor"}),
        ("Progressbar", {**frame("progress"), **text(tx("label"))}),
        ("ProgressbarContents", {**frame("progress-pattern"), **text(sel)}),
        ("ItemView", {**frame("itemview"), **text(tx("label"), press=sel, toggle=sel, margins=(0, 0, 2, 2))}),
        ("Splitter", {"frame": False, "interior": True, "interior.element": "splitter", "indicator.element": "splitter-grip",
                      "indicator.size": 0}),
        ("Scrollbar", {**none, "indicator.element": "arrow", "indicator.size": 0}),
        ("ScrollbarSlider", {**frame("scrollbarslider"), "indicator.element": "grip", "indicator.size": 0}),
        ("ScrollbarGroove", {**frame("scrollgroove")}),
        ("MenuItem", {**frame("menuitem"), "indicator.element": "menuitem", "indicator.size": 9, "min_height": T("size.menu_row"),
                      **text(T("color.menu.text"), focus=sel, press=sel, toggle=sel,
                             margins=(0, 0, T("size.menu_pad_x") - mF - GEO["menuitem"][2], T("size.menu_pad_x") - mF - GEO["menuitem"][2]))}),
        ("MenuBar", {"frame": False, "interior": True, "interior.element": "menubar", **text(tx("label"))}),
        ("MenuBarItem", {**frame("menubaritem"), **text(tx("label"), press=sel, toggle=sel, margins=(2, 2, 8, 8))}),
        ("Menu", {**frame("menu", geo="_menu"), "frame.top": mF, "frame.bottom": mF, "frame.left": mF, "frame.right": mF,
                  **text(T("color.menu.text"))}),
        ("TitleBar", {"frame": False, "interior": True, "interior.element": "titlebar", "indicator.element": "mdi",
                      "indicator.size": 12, **text(tx("title_inactive"), focus=tx("title_active"))}),
        ("Dock", {**none, **text(tx("label"))}),
        ("DockTitle", {"frame": False, "interior": True, "interior.element": "dock", **text(tx("label"))}),
        ("GroupBox", {**frame("group"), **text(tx("label"), margins=(0, 0, 0, 0))}),
        ("ToolTip", {**frame("tooltip", geo="_tooltip"), "frame.top": T("radius.tooltip"), "frame.bottom": T("radius.tooltip"),
                     "frame.left": T("radius.tooltip"), "frame.right": T("radius.tooltip"),
                     **text(T("color.tooltip.text"), margins=(0, 0, 4, 4),
                            sh={**shadow, "text.shadow.alpha": round(255 * TOOLTIP_TEXT_SHADOW_A)})}),
        ("StatusBar", {**frame("statusbar"), **text(tx("label"))}),
        ("Window", {**none}),
        ("WindowTranslucent", {**none}),
    ]
    return out


def kvconfig_text(secs):
    def val(v):
        return ("true" if v else "false") if isinstance(v, bool) else str(v)
    return "\n".join(f"[{s}]\n" + "".join(f"{k}={val(v)}\n" for k, v in kv.items()) for s, kv in secs)


def default_ids():
    f = Path(__file__).resolve().parent.parent / "kvantum_default_ids.txt"
    return {ln.strip() for ln in f.read_text().splitlines() if ln.strip() and not ln.startswith("#")}


def build(ctx):
    T = ctx.T
    sheet = Sheet()
    elements(T, sheet)
    missing = default_ids() - sheet.ids
    assert not missing, f"Kvantum would draw its default theme for: {', '.join(sorted(missing))}"
    rel = f"_config/Kvantum/{ctx.id}"
    d = ctx.build / rel; d.mkdir(parents=True, exist_ok=True)
    (d / f"{ctx.id}.svg").write_text(sheet.doc())
    (d / f"{ctx.id}.kvconfig").write_text(kvconfig_text(sections(T)))
    ctx.defaults.append(("[kdeglobals][KDE]", {"widgetStyle": STYLE_KEY}))
    ctx.notes.append(f"controls: Kvantum theme {ctx.id} ({len(sheet.ids)} elements), style key '{STYLE_KEY}': needs the patched "
                     "Kvantum plugin with that key (fedora-mac-desktop themes/kvantum/build_plugin.sh, e6a3798 or later) "
                     "installed; with an older plugin Qt falls back to Breeze. 20-px menu rows, readable disabled button "
                     "labels and pop-up lists over their button need skeuopear-controls.patch (si-kvplugin or later); an "
                     "older plugin ignores those keys (26-px rows, dim labels, list below the button)")
    return [rel]
