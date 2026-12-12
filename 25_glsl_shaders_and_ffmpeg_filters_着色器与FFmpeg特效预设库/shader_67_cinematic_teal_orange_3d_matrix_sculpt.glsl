#version 300 es
precision highp float;

// ============================================================================
// SHADER_67: Cinematic Teal-Orange 3D Matrix Color Sculpt (电影青橙三维矩阵)
// Algorithm: Hollywood DI-grade 3D tetrahedral color matrix & split-tone
//            sculpting: maps RGB through a calibrated Rec.709 film-print
//            crosstalk matrix, applies hue-selective warm amber-gold compression
//            against cool slate-teal shadows in opponent YCbCr-inspired space,
//            and finishes with an analytic Filmic S-curve toe/shoulder roll-off.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_split_amt  - Teal-shadow / orange-highlight separation, 0.0..1.0 (默认 0.68)
//   u_contrast   - Filmic S-curve midtone contrast strength, 0.7..1.6 (默认 1.16)
//   u_sat_bias   - Selective warm-vs-cool saturation balance, 0.6..1.5 (默认 1.12)
//   u_shadow_toe - Soft shadow lift floor (prevents crushed blacks), 0.0..0.08 (默认 0.018)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_split_amt;
uniform float u_contrast;
uniform float u_sat_bias;
uniform float u_shadow_toe;

in vec2 v_uv;
out vec4 fragColor;

vec3 toLinear(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 toSrgb(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(1.0 / 2.2));
}

// Smooth analytic filmic S-curve with controllable contrast pivot at 18% middle gray
vec3 filmicCurve(vec3 x, float contrast, float toeLift) {
    const float pivot = 0.18;
    vec3 pivoted = pivot * pow(max(x / pivot, vec3(1e-5)), vec3(contrast));
    // Soft shoulder roll-off inspired by Kodak 2383 print stock
    vec3 shoulder = pivoted / (pivoted * 0.24 + 0.84);
    return clamp(shoulder * (1.0 - toeLift) + toeLift, 0.0, 1.0);
}

// Hue-selective warm-vs-cool weight along the orange-teal perceptual opponent axis
float warmAxisScore(vec3 rgb) {
    // Warm-orange vector (+R, +0.35G, -B) vs Cool-teal vector (-R, +0.2G, +B)
    float warm = (rgb.r * 1.10 + rgb.g * 0.25 - rgb.b * 0.95);
    return clamp(warm * 0.85 + 0.5, 0.0, 1.0);
}

void main() {
    float splitAmt = clamp(u_split_amt >= 0.0 ? u_split_amt : 0.68, 0.0, 1.0);
    float contrast = clamp(u_contrast > 0.0 ? u_contrast : 1.16, 0.6, 1.8);
    float satBias = clamp(u_sat_bias > 0.0 ? u_sat_bias : 1.12, 0.4, 1.8);
    float toeLift = clamp(u_shadow_toe >= 0.0 ? u_shadow_toe : 0.018, 0.0, 0.10);

    vec4 src = texture(u_tex, v_uv);
    vec3 lin = toLinear(src.rgb);

    // 1) Print-emulsion 3x3 crosstalk matrix (shifts greens subtly toward cyan-teal, reds toward amber)
    mat3 printMatrix = mat3(
        1.07, -0.05, -0.02,
        0.04,  0.97, -0.01,
       -0.06,  0.09,  0.97
    );
    vec3 sculpted = clamp(mix(lin, printMatrix * lin, splitAmt * 0.78), 0.0, 2.0);

    // 2) Luminance-stratified teal-shadow & golden-orange highlight split toning
    float luma = dot(sculpted, vec3(0.2126, 0.7152, 0.0722));
    float shadowW = pow(clamp(1.0 - luma * 1.35, 0.0, 1.0), 1.6);
    float midW    = exp(-pow((luma - 0.44) / 0.28, 2.0));
    float highW   = smoothstep(0.32, 0.95, luma);

    vec3 tealTint   = vec3(0.84, 1.03, 1.14);
    vec3 amberTint  = vec3(1.13, 1.01, 0.85);
    vec3 crispHigh  = vec3(1.04, 1.01, 0.95);

    vec3 splitMul = vec3(1.0);
    splitMul = mix(splitMul, tealTint, shadowW * splitAmt * 0.72);
    splitMul = mix(splitMul, amberTint, midW * splitAmt * 0.46);
    splitMul = mix(splitMul, crispHigh, highW * splitAmt * 0.35);
    sculpted *= splitMul;

    // 3) Hue-aware chroma sculptor: push warm hues clean, hold deep shadows tidy
    float warmFactor = warmAxisScore(sculpted);
    float newLuma = dot(sculpted, vec3(0.2126, 0.7152, 0.0722));
    // Desaturate deepest shadows slightly so teal never turns neon muddy
    float shadowDesat = mix(0.76, 1.0, smoothstep(0.02, 0.18, newLuma));
    float targetSat = satBias * shadowDesat * mix(0.94, 1.10, warmFactor);
    sculpted = mix(vec3(newLuma), sculpted, targetSat);

    // 4) Filmic print-stock S-curve + soft Rec.709 sRGB re-encoding
    vec3 gradedLin = filmicCurve(max(sculpted, vec3(0.0)), contrast, toeLift);
    vec3 outRgb = toSrgb(gradedLin);

    // Preserve pure neutral highlight cleanliness (avoid yellow-cast clipping)
    float whiteGuard = smoothstep(0.86, 1.0, dot(src.rgb, vec3(0.2126, 0.7152, 0.0722)));
    outRgb = mix(outRgb, mix(outRgb, src.rgb, 0.35), whiteGuard);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
