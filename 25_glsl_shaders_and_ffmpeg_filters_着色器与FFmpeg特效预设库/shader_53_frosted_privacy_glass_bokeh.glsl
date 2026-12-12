#version 300 es
precision highp float;

// ============================================================================
// SHADER_53: Frosted Privacy Glass Bokeh Diffusion (磨砂毛玻璃散景漫射)
// Algorithm: Acid-etched privacy glass optics combining high-frequency micro-
//            facet surface scatter jitter, 18-tap Vogel spiral translucent
//            bokeh diffusion, faint icy glass transmission tint, and edge sheen.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_frost_radius - Translucent blur disc radius in px, 2.0..30.0 (默认 14.0)
//   u_micro_grain  - Acid-etched micro-facet scatter roughness, 0.0..1.0 (默认 0.42)
//   u_glass_tint   - Frosted milky-cool glass opacity, 0.0..0.4 (默认 0.14)
//   u_intensity    - Wet/dry blend with clear glass, 0.0..1.0 (默认 1.0)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_frost_radius;
uniform float u_micro_grain;
uniform float u_glass_tint;
uniform float u_intensity;

in vec2 v_uv;
out vec4 fragColor;

vec2 hash22(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.xx + p3.yz) * p3.zy);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    vec4 src = texture(u_tex, v_uv);

    float radPx = clamp(u_frost_radius > 0.0 ? u_frost_radius : 14.0, 1.0, 36.0);
    float micro = clamp(u_micro_grain >= 0.0 ? u_micro_grain : 0.42, 0.0, 1.0);
    float tintAmt = clamp(u_glass_tint >= 0.0 ? u_glass_tint : 0.14, 0.0, 0.5);
    float mixAmt = clamp(u_intensity > 0.0 ? u_intensity : 1.0, 0.0, 1.0);

    // Static sandblasted micro-crystal orientation locked to screen coordinates
    vec2 grainCell = floor(gl_FragCoord.xy * 0.75);
    vec2 rnd = hash22(grainCell);
    vec2 facetJitter = (rnd - 0.5) * 2.0 * micro * radPx * 0.35 * texel;

    const int TAPS = 18;
    const float GOLDEN_ANGLE = 2.39996323;
    float baseAngle = rnd.x * 6.2831853;

    vec3 accum = vec3(0.0);
    float wSum = 0.0;

    for (int i = 0; i < TAPS; i++) {
        float fi = float(i) + 0.5;
        float rNorm = sqrt(fi / float(TAPS));
        float theta = fi * GOLDEN_ANGLE + baseAngle;
        vec2 off = vec2(cos(theta), sin(theta)) * (rNorm * radPx) * texel + facetJitter;
        vec3 s = texture(u_tex, clamp(v_uv + off, 0.0, 1.0)).rgb;

        // Smooth Gaussian-like aperture weight emphasizes bright defocused light pools
        float luma = dot(s, vec3(0.2126, 0.7152, 0.0722));
        float w = exp(-1.1 * rNorm * rNorm) * (1.0 + smoothstep(0.65, 1.0, luma) * 1.4);
        accum += s * w;
        wSum += w;
    }

    vec3 diffused = accum / max(wSum, 1e-5);

    // Diagonal specular sheen sweeping softly across frosted surface
    float diag = v_uv.x * 0.72 + v_uv.y * 0.68;
    float sheen = exp(-pow(diag - (0.5 + 0.12 * sin(u_time * 0.4)), 2.0) * 16.0) * 0.07;

    // Fine frosted micro-sparkle from etched glass pores
    float sparkle = (rnd.y - 0.5) * 0.04 * micro;
    vec3 milkyGlass = vec3(0.86, 0.92, 0.96);

    vec3 frosted = mix(diffused, milkyGlass, tintAmt) + vec3(sheen + sparkle);
    vec3 outCol = mix(src.rgb, clamp(frosted, 0.0, 1.0), mixAmt);
    fragColor = vec4(outCol, src.a);
}
