#version 300 es
precision highp float;

// ============================================================================
// SHADER_46: Photochemical Bleach-Bypass Silver Retention (胶片留银冲洗滤镜)
// Algorithm: Models ENR / Skip-Bleach photochemical lab process where metallic
//            silver remains over dye layers: deep crushed shadow contrast,
//            overlay/soft-light silver density retention, cool steel shadows,
//            and crisp desaturated midtones.
// Standard Uniforms:
//   u_tex        - Source RGBA video/image texture (输入纹理)
//   u_resolution - Viewport resolution in pixels (画布分辨率)
//   u_time       - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_silver_amount - Retained silver density blend, 0.0..1.0 (默认 0.72)
//   u_desat         - Dye desaturation strength, 0.0..1.0 (默认 0.48)
//   u_contrast      - S-curve shadow/highlight punch, 0.8..1.8 (默认 1.24)
//   u_cool_shadow   - Steel-blue silver shadow cast, 0.0..0.5 (默认 0.16)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_silver_amount;
uniform float u_desat;
uniform float u_contrast;
uniform float u_cool_shadow;

in vec2 v_uv;
out vec4 fragColor;

// Photochemical overlay operator simulating silver layer optical density
vec3 blendOverlay(vec3 base, vec3 top) {
    vec3 lo = 2.0 * base * top;
    vec3 hi = 1.0 - 2.0 * (1.0 - base) * (1.0 - top);
    return mix(lo, hi, step(0.5, base));
}

// Pegtop continuous soft-light avoids mid-gray discontinuity on gradients
vec3 blendSoftLight(vec3 base, vec3 top) {
    return (1.0 - 2.0 * top) * base * base + 2.0 * top * base;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec4 src = texture(u_tex, v_uv);

    float silverAmt = clamp(u_silver_amount > 0.0 ? u_silver_amount : 0.72, 0.0, 1.0);
    float desat = clamp(u_desat >= 0.0 ? u_desat : 0.48, 0.0, 1.0);
    float contrast = clamp(u_contrast > 0.0 ? u_contrast : 1.24, 0.6, 2.0);
    float coolCast = clamp(u_cool_shadow >= 0.0 ? u_cool_shadow : 0.16, 0.0, 0.6);

    vec3 col = clamp(src.rgb, 0.0, 1.0);

    // Orthochromatic-leaning silver density channel (stronger blue/green response)
    float silverLuma = dot(col, vec3(0.24, 0.64, 0.12));
    float silverCurve = smoothstep(0.04, 0.96, silverLuma);
    vec3 silverLayer = vec3(silverCurve);

    // Combine retained silver with base dye emulsion (60% Overlay + 40% SoftLight)
    vec3 ov = blendOverlay(col, silverLayer);
    vec3 sl = blendSoftLight(col, silverLayer);
    vec3 bleached = mix(col, mix(sl, ov, 0.60), silverAmt);

    // Partial dye bleach desaturation
    float outLuma = dot(bleached, vec3(0.2126, 0.7152, 0.0722));
    bleached = mix(bleached, vec3(outLuma), desat);

    // Filmic toe crush and rolled highlight shoulder
    vec3 sCurve = clamp((bleached - 0.48) * contrast + 0.48, 0.0, 1.0);
    sCurve = sCurve * sCurve * (3.0 - 2.0 * sCurve) * 0.28 + sCurve * 0.72;

    // Cool metallic steel shadow tint & subtle ivory highlight warmth
    float shadowMask = pow(1.0 - clamp(outLuma, 0.0, 1.0), 2.2);
    float hiMask = pow(clamp(outLuma, 0.0, 1.0), 2.4);
    sCurve += vec3(-0.04, 0.005, 0.055) * shadowMask * coolCast * 2.0;
    sCurve += vec3(0.03, 0.02, -0.01) * hiMask * coolCast;

    // Reference resolution & time lightly via negligible sub-LSB film grain
    float grainSeed = dot(v_uv * res, vec2(12.9898, 78.233)) + floor(u_time * 24.0) * 1.37;
    float fineGrain = (fract(sin(grainSeed) * 43758.5453) - 0.5) * 0.022 * silverAmt;

    fragColor = vec4(clamp(sCurve + fineGrain, 0.0, 1.0), src.a);
}
