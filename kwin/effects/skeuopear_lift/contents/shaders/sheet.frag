#version 140
// Skeuopear Sheet (from the R1G lab): a modal dialog slides down out from under its parent's title bar.
// Pure translation + clip at the dialog's top edge (contents never scaled), with a soft lip shadow.
#include "colormanagement.glsl"
#include "saturation.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
in vec2 texcoord0;
uniform float flipY;      // 1 = KWin window texture (texcoord y grows toward screen top), 0 = offrender
vec2 fy(vec2 t) { return vec2(t.x, mix(t.y, 1.0 - t.y, flipY)); }  // texture <-> screen-down, its own inverse
out vec4 fragColor;

uniform float progress;   // 0 = hidden under the lip, 1 = in place
uniform vec4 src;         // screen rect of the texture (expanded geometry)
uniform vec4 win;         // dialog frame rect

void main() {
    vec2 s = src.xy + fy(texcoord0) * src.zw;
    float lip = win.y;
    if (s.y < lip - 0.5 && progress < 0.999) { fragColor = vec4(0.0); return; }
    vec2 from = s - vec2(0.0, (1.0 - progress) * win.w);   // the point of the dialog shown here
    vec2 tc = fy((from - src.xy) / src.zw);
    if (any(lessThan(tc, vec2(0.0))) || any(greaterThan(tc, vec2(1.0)))) { fragColor = vec4(0.0); return; }
    vec4 c = texture(sampler, tc);
    c = encodingToNits(c, sourceNamedTransferFunction, sourceTransferFunctionParams.x, sourceTransferFunctionParams.y);
    c.rgb = (colorimetryTransform * vec4(c.rgb, 1.0)).rgb;
    c = adjustSaturation(c);
    // the parent's title bar casts a short shadow on the sheet while it moves
    float shade = 1.0 - 0.35 * (1.0 - smoothstep(0.0, 10.0, s.y - lip)) * (1.0 - progress * 0.6);
    c.rgb *= shade;
    c *= modulation;
    c.rgb = doTonemapping(c.rgb);
    fragColor = nitsToDestinationEncoding(c);
}
