#version 300 es
precision highp float;

// ============================================================================
// SHADER_87: Dynamic Dual-Tone Duotone Poster Blend (动态双色海报色调映射)
// Algorithm: Editorial print & music-video duotone screenprint shader:
//            1) Extracts perceptual Rec.709 luminance enhanced by tunable
//               S-curve tonal contrast & micro-shadow definition;
//            2) Maps tone across a rich dual-ink ramp (deep indigo-violet
//               shadow ink -> vibrant coral-amber highlight ink) with optional
//               continuous harmonic hue rotation (`u_hue_shift` + `u_cycle_speed`);
//            3) Blends smooth silkscreen paper tooth + subtle high-contrast
//               halftone graphic accent while supporting original chroma bleed.
// Standard Uniforms:
//   u_tex            - Source RGBA video/image texture (输入纹理)
//   u_resolution     - Viewport resolution in pixels (画布分辨率)
//   u_time           - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_hue_shift      - Base duotone palette angle in turns, 0.0..1.0 (默认 0.0)
//   u_cycle_speed    - Dynamic palette rotation Hz, 0.0..0.5 (默认 0.04)
//   u_contrast       - Poster tonal S-curve contrast, 0.5..2.2 (默认 1.28)
//   u_mix            - Blend with original footage, 0.0..1.0 (默认 0.92)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_hue_shift;
uniform float u_cycle_speed;
uniform float u_contrast;
uniform float u_mix;

in vec2 v_uv;
out vec4 fragColor;

// Smooth cosine palette helper for harmonically balanced complementary ink pairs
vec3 hslToRgb(vec3 hsl) {
    vec3 rgb = clamp(abs(mod(hsl.x * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
    rgb = rgb * rgb * (3.0 - 2.0 * rgb);
    return hsl.z + hsl.y * (rgb - 0.5) * (1.0 - abs(2.0 * hsl.z - 1.0));
}

float ign(vec2 px) {
    return fract(52.9829189 * fract(dot(px, vec2(0.06711056, 0.00583715))));
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 px  = v_uv * res;

    float hueBase   = fract(u_hue_shift);
    float cycleSpd  = clamp(u_cycle_speed >= 0.0 ? u_cycle_speed : 0.04, 0.0, 0.6);
    float contrast  = clamp(u_contrast    > 0.0  ? u_contrast    : 1.28, 0.4, 2.5);
    float wetMix    = clamp(u_mix         >= 0.0 ? u_mix         : 0.92, 0.0, 1.0);

    vec4 src = texture(u_tex, v_uv);

    // Perceptual luminance with gentle green-red clarity boost for graphic impact
    float lum = dot(src.rgb, vec3(0.24, 0.66, 0.10));

    // Adjustable symmetric contrast curve centered at perceptual mid-gray (0.48)
    float centered = (lum - 0.48) * contrast + 0.50;
    float tone = clamp(centered, 0.0, 1.0);
    // Smooth editorial S-curve toe & highlight compression
    tone = mix(tone, tone * tone * (3.0 - 2.0 * tone), 0.48);

    // Subtle dynamic palette rotation keeps title cards & MV loops alive
    float hPhase = fract(hueBase + u_time * cycleSpd);

    // Default hPhase=0.0 yields iconic Midnight Ultramarine (0.64) -> Vivid Coral-Gold (0.06)
    float hShadow = fract(0.64 + hPhase);
    float hMid    = fract(0.92 + hPhase);
    float hHigh   = fract(0.06 + hPhase);

    vec3 inkShadow = hslToRgb(vec3(hShadow, 0.68, 0.12));
    vec3 inkMid    = hslToRgb(vec3(hMid,    0.72, 0.44));
    vec3 inkHigh   = hslToRgb(vec3(hHigh,   0.86, 0.78));

    // Three-stop screenprint gradient avoids muddy gray midtones
    vec3 duoLow  = mix(inkShadow, inkMid,  smoothstep(0.00, 0.54, tone));
    vec3 duoFull = mix(duoLow,    inkHigh, smoothstep(0.42, 0.98, tone));

    // Crisp off-white poster highlight kiss for peak specular readability
    float specKiss = smoothstep(0.86, 1.00, tone);
    duoFull = mix(duoFull, vec3(0.98, 0.96, 0.92), specKiss * 0.42);

    // Subtle silkscreen paper grain & anti-banding dither
    float tooth = (ign(px * 0.75) - 0.5) * 0.032;
    duoFull += tooth;

    // Gentle poster framing vignette
    vec2 d = v_uv - 0.5;
    float frameVig = 1.0 - 0.18 * dot(d, d) * 2.4;
    duoFull *= clamp(frameVig, 0.75, 1.0);

    vec3 outRgb = mix(src.rgb, clamp(duoFull, 0.0, 1.0), wetMix);
    fragColor = vec4(outRgb, src.a);
}
