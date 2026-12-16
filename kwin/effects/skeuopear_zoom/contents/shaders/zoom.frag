#version 140
// Skeuopear Zoom (from the R1G lab): maximise / full screen / tile WITHOUT stretching the contents.
// The quad is held at the union of the old and new frame; this shader draws the window inside an animated
// rect V (old -> new) as a "smart nine-slice" of the NEW window texture:
//   title bar: left zone (buttons) anchored left, right zone anchored right, title centred, gaps filled with
//              a plain column of the bar;   body: anchored top-left at scale 1 (cut / reveal), right and bottom
//              borders + corners anchored to V's edges;   beyond the app's drawn contents: its background colour;
//   shadow: drawn here around V (so it travels with the frame), the window's own shadow is not sampled.
#include "colormanagement.glsl"
#include "saturation.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
in vec2 texcoord0;
uniform float flipY;      // 1 = KWin window texture (texcoord y grows toward screen top), 0 = offrender
vec2 fy(vec2 t) { return vec2(t.x, mix(t.y, 1.0 - t.y, flipY)); }  // texture <-> screen-down, its own inverse
out vec4 fragColor;

uniform float progress;   // 0 = old rect, 1 = new rect
uniform vec4 quad;        // screen rect the held quad covers
uniform vec4 src;         // screen rect of the texture (new expanded geometry)
uniform vec4 oldR;        // old frame rect
uniform vec4 newR;        // new frame rect (the texture's frame)
uniform vec4 borders;     // left, top (title bar), right, bottom border of the NEW frame, px
uniform vec2 drawn;       // size of what the app has drawn, px (client area), 0 = whole frame
uniform vec4 zones;       // title bar: left zone, right zone, title half-width, filler column x (from left)
uniform float radius;     // frame corner radius for the drawn shadow / outer edge
uniform float debug;
uniform float fadeIn;     // maximise B' (shader-only): body = app background, the new layout fades in (smoothstep); 0 = A cut/reveal

float sdBox(vec2 p, vec2 c, vec2 e, float r) {
    vec2 q = abs(p - c) - e + vec2(r);
    return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - r;
}

vec4 decode(vec4 c) {
    c = encodingToNits(c, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    c.rgb = (colorimetryTransform * vec4(c.rgb, 1.0)).rgb;
    return c;
}

// the app's own background colour, OPAQUE: the median (by luminance) of 5 body pixels along the bottom row, 3 px up
// (as skeuopear_maximise's live.frag, R2Z: one pixel 8 px in from the bottom-left landed on a glyph of Konsole's prompt
// line -> grey fill). Corners stay out (8 px in): 2 px fell inside the rounded window corner (R1G3 fsdbg2 restore).
vec4 bgAt(vec2 bp) {
    vec4 c = decode(texture(sampler, fy((newR.xy + bp - src.xy) / src.zw)));
    return vec4(c.rgb / max(c.a, 0.001), 1.0);   // premultiplied -> opaque
}
float luma(vec4 c) { return dot(c.rgb, vec3(0.2126, 0.7152, 0.0722)); }
vec4 appBackground(vec2 lim) {
    float x0 = borders.x + 8.0, x1 = lim.x - 8.0, y = lim.y - 3.0;
    vec4 c[5];
    for (int i = 0; i < 5; i++) c[i] = bgAt(vec2(mix(x0, x1, float(i) / 4.0), y));
    // median: the sample with exactly two others darker (ties broken by index)
    for (int i = 0; i < 5; i++) {
        int below = 0;
        for (int k = 0; k < 5; k++) if (luma(c[k]) < luma(c[i]) || (luma(c[k]) == luma(c[i]) && k < i)) below++;
        if (below == 2) return c[i];
    }
    return c[0];
}

void main() {
    if (debug > 0.5) { fragColor = vec4(texcoord0, 0.0, 1.0); return; }
    vec2 s = quad.xy + fy(texcoord0) * quad.zw;
    vec4 V = mix(oldR, newR, progress);
    vec2 l = s - V.xy;                         // point inside V
    float Nw = newR.z, Nh = newR.w;
    float sd = sdBox(s, V.xy + V.zw * 0.5, V.zw * 0.5, radius);
    vec4 result;
    if (sd > 0.0) {
        // outside the frame: our own soft shadow, offset down a little
        float d = sdBox(s - vec2(0.0, 6.0), V.xy + V.zw * 0.5, V.zw * 0.5, radius);
        float a = 0.42 * (1.0 - smoothstep(-4.0, 30.0, d)) * (1.0 - step(0.0, -d) * 0.0);
        fragColor = vec4(0.0, 0.0, 0.0, a) * modulation.a;
        return;
    }
    vec2 sp;                                   // point in the new frame, px from its top-left
    bool body = false;
    // vertical
    if (l.y < borders.y) sp.y = l.y;                                   // title bar
    else if (l.y > V.w - max(borders.w, radius)) sp.y = Nh - (V.w - l.y); // bottom border + corners
    else { sp.y = l.y; body = true; }
    // horizontal
    if (l.y < borders.y) {
        if (l.x < zones.x) sp.x = l.x;
        else if (V.z - l.x < zones.y) sp.x = Nw - (V.z - l.x);
        else if (abs(l.x - V.z * 0.5) < zones.z) sp.x = Nw * 0.5 + (l.x - V.z * 0.5);
        else sp.x = zones.w;
    } else if (l.x > V.z - max(borders.z, radius)) {
        sp.x = Nw - (V.z - l.x);
    } else {
        sp.x = l.x;
    }
    // body point past what the app has drawn so far: its background colour
    vec2 lim = vec2(drawn.x > 0.0 ? borders.x + drawn.x : Nw - borders.z, drawn.y > 0.0 ? borders.y + drawn.y : Nh - borders.w);
    if (body && (sp.x >= lim.x || sp.y >= lim.y) && l.x <= V.z - max(borders.z, radius)) {
        result = appBackground(lim);
    } else {
        sp = clamp(sp, vec2(0.5), vec2(Nw, Nh) - 0.5);
        vec2 tc = fy((newR.xy + sp - src.xy) / src.zw);
        result = decode(texture(sampler, tc));
    }
    if (fadeIn > 0.5 && body && l.x <= V.z - max(borders.z, radius)) {
        result = mix(appBackground(lim), result, smoothstep(0.35, 0.95, progress));
    }
    result = adjustSaturation(result);
    result *= modulation;
    result.rgb = doTonemapping(result.rgb);
    result = nitsToDestinationEncoding(result);
    // 1-px AA on the outer edge
    fragColor = result * clamp(-sd + 0.5, 0.0, 1.0);
}
