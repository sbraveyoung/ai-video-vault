#version 300 es
precision highp float;

// ============================================================================
// SHADER_97: Crisp HUD Radar Sweep Polar Mask (极坐标雷达扫描与科技准星叠层)
// Algorithm: Analytic vector-sharp polar HUD compositor over video footage:
//            1) Converts aspect-corrected UV into polar radius `r` and azimuth
//               `theta`, evaluating a rotating phosphorescent radar beam wedge
//               with exponential angular decay tail;
//            2) Renders anti-aliased concentric range rings, degree compass
//               tick marks, and corner optical bracket crosshairs using `fwidth`;
//            3) Composites cleanly over source video with phosphor highlight boost.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_sweep_hz       - Radar rotation revolutions per sec, 0.05..2.0 (默认 0.35)
//   u_ring_count     - Concentric range ring divisions, 2.0..8.0 (默认 4.0)
//   u_hud_opacity    - HUD overlay intensity, 0.0..1.5 (默认 0.85)
//   u_hue_shift      - Phosphor color shift 0=cyan, 0.33=amber, 0.66=emerald (默认 0.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_sweep_hz;
uniform float u_ring_count;
uniform float u_hud_opacity;
uniform float u_hue_shift;

in vec2 v_uv;
out vec4 fragColor;

const float PI  = 3.14159265;
const float TAU = 6.28318530;

vec3 hudPalette(float s) {
    vec3 cyan    = vec3(0.18, 0.86, 1.00);
    vec3 amber   = vec3(1.00, 0.72, 0.18);
    vec3 emerald = vec3(0.20, 0.96, 0.56);
    float f = fract(s) * 3.0;
    if (f < 1.0) return mix(cyan, amber, f);
    if (f < 2.0) return mix(amber, emerald, f - 1.0);
    return mix(emerald, cyan, f - 2.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;
    vec4 src = texture(u_tex, v_uv);

    float hz    = clamp(u_sweep_hz > 0.0 ? u_sweep_hz : 0.35, 0.05, 2.5);
    float rings = clamp(u_ring_count >= 2.0 ? floor(u_ring_count) : 4.0, 2.0, 10.0);
    float opac  = clamp(u_hud_opacity >= 0.0 ? u_hud_opacity : 0.85, 0.0, 1.6);
    vec3 hudCol = hudPalette(u_hue_shift);

    vec2 p = (v_uv - 0.5) * vec2(aspect, 1.0);
    float r = length(p);
    float maxR = 0.44;
    float px = max(1.0 / min(res.x, res.y), 0.0012);

    // Polar angle normalized to [0..1] clockwise from top
    float ang = fract((atan(p.x, p.y) / TAU) + 1.0);
    float sweepHead = fract(u_time * hz);
    float angDelta = fract(sweepHead - ang + 1.0);

    // Exponential phosphor decay trail behind leading scan beam
    float inDisc = smoothstep(maxR + px * 2.0, maxR - px * 2.0, r);
    float beamLead = exp(-angDelta * 95.0) * inDisc;
    float beamTail = pow(max(1.0 - angDelta * 2.6, 0.0), 3.0) * 0.42 * inDisc;

    // Concentric range circles + outer bezel ring
    float ringFreq = r * rings / maxR;
    float ringDist = abs(fract(ringFreq + 0.5) - 0.5) / (rings / maxR);
    float ringLine = smoothstep(px * 1.8, px * 0.4, ringDist) * inDisc * 0.65;
    float outerRing = smoothstep(px * 2.4, px * 0.5, abs(r - maxR)) * 0.95;

    // 36 azimuth compass ticks around outer perimeter
    float tickPhase = abs(fract(ang * 36.0 + 0.5) - 0.5) / 36.0 * TAU * r;
    float tickBand = step(maxR - 0.022, r) * step(r, maxR + 0.002);
    float ticks = smoothstep(px * 1.6, px * 0.4, tickPhase) * tickBand * 0.8;

    // Central optical crosshair with center clearance gap
    float crossH = smoothstep(px * 1.5, px * 0.3, abs(p.y)) * step(0.03, abs(p.x)) * step(abs(p.x), maxR);
    float crossV = smoothstep(px * 1.5, px * 0.3, abs(p.x)) * step(0.03, abs(p.y)) * step(abs(p.y), maxR);
    float crossHair = max(crossH, crossV) * 0.38;

    // Radar sweep illuminates subtle underlying highlight contrast
    float hudMask = clamp(beamLead * 1.25 + beamTail + ringLine + outerRing + ticks + crossHair, 0.0, 1.5);
    float luma = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 pingBoost = hudCol * smoothstep(0.55, 0.95, luma) * (beamTail * 1.8 + beamLead) * 0.65;

    vec3 outRgb = src.rgb * (1.0 - inDisc * 0.08 * opac) + (hudCol * hudMask + pingBoost) * opac;
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
