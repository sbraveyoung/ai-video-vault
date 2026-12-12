#version 300 es
precision highp float;

// ============================================================================
// SHADER_49: Split-Tone Shadow/Highlight Film Cross-Process (胶片负冲分离色调)
// Algorithm: Emulates E-6 reversal slide film cross-processed in C-41 chemistry
//            via independent non-linear per-channel cubic tone splines plus
//            configurable shadow/highlight split-tone hue wheels and crossover.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_xpro_amount - Cross-process channel curve strength, 0.0..1.0 (默认 0.78)
//   u_shadow_hue  - Shadow tint hue in [0..1] (0.55 teal-blue 默认 0.56)
//   u_high_hue    - Highlight tint hue in [0..1] (0.11 warm amber 默认 0.12)
//   u_balance     - Crossover pivot shift (-0.35..+0.35, 默认 0.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_xpro_amount;
uniform float u_shadow_hue;
uniform float u_high_hue;
uniform float u_balance;

in vec2 v_uv;
out vec4 fragColor;

vec3 hueToRgb(float h) {
    vec3 k = vec3(1.0, 2.0 / 3.0, 1.0 / 3.0);
    vec3 p = abs(fract(vec3(h) + k) * 6.0 - 3.0);
    return clamp(p - 1.0, 0.0, 1.0);
}

// Smooth cubic Hermite spline with toe/shoulder control points
float toneSpline(float x, float toe, float mid, float shoulder) {
    float c = clamp(x, 0.0, 1.0);
    float s = c * c * (3.0 - 2.0 * c);
    float lo = mix(toe, mid, clamp(c * 2.0, 0.0, 1.0));
    float hi = mix(mid, shoulder, clamp((c - 0.5) * 2.0, 0.0, 1.0));
    return clamp(mix(lo, hi, smoothstep(0.35, 0.65, s)), 0.0, 1.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec4 src = texture(u_tex, v_uv);

    float xpro = clamp(u_xpro_amount > 0.0 ? u_xpro_amount : 0.78, 0.0, 1.0);
    float sHue = (u_shadow_hue > 0.0) ? fract(u_shadow_hue) : 0.56;
    float hHue = (u_high_hue > 0.0) ? fract(u_high_hue) : 0.12;
    float pivot = clamp(0.5 + u_balance, 0.15, 0.85);

    vec3 col = clamp(src.rgb, 0.0, 1.0);

    // Classic E-6 in C-41 staggered RGB sensitometric curves:
    //   Red: steep contrast S-curve; Green: warm midtone lift; Blue: lifted toe & clipped yellow highlights
    vec3 xproCol;
    xproCol.r = toneSpline(col.r, 0.00, 0.52, 1.00);
    xproCol.g = toneSpline(col.g, 0.03, 0.55, 0.96);
    xproCol.b = toneSpline(col.b, 0.11, 0.44, 0.84);

    // Contrast boost along green/yellow mid-highlights
    xproCol = clamp((xproCol - 0.5) * 1.14 + 0.5, 0.0, 1.0);
    vec3 graded = mix(col, xproCol, xpro);

    // Luminance-partitioned split-tone shadow & highlight dye wash
    float luma = dot(graded, vec3(0.2126, 0.7152, 0.0722));
    float shadowW = pow(clamp(1.0 - luma / max(pivot, 0.05), 0.0, 1.0), 1.6);
    float highW   = pow(clamp((luma - pivot) / max(1.0 - pivot, 0.05), 0.0, 1.0), 1.5);

    vec3 shadowCol = mix(vec3(0.5), hueToRgb(sHue), 0.65);
    vec3 highCol   = mix(vec3(0.5), hueToRgb(hHue), 0.58);

    // Soft-light style split tinting preserves luminance fidelity
    graded = mix(graded, graded * (0.65 + 0.70 * shadowCol), shadowW * 0.42 * xpro);
    graded = mix(graded, 1.0 - (1.0 - graded) * (1.35 - 0.70 * highCol), highW * 0.36 * xpro);

    // Micro organic breathing modulation kept near-zero unless animated
    float micro = 1.0 + 0.003 * sin(u_time * 0.5 + v_uv.y * (res.y * 0.001));
    fragColor = vec4(clamp(graded * micro, 0.0, 1.0), src.a);
}
