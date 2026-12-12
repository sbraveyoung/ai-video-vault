#version 300 es
precision highp float;

// ============================================================================
// SHADER_71: Glass Brick Architectural Distortion Refraction (建筑玻璃砖折射)
// Algorithm: Mid-century modernist architectural glass-block wall optical
//            refraction: tiles viewport into beveled square glass bricks with
//            internal wavy fluted pillow curvature, computes analytic 3D
//            surface normal per brick, applies Snell-approximated RGB chromatic
//            refraction, mortar-grout occlusion, and grazing Fresnel highlights.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_brick_cols   - Number of glass brick columns across width, 4..28 (默认 10.0)
//   u_refract_str  - Optical refraction displacement strength, 0.01..0.18 (默认 0.065)
//   u_flute_freq   - Internal wavy glass pillow rib frequency, 1.0..6.0 (默认 2.5)
//   u_grout_width  - Architectural mortar joint border width, 0.01..0.12 (默认 0.045)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_brick_cols;
uniform float u_refract_str;
uniform float u_flute_freq;
uniform float u_grout_width;

in vec2 v_uv;
out vec4 fragColor;

// Rounded-square SDF inside a normalized brick cell [-0.5, +0.5]
float roundedBoxSdf(vec2 p, vec2 halfSize, float radius) {
    vec2 q = abs(p) - halfSize + radius;
    return length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - radius;
}

// Evaluate height of curved architectural glass block + internal pressed-glass ripple
float brickHeight(vec2 cellUv, float fluteFreq) {
    vec2 p = cellUv * 2.0; // [-1, 1]
    // Pillow dome drops smoothly toward beveled brick rim
    float dome = max(0.0, 1.0 - pow(abs(p.x), 2.6)) * max(0.0, 1.0 - pow(abs(p.y), 2.6));
    // Subtle pressed wavy water-glass flutes inside each block
    float ripple = 0.08 * sin(p.x * fluteFreq * 3.14159 + sin(p.y * 2.5) * 0.65)
                 + 0.06 * cos(p.y * fluteFreq * 3.14159);
    return dome + ripple * dome;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    float aspect = res.x / res.y;

    float cols = clamp(u_brick_cols > 0.0 ? u_brick_cols : 10.0, 3.0, 32.0);
    float refractStr = clamp(u_refract_str > 0.0 ? u_refract_str : 0.065, 0.005, 0.25);
    float fluteFreq = clamp(u_flute_freq > 0.0 ? u_flute_freq : 2.5, 0.5, 8.0);
    float groutW = clamp(u_grout_width > 0.0 ? u_grout_width : 0.045, 0.005, 0.16);

    vec2 gridCount = vec2(cols, max(2.0, floor(cols / aspect + 0.5)));
    vec2 gridPos = v_uv * gridCount;
    vec2 cellCenter = floor(gridPos) + 0.5;
    vec2 localUv = fract(gridPos) - 0.5; // [-0.5, 0.5]

    // Central finite differences compute the brick's optical surface normal
    const float eps = 0.015;
    float hL = brickHeight(localUv - vec2(eps, 0.0), fluteFreq);
    float hR = brickHeight(localUv + vec2(eps, 0.0), fluteFreq);
    float hD = brickHeight(localUv - vec2(0.0, eps), fluteFreq);
    float hU = brickHeight(localUv + vec2(0.0, eps), fluteFreq);

    vec3 normal = normalize(vec3((hL - hR) / (2.0 * eps), (hD - hU) / (2.0 * eps), 1.35));

    // Subtle internal frosted dispersion & RGB Snell wavelength offset
    vec2 baseShift = normal.xy * refractStr;
    vec2 blockCenterUv = cellCenter / gridCount;
    vec2 uvG = mix(v_uv, blockCenterUv, 0.22) + baseShift;
    vec2 uvR = uvG + baseShift * 0.12;
    vec2 uvB = uvG - baseShift * 0.12;

    // 4-tap subtle frosted glass diffusion behind each thick architectural block
    vec2 texel = 1.0 / res;
    vec3 glassRgb = vec3(0.0);
    for (int k = 0; k < 4; ++k) {
        float ang = float(k) * 1.570796 + 0.785398;
        vec2 blurOff = vec2(cos(ang), sin(ang)) * 2.2 * texel;
        glassRgb.r += texture(u_tex, clamp(uvR + blurOff, texel, 1.0 - texel)).r;
        glassRgb.g += texture(u_tex, clamp(uvG + blurOff, texel, 1.0 - texel)).g;
        glassRgb.b += texture(u_tex, clamp(uvB + blurOff, texel, 1.0 - texel)).b;
    }
    glassRgb *= 0.25;

    // Slight green-aqua soda-lime architectural glass tint + Fresnel rim bevel gleam
    glassRgb *= vec3(0.95, 1.01, 1.00);
    vec3 lightDir = normalize(vec3(0.45, 0.65, 0.85));
    float spec = pow(max(dot(reflect(-lightDir, normal), vec3(0.0, 0.0, 1.0)), 0.0), 22.0);
    float fresnel = pow(1.0 - max(normal.z, 0.0), 2.4);

    // Beveled edge shadow + clean matte architectural grout joint
    float sdf = roundedBoxSdf(localUv, vec2(0.5 - groutW), 0.07);
    float insideGlass = 1.0 - smoothstep(-0.015, 0.012, sdf);
    float bevelRim = smoothstep(-0.075, -0.012, sdf) * insideGlass;

    glassRgb += vec3(0.88, 0.96, 1.00) * (spec * 0.42 + fresnel * 0.28 + bevelRim * 0.16);
    vec3 mortarColor = mix(vec3(0.16, 0.18, 0.20), glassRgb * 0.45, 0.35);

    vec3 outRgb = mix(mortarColor, glassRgb, insideGlass);
    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
