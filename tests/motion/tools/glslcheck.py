#!/usr/bin/env python3
"""Compile the lab's fragment shaders in an offscreen GL context with stub KWin includes (syntax/type check only).
    glslcheck.py FILE.frag ..."""
import sys, re
from PySide6.QtGui import QGuiApplication, QOpenGLContext, QOffscreenSurface, QSurfaceFormat
from PySide6.QtOpenGL import QOpenGLShader
STUB = {
 "colormanagement.glsl": """uniform int sourceNamedTransferFunction; uniform vec2 sourceTransferFunctionParams; uniform mat4 colorimetryTransform;
vec4 encodingToNits(vec4 c, int f, float a, float b) { return c; } vec3 doTonemapping(vec3 c) { return c; } vec4 nitsToDestinationEncoding(vec4 c) { return c; }""",
 "saturation.glsl": "uniform float saturation; vec4 adjustSaturation(vec4 c) { return c; }"}
app = QGuiApplication(sys.argv[:1])
fmt = QSurfaceFormat(); fmt.setVersion(3, 1)
ctx = QOpenGLContext(); ctx.setFormat(fmt); ok = ctx.create()
surf = QOffscreenSurface(); surf.setFormat(ctx.format()); surf.create(); ctx.makeCurrent(surf)
print("GL", ctx.format().majorVersion(), ctx.format().minorVersion(), "gles" if ctx.isOpenGLES() else "desktop")
rc = 0
for f in sys.argv[1:]:
    src = open(f).read()
    src = re.sub(r'#include "([^"]+)"', lambda m: STUB[m.group(1)], src)
    sh = QOpenGLShader(QOpenGLShader.Fragment)
    good = sh.compileSourceCode(src)
    print(f, "OK" if good else "FAIL\n" + sh.log()); rc |= not good
sys.exit(rc)
