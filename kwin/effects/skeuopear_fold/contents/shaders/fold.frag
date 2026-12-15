#version 140
// Skeuopear Fold (from the R1G lab): a closing window folds its top half down over the bottom half like a card
// (fake perspective by inverse mapping, no mesh), then the folded card drops away and fades.
#include "colormanagement.glsl"
#include "saturation.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
in vec2 texcoord0;
uniform float flipY;      // 1 = KWin window texture (texcoord y grows toward screen top), 0 = offrender
vec2 fy(vec2 t) { return vec2(t.x, mix(t.y, 1.0 - t.y, flipY)); }  // texture <-> screen-down, its own inverse
out vec4 fragColor;

uniform float progress;   // 0 = open window, 1 = gone
uniform vec4 quad;        // screen rect of the held quad
uniform vec4 src;         // screen rect of the texture (expanded geometry)
uniform vec4 win;         // frame rect

vec4 tex(vec2 p) {        // window pixel at screen point p of the unfolded window
    vec2 tc = fy((p - src.xy) / src.zw);
    vec4 c = texture(sampler, tc);
    c = encodingToNits(c, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    c.rgb = (colorimetryTransform * vec4(c.rgb, 1.0)).rgb;
    return c;
}
bool inFrame(vec2 p) { return all(greaterThanEqual(p, win.xy)) && all(lessThan(p, win.xy + win.zw)); }

void main() {
    float pA = smoothstep(0.0, 0.7, progress), pB = smoothstep(0.55, 1.0, progress);
    vec2 s = quad.xy + fy(texcoord0) * quad.zw - vec2(0.0, 24.0 * pB);
    float half_ = win.w * 0.5, ym = win.y + half_, cx = win.x + win.z * 0.5;
    float th = 3.14159265 * pA, D = 3.0 * win.w;
    float d = ym - s.y;                                  // + above the fold line
    float den = D * cos(th) + d * sin(th);
    vec4 c = vec4(0.0);
    bool hit = false;
    if (abs(den) > 1e-3) {
        float r = d * D / den;                           // distance of the flap point from the fold, unfolded
        if (r >= 0.0 && r <= half_) {
            float f = D / (D - r * sin(th));
            vec2 sp = vec2(cx + (s.x - cx) / f, ym - r);
            if (inFrame(sp)) {
                hit = true;
                if (cos(th) >= 0.0) { c = tex(sp); c.rgb *= 0.55 + 0.45 * cos(th); }
                else { c = tex(vec2(sp.x, sp.y)); c.rgb = vec3(dot(c.rgb, vec3(0.3, 0.59, 0.11))) * (0.25 + 0.2 * -cos(th)); }
            }
        }
    }
    if (!hit && s.y >= ym && inFrame(s)) {
        c = tex(s);
        c.rgb *= 1.0 - 0.3 * smoothstep(0.5, 1.0, pA);  // under the flap's shadow
    }
    c = adjustSaturation(c);
    c *= modulation * (1.0 - pB);
    c.rgb = doTonemapping(c.rgb);
    fragColor = nitsToDestinationEncoding(c);
}
