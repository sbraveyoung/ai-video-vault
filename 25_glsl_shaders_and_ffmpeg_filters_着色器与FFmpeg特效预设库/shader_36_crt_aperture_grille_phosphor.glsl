#version 300 es
precision highp float;

// ============================================================================
// SHADER_36: Retro CRT Aperture-Grille Phosphor Mask (复古特丽珑荫栅荧光屏)
// Algorithm: Trinitron-style vertical RGB phosphor aperture grille with
//            horizontal beam focus spot profile, subtle glass curvature,
//            horizontal tension damper wires, and phosphor bloom persistence.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_curvature  - Cathode glass convex curvature, 0.0..0.35 (默认 0.14)
//   u_mask_strength - RGB phosphor triad depth, 0.0..1.0 (默认 0.55)
//   u_scanline   - Horizontal electron scanline modulation, 0.0..1.0 (默认 0.48)
//   u_bloom      - Phosphor overbright halation lift, 0.0..1.0 (默认 0.32)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_curvature;
uniform float u_mask_strength;
uniform float u_scanline;
uniform float u_bloom;

in vec2 v_uv;
out vec4 fragColor;

vec2 curveGlass(vec2 uv, float amount) {
    vec2 p = uv * 2.0 - 1.0;
    vec2 off = abs(p.yx) * amount;
    p = p + p * off * off;
    return p * 0.5 + 0.5;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float curv = clamp(u_curvature >= 0.0 ? u_curvature : 0.14, 0.0, 0.4);
    float maskStr = clamp(u_mask_strength >= 0.0 ? u_mask_strength : 0.55, 0.0, 1.0);
    float scanStr = clamp(u_scanline >= 0.0 ? u_scanline : 0.48, 0.0, 1.0);
    float bloomStr = clamp(u_bloom >= 0.0 ? u_bloom : 0.32, 0.0, 1.0);

    vec2 uv = curveGlass(v_uv, curv);

    // Smooth curved bezel clip outside [0, 1]
    vec2 edge = smoothstep(vec2(0.0), vec2(0.012), uv) * smoothstep(vec2(0.0), vec2(0.012), 1.0 - uv);
    float bezelMask = edge.x * edge.y;

    // Slight horizontal beam convergence offset (analog gun misconvergence)
    vec2 texel = 1.0 / res;
    vec3 core;
    core.r = texture(u_tex, clamp(uv + vec2( texel.x * 0.8, 0.0), 0.0, 1.0)).r;
    core.g = texture(u_tex, clamp(uv,                             0.0, 1.0)).g;
    core.b = texture(u_tex, clamp(uv + vec2(-texel.x * 0.8, 0.0), 0.0, 1.0)).b;
    float alpha = texture(u_tex, clamp(uv, 0.0, 1.0)).a;

    // Linearize approximate gamma 2.2 for physically plausible phosphor bloom
    vec3 lin = pow(max(core, vec3(0.0)), vec3(2.2));

    // Horizontal neighbor beam spread for phosphor halation
    vec3 blurH = (
        pow(max(texture(u_tex, clamp(uv + vec2(-2.0 * texel.x, 0.0), 0.0, 1.0)).rgb, vec3(0.0)), vec3(2.2)) +
        pow(max(texture(u_tex, clamp(uv + vec2( 2.0 * texel.x, 0.0), 0.0, 1.0)).rgb, vec3(0.0)), vec3(2.2))
    ) * 0.5;
    lin = mix(lin, max(lin, blurH), bloomStr * 0.65);

    // Dynamic-width horizontal scanline profile (brighter beams expand vertically)
    float scanCount = res.y * 0.5;
    float scanPhase = fract(uv.y * scanCount) - 0.5;
    vec3 beamWidth = mix(vec3(0.28), vec3(0.48), clamp(lin, 0.0, 1.0));
    vec3 scanProfile = exp(-(scanPhase * scanPhase) / max(beamWidth * beamWidth * 0.5, vec3(0.02)));
    lin *= mix(vec3(1.0), scanProfile * 1.32, scanStr);

    // Aperture-grille vertical RGB subpixel triads (3-pixel cycle)
    float subPx = mod(floor(gl_FragCoord.x), 3.0);
    vec3 grille = vec3(
        subPx < 0.5 ? 1.18 : 0.62,
        (subPx >= 0.5 && subPx < 1.5) ? 1.18 : 0.62,
        subPx >= 1.5 ? 1.18 : 0.62
    );
    lin *= mix(vec3(1.0), grille, maskStr);

    // Signature Trinitron horizontal damper wires at 1/3 and 2/3 screen height
    float wire1 = 1.0 - 0.14 * exp(-pow((uv.y - 0.333) * res.y * 0.65, 2.0));
    float wire2 = 1.0 - 0.14 * exp(-pow((uv.y - 0.667) * res.y * 0.65, 2.0));
    lin *= wire1 * wire2;

    // Gentle 60Hz roll bar hum & corner tube shadow
    float rollHum = 0.985 + 0.015 * sin(uv.y * 6.28318 - u_time * 4.5);
    vec2 vigP = (uv - 0.5) * 2.0;
    float tubeVig = clamp(1.0 - dot(vigP, vigP) * 0.22, 0.0, 1.0);

    vec3 outCol = pow(clamp(lin * rollHum * tubeVig * 1.18, 0.0, 1.0), vec3(1.0 / 2.2));
    fragColor = vec4(outCol * bezelMask, alpha);
}
