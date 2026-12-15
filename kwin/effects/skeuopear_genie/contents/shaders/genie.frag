#version 140
// Skeuopear Genie (from the R1G lab). The window quad is stretched by the JS side to cover the bounding box of
// window + Dock icon; this shader maps every screen point back to a point of the ORIGINAL window texture
// (inverse mapping), so the funnel can reach outside the window without any C++ / mesh deformation.
#include "colormanagement.glsl"
#include "saturation.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
in vec2 texcoord0;
uniform float flipY;      // 1 = KWin window texture (texcoord y grows toward screen top), 0 = offrender
vec2 fy(vec2 t) { return vec2(t.x, mix(t.y, 1.0 - t.y, flipY)); }  // texture <-> screen-down, its own inverse
out vec4 fragColor;

uniform float progress;   // 0 = window, 1 = inside the icon
uniform vec4 quad;        // screen rect (x, y, w, h) the stretched quad covers now
uniform vec4 src;         // screen rect of the unstretched texture (expanded geometry incl. shadow)
uniform vec4 win;         // window frame rect, screen px
uniform vec4 icon;        // target icon rect, screen px
uniform float side;       // where the icon is: 0 below, 1 left, 2 right, 3 above
uniform float debug;      // 1 = paint texcoords

// funnel space: the icon is always "below" (larger y)
vec2 toF(vec2 p) {
    if (side < 0.5) return p;
    if (side < 1.5) return vec2(p.y, -p.x);
    if (side < 2.5) return vec2(-p.y, p.x);
    return vec2(-p.x, -p.y);
}
vec2 fromF(vec2 q) {
    if (side < 0.5) return q;
    if (side < 1.5) return vec2(-q.y, q.x);
    if (side < 2.5) return vec2(q.y, -q.x);
    return vec2(-q.x, -q.y);
}
vec4 rectF(vec4 r) { // rect (x,y,w,h) -> funnel-space (left, top, right, bottom)
    vec2 a = toF(r.xy), b = toF(r.xy + r.zw);
    return vec4(min(a, b), max(a, b));
}

void main() {
    if (debug > 0.5) { fragColor = vec4(texcoord0, 0.0, 1.0); return; }
    vec2 s = quad.xy + fy(texcoord0) * quad.zw;           // screen point of this fragment
    vec2 p = toF(s);
    vec4 W = rectF(win), I = rectF(icon);
    float t = progress;
    float p1 = smoothstep(0.0, 0.55, t);               // funnel bends in
    float p2 = smoothstep(0.25, 1.0, t);               // contents slide down into the icon
    float top = mix(W.y, I.y, p2);
    float bot = mix(W.w, I.w, p1);
    // classic genie silhouette: full width over the upper part, an S-curve neck that reaches the icon's
    // width shortly before the icon, then a straight neck
    float yn = (p.y - W.y) / max(I.y - W.y, 1.0);
    float bend = smoothstep(0.30, 0.92, yn) * p1;      // 0 above the funnel, 1 at the neck
    float L = mix(W.x, I.x, bend), R = mix(W.z, I.z, bend);
    float v = (p.y - top) / max(bot - top, 0.001);
    float u = (p.x - L) / max(R - L, 0.001);
    // 1-px antialiased funnel edges
    float a = clamp(min(p.x - L, R - p.x) + 0.5, 0.0, 1.0) * clamp(min(p.y - top, bot - p.y) + 0.5, 0.0, 1.0);
    if (a <= 0.0) { fragColor = vec4(0.0); return; }
    vec2 fp = vec2(mix(W.x, W.z, clamp(u, 0.0, 1.0)), mix(W.y, W.w, clamp(v, 0.0, 1.0)));
    vec2 sp = fromF(fp);                                // point of the original window, screen px
    vec2 tc = fy((sp - src.xy) / src.zw);
    vec4 result = texture(sampler, tc);
    result = encodingToNits(result, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    result.rgb = (colorimetryTransform * vec4(result.rgb, 1.0)).rgb;
    result = adjustSaturation(result);
    result *= modulation;
    result.rgb = doTonemapping(result.rgb);
    result = nitsToDestinationEncoding(result);
    fragColor = result * a * (1.0 - smoothstep(0.88, 1.0, t)); // last bit: into the icon
}
