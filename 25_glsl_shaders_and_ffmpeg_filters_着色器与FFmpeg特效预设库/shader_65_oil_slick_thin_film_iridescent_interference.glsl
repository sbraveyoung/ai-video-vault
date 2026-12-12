#version 300 es
precision highp float;

// ============================================================================
// SHADER_65: Oil-Slick Thin-Film Iridescent Interference (油膜薄膜干涉虹彩)
// Algorithm: Physically inspired Airy thin-film optical path difference (OPD)
//            interference model: computes 2 * n_film * thickness * cos(theta)
//            from flowing curl-warped film thickness and source surface slope,
//            evaluating constructive/destructive phase shifts at R (650nm),
//            G (532nm), and B (460nm) wavelengths over specular highlights.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_thickness  - Base thin-film thickness in nanometers, 200..900 (默认 480.0)
//   u_flow_speed - Fluid iridescence advection speed, 0.0..2.0 (默认 0.38)
//   u_mix        - Iridescent sheen overlay strength, 0.0..1.0 (默认 0.55)
//   u_ior        - Oil film index of refraction, 1.25..1.85 (默认 1.48)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_thickness;
uniform float u_flow_speed;
uniform float u_mix;
uniform float u_ior;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float valueNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// 4-octave domain-warped fBM representing smoothly undulating oil-film height
float filmFbm(vec2 p) {
    float v = 0.0;
    float amp = 0.5;
    mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
    for (int i = 0; i < 4; ++i) {
        v += amp * valueNoise(p);
        p = rot * p * 2.04 + vec2(1.7, 9.2);
        amp *= 0.5;
    }
    return v;
}

// Thin-film spectral reflectance for RGB primaries (lambda = 650, 532, 460 nm)
vec3 thinFilmReflectance(float opdNm) {
    const vec3 lambda = vec3(650.0, 532.0, 460.0);
    const float TWO_PI = 6.2831853;
    // Phase difference includes half-wave (PI) reflection shift at air-oil interface
    vec3 phase = TWO_PI * opdNm / lambda + 3.14159265;
    // Second-order coherence envelope dampens rainbow cycling for very thick films
    float coherence = exp(-abs(opdNm - 550.0) * 0.00055);
    vec3 interference = 0.5 + 0.5 * cos(phase) * coherence;
    return clamp(interference, 0.0, 1.0);
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;
    float aspect = res.x / res.y;

    float baseThick = clamp(u_thickness > 0.0 ? u_thickness : 480.0, 140.0, 1200.0);
    float flowSpd = clamp(u_flow_speed >= 0.0 ? u_flow_speed : 0.38, 0.0, 3.0);
    float sheenMix = clamp(u_mix >= 0.0 ? u_mix : 0.55, 0.0, 1.0);
    float ior = clamp(u_ior > 0.0 ? u_ior : 1.48, 1.15, 2.20);

    vec4 src = texture(u_tex, v_uv);

    // Derive pseudo-normal from local luminance relief so sheen hugs 3D contours
    float lC = dot(src.rgb, vec3(0.2126, 0.7152, 0.0722));
    float lR = dot(texture(u_tex, clamp(v_uv + vec2(texel.x * 2.0, 0.0), 0.0, 1.0)).rgb, vec3(0.2126, 0.7152, 0.0722));
    float lU = dot(texture(u_tex, clamp(v_uv + vec2(0.0, texel.y * 2.0), 0.0, 1.0)).rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 normal = normalize(vec3((lC - lR) * 4.5, (lC - lU) * 4.5, 1.0));

    // View vector varies slightly across the frame for realistic grazing-angle Fresnel shift
    vec2 ndc = (v_uv - 0.5) * vec2(aspect, 1.0);
    vec3 viewDir = normalize(vec3(-ndc * 0.55, 1.0));
    float cosThetaI = clamp(dot(normal, viewDir), 0.05, 1.0);

    // Snell's law: cos(theta_t) inside the thin film
    float sin2I = max(0.0, 1.0 - cosThetaI * cosThetaI);
    float cosThetaT = sqrt(max(0.02, 1.0 - sin2I / (ior * ior)));

    // Domain-warped fluid oil thickness variation (nm)
    vec2 p = vec2(v_uv.x * aspect, v_uv.y) * 2.6;
    float t = u_time * flowSpd;
    vec2 warp = vec2(filmFbm(p + vec2(t * 0.4, -t * 0.25)), filmFbm(p + vec2(-t * 0.3, t * 0.35) + 4.3));
    float thicknessField = filmFbm(p + warp * 1.45 + vec2(0.0, t * 0.15));
    float localThickness = baseThick * (0.55 + 1.10 * thicknessField) + lC * 165.0;

    // Optical path difference OPD = 2 * n * d * cos(theta_t)
    float opd = 2.0 * ior * localThickness * cosThetaT;
    vec3 iridescence = thinFilmReflectance(opd);

    // Schlick Fresnel term + highlight-aware response keeps dark shadows rich & velvety
    float f0 = pow((1.0 - ior) / (1.0 + ior), 2.0);
    float fresnel = f0 + (1.0 - f0) * pow(1.0 - cosThetaI, 3.2);
    float specularGate = smoothstep(0.08, 0.85, lC) * 0.65 + fresnel * 0.95;

    // Screen/soft-tint composite preserves underlying readability while radiating oil-slick color
    vec3 screenTint = 1.0 - (1.0 - src.rgb) * (1.0 - iridescence * 0.72);
    vec3 multTint = src.rgb * mix(vec3(1.0), iridescence * 1.35 + 0.15, 0.55);
    vec3 styled = mix(multTint, screenTint, 0.58);

    vec3 outRgb = mix(src.rgb, styled, sheenMix * clamp(specularGate, 0.15, 1.0));
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), src.a);
}
