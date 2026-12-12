#version 300 es
precision highp float;

// ============================================================================
// SHADER_78: Silver-Halide Micro-Contrast Clarity Unsharp (卤化银微反差通透锐化)
// Algorithm: Dual-band luminance-protected acutance & local clarity processor:
//            1) Separates luminance (Rec.709) from chrominance so sharpening
//               never injects harsh chromatic edge ringing;
//            2) Computes a fine 1.4px silver-halide adjacency (Eberhard edge
//               acutance) pass and a wider 5.5px edge-aware bilateral local
//               clarity pass;
//            3) Modulates both detail layers with a bell-shaped midtone mask
//               and soft-clipping halo guard so highlights & deep blacks stay
//               clean and organic.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_acutance       - Fine silver-halide edge sharpness, 0.0..1.5 (默认 0.58)
//   u_clarity        - Medium-radius local micro-contrast, 0.0..1.5 (默认 0.52)
//   u_halo_guard     - Edge-preserving bilateral sensitivity, 0.05..0.5 (默认 0.16)
//   u_grain_touch    - Subtle silver-halide micro-texture, 0.0..0.06 (默认 0.015)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_acutance;
uniform float u_clarity;
uniform float u_halo_guard;
uniform float u_grain_touch;

in vec2 v_uv;
out vec4 fragColor;

float luma709(vec3 c) {
    return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// 9-tap fine Gaussian luminance blur for chemical adjacency acutance
float sampleFineLuma(vec2 uv, vec2 texel) {
    vec2 d = texel * 1.4;
    vec2 lo = texel, hi = 1.0 - texel;
    float c  = luma709(texture(u_tex, uv).rgb) * 0.25;
    float ax = (luma709(texture(u_tex, clamp(uv + vec2( d.x, 0.0), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2(-d.x, 0.0), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2(0.0,  d.y), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2(0.0, -d.y), lo, hi)).rgb)) * 0.125;
    float dg = (luma709(texture(u_tex, clamp(uv + vec2( d.x,  d.y), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2(-d.x,  d.y), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2( d.x, -d.y), lo, hi)).rgb)
              + luma709(texture(u_tex, clamp(uv + vec2(-d.x, -d.y), lo, hi)).rgb)) * 0.0625;
    return c + ax + dg;
}

// Edge-preserving bilateral ring blur (medium radius) for halo-free local clarity
float sampleBilateralLuma(vec2 uv, vec2 texel, float centerY, float sigmaRange) {
    float acc = centerY * 0.20;
    float wSum = 0.20;
    float invRange2 = 1.0 / max(2.0 * sigmaRange * sigmaRange, 1e-4);

    for (int k = 0; k < 8; ++k) {
        float ang = float(k) * 0.78539816;
        vec2 dir = vec2(cos(ang), sin(ang));
        vec2 uv1 = clamp(uv + dir * 3.5 * texel, texel, 1.0 - texel);
        vec2 uv2 = clamp(uv + dir * 6.5 * texel, texel, 1.0 - texel);

        float y1 = luma709(texture(u_tex, uv1).rgb);
        float y2 = luma709(texture(u_tex, uv2).rgb);

        float w1 = 0.72 * exp(-(y1 - centerY) * (y1 - centerY) * invRange2);
        float w2 = 0.36 * exp(-(y2 - centerY) * (y2 - centerY) * invRange2);

        acc += y1 * w1 + y2 * w2;
        wSum += w1 + w2;
    }
    return acc / max(wSum, 1e-4);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float acutance  = clamp(u_acutance   >= 0.0 ? u_acutance   : 0.58,  0.0, 1.8);
    float clarity   = clamp(u_clarity    >= 0.0 ? u_clarity    : 0.52,  0.0, 1.8);
    float haloGuard = clamp(u_halo_guard > 0.0  ? u_halo_guard : 0.16,  0.04, 0.55);
    float grainAmt  = clamp(u_grain_touch >= 0.0 ? u_grain_touch : 0.015, 0.0, 0.08);

    vec4 src = texture(u_tex, v_uv);
    float y0 = luma709(src.rgb);

    float yFine = sampleFineLuma(v_uv, texel);
    float yMed  = sampleBilateralLuma(v_uv, texel, y0, haloGuard);

    // High-frequency acutance detail & medium-frequency micro-contrast detail
    float fineDetail = y0 - yFine;
    float medDetail  = y0 - yMed;

    // Soft-tanh limiter suppresses white/black outline ringing on extreme contrast edges
    fineDetail = tanh(fineDetail * 6.0) / 6.0;
    medDetail  = tanh(medDetail  * 4.5) / 4.5;

    // Midtone protection bell curve (peaks at Y=0.5, smoothly tapers near 0 and 1)
    float midBell = 4.0 * y0 * (1.0 - y0);
    float detailDelta = fineDetail * acutance * (0.45 + 0.55 * midBell)
                      + medDetail  * clarity  * (0.35 + 0.65 * midBell);

    // Subtle organic silver-halide emulsion grain tied to midtone density
    float grain = (hash12(floor(v_uv * res) + fract(u_time * 12.0) * 19.0) - 0.5) * grainAmt * midBell;
    float yOut = clamp(y0 + detailDelta + grain, 0.0, 1.0);

    // Recombine luminance onto original chroma cleanly without hue twist
    vec3 chroma = src.rgb - vec3(y0);
    float satBoost = 1.0 + clamp(detailDelta * 0.45, -0.10, 0.12);
    vec3 outRgb = clamp(vec3(yOut) + chroma * satBoost, 0.0, 1.0);

    fragColor = vec4(outRgb, src.a);
}
