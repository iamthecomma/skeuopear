#!/usr/bin/env python3
"""Render the lab's REAL fragment shaders offscreen (no KWin): a code-drawn window on a code-drawn desktop,
uniforms set the way each effect's main.js sets them. Frames for previews + GPU time per frame (glFinish).
    QT_QPA_PLATFORM=offscreen offrender.py SCENE OUTDIR [FRAMES]
    SCENE = genie | genie-left | unminimize | maximize | restore | maximize-late | sheet | fold
KWin-specific parts NOT reproduced here: the held quad (Size+Translation), the shadow-expanded texture,
colour management (stubbed to identity). Those are checked in the nested KWin runs."""
import os, re, sys, time
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (QGuiApplication, QOpenGLContext, QOffscreenSurface, QSurfaceFormat, QImage, QPainter,
                           QColor, QLinearGradient, QFont, QPen, QRadialGradient)
from PySide6.QtOpenGL import (QOpenGLShaderProgram, QOpenGLShader, QOpenGLFramebufferObject, QOpenGLTexture,
                              QOpenGLBuffer, QOpenGLVertexArrayObject, QOpenGLFramebufferObjectFormat)

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW, SH = 1280, 800
STUB = {
    "colormanagement.glsl": "uniform int sourceNamedTransferFunction; uniform vec2 sourceTransferFunctionParams; uniform mat4 colorimetryTransform;\n"
    "vec4 encodingToNits(vec4 c, int f, float a, float b) { return c; } vec3 doTonemapping(vec3 c) { return c; } vec4 nitsToDestinationEncoding(vec4 c) { return c; }",
    "saturation.glsl": "uniform float saturation; vec4 adjustSaturation(vec4 c) { return c; }"}
VERT = "#version 140\nin vec2 pos; out vec2 texcoord0; void main() { texcoord0 = pos; gl_Position = vec4(pos.x * 2.0 - 1.0, 1.0 - pos.y * 2.0, 0.0, 1.0); }"
TITLE = 30  # code-drawn title bar height


def window_image(w, h, title, maximized=False):
    """A code-drawn Skeuopear-ish dark window: title bar + traffic-light-free neutral buttons + grid/circles body."""
    img = QImage(w, h, QImage.Format_ARGB32_Premultiplied); img.fill(0)
    p = QPainter(img); p.setRenderHint(QPainter.Antialiasing)
    r = 0 if maximized else 7
    g = QLinearGradient(0, 0, 0, TITLE); g.setColorAt(0, QColor("#4a4d53")); g.setColorAt(1, QColor("#36383d"))
    p.setPen(Qt.NoPen); p.setBrush(g); p.drawRoundedRect(QRectF(0, 0, w, TITLE + r), r, r)
    p.fillRect(QRectF(0, TITLE, w, h - TITLE), QColor("#2b2d31"))
    p.setPen(QPen(QColor("#45484e"), 1))
    for x in range(0, w, 40): p.drawLine(x, TITLE, x, h)
    for y in range(TITLE, h, 40): p.drawLine(0, y, w, y)
    p.setPen(QPen(QColor("#4aa3ff"), 4)); p.setBrush(Qt.NoBrush)
    for cx, cy in ((80, TITLE + 80), (w - 80, TITLE + 80), (80, h - 80), (w - 80, h - 80)):
        p.drawEllipse(QPointF(cx, cy), 50, 50)
    p.setPen(Qt.NoPen)
    for i, c in enumerate(("#8a8d93", "#8a8d93", "#8a8d93")):
        p.setBrush(QColor(c)); p.drawEllipse(QPointF(18 + i * 20, TITLE / 2), 6, 6)
    p.setPen(QColor("#d8d8d8")); p.setFont(QFont("Sans", 10, QFont.Bold))
    p.drawText(QRectF(0, 0, w, TITLE), Qt.AlignCenter, title)
    p.setPen(QColor("#e8e8e8")); p.setFont(QFont("Sans", 24, QFont.Bold))
    p.drawText(QRectF(0, TITLE, w, h - TITLE), Qt.AlignCenter, f"{title}\n{w}×{h}")
    p.end(); return img


