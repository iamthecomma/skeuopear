#version 140
// Skeuopear Maximise: the OLD window (snapshot taken before maximise / restore) at scale 1, anchored to the moving
// frame's top-left, only inside the new frame's body (the title bar and borders come from live.frag), fading out.
#include "colormanagement.glsl"
#include "saturation.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
in vec2 texcoord0;
uniform float flipY;      // 1 = texture y grows toward the screen top
vec2 fy(vec2 t) { return vec2(t.x, mix(t.y, 1.0 - t.y, flipY)); }
out vec4 fragColor;

uniform vec4 quad;        // screen rect the quad covers
uniform vec4 V;           // the frame drawn this frame (old -> new)
uniform vec4 src;         // screen rect the old texture covers (old expanded geometry)
uniform vec4 oldR;        // old frame rect
uniform vec4 oldBody;     // old contents rect, px from the old frame's top-left (x, y, w, h)
uniform vec4 borders;     // new frame's left, top, right, bottom border, px: the body we may cover
uniform float radius;
uniform float alpha;      // 1 -> 0

float sdBox(vec2 p, vec2 c, vec2 e, float r) {
    vec2 q = abs(p - c) - e + vec2(r);
    return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - r;
}

void main() {
    vec2 s = quad.xy + fy(texcoord0) * quad.zw;
    vec2 l = s - V.xy;
    // inside V's body (new borders) and inside the old body, both at scale 1 from the top-left
    bool inBody = l.x >= borders.x && l.y >= borders.y && l.x < V.z - borders.z && l.y < V.w - borders.w;
    bool inOld = l.x >= oldBody.x && l.y >= oldBody.y && l.x < oldBody.x + oldBody.z && l.y < oldBody.y + oldBody.w;
    float sd = sdBox(s, V.xy + V.zw * 0.5, V.zw * 0.5, radius);
    if (!inBody || !inOld || sd > 0.0 || alpha <= 0.0) { fragColor = vec4(0.0); return; }
    // the old body's right and bottom edges are cut, not frame edges: feather them (a hard line showed, R2Z run 1)
    float edge = clamp(min(oldBody.x + oldBody.z - l.x, oldBody.y + oldBody.w - l.y) / 24.0, 0.0, 1.0);
    vec2 tc = fy((oldR.xy + l - src.xy) / src.zw);
    vec4 c = texture(sampler, tc);
    c = encodingToNits(c, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    c.rgb = (colorimetryTransform * vec4(c.rgb, 1.0)).rgb;
    c = adjustSaturation(c);
    c *= modulation * alpha * smoothstep(0.0, 1.0, edge);
    c.rgb = doTonemapping(c.rgb);
    c = nitsToDestinationEncoding(c);
    fragColor = c * clamp(-sd + 0.5, 0.0, 1.0);
}
