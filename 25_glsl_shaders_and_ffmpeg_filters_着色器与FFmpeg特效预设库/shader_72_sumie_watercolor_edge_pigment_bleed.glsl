#version 300 es
precision highp float;

// ============================================================================
// SHADER_72: Sumi-e Watercolor Edge Pigment Bleed (水墨宣纸边缘晕染渗化)
// Algorithm: East-Asian Xuan rice-paper ink-wash & watercolor capillary bleed:
//            combines 4-quadrant Kuwahara directional smoothing (painterly
//            wash preservation), capillary pigment pooling (coffee-ring edge
//            darkening along high-gradient ink boundaries), organic rice-paper
//            fiber bump shading, and subtle wet-edge diffusion.
// Standard Uniforms:
//   u_tex          - Source RGBA video/image texture (输入纹理)
//   u_resolution   - Viewport resolution in pixels (画布分辨率)
//   u_time         - Playback timestamp in seconds (时间秒)
// Custom Uniforms:
//   u_bleed_px     - Capillary wet-edge pigment spread in px, 1.0..8.0 (默认 3.4)
//   u_ink_pooling  - Dark pigment edge pooling intensity, 0.0..1.5 (默认 0.72)
//   u_paper_grain  - Xuan rice-paper warm fiber texture amount, 0.0..1.0 (默认 0.45)
//   u_ink_desat    - Sumi-e muted mineral pigment desaturation, 0.0..1.0 (默认 0.42)
// ============================================================================

uniform sampler2D u_tex;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_bleed_px;
uniform float u_ink_pooling;
uniform float u_paper_grain;
uniform float u_ink_desat;

in vec2 v_uv;
out vec4 fragColor;

float hash21(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float paperNoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
        u.y
    );
}

// Compute mean & luminance variance of one Kuwahara quadrant for clean wash strokes
void sampleQuadrant(vec2 uv, vec2 texel, vec2 dirSign, float stepPx, out vec3 meanCol, out float varVal) {
    vec3 m1 = vec3(0.0);
    vec3 m2 = vec3(0.0);
    for (int y = 0; y <= 2; ++y) {
        for (int x = 0; x <= 2; ++x) {
            vec2 off = vec2(float(x) * dirSign.x, float(y) * dirSign.y) * stepPx * texel;
            vec3 c = texture(u_tex, clamp(uv + off, texel, 1.0 - texel)).rgb;
            m1 += c;
            m2 += c * c;
        }
    }
    meanCol = m1 / 9.0;
    vec3 v = max(m2 / 9.0 - meanCol * meanCol, vec3(0.0));
    varVal = v.r + v.g + v.b;
}

void main() {
    vec2 res = max(u_resolution, vec2(1.0));
    vec2 texel = 1.0 / res;

    float bleedPx = clamp(u_bleed_px > 0.0 ? u_bleed_px : 3.4, 0.8, 10.0);
    float pooling = clamp(u_ink_pooling >= 0.0 ? u_ink_pooling : 0.72, 0.0, 1.8);
    float grainAmt = clamp(u_paper_grain >= 0.0 ? u_paper_grain : 0.45, 0.0, 1.0);
    float inkDesat = clamp(u_ink_desat >= 0.0 ? u_ink_desat : 0.42, 0.0, 1.0);

    // Anisotropic Xuan paper fiber field drives organic wet-ink capillary distortion
    vec2 paperCoord = gl_FragCoord.xy * 0.085;
    float fiberA = paperNoise(paperCoord * vec2(1.0, 2.8));
    float fiberB = paperNoise(paperCoord * vec2(2.6, 0.9) + 17.3);
    float fineTooth = paperNoise(gl_FragCoord.xy * 0.42);
    float paperHeight = fiberA * 0.45 + fiberB * 0.35 + fineTooth * 0.20;

    // Slight capillary UV wobble spreads ink along paper grain fibers
    vec2 bleedOffset = (vec2(fiberA - 0.5, fiberB - 0.5) * 2.0) * bleedPx * texel;
    vec2 wetUv = clamp(v_uv + bleedOffset, texel, 1.0 - texel);

    // 4-quadrant Kuwahara filter produces translucent pooled ink washes
    vec3 qMean[4];
    float qVar[4];
    float kStep = bleedPx * 0.55;
    sampleQuadrant(wetUv, texel, vec2(-1.0, -1.0), kStep, qMean[0], qVar[0]);
    sampleQuadrant(wetUv, texel, vec2( 1.0, -1.0), kStep, qMean[1], qVar[1]);
    sampleQuadrant(wetUv, texel, vec2(-1.0,  1.0), kStep, qMean[2], qVar[2]);
    sampleQuadrant(wetUv, texel, vec2( 1.0,  1.0), kStep, qMean[3], qVar[3]);

    vec3 wash = qMean[0];
    float minV = qVar[0];
    for (int i = 1; i < 4; ++i) {
        if (qVar[i] < minV) {
            minV = qVar[i];
            wash = qMean[i];
        }
    }

    // Pigment pooling (wet-edge rim darkening): difference between local detail and broad wash
    vec3 broadBlur = (qMean[0] + qMean[1] + qMean[2] + qMean[3]) * 0.25;
    float edgePool = clamp(length(wash - broadBlur) * 3.8, 0.0, 1.0);
    float dryEdge = smoothstep(0.08, 0.55, edgePool);

    // Blend mineral pigment toward Sumi-e carbon ink & warm Xuan cream paper highlights
    float washLuma = dot(wash, vec3(0.299, 0.587, 0.114));
    vec3 sumiInk = mix(vec3(0.10, 0.11, 0.12), vec3(0.95, 0.92, 0.85), smoothstep(0.04, 0.96, washLuma));
    vec3 pigment = mix(wash, sumiInk, inkDesat);

    // Darken wet-edge perimeter where suspended ink particles settle on drying
    pigment = mix(pigment, pigment * pigment * 0.62, dryEdge * pooling * 0.78);

    // Multiply warm fibrous Xuan rice-paper tooth onto the painted wash
    vec3 xuanPaper = mix(vec3(0.92, 0.89, 0.82), vec3(0.99, 0.97, 0.92), paperHeight);
    vec3 outRgb = pigment * mix(vec3(1.0), xuanPaper, grainAmt * 0.88);
    // Lift bare paper highlights softly so high-key zones read as unpainted paper
    outRgb = mix(outRgb, xuanPaper, smoothstep(0.86, 1.0, washLuma) * grainAmt * 0.35);

    fragColor = vec4(clamp(outRgb, 0.0, 1.0), texture(u_tex, v_uv).a);
}