def desktop(dock_icon=None, extra=None):
    img = QImage(SW, SH, QImage.Format_ARGB32_Premultiplied)
    p = QPainter(img); p.setRenderHint(QPainter.Antialiasing)
    g = QRadialGradient(SW * 0.5, SH * 0.35, SW * 0.8); g.setColorAt(0, QColor("#2f3a4a")); g.setColorAt(1, QColor("#121519"))
    p.fillRect(img.rect(), g)
    p.fillRect(QRectF(0, 0, SW, 24), QColor(30, 31, 34, 235))  # top bar
    if dock_icon:
        x, y, w, h = dock_icon
        p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, 40)); p.drawRoundedRect(QRectF(x - 200, y - 8, w + 400, h + 16), 12, 12)
        for k in range(-3, 4):
            p.setBrush(QColor("#5c88c4") if k == 0 else QColor("#6b6f76")); p.drawRoundedRect(QRectF(x + k * (w + 12), y, w, h), 12, 12)
    if extra: extra(p)
    p.end(); return img


class GL:
    def __init__(s):
        s.app = QGuiApplication(sys.argv[:1])
        fmt = QSurfaceFormat(); fmt.setVersion(3, 1)
        s.ctx = QOpenGLContext(); s.ctx.setFormat(fmt); s.ctx.create()
        s.surf = QOffscreenSurface(); s.surf.setFormat(s.ctx.format()); s.surf.create(); s.ctx.makeCurrent(s.surf)
        s.f = s.ctx.functions()
        ff = QOpenGLFramebufferObjectFormat(); ff.setInternalTextureFormat(0x8058)  # GL_RGBA8
        s.fbo = QOpenGLFramebufferObject(SW, SH, ff)
        s.vao = QOpenGLVertexArrayObject(); s.vao.create(); s.vao.bind()
        import array
        s.vbo = QOpenGLBuffer(); s.vbo.create(); s.vbo.bind()
        data = array.array("f", [0, 0, 1, 0, 0, 1, 1, 1]).tobytes(); s.vbo.allocate(data, len(data))

    def program(s, frag):
        src = re.sub(r'#include "([^"]+)"', lambda m: STUB[m.group(1)], open(frag).read())
        pr = QOpenGLShaderProgram()
        assert pr.addShaderFromSourceCode(QOpenGLShader.Vertex, VERT), pr.log()
        assert pr.addShaderFromSourceCode(QOpenGLShader.Fragment, src), pr.log()
        pr.bindAttributeLocation("pos", 0); assert pr.link(), pr.log()
        return pr

    def texture(s, img):
        t = QOpenGLTexture(img.convertToFormat(QImage.Format_RGBA8888_Premultiplied))
        t.setMinificationFilter(QOpenGLTexture.Linear); t.setMagnificationFilter(QOpenGLTexture.Linear)
        t.setWrapMode(QOpenGLTexture.ClampToEdge); return t

    def draw(s, pr, tex, uni):
        s.fbo.bind(); s.f.glViewport(0, 0, SW, SH)
        s.f.glClearColor(0, 0, 0, 0); s.f.glClear(0x4000)
        vp = uni.pop("_vp", None)
        if vp: s.f.glViewport(int(vp[0]), int(SH - vp[1] - vp[3]), int(vp[2]), int(vp[3]))
        pr.bind(); tex.bind(0); pr.setUniformValue1i("sampler", 0)
        from PySide6.QtGui import QVector4D, QVector2D, QMatrix4x4
        pr.setUniformValue("modulation", QVector4D(1, 1, 1, 1)); pr.setUniformValue("colorimetryTransform", QMatrix4x4())
        for k, v in uni.items():
            if isinstance(v, (int, float)): pr.setUniformValue1f(k, float(v))
            elif len(v) == 2: pr.setUniformValue(k, QVector2D(*v))
            else: pr.setUniformValue(k, QVector4D(*v))
        s.vbo.bind(); pr.enableAttributeArray(0); pr.setAttributeBuffer(0, 0x1406, 0, 2, 0)
        t0 = time.perf_counter(); s.f.glDrawArrays(5, 0, 4); s.f.glFinish(); dt = time.perf_counter() - t0
        img = s.fbo.toImage(); s.fbo.release(); return img, dt


