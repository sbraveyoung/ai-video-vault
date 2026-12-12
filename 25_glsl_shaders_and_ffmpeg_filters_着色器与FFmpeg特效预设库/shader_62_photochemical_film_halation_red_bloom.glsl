#version 300 es
precision highp float;

// ============================================================================
// SHADER_62: Photochemical Film Halation Red-Channel Bloom (胶片化学红光光晕)
// Algorithm: Simulates light scattering through 35mm motion-picture emulsion
//            layers, reflecting off the film base back into the red-sensitive
//            silver-halide layer. Separates high-intensity highlights in linear
//            space, applies a dual-radius Gaussian halo (tight crimson core +
//            wide amber-orange bleed), and screen-composites into the plate.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_threshold  - Highlight luminance threshold for halation, 0.35..0.95 (默认 0.68)
//   u_spread_px  - Scattering radius across film base in px, 4.0..36.0 (默认 16.0)
//   u_intensity  - Red-orange halation blend intensity, 0.0..1.5 (默认 0.65)
//   u_warmth     - Orange secondary bleed shift (0=pure red, 1=amber), 0.0..1.0 (默认 0.35)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_threshold;
uniform float u_spread_px;
uniform float u_intensity;
uniform float u_warmth;

in vec2 v_uv;
out vec4 fragColor;

vec3 srgbToLin(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 linToSrgb(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(1.0 / 2.2));
}

// Soft-knee specular energy extraction weighted toward bright red/white emitters
float extractHalationEnergy(vec3 linRgb, float thresh) {
    float luma = dot(linRgb, vec3(0.28, 0.58, 0.14));
    float peak = max(linRgb.r, luma);
    float knee = 0.14;
    float soft = clamp((peak - thresh + knee) / (2.0 * knee), 0.0, 1.0);
    soft = soft * soft * (3.0 - 2.0 * soft);
    float hard = max(peak - thresh, 0.0);
    return hard + soft * 0.18 * max(peak - thresh * 0.85, 0.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float thresh = clamp(u_threshold > 0.0 ? u_threshold : 0.68, 0.20, 0.96);
    float spread = clamp(u_spread_px > 0.0 ? u_spread_px : 16.0, 2.0, 42.0);
    float intensity = clamp(u_intensity >= 0.0 ? u_intensity : 0.65, 0.0, 2.0);
    float warmth = clamp(u_warmth >= 0.0 ? u_warmth : 0.35, 0.0, 1.0);

    vec4 src = texture(u_tex, v_uv);
    vec3 baseLin = srgbToLin(src.rgb);

    // Dual-lobe radial scatter integral: inner tight crimson lobe + outer diffuse red-orange lobe
    float innerHalo = 0.0;
    float outerHalo = 0.0;
    float wInnerSum = 0.0;
    float wOuterSum = 0.0;

    // 12 directional spokes x 3 radial shells (golden-angle staggered for isotropic scatter)
    const int SPOKES = 12;
    const float TWO_PI = 6.2831853;
    float jitterAng = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 0.25;

    for (int s = 0; s < SPOKES; ++s) {
        float ang = (float(s) / float(SPOKES)) * TWO_PI + jitterAng;
        vec2 dir = vec2(cos(ang), sin(ang));

        // Shell 1: Inner crimson scatter (0.28 * spread)
        vec2 uv1 = clamp(v_uv + dir * spread * 0.28 * texel, texel, 1.0 - texel);
        float e1 = extractHalationEnergy(srgbToLin(texture(u_tex, uv1).rgb), thresh);
        innerHalo += e1 * 0.62;
        wInnerSum += 0.62;

        // Shell 2: Mid emulsion bounce (0.62 * spread)
        vec2 uv2 = clamp(v_uv + dir * spread * 0.62 * texel, texel, 1.0 - texel);
        float e2 = extractHalationEnergy(srgbToLin(texture(u_tex, uv2).rgb), thresh);
        innerHalo += e2 * 0.38;
        wInnerSum += 0.38;
        outerHalo += e2 * 0.55;
        wOuterSum += 0.55;

        // Shell 3: Wide base-reflection red glow (1.05 * spread)
        vec2 uv3 = clamp(v_uv + dir * spread * 1.05 * texel, texel, 1.0 - texel);
        float e3 = extractHalationEnergy(srgbToLin(texture(u_tex, uv3).rgb), thresh);
        outerHalo += e3 * 0.45;
        wOuterSum += 0.45;
    }

    innerHalo /= max(wInnerSum, 1e-4);
    outerHalo /= max(wOuterSum, 1e-4);

    // Suppress self-washout on already clipped whites so halation hugs high-contrast borders
    float centerLuma = dot(baseLin, vec3(0.2126, 0.7152, 0.0722));
    float edgeEmphasis = mix(1.0, 0.55, smoothstep(0.75, 1.0, centerLuma));

    // Inner core: fiery orange-red; outer skirt: deep spectral crimson
    vec3 innerTint = mix(vec3(1.00, 0.16, 0.02), vec3(1.00, 0.40, 0.06), warmth);
    vec3 outerTint = mix(vec3(0.95, 0.05, 0.01), vec3(0.98, 0.15, 0.02), warmth);

    vec3 haloLin = (innerTint * innerHalo * 1.15 + outerTint * outerHalo * 0.95) * intensity * edgeEmphasis;

    // Gentle Kodak-style shoulder compression prevents hard clipping in red channel
    vec3 combinedLin = baseLin + haloLin * (1.0 - 0.35 * baseLin);
    combinedLin = combinedLin / (1.0 + 0.12 * max(combinedLin - 0.85, vec3(0.0)));

    vec3 outRgb = linToSrgb(clamp(combinedLin, 0.0, 1.0));
    fragColor = vec4(outRgb, src.a);
}
