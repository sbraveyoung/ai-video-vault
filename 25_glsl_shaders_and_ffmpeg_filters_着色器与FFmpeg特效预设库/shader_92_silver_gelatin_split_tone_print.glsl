#version 300 es
precision highp float;

// ============================================================================
// SHADER_92: Silver-Gelatin Split-Tone Darkroom Print (银盐黑白双色暗房印相)
// Algorithm: Classic darkroom fiber-base silver-gelatin printing pipeline:
//            1) Orthochromatic/panchromatic spectral channel weighting into
//               high-microcontrast monochrome exposure density;
//            2) H&D characteristic S-curve shoulder & toe compression giving
//               silky silver highlights and velvety deep selenium blacks;
//            3) Split-toning blend mapping deep shadows to cool selenium-slate
//               and upper highlights to warm sepia-ivory + subtle paper grain.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_contrast       - Paper grade H&D contrast, 0.6..2.2 (默认 1.28)
//   u_selenium       - Shadow cool selenium toning strength, 0.0..1.0 (默认 0.48)
//   u_warm_paper     - Highlight warm fiber-paper cast, 0.0..1.0 (默认 0.36)
//   u_grain          - Fine silver-halide grain amplitude, 0.0..0.15 (默认 0.032)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_contrast;
uniform float u_selenium;
uniform float u_warm_paper;
uniform float u_grain;

in vec2 v_uv;
out vec4 fragColor;

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// H&D silver-gelatin paper characteristic tone curve
float hdCurve(float x, float contrast) {
    float c = clamp(x, 0.0, 1.0);
    float s = pow(c, contrast) / (pow(c, contrast) + pow(1.0 - c, contrast));
    return mix(c, s, 0.72);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec4 src = texture(u_tex, v_uv);

    float contrast  = clamp(u_contrast > 0.0 ? u_contrast : 1.28, 0.6, 2.4);
    float selenium  = clamp(u_selenium >= 0.0 ? u_selenium : 0.48, 0.0, 1.0);
    float warmPaper = clamp(u_warm_paper >= 0.0 ? u_warm_paper : 0.36, 0.0, 1.0);
    float grainAmt  = clamp(u_grain >= 0.0 ? u_grain : 0.032, 0.0, 0.16);

    // Linearized panchromatic monochrome luminance (slight red-filter sky drama)
    vec3 lin = pow(max(src.rgb, 0.0), vec3(2.2));
    float mono = dot(lin, vec3(0.32, 0.56, 0.12));
    float enc = pow(clamp(mono, 0.0, 1.0), 1.0 / 2.2);

    // Apply paper grade S-curve + D-max darkroom black density
    float tone = hdCurve(enc, contrast);
    tone = mix(0.025, 0.965, tone);

    // Split-tone darkroom chemistry: cool selenium shadows + warm baryta ivory highlights
    vec3 shadowTint = mix(vec3(1.0), vec3(0.82, 0.88, 1.02), selenium);
    vec3 hiTint     = mix(vec3(1.0), vec3(1.05, 0.99, 0.88), warmPaper);
    vec3 midTint    = mix(shadowTint, hiTint, smoothstep(0.18, 0.84, tone));

    vec3 printRgb = vec3(tone) * midTint;

    // Fine organic silver-halide emulsion grain peaking in midtones
    vec2 gPos = floor(v_uv * res) + vec2(fract(u_time * 24.0) * 173.0, 0.0);
    float n = (hash12(gPos) + hash12(gPos + 19.7) - 1.0);
    float midMask = 4.0 * tone * (1.0 - tone);
    printRgb += vec3(n * grainAmt * (0.35 + 0.65 * midMask));

    // Gentle enlarger lens edge burn
    float r = length((v_uv - 0.5) * 2.0);
    printRgb *= mix(1.0, 0.84, smoothstep(0.65, 1.42, r));

    fragColor = vec4(clamp(printRgb, 0.0, 1.0), src.a);
}