def ease_inout_sine(t):
    import math; return -(math.cos(math.pi * t) - 1) / 2


def scene(name):
    """-> (shader, texture image, background, list of uniform dicts per frame, label)"""
    full = [0, 0, SW, SH]
    if name.startswith("genie") or name == "unminimize":
        win = [320, 120, 640, 420]
        icon = [608, 724, 64, 64] if name != "genie-left" else [12, 368, 64, 64]
        side = 1.0 if name == "genie-left" else 0.0
        bg = desktop(icon if side == 0 else None, (lambda p: [p.setBrush(QColor("#5c88c4")), p.setPen(Qt.NoPen), p.drawRoundedRect(QRectF(*icon), 12, 12)]) if side else None)
        fr = lambda t: {"progress": ease_inout_sine(1 - t if name == "unminimize" else t), "quad": full, "src": win, "win": win, "icon": icon, "side": side, "debug": 0.0}
        return "skeuopear_genie/contents/shaders/genie.frag", window_image(640, 420, "genie"), bg, fr
    if name in ("maximize", "restore", "maximize-late"):
        small, big = [300, 160, 560, 380], [0, 24, SW, SH - 24]
        old, new = (small, big) if name != "restore" else (big, small)
        tex_size = new[2:] if name != "maximize-late" else small[2:]
        img = window_image(int(tex_size[0]), int(tex_size[1]), "zoom", maximized=(new == big and name != "maximize-late"))
        drawn = [tex_size[0], tex_size[1] - TITLE] if name == "maximize-late" else [new[2], new[3] - TITLE]
        src = [new[0], new[1], tex_size[0], tex_size[1]] if name == "maximize-late" else new
        rad = 0.0 if new == big else 4.0
        fr = lambda t: {"progress": 1 - (1 - t) ** 3, "quad": full, "src": src, "oldR": old, "newR": new,
                        "borders": [0, TITLE, 0, 0], "drawn": drawn, "zones": [110, 110, min(220, new[2] / 4), 110], "radius": rad, "debug": 0.0, "fadeIn": float(os.environ.get("FADEIN", "0"))}
        return "skeuopear_zoom/contents/shaders/zoom.frag", img, desktop(), fr
    if name == "sheet":
        parent = [340, 140, 600, 400]; dlg = [430, 140 + TITLE, 420, 200]
        par = window_image(600, 400, "document")
        bg = desktop(extra=lambda p: p.drawImage(parent[0], parent[1], par))
        d = window_image(420, 200, "sheet");
        fr = lambda t: {"progress": 1 - (1 - t) ** 3, "src": [dlg[0], dlg[1], dlg[2], dlg[3]], "win": dlg, "_vp": dlg}
        return "skeuopear_lift/contents/shaders/sheet.frag", d, bg, fr
    if name == "fold":
        win = [340, 160, 600, 400]
        fr = lambda t: {"progress": t * t * 2 if t < .5 else 1 - (-2 * t + 2) ** 2 / 2, "quad": full, "src": win, "win": win}
        return "skeuopear_fold/contents/shaders/fold.frag", window_image(600, 400, "fold"), desktop(), fr
    raise SystemExit("unknown scene " + name)


def main():
    name, out = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    os.makedirs(out, exist_ok=True)
    gl = GL()
    frag, img, bg, fr = scene(name)
    pr = gl.program(os.path.join(R, "..", "..", "kwin", "effects", frag))
    tex = gl.texture(img)
    times = []
    for i in range(n):
        t = i / (n - 1)
        layer, dt = gl.draw(pr, tex, fr(t)); times.append(dt * 1000)
        frame = bg.copy(); p = QPainter(frame); p.drawImage(0, 0, layer); p.end()
        frame.save(f"{out}/{i:03d}.png")
    times.sort()
    print(f"{name}: {n} frames  GPU+readback-free draw ms: median {times[len(times)//2]:.2f}  max {times[-1]:.2f}")


main()
